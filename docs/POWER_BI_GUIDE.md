# Power BI build guide

## Data model

Use single-direction, one-to-many relationships where possible:

- Patients `1 → *` Appointments on `patient_id`
- Doctors `1 → *` Appointments on `doctor_id`
- Appointments `1 → 1` Treatments on `appointment_id`
- Treatments `1 → 1` Billing on `treatment_id`
- Patients `1 → *` Billing on `patient_id` should be inactive or omitted to avoid an ambiguous route. Validate patient agreement in Power Query/audit logic instead.

Create a Calendar table spanning the appointment dates and mark it as the date table. Relate Calendar to Appointments on `appointment_date`. Keep treatment and billing date links inactive unless a measure explicitly needs them.

## Power Query steps

1. Get Data → Text/CSV for all five files in `data/raw`.
2. Set all IDs and phone numbers to Text; amounts/cost to Fixed decimal; dates using **Change type → Using locale → English (United Kingdom)** because inputs are `dd-mm-yyyy`.
3. Trim text columns and standardise status case, but keep the original query unchanged by creating Reference queries for transformations.
4. Merge Appointments→Treatments→Billing into `Encounter Audit` and add flags matching `sql/01_schema.sql`.
5. Keep the five raw queries plus the audit query. Disable load only for intermediate helper queries.

## Core DAX measures

```DAX
Total Appointments = DISTINCTCOUNT(Appointments[appointment_id])

Completed Appointments =
CALCULATE([Total Appointments], Appointments[status] = "Completed")

Completion Rate = DIVIDE([Completed Appointments], [Total Appointments])

No-show Rate =
DIVIDE(CALCULATE([Total Appointments], Appointments[status] = "No-show"), [Total Appointments])

Cancellation Rate =
DIVIDE(CALCULATE([Total Appointments], Appointments[status] = "Cancelled"), [Total Appointments])

Scheduled Records =
CALCULATE([Total Appointments], Appointments[status] = "Scheduled")

Unique Patients = DISTINCTCOUNT(Appointments[patient_id])

Raw Billed Value = SUM(Billing[amount])

Raw Paid Value = CALCULATE([Raw Billed Value], Billing[payment_status] = "Paid")

Raw Collection Rate = DIVIDE([Raw Paid Value], [Raw Billed Value])

Valid Billed Value =
CALCULATE(SUM('Encounter Audit'[amount]), 'Encounter Audit'[dq_pass_flag] = 1)

Valid Paid Value =
CALCULATE([Valid Billed Value], 'Encounter Audit'[payment_status] = "Paid")

Valid Collection Rate = DIVIDE([Valid Paid Value], [Valid Billed Value])

Valid Outstanding Value = [Valid Billed Value] - [Valid Paid Value]

Invalid Encounter Count =
CALCULATE(COUNTROWS('Encounter Audit'), 'Encounter Audit'[dq_pass_flag] = 0)

Data Quality Pass Rate =
DIVIDE(CALCULATE(COUNTROWS('Encounter Audit'), 'Encounter Audit'[dq_pass_flag] = 1), COUNTROWS('Encounter Audit'))
```

Repeat patient rate requires a patient-frequency calculation:

```DAX
Repeat Patients =
COUNTROWS(FILTER(VALUES(Appointments[patient_id]), CALCULATE([Total Appointments]) >= 2))

Repeat Patient Rate = DIVIDE([Repeat Patients], [Unique Patients])
```

## Page 1 — Operations

- KPI cards: Appointments, Completion rate, No-show rate, Cancellation rate, Scheduled records.
- Line chart: Month on axis; appointment count split by status.
- Matrix: Doctor → specialty → branch with appointments and three rates.
- Bar chart: branch workload share.
- Slicers: date, branch, specialty, doctor, visit reason.

## Page 2 — Revenue

- Put a visible warning banner explaining raw vs valid encounters.
- KPI cards: Valid billed, valid paid, valid collection rate, valid outstanding, average valid bill.
- Small secondary cards: raw billed and raw collection rate for reconciliation only.
- Column chart: valid billed value by payment status.
- Bar chart: valid treatment mix.
- Drill-through table: bill → treatment → appointment with validity flags.

## Page 3 — Data Quality

- KPI cards: DQ pass rate, invalid encounter count, orphan count, mismatch count.
- Bar chart: invalid encounters and billed value by appointment status.
- Rule-level audit table: rule, exceptions, pass/fail.
- Exception queue with appointment, treatment, bill, doctor, status, amount, and failed flags.
- Conditional colours: red exceptions, amber warnings, green passes.

## Screenshots for GitHub

Export each page as PNG (or take a clean full-page screenshot at 100% zoom) and save as:

- `screenshots/01_operations.png`
- `screenshots/02_revenue.png`
- `screenshots/03_data_quality.png`

