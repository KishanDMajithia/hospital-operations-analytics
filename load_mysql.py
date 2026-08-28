"""Load the five raw CSV files into the MySQL staging tables.

First run ``sql_scripts/01_create_staging_tables.sql`` in MySQL Workbench. Then set:

    HOSPITAL_DB_USER
    HOSPITAL_DB_PASSWORD

Optional variables are HOSPITAL_DB_HOST, HOSPITAL_DB_PORT,
HOSPITAL_DB_NAME, and HOSPITAL_DATA_DIR.
"""

from __future__ import annotations

import argparse
import os
import sys

from audit_data import TABLE_COLUMNS, load_source_data

try:
    import mysql.connector as mysql_connector
except ModuleNotFoundError:  # Handled with a user-friendly message at runtime.
    mysql_connector = None


LOAD_ORDER = ["patients", "doctors", "appointments", "treatments", "billing"]


def connection_settings() -> dict[str, object]:
    user = os.getenv("HOSPITAL_DB_USER")
    password = os.getenv("HOSPITAL_DB_PASSWORD")
    if not user or password is None:
        raise RuntimeError(
            "Set HOSPITAL_DB_USER and HOSPITAL_DB_PASSWORD before running the loader."
        )
    return {
        "host": os.getenv("HOSPITAL_DB_HOST", "localhost"),
        "port": int(os.getenv("HOSPITAL_DB_PORT", "3306")),
        "user": user,
        "password": password,
        "database": os.getenv("HOSPITAL_DB_NAME", "hospital_analytics"),
    }


def _staging_table(source_name: str) -> str:
    return f"stg_{source_name}"


def _serialise(value: object) -> object:
    if value is None:
        return None
    if hasattr(value, "strftime"):
        return value.strftime("%d-%m-%Y")
    try:
        if value != value:  # NaN/NaT
            return None
    except (TypeError, ValueError):
        pass
    return str(value)


def load_staging_tables(replace: bool = False) -> None:
    if mysql_connector is None:
        raise RuntimeError(
            "MySQL connector is not installed. Run: pip install -r requirements.txt"
        )
    data = load_source_data()
    settings = connection_settings()
    connection = mysql_connector.connect(**settings)

    try:
        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")
        existing = {row[0] for row in cursor.fetchall()}
        missing = [_staging_table(name) for name in LOAD_ORDER if _staging_table(name) not in existing]
        if missing:
            raise RuntimeError(
                "Missing staging tables: " + ", ".join(missing)
                + ". Run sql_scripts/01_create_staging_tables.sql first."
            )

        for source_name in LOAD_ORDER:
            table_name = _staging_table(source_name)
            cursor.execute(f"SELECT COUNT(*) FROM `{table_name}`")
            current_rows = int(cursor.fetchone()[0])
            if current_rows and not replace:
                raise RuntimeError(
                    f"{table_name} already contains {current_rows} rows. "
                    "Use --replace only if you intend to reload all staging data."
                )

        if replace:
            for source_name in reversed(LOAD_ORDER):
                cursor.execute(f"DELETE FROM `{_staging_table(source_name)}`")

        for source_name in LOAD_ORDER:
            table_name = _staging_table(source_name)
            columns = TABLE_COLUMNS[source_name]
            placeholders = ", ".join(["%s"] * len(columns))
            column_sql = ", ".join(f"`{column}`" for column in columns)
            insert_sql = f"INSERT INTO `{table_name}` ({column_sql}) VALUES ({placeholders})"
            rows = [
                tuple(_serialise(value) for value in row)
                for row in data[source_name][columns].itertuples(index=False, name=None)
            ]
            cursor.executemany(insert_sql, rows)
            print(f"Loaded {len(rows):>3} rows into {table_name}")

        connection.commit()
        print("Staging load completed successfully.")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Delete existing staging rows before reloading the CSV files.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    try:
        load_staging_tables(replace=parse_args().replace)
    except Exception as exc:
        print(f"Load failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
