"""Reproduce the hospital dataset audit and export verified outputs.

Run from the project root:

    python audit_data.py

The script reads the five CSV files from ``data_raw`` (or ``data/raw``),
validates their keys and relationships, builds an encounter-level audit table,
and writes three files to ``outputs``.
"""

from __future__ import annotations

import os
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent
TABLE_COLUMNS = {
    "patients": [
        "patient_id", "first_name", "last_name", "gender", "date_of_birth",
        "contact_number", "address", "registration_date", "insurance_provider",
        "insurance_number", "email",
    ],
    "doctors": [
        "doctor_id", "first_name", "last_name", "specialization",
        "phone_number", "years_experience", "hospital_branch", "email",
    ],
    "appointments": [
        "appointment_id", "patient_id", "doctor_id", "appointment_date",
        "appointment_time", "reason_for_visit", "status",
    ],
    "treatments": [
        "treatment_id", "appointment_id", "treatment_type", "description",
        "cost", "treatment_date",
    ],
    "billing": [
        "bill_id", "patient_id", "treatment_id", "bill_date", "amount",
        "payment_method", "payment_status",
    ],
}


def resolve_data_directory(project_root: Path = PROJECT_ROOT) -> Path:
    """Locate the CSV directory, allowing an explicit environment override."""
    configured = os.getenv("HOSPITAL_DATA_DIR")
    candidates = []
    if configured:
        candidates.append(Path(configured).expanduser())
    candidates.extend([project_root / "data_raw", project_root / "data" / "raw"])

    for candidate in candidates:
        if candidate.is_dir():
            return candidate.resolve()

    searched = ", ".join(str(path) for path in candidates)
    raise FileNotFoundError(
        f"Could not find the raw CSV folder. Checked: {searched}. "
        "Create data_raw/ or set HOSPITAL_DATA_DIR."
    )


def _find_csv(data_dir: Path, table_name: str) -> Path:
    """Prefer a clean filename but tolerate downloaded suffixes such as (3)."""
    exact = data_dir / f"{table_name}.csv"
    if exact.exists():
        return exact

    matches = sorted(data_dir.glob(f"{table_name}*.csv"))
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise FileNotFoundError(f"Missing {table_name}.csv in {data_dir}")
    raise FileExistsError(
        f"Multiple CSVs match {table_name!r} in {data_dir}; keep one clean copy."
    )


def _clean_text(frame: pd.DataFrame) -> pd.DataFrame:
    cleaned = frame.copy()
    for column in cleaned.columns:
        if cleaned[column].dtype == "object":
            cleaned[column] = cleaned[column].str.strip()
    return cleaned


def load_source_data(data_dir: Path | None = None) -> dict[str, pd.DataFrame]:
    """Load and standardise the five source CSVs without changing their meaning."""
    directory = Path(data_dir).resolve() if data_dir else resolve_data_directory()
    data: dict[str, pd.DataFrame] = {}

    for table_name, expected_columns in TABLE_COLUMNS.items():
        file_path = _find_csv(directory, table_name)
        frame = _clean_text(pd.read_csv(file_path, dtype=str, keep_default_na=False))
        missing_columns = [c for c in expected_columns if c not in frame.columns]
        if missing_columns:
            raise ValueError(
                f"{file_path.name} is missing columns: {', '.join(missing_columns)}"
            )
        data[table_name] = frame[expected_columns].copy()

    for table_name, columns in {
        "patients": ["date_of_birth", "registration_date"],
        "appointments": ["appointment_date"],
        "treatments": ["treatment_date"],
        "billing": ["bill_date"],
    }.items():
        for column in columns:
            data[table_name][column] = pd.to_datetime(
                data[table_name][column], format="%d-%m-%Y", errors="coerce"
            )

    data["doctors"]["years_experience"] = pd.to_numeric(
        data["doctors"]["years_experience"], errors="coerce"
    )
    data["treatments"]["cost"] = pd.to_numeric(
        data["treatments"]["cost"], errors="coerce"
    )
    data["billing"]["amount"] = pd.to_numeric(
        data["billing"]["amount"], errors="coerce"
    )
    return data


def build_encounter_audit(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Join appointment, treatment, and billing rows and calculate DQ flags."""
    appointments = data["appointments"].rename(
        columns={"patient_id": "patient_id_appointment"}
    )
    treatments = data["treatments"].rename(
        columns={"appointment_id": "treatment_appointment_id"}
    )
    billing = data["billing"].rename(
        columns={
            "patient_id": "patient_id_billing",
            "treatment_id": "billing_treatment_id",
        }
    )

    audit = appointments.merge(
        treatments,
        how="left",
        left_on="appointment_id",
        right_on="treatment_appointment_id",
    ).merge(
        billing,
        how="left",
        left_on="treatment_id",
        right_on="billing_treatment_id",
    )

    audit["has_treatment_flag"] = audit["treatment_id"].notna().astype(int)
    audit["has_bill_flag"] = audit["bill_id"].notna().astype(int)
    audit["completed_appointment_flag"] = audit["status"].eq("Completed").astype(int)
    audit["patient_match_flag"] = (
        audit["patient_id_appointment"].notna()
        & audit["patient_id_billing"].notna()
        & audit["patient_id_appointment"].eq(audit["patient_id_billing"])
    ).astype(int)
    audit["cost_match_flag"] = (
        audit["cost"].notna()
        & audit["amount"].notna()
        & audit["cost"].sub(audit["amount"]).abs().le(0.01)
    ).astype(int)
    audit["date_match_flag"] = (
        audit["appointment_date"].notna()
        & audit["treatment_date"].notna()
        & audit["bill_date"].notna()
        & audit["appointment_date"].eq(audit["treatment_date"])
        & audit["treatment_date"].eq(audit["bill_date"])
    ).astype(int)

    required_flags = [
        "has_treatment_flag",
        "has_bill_flag",
        "completed_appointment_flag",
        "patient_match_flag",
        "cost_match_flag",
        "date_match_flag",
    ]
    audit["dq_pass_flag"] = audit[required_flags].eq(1).all(axis=1).astype(int)
    return audit


def _duplicate_or_blank_count(frame: pd.DataFrame, column: str) -> int:
    values = frame[column].fillna("").astype(str).str.strip()
    return int(values.eq("").sum() + values[values.ne("")].duplicated(keep=False).sum())


def _test_row(name: str, exceptions: int) -> dict[str, object]:
    return {"test": name, "passed": exceptions == 0, "exception_count": int(exceptions)}


def run_quality_tests(
    data: dict[str, pd.DataFrame], audit: pd.DataFrame
) -> pd.DataFrame:
    """Return rule-level validation results for the source and encounter layers."""
    patients = data["patients"]
    doctors = data["doctors"]
    appointments = data["appointments"]
    treatments = data["treatments"]
    billing = data["billing"]

    tests = [
        _test_row("Patient primary keys unique", _duplicate_or_blank_count(patients, "patient_id")),
        _test_row("Doctor primary keys unique", _duplicate_or_blank_count(doctors, "doctor_id")),
        _test_row("Appointment primary keys unique", _duplicate_or_blank_count(appointments, "appointment_id")),
        _test_row("Treatment primary keys unique", _duplicate_or_blank_count(treatments, "treatment_id")),
        _test_row("Bill primary keys unique", _duplicate_or_blank_count(billing, "bill_id")),
        _test_row(
            "Appointment patients exist",
            int((~appointments["patient_id"].isin(patients["patient_id"])).sum()),
        ),
        _test_row(
            "Appointment doctors exist",
            int((~appointments["doctor_id"].isin(doctors["doctor_id"])).sum()),
        ),
        _test_row(
            "Treatment appointments exist",
            int((~treatments["appointment_id"].isin(appointments["appointment_id"])).sum()),
        ),
        _test_row(
            "Bill treatments exist",
            int((~billing["treatment_id"].isin(treatments["treatment_id"])).sum()),
        ),
        _test_row(
            "Bill patients exist",
            int((~billing["patient_id"].isin(patients["patient_id"])).sum()),
        ),
        _test_row(
            "Appointment and bill patient agree",
            int((audit["patient_match_flag"] == 0).sum()),
        ),
        _test_row(
            "Treatment cost and bill amount agree",
            int((audit["cost_match_flag"] == 0).sum()),
        ),
        _test_row("Encounter dates agree", int((audit["date_match_flag"] == 0).sum())),
        _test_row(
            "Treatments only follow completed appointments",
            int(
                (
                    audit["treatment_id"].notna()
                    & audit["status"].ne("Completed")
                ).sum()
            ),
        ),
    ]
    return pd.DataFrame(tests)


def calculate_metrics(
    data: dict[str, pd.DataFrame], audit: pd.DataFrame
) -> dict[str, float]:
    """Calculate the verified whole-dataset metrics used by the project."""
    appointments = data["appointments"]
    billing = data["billing"]
    total = float(appointments["appointment_id"].nunique())
    status_counts = appointments.groupby("status")["appointment_id"].nunique()

    raw_billed = float(billing["amount"].sum())
    raw_paid = float(billing.loc[billing["payment_status"].eq("Paid"), "amount"].sum())
    valid = audit[audit["dq_pass_flag"].eq(1)]
    valid_billed = float(valid["amount"].sum())
    valid_paid = float(valid.loc[valid["payment_status"].eq("Paid"), "amount"].sum())

    return {
        "total_appointments": total,
        "completed_appointments": float(status_counts.get("Completed", 0)),
        "completion_rate": float(status_counts.get("Completed", 0) / total) if total else 0.0,
        "no_show_rate": float(status_counts.get("No-show", 0) / total) if total else 0.0,
        "cancellation_rate": float(status_counts.get("Cancelled", 0) / total) if total else 0.0,
        "raw_billed_value": raw_billed,
        "raw_paid_value": raw_paid,
        "raw_collection_rate": raw_paid / raw_billed if raw_billed else 0.0,
        "valid_billed_value": valid_billed,
        "valid_paid_value": valid_paid,
        "valid_collection_rate": valid_paid / valid_billed if valid_billed else 0.0,
        "non_completed_encounters_with_treatment_and_bill": float(
            (
                audit["status"].ne("Completed")
                & audit["treatment_id"].notna()
                & audit["bill_id"].notna()
            ).sum()
        ),
    }


def exception_queue(audit: pd.DataFrame) -> pd.DataFrame:
    """Return the record-level queue used on the Data Quality page."""
    exceptions = audit[audit["dq_pass_flag"].eq(0)].copy()
    exceptions["patient_match"] = exceptions["patient_match_flag"].astype(bool)
    exceptions["cost_match"] = exceptions["cost_match_flag"].astype(bool)
    exceptions["date_match"] = exceptions["date_match_flag"].astype(bool)
    columns = [
        "appointment_id",
        "patient_id_appointment",
        "doctor_id",
        "status",
        "treatment_id",
        "bill_id",
        "amount",
        "payment_status",
        "patient_match",
        "cost_match",
        "date_match",
    ]
    return exceptions[columns].sort_values("appointment_id")


def export_audit_outputs(
    metrics: dict[str, float],
    tests: pd.DataFrame,
    exceptions: pd.DataFrame,
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(metrics.items(), columns=["metric", "value"]).to_csv(
        output_dir / "verified_metrics.csv", index=False
    )
    tests.to_csv(output_dir / "data_quality_test_results.csv", index=False)
    exceptions.to_csv(output_dir / "encounter_exceptions.csv", index=False)


def run_audit(
    data_dir: Path | None = None, output_dir: Path | None = None
) -> tuple[dict[str, pd.DataFrame], pd.DataFrame, dict[str, float], pd.DataFrame]:
    data = load_source_data(data_dir)
    audit = build_encounter_audit(data)
    metrics = calculate_metrics(data, audit)
    tests = run_quality_tests(data, audit)
    exceptions = exception_queue(audit)
    export_audit_outputs(metrics, tests, exceptions, output_dir or PROJECT_ROOT / "outputs")
    return data, audit, metrics, tests


def _print_summary(metrics: dict[str, float], tests: pd.DataFrame) -> None:
    print("Hospital data audit completed")
    print(f"Appointments: {int(metrics['total_appointments'])}")
    print(f"Completion rate: {metrics['completion_rate']:.1%}")
    print(f"Raw billed value: Rs {metrics['raw_billed_value']:,.2f}")
    print(f"Valid billed value: Rs {metrics['valid_billed_value']:,.2f}")
    failed = tests.loc[~tests["passed"]]
    print(f"Rules passed: {int(tests['passed'].sum())}/{len(tests)}")
    if not failed.empty:
        print("Rules requiring attention:")
        for row in failed.itertuples(index=False):
            print(f"  - {row.test}: {row.exception_count} exceptions")
    print(f"Outputs written to: {PROJECT_ROOT / 'outputs'}")


if __name__ == "__main__":
    _, _, calculated_metrics, quality_tests = run_audit()
    _print_summary(calculated_metrics, quality_tests)
