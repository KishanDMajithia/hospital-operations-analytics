# Hospital Operations & Revenue Analytics

An end-to-end analytics project that follows the patient journey from appointment booking to treatment and payment. It combines operational, financial and data-quality reporting so decision-makers can distinguish raw billing totals from valid completed encounters.

## Live dashboard

**[Open the interactive Streamlit dashboard](https://hospital-operations-analytics-jbvgzdzk4kkw4sfzkl9pc3.streamlit.app/)**

The dashboard covers 12 months of hospital activity and supports automatic filtering by date, branch, specialisation and doctor.

## Business problem

Hospital activity is stored across separate patient, doctor, appointment, treatment and billing records. Reporting directly from the billing table can overstate meaningful financial performance when treatments or bills are linked to appointments that were not completed.

This project addresses three questions:

1. Where are appointment completion, no-show and cancellation gaps occurring?
2. What revenue remains after applying encounter-validity rules?
3. Which records require investigation before they are used for reporting?

## Dashboard preview

### Operations

Tracks appointment conversion, monthly status movement, branch workload and doctor-level operational performance.

![Operations dashboard](assets/operations-dashboard.jpg)

### Revenue

Separates raw billing totals from valid-encounter KPIs and analyses billed value, collections, appointment status and treatment mix.

![Revenue dashboard](assets/revenue-dashboard.jpg)

### Data Quality

Shows the strict validation pass rate, invalid billed value, rule failures and a record-level exception queue.

![Data Quality dashboard](assets/data-quality-dashboard.jpg)

## Key findings

| Finding | Verified result |
|---|---:|
| Appointment completion rate | 23.0% |
| No-show rate | 26.0% |
| Cancellation rate | 25.5% |
| Encounters passing every validation rule | 46 of 200 |
| Treatments and bills linked to non-completed appointments | 154 |
| Raw billed value | ₹551,249.85 |
| Valid billed value | ₹124,100.46 |
| Invalid-status billed value | ₹427,149.39 |
| Orphan, patient, cost and date mismatches | 0 |

The primary data-quality issue is not a broken relationship or mismatched amount. All 154 failed encounters are linked to appointments marked Scheduled, Cancelled or No-show rather than Completed.

## Solution architecture

```mermaid
flowchart TD
    A[Raw hospital CSVs] --> B[Python audit pipeline]
    A --> C[MySQL staging layer]
    C --> D[Governed relational tables]
    D --> E[SQL business analysis]
    B --> F[Streamlit dashboard]
    B --> G[Validation outputs]
```

## Data model

```mermaid
erDiagram
    PATIENTS ||--o{ APPOINTMENTS : books
    DOCTORS ||--o{ APPOINTMENTS : handles
    APPOINTMENTS ||--o| TREATMENTS : produces
    TREATMENTS ||--o| BILLING : generates
    PATIENTS ||--o{ BILLING : charged_to
```

The model uses primary keys, foreign keys, typed dates and times, decimal financial values and controlled status fields. A governed encounter is valid only when it has a completed appointment, treatment and bill with matching patient, date and financial values.

## Analytical coverage

- Appointment completion, no-show, cancellation and scheduling trends
- Branch, specialisation and doctor workload comparisons
- Raw versus valid billed, paid and outstanding value
- Collection performance and payment-status mix
- Treatment mix for valid encounters
- Orphan, patient, cost, date and appointment-status validation
- Record-level exception reporting

The SQL layer contains 15 business analyses using joins, CTEs, window functions, conditional aggregation and validation logic. The dashboard presents 20+ operational, revenue and data-quality KPIs across three pages.

## Technology stack

- **Python and pandas:** ingestion, transformation and validation
- **Streamlit:** interactive dashboard and filtering
- **Plotly:** operational, financial and quality visualisations
- **MySQL and SQL:** staging, governed relational modelling and analysis
- **Git and GitHub:** version control and project publishing
- **Streamlit Community Cloud:** public deployment

## Repository structure

```text
hospital-operations-analytics/
├── .streamlit/config.toml
├── assets/
│   ├── operations-dashboard.jpg
│   ├── revenue-dashboard.jpg
│   └── data-quality-dashboard.jpg
├── data_raw/
│   ├── appointments.csv
│   ├── billing.csv
│   ├── doctors.csv
│   ├── patients.csv
│   └── treatments.csv
├── docs/
│   ├── BUSINESS_RECOMMENDATIONS.md
│   ├── KPI_DICTIONARY.md
│   └── POWER_BI_GUIDE.md
├── outputs/
│   ├── dashboard_preview.html
│   ├── data_quality_test_results.csv
│   ├── encounter_exceptions.csv
│   └── verified_metrics.csv
├── sql_scripts/
│   ├── 01_create_staging_tables.sql
│   ├── 02_data_quality_audit.sql
│   ├── 03_create_final_tables.sql
│   └── 04_business_analysis.sql
├── app.py
├── audit_data.py
├── generate_preview.py
├── load_mysql.py
├── Open_Dashboard.bat
├── requirements.txt
└── README.md
```

## Run locally

Python 3.12 is recommended.

```powershell
git clone https://github.com/Kruze-13/hospital-operations-analytics.git
cd hospital-operations-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows users can subsequently launch the dashboard using `Open_Dashboard.bat`.

## Reproduce the data-quality audit

```powershell
python audit_data.py
```

The audit regenerates:

- `outputs/verified_metrics.csv`
- `outputs/data_quality_test_results.csv`
- `outputs/encounter_exceptions.csv`

To regenerate the static no-install preview:

```powershell
python generate_preview.py
```

## Optional MySQL workflow

The Streamlit dashboard reads the CSV files directly and does not require a database connection. To reproduce the relational SQL workflow:

1. Run `sql_scripts/01_create_staging_tables.sql` in MySQL Workbench.
2. Set the credentials only for the current PowerShell session:

```powershell
$env:HOSPITAL_DB_USER="root"
$env:HOSPITAL_DB_PASSWORD="your-local-password"
python load_mysql.py
```

3. Run the remaining scripts in order:

```text
sql_scripts/02_data_quality_audit.sql
sql_scripts/03_create_final_tables.sql
sql_scripts/04_business_analysis.sql
```

Never commit database passwords or `.streamlit/secrets.toml`.

## Dataset and reporting limitations

- The dataset is synthetic Kaggle portfolio data, not real patient information.
- `Paid` is treated as a proxy for collected value because settlement references and receipt dates are unavailable.
- The strict validation rule treats treatments and bills attached to non-completed appointments as invalid for governed KPI reporting.
- The Power BI document is retained as an optional implementation guide; Streamlit is the completed interactive dashboard for this repository.
