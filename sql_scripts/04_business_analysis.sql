/*
 * Hospital Operations, Revenue and Data Quality Analytics
 * File: 04_business_analysis.sql
 * Database: MySQL 8+
 *
 * Prerequisite:
 * Run creating_tables.sql, 02_data_quality_audit.sql and
 * 03_create_final_tables.sql before this file.
 *
 * Execute each numbered query separately in MySQL Workbench.
 */

USE hospital_analytics;

SELECT DATABASE() AS current_database;


/* =====================================================
   QUERY 1: APPOINTMENT CONVERSION FUNNEL
   Business question:
   What proportion of appointments converts into completed care?
   ===================================================== */

SELECT
    COUNT(DISTINCT appointment_id) AS total_appointments,

    COUNT(DISTINCT CASE
        WHEN status = 'Completed' THEN appointment_id
    END) AS completed_appointments,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN status = 'Completed' THEN appointment_id
        END) / NULLIF(COUNT(DISTINCT appointment_id), 0),
        1
    ) AS completion_rate_pct,

    COUNT(DISTINCT CASE
        WHEN status = 'No-show' THEN appointment_id
    END) AS no_show_appointments,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN status = 'No-show' THEN appointment_id
        END) / NULLIF(COUNT(DISTINCT appointment_id), 0),
        1
    ) AS no_show_rate_pct,

    COUNT(DISTINCT CASE
        WHEN status = 'Cancelled' THEN appointment_id
    END) AS cancelled_appointments,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN status = 'Cancelled' THEN appointment_id
        END) / NULLIF(COUNT(DISTINCT appointment_id), 0),
        1
    ) AS cancellation_rate_pct,

    COUNT(DISTINCT CASE
        WHEN status = 'Scheduled' THEN appointment_id
    END) AS scheduled_appointments

FROM appointments;


/* =====================================================
   QUERY 2: MONTHLY APPOINTMENT TREND
   Business question:
   How do completion, no-show and cancellation rates change by month?
   ===================================================== */

SELECT
    DATE_FORMAT(appointment_date, '%Y-%m') AS appointment_month,
    COUNT(DISTINCT appointment_id) AS total_appointments,

    COUNT(DISTINCT CASE
        WHEN status = 'Completed' THEN appointment_id
    END) AS completed_appointments,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN status = 'Completed' THEN appointment_id
        END) / NULLIF(COUNT(DISTINCT appointment_id), 0),
        1
    ) AS completion_rate_pct,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN status = 'No-show' THEN appointment_id
        END) / NULLIF(COUNT(DISTINCT appointment_id), 0),
        1
    ) AS no_show_rate_pct,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN status = 'Cancelled' THEN appointment_id
        END) / NULLIF(COUNT(DISTINCT appointment_id), 0),
        1
    ) AS cancellation_rate_pct

FROM appointments
GROUP BY DATE_FORMAT(appointment_date, '%Y-%m')
ORDER BY appointment_month;


/* =====================================================
   QUERY 3: UNIQUE AND REPEAT PATIENTS
   Business question:
   How many patients used the hospital and how many visited repeatedly?
   ===================================================== */

WITH patient_frequency AS (
    SELECT
        patient_id,
        COUNT(DISTINCT appointment_id) AS appointment_count
    FROM appointments
    GROUP BY patient_id
)

SELECT
    COUNT(*) AS unique_patients,

    SUM(CASE
        WHEN appointment_count >= 2 THEN 1
        ELSE 0
    END) AS repeat_patients,

    ROUND(
        100.0 * SUM(CASE
            WHEN appointment_count >= 2 THEN 1
            ELSE 0
        END) / NULLIF(COUNT(*), 0),
        1
    ) AS repeat_patient_rate_pct,

    ROUND(AVG(appointment_count), 2) AS appointments_per_active_patient

FROM patient_frequency;


/* =====================================================
   QUERY 4: DOCTOR WORKLOAD AND OPERATIONAL PERFORMANCE
   Business question:
   Which doctors have workload, completion, no-show or cancellation gaps?
   ===================================================== */

SELECT
    d.doctor_id,
    CONCAT('Dr ', d.first_name, ' ', d.last_name) AS doctor_name,
    d.specialization,
    d.hospital_branch,
    COUNT(DISTINCT a.appointment_id) AS total_appointments,

    COUNT(DISTINCT CASE
        WHEN a.status = 'Completed' THEN a.appointment_id
    END) AS completed_appointments,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.status = 'Completed' THEN a.appointment_id
        END) / NULLIF(COUNT(DISTINCT a.appointment_id), 0),
        1
    ) AS completion_rate_pct,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.status = 'No-show' THEN a.appointment_id
        END) / NULLIF(COUNT(DISTINCT a.appointment_id), 0),
        1
    ) AS no_show_rate_pct,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.status = 'Cancelled' THEN a.appointment_id
        END) / NULLIF(COUNT(DISTINCT a.appointment_id), 0),
        1
    ) AS cancellation_rate_pct

FROM doctors d
LEFT JOIN appointments a
    ON d.doctor_id = a.doctor_id
GROUP BY
    d.doctor_id,
    d.first_name,
    d.last_name,
    d.specialization,
    d.hospital_branch
ORDER BY
    completion_rate_pct ASC,
    total_appointments DESC;


/* =====================================================
   QUERY 5: BRANCH WORKLOAD AND PERFORMANCE
   Business question:
   Which branches carry the most workload and where are the gaps?
   ===================================================== */

WITH branch_performance AS (
    SELECT
        d.hospital_branch,
        COUNT(DISTINCT a.appointment_id) AS total_appointments,

        COUNT(DISTINCT CASE
            WHEN a.status = 'Completed' THEN a.appointment_id
        END) AS completed_appointments,

        COUNT(DISTINCT CASE
            WHEN a.status = 'No-show' THEN a.appointment_id
        END) AS no_show_appointments,

        COUNT(DISTINCT CASE
            WHEN a.status = 'Cancelled' THEN a.appointment_id
        END) AS cancelled_appointments

    FROM appointments a
    JOIN doctors d
        ON a.doctor_id = d.doctor_id
    GROUP BY d.hospital_branch
)

SELECT
    hospital_branch,
    total_appointments,

    ROUND(
        100.0 * total_appointments
        / NULLIF(SUM(total_appointments) OVER (), 0),
        1
    ) AS workload_share_pct,

    completed_appointments,

    ROUND(
        100.0 * completed_appointments
        / NULLIF(total_appointments, 0),
        1
    ) AS completion_rate_pct,

    ROUND(
        100.0 * no_show_appointments
        / NULLIF(total_appointments, 0),
        1
    ) AS no_show_rate_pct,

    ROUND(
        100.0 * cancelled_appointments
        / NULLIF(total_appointments, 0),
        1
    ) AS cancellation_rate_pct

FROM branch_performance
ORDER BY total_appointments DESC;


/* =====================================================
   QUERY 6: SPECIALIZATION PERFORMANCE
   Business question:
   Which medical specializations have the largest operational gaps?
   ===================================================== */

SELECT
    d.specialization,
    COUNT(DISTINCT a.appointment_id) AS total_appointments,

    COUNT(DISTINCT CASE
        WHEN a.status = 'Completed' THEN a.appointment_id
    END) AS completed_appointments,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.status = 'Completed' THEN a.appointment_id
        END) / NULLIF(COUNT(DISTINCT a.appointment_id), 0),
        1
    ) AS completion_rate_pct,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.status = 'No-show' THEN a.appointment_id
        END) / NULLIF(COUNT(DISTINCT a.appointment_id), 0),
        1
    ) AS no_show_rate_pct,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.status = 'Cancelled' THEN a.appointment_id
        END) / NULLIF(COUNT(DISTINCT a.appointment_id), 0),
        1
    ) AS cancellation_rate_pct

FROM appointments a
JOIN doctors d
    ON a.doctor_id = d.doctor_id
GROUP BY d.specialization
ORDER BY completion_rate_pct ASC;


/* =====================================================
   QUERY 7: RAW FINANCIAL KPIs
   Business question:
   What do the billing records show before encounter-quality rules?
   ===================================================== */

SELECT
    COUNT(DISTINCT bill_id) AS total_bills,
    ROUND(SUM(amount), 2) AS raw_billed_value,

    ROUND(SUM(CASE
        WHEN payment_status = 'Paid' THEN amount
        ELSE 0
    END), 2) AS raw_paid_value,

    ROUND(SUM(CASE
        WHEN payment_status <> 'Paid' THEN amount
        ELSE 0
    END), 2) AS raw_outstanding_value,

    ROUND(
        100.0 * SUM(CASE
            WHEN payment_status = 'Paid' THEN amount
            ELSE 0
        END) / NULLIF(SUM(amount), 0),
        1
    ) AS raw_collection_rate_pct,

    ROUND(AVG(amount), 2) AS raw_average_bill_value

FROM billing;


/* =====================================================
   QUERY 8: VALID-ENCOUNTER FINANCIAL KPIs
   Business question:
   What financial performance remains after invalid encounters are excluded?
   ===================================================== */

SELECT
    COUNT(DISTINCT bill_id) AS valid_bill_count,
    ROUND(SUM(billed_amount), 2) AS valid_billed_value,

    ROUND(SUM(CASE
        WHEN payment_status = 'Paid' THEN billed_amount
        ELSE 0
    END), 2) AS valid_paid_value,

    ROUND(SUM(CASE
        WHEN payment_status <> 'Paid' THEN billed_amount
        ELSE 0
    END), 2) AS valid_outstanding_value,

    ROUND(
        100.0 * SUM(CASE
            WHEN payment_status = 'Paid' THEN billed_amount
            ELSE 0
        END) / NULLIF(SUM(billed_amount), 0),
        1
    ) AS valid_collection_rate_pct,

    ROUND(AVG(billed_amount), 2) AS valid_average_bill_value

FROM encounter_audit
WHERE dq_pass_flag = 1;


/* =====================================================
   QUERY 9: PAYMENT-STATUS ANALYSIS
   Business question:
   How are bills and billed value divided among paid, pending and failed?
   ===================================================== */

WITH payment_summary AS (
    SELECT
        payment_status,
        COUNT(DISTINCT bill_id) AS bill_count,
        SUM(amount) AS billed_value
    FROM billing
    GROUP BY payment_status
)

SELECT
    payment_status,
    bill_count,

    ROUND(
        100.0 * bill_count / NULLIF(SUM(bill_count) OVER (), 0),
        1
    ) AS bill_share_pct,

    ROUND(billed_value, 2) AS billed_value,

    ROUND(
        100.0 * billed_value / NULLIF(SUM(billed_value) OVER (), 0),
        1
    ) AS value_share_pct,

    ROUND(billed_value / NULLIF(bill_count, 0), 2) AS average_bill_value

FROM payment_summary
ORDER BY billed_value DESC;


/* =====================================================
   QUERY 10: TREATMENT MIX
   Business question:
   Which treatments occur most often and how much remains valid?
   ===================================================== */

SELECT
    treatment_type,
    COUNT(DISTINCT treatment_id) AS raw_treatment_count,
    SUM(dq_pass_flag) AS valid_treatment_count,
    ROUND(SUM(treatment_cost), 2) AS raw_treatment_value,

    ROUND(SUM(CASE
        WHEN dq_pass_flag = 1 THEN treatment_cost
        ELSE 0
    END), 2) AS valid_treatment_value,

    ROUND(AVG(treatment_cost), 2) AS raw_average_treatment_cost

FROM encounter_audit
GROUP BY treatment_type
ORDER BY raw_treatment_count DESC;


/* =====================================================
   QUERY 11: RECORDS LINKED TO NON-COMPLETED APPOINTMENTS
   Business question:
   How many treatments and bills are linked to non-completed appointments?
   ===================================================== */

SELECT
    appointment_status,
    COUNT(DISTINCT treatment_id) AS treatment_count,
    COUNT(DISTINCT bill_id) AS bill_count,
    ROUND(SUM(billed_amount), 2) AS billed_value,

    ROUND(SUM(CASE
        WHEN payment_status = 'Paid' THEN billed_amount
        ELSE 0
    END), 2) AS paid_value

FROM encounter_audit
WHERE appointment_status <> 'Completed'
GROUP BY appointment_status
ORDER BY treatment_count DESC;


/* =====================================================
   QUERY 12: ORPHAN-RECORD AUDIT
   Business question:
   Do any child records point to missing parent records?
   ===================================================== */

SELECT
    'Appointment without patient' AS relationship_test,
    COUNT(*) AS orphan_count
FROM appointments a
LEFT JOIN patients p
    ON a.patient_id = p.patient_id
WHERE p.patient_id IS NULL

UNION ALL

SELECT
    'Appointment without doctor',
    COUNT(*)
FROM appointments a
LEFT JOIN doctors d
    ON a.doctor_id = d.doctor_id
WHERE d.doctor_id IS NULL

UNION ALL

SELECT
    'Treatment without appointment',
    COUNT(*)
FROM treatments t
LEFT JOIN appointments a
    ON t.appointment_id = a.appointment_id
WHERE a.appointment_id IS NULL

UNION ALL

SELECT
    'Bill without treatment',
    COUNT(*)
FROM billing b
LEFT JOIN treatments t
    ON b.treatment_id = t.treatment_id
WHERE t.treatment_id IS NULL

UNION ALL

SELECT
    'Bill without patient',
    COUNT(*)
FROM billing b
LEFT JOIN patients p
    ON b.patient_id = p.patient_id
WHERE p.patient_id IS NULL;


/* =====================================================
   QUERY 13: INTERNAL-CONSISTENCY AUDIT
   Business question:
   Are the connected encounter records internally consistent?
   ===================================================== */

SELECT
    SUM(CASE
        WHEN has_treatment_flag = 0 THEN 1
        ELSE 0
    END) AS missing_treatment_count,

    SUM(CASE
        WHEN has_bill_flag = 0 THEN 1
        ELSE 0
    END) AS missing_bill_count,

    SUM(CASE
        WHEN patient_match_flag = 0 THEN 1
        ELSE 0
    END) AS patient_mismatch_count,

    SUM(CASE
        WHEN cost_match_flag = 0 THEN 1
        ELSE 0
    END) AS cost_mismatch_count,

    SUM(CASE
        WHEN date_match_flag = 0 THEN 1
        ELSE 0
    END) AS date_mismatch_count

FROM encounter_audit;


/* =====================================================
   QUERY 14: OVERALL DATA-QUALITY PASS RATE
   Business question:
   What proportion of encounters passes every defined validity rule?
   ===================================================== */

SELECT
    COUNT(*) AS total_audited_encounters,
    SUM(dq_pass_flag) AS passed_encounters,
    COUNT(*) - SUM(dq_pass_flag) AS failed_encounters,

    ROUND(
        100.0 * SUM(dq_pass_flag) / NULLIF(COUNT(*), 0),
        1
    ) AS data_quality_pass_rate_pct

FROM encounter_audit;


/* =====================================================
   QUERY 15: DETAILED EXCEPTION QUEUE
   Business question:
   Which specific encounters require investigation?
   ===================================================== */

SELECT
    appointment_id,
    appointment_date,
    appointment_patient_id,
    doctor_id,
    appointment_status,
    treatment_id,
    treatment_type,
    treatment_date,
    treatment_cost,
    bill_id,
    billing_patient_id,
    bill_date,
    billed_amount,
    payment_method,
    payment_status,
    has_treatment_flag,
    has_bill_flag,
    completed_appointment_flag,
    patient_match_flag,
    cost_match_flag,
    date_match_flag,
    dq_pass_flag

FROM encounter_audit
WHERE dq_pass_flag = 0
ORDER BY
    appointment_date,
    appointment_id;


/* =====================================================
   FINAL RECONCILIATION
   Compact check of the main operational, financial and
   data-quality results used in the dashboard.
   ===================================================== */

SELECT
    COUNT(*) AS total_appointments,

    SUM(CASE
        WHEN appointment_status = 'Completed' THEN 1
        ELSE 0
    END) AS completed_appointments,

    ROUND(
        100.0 * SUM(CASE
            WHEN appointment_status = 'Completed' THEN 1
            ELSE 0
        END) / NULLIF(COUNT(*), 0),
        1
    ) AS completion_rate_pct,

    ROUND(SUM(billed_amount), 2) AS raw_billed_value,

    ROUND(SUM(CASE
        WHEN payment_status = 'Paid' THEN billed_amount
        ELSE 0
    END), 2) AS raw_paid_value,

    SUM(dq_pass_flag) AS valid_encounters,

    ROUND(SUM(CASE
        WHEN dq_pass_flag = 1 THEN billed_amount
        ELSE 0
    END), 2) AS valid_billed_value,

    COUNT(*) - SUM(dq_pass_flag) AS invalid_encounters

FROM encounter_audit;

