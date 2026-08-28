# Hospital Operations & Revenue Analytics

Portfolio project using **MySQL, Power BI, Python/Streamlit and Excel-compatible CSVs** to analyse 660 rows across five connected hospital tables: 50 patients, 10 doctors, and 200 each of appointments, treatments and bills.

> Dataset note: this is synthetic portfolio data, not real patient data. The analysis covers calendar year 2023.

## Executive finding

The raw financial totals are not decision-safe. **154 of 200 treatments and bills are linked to appointments that were not completed.** These records account for **₹427,149.39 (77.5%)** of the ₹551,249.85 raw billed value. The project therefore separates raw reconciliation metrics from governance-safe metrics based on completed, internally consistent encounters.

| Metric | Verified result |
|---|---:|
| Completion / no-show / cancellation | 23.0% / 26.0% / 25.5% |
| Raw billed / paid / collection | ₹551,249.85 / ₹173,424.90 / 31.5% |
| Valid billed / paid / collection | ₹124,100.46 / ₹31,063.27 / 25.0% |
| Non-completed encounters with treatment and bill | 154 of 200 |
| Orphans / cost mismatches / patient mismatches | 0 / 0 / 0 |

## Data model

```mermaid
erDiagram
    PATIENTS ||--o{ APPOINTMENTS : books
    DOCTORS ||--o{ APPOINTMENTS : attends
    APPOINTMENTS ||--o| TREATMENTS : produces
    TREATMENTS ||--o| BILLING : generates
    PATIENTS ||--o{ BILLING : charged_to
```

The direct Patient→Billing relationship is useful for validation but should not create an active ambiguous filter route in Power BI.

## Run the immediate dashboard for free

Install Python 3.11+ and use a terminal in this folder:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The browser opens a three-page dashboard: Operations, Revenue and Data Quality. No database is required for this demonstration layer.

## Build the MySQL analysis for free

1. Install **MySQL Community Server 8.4 LTS** and **MySQL Workbench** from the official MySQL downloads.
2. In Workbench, open and run `sql/01_schema.sql`.
3. With the virtual environment active, set the password only for the current terminal and run the loader:

```powershell
$env:HOSPITAL_DB_USER="root"
$env:HOSPITAL_DB_PASSWORD="your-local-password"
python load_mysql.py
```

4. Open `sql/02_analysis_queries.sql` in Workbench and run the queries. Never commit a password; the project reads it from an environment variable.

## Build Power BI Desktop for free

Power BI Desktop is free on Windows. Follow [`docs/POWER_BI_GUIDE.md`](docs/POWER_BI_GUIDE.md) to import the CSVs, build the data model, create the audit table and use the supplied DAX. A public web publish is not required: the `.pbix` plus screenshots can be shown in interviews and stored in the repository. Do not upload sensitive data to Power BI Service.

## Repository map

```text
data/raw/                     Five source CSVs
sql/01_schema.sql             Relational schema and governed encounter-audit view
sql/02_analysis_queries.sql   15 business and validation analyses
docs/KPI_DICTIONARY.md        Numerator, denominator and exclusion rules
docs/POWER_BI_GUIDE.md        Model, DAX and three-page dashboard specification
docs/BUSINESS_RECOMMENDATIONS.md
audit_data.py                 Reproducible validation and output export
load_mysql.py                 Safe CSV-to-MySQL loader
app.py                        Optional local Streamlit dashboard
generate_preview.py           Creates a no-install HTML dashboard snapshot
outputs/                      Generated metrics and exception queue
```

## Reproduce the audit

```bash
python audit_data.py
```

This writes `verified_metrics.csv`, `data_quality_test_results.csv`, and `encounter_exceptions.csv` into `outputs/`.

For an immediate, dependency-light preview, run `python generate_preview.py` and open `outputs/dashboard_preview.html`.

## Suggested GitHub workflow

1. Create an empty public GitHub repository named `hospital-operations-revenue-analytics`.
2. Copy this project into it, run the audit and dashboard, and add three dashboard screenshots under `screenshots/`.
3. Commit the SQL, documentation, source CSVs (synthetic only), output summaries and screenshots. Do not commit `.venv`, passwords or real health data.
4. Pin the repository to your GitHub profile and link it in the CV project heading.

## CV bullets after you complete the dashboard

- Modelled 660 rows across five relational healthcare tables covering 50 patients, 10 doctors and 200 each of appointments, treatments and bills; defined governed operational, patient and collections KPIs with explicit numerator, denominator and exclusion rules.
- Developed 15 MySQL analyses and validation checks that detected 154 treatments and bills linked to non-completed appointments, preventing ₹427K of logically invalid billed value from distorting revenue reporting.
- Built a three-page Power BI dashboard for completion, no-show, cancellation, doctor workload, collections and data quality, with branch- and specialty-level drill-downs and an encounter exception queue.

Do not claim “built Power BI dashboard” until the `.pbix` and screenshots are complete. Until then, say “designed” or “building.”
