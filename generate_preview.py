"""Generate a portable HTML snapshot of the hospital dashboard.

Run:

    python generate_preview.py

Then open ``outputs/dashboard_preview.html`` in any modern browser.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd

from audit_data import PROJECT_ROOT, build_encounter_audit, load_source_data


def money(value: float) -> str:
    return f"₹{value:,.2f}"


def pct(value: float) -> str:
    return f"{value:.1%}"


def card(label: str, value: str) -> str:
    return f'<div class="card"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'


def make_table(frame: pd.DataFrame) -> str:
    return frame.to_html(index=False, border=0, classes="data-table", escape=True)


def build_preview() -> str:
    data = load_source_data()
    audit = build_encounter_audit(data)
    doctors = data["doctors"][
        ["doctor_id", "first_name", "last_name", "specialization", "hospital_branch"]
    ].copy()
    doctors["doctor_name"] = "Dr " + doctors["first_name"] + " " + doctors["last_name"]
    audit = audit.merge(
        doctors[["doctor_id", "doctor_name", "specialization", "hospital_branch"]],
        on="doctor_id",
        how="left",
    )

    total = audit["appointment_id"].nunique()
    statuses = audit.groupby("status")["appointment_id"].nunique()
    completed = int(statuses.get("Completed", 0))
    no_show = int(statuses.get("No-show", 0))
    cancelled = int(statuses.get("Cancelled", 0))
    scheduled = int(statuses.get("Scheduled", 0))

    doctor = audit.groupby(
        ["doctor_id", "doctor_name", "specialization", "hospital_branch"],
        as_index=False,
    ).agg(
        appointments=("appointment_id", "nunique"),
        completed=("completed_appointment_flag", "sum"),
        no_shows=("status", lambda s: int(s.eq("No-show").sum())),
        cancellations=("status", lambda s: int(s.eq("Cancelled").sum())),
    )
    doctor["completion_rate"] = doctor["completed"] / doctor["appointments"]
    doctor["no_show_rate"] = doctor["no_shows"] / doctor["appointments"]
    doctor["cancellation_rate"] = doctor["cancellations"] / doctor["appointments"]
    doctor_table = doctor[
        [
            "doctor_id", "doctor_name", "specialization", "hospital_branch",
            "appointments", "completion_rate", "no_show_rate", "cancellation_rate",
        ]
    ].sort_values("completion_rate")
    doctor_table.columns = [
        "Doctor ID", "Doctor", "Specialization", "Hospital Branch", "Appointments",
        "Completion Rate", "No-show Rate", "Cancellation Rate",
    ]
    for column in ["Completion Rate", "No-show Rate", "Cancellation Rate"]:
        doctor_table[column] = doctor_table[column].map(pct)

    raw_billed = float(audit["amount"].sum())
    raw_paid = float(audit.loc[audit["payment_status"].eq("Paid"), "amount"].sum())
    valid = audit[audit["dq_pass_flag"].eq(1)]
    valid_billed = float(valid["amount"].sum())
    valid_paid = float(valid.loc[valid["payment_status"].eq("Paid"), "amount"].sum())

    status_value = audit.groupby("status", as_index=False).agg(
        encounters=("appointment_id", "nunique"), billed_value=("amount", "sum")
    )
    status_rows = "".join(
        f'<div class="bar-row"><label>{escape(row.status)}</label>'
        f'<div class="bar"><i style="width:{100 * row.encounters / total:.1f}%"></i></div>'
        f'<b>{row.encounters} · {money(row.billed_value)}</b></div>'
        for row in status_value.itertuples(index=False)
    )

    invalid = audit[audit["dq_pass_flag"].eq(0)].copy()
    invalid_value = float(invalid["amount"].sum())
    orphan_count = int(
        (audit["has_treatment_flag"].eq(0) | audit["has_bill_flag"].eq(0)).sum()
    )
    mismatch_count = int(
        (
            audit["patient_match_flag"].eq(0)
            | audit["cost_match_flag"].eq(0)
            | audit["date_match_flag"].eq(0)
        ).sum()
    )
    exception_table = invalid[
        [
            "appointment_id", "appointment_date", "doctor_id", "hospital_branch",
            "status", "treatment_id", "bill_id", "amount", "payment_status",
        ]
    ].sort_values(["appointment_date", "appointment_id"]).head(20)
    exception_table["appointment_date"] = exception_table["appointment_date"].dt.strftime("%d-%m-%Y")
    exception_table["amount"] = exception_table["amount"].map(money)
    exception_table.columns = [
        "Appointment ID", "Appointment Date", "Doctor ID", "Hospital Branch",
        "Status", "Treatment ID", "Bill ID", "Amount", "Payment Status",
    ]

    operations_cards = "".join(
        [
            card("Appointments", f"{total:,}"),
            card("Completion rate", pct(completed / total)),
            card("No-show rate", pct(no_show / total)),
            card("Cancellation rate", pct(cancelled / total)),
            card("Scheduled records", f"{scheduled:,}"),
        ]
    )
    revenue_cards = "".join(
        [
            card("Raw billed", money(raw_billed)),
            card("Raw paid", money(raw_paid)),
            card("Raw collection", pct(raw_paid / raw_billed)),
            card("Valid billed", money(valid_billed)),
            card("Valid paid", money(valid_paid)),
            card("Valid collection", pct(valid_paid / valid_billed)),
        ]
    )
    quality_cards = "".join(
        [
            card("Strict DQ pass rate", pct(len(valid) / len(audit))),
            card("Invalid encounters", f"{len(invalid):,}"),
            card("Invalid billed value", money(invalid_value)),
            card("Mismatch records", f"{mismatch_count:,}"),
            card("Orphan records", f"{orphan_count:,}"),
        ]
    )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hospital Operations & Revenue Analytics</title>
<style>
:root{{--ink:#182234;--muted:#667085;--navy:#173a5e;--blue:#2878bd;--red:#b42318;--amber:#b54708}}
*{{box-sizing:border-box}} body{{margin:0;background:#f5f7fa;color:var(--ink);font:14px/1.45 Inter,Segoe UI,Arial,sans-serif}}
header{{background:linear-gradient(120deg,#102f4c,#1d5d8f);color:white;padding:30px max(5vw,30px)}}
header h1{{margin:0 0 6px;font-size:28px}} header p{{margin:0;opacity:.82}}
nav{{display:flex;gap:8px;padding:16px max(5vw,30px) 0;flex-wrap:wrap}}
button{{border:0;border-radius:9px;padding:11px 18px;background:#dce7f0;color:#24445f;font-weight:700;cursor:pointer}}
button.active{{background:var(--navy);color:white}} main{{padding:16px max(5vw,30px) 40px}}
.tab{{display:none}} .tab.active{{display:block}} .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:14px;margin-bottom:18px}}
.card,.panel{{background:white;border:1px solid #e4e7ec;border-radius:12px;box-shadow:0 2px 8px #1322380b}}
.card{{padding:17px}} .card span{{display:block;color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em}}
.card strong{{display:block;font-size:25px;margin-top:7px}} .panel{{padding:20px;margin-bottom:18px}}
h2{{margin:0 0 13px;font-size:18px}} .warning{{border-left:5px solid var(--amber);background:#fff8ed;padding:14px 16px;margin-bottom:18px;border-radius:8px;color:#7a2e0e}}
.table-wrap{{overflow:auto;max-height:540px}} table{{border-collapse:collapse;width:100%;font-size:13px}}
th{{background:#edf3f8;color:#344054;text-align:left;position:sticky;top:0}} th,td{{padding:10px 11px;border-bottom:1px solid #eaecf0;white-space:nowrap}}
tr:hover td{{background:#f8fafc}} .bar-row{{display:grid;grid-template-columns:100px 1fr 210px;gap:12px;align-items:center;margin:13px 0}}
.bar{{height:14px;background:#e9eff5;border-radius:20px;overflow:hidden}} .bar i{{display:block;height:100%;background:linear-gradient(90deg,#4c9ad4,#173a5e);border-radius:20px}}
.note{{color:var(--muted);font-size:12px}} @media(max-width:700px){{.bar-row{{grid-template-columns:80px 1fr}}.bar-row b{{grid-column:2}}}}
</style></head><body>
<header><h1>Hospital Operations & Revenue Analytics</h1><p>Synthetic 2023 portfolio dataset · five connected relational tables</p></header>
<nav><button class="active" onclick="showTab('ops',this)">Operations</button><button onclick="showTab('rev',this)">Revenue</button><button onclick="showTab('dq',this)">Data Quality</button></nav>
<main>
<section id="ops" class="tab active"><div class="cards">{operations_cards}</div><div class="panel"><h2>Doctor operational scorecard</h2><div class="table-wrap">{make_table(doctor_table)}</div></div></section>
<section id="rev" class="tab"><div class="warning"><b>Governance warning:</b> raw bills include scheduled, cancelled and no-show appointments. Valid-encounter KPIs should drive decisions.</div><div class="cards">{revenue_cards}</div><div class="panel"><h2>Billed value by appointment status</h2>{status_rows}</div></section>
<section id="dq" class="tab"><div class="cards">{quality_cards}</div><div class="panel"><h2>Exception queue — first 20 of {len(invalid)}</h2><div class="table-wrap">{make_table(exception_table)}</div><p class="note">The complete queue is available in outputs/encounter_exceptions.csv.</p></div></section>
</main>
<script>function showTab(id,el){{document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));document.querySelectorAll('button').forEach(x=>x.classList.remove('active'));document.getElementById(id).classList.add('active');el.classList.add('active')}}</script>
</body></html>"""


def main() -> None:
    output_dir = PROJECT_ROOT / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "dashboard_preview.html"
    output_file.write_text(build_preview(), encoding="utf-8")
    print(f"Dashboard preview created: {output_file}")


if __name__ == "__main__":
    main()

