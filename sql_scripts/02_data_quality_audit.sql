/*
 * Number of rows in each table
 */
USE hospital_analytics;

SELECT DATABASE() AS current_database;

SELECT
    'Patients' AS table_name,
    COUNT(*) AS rows_loaded
FROM stg_patients

UNION ALL

SELECT
    'Doctors',
    COUNT(*)
FROM stg_doctors

UNION ALL

SELECT
    'Appointments',
    COUNT(*)
FROM stg_appointments

UNION ALL

SELECT
    'Treatments',
    COUNT(*)
FROM stg_treatments

UNION ALL

SELECT
    'Billing',
    COUNT(*)
    
FROM stg_billing;



/*
 * This querry is used to count values in every patient column - missing values
 * 
 * the trim function is used to remove unnecessary characters(spaces) while fetching our data
 */
SELECT
    SUM(patient_id IS NULL OR TRIM(patient_id) = '') 
        AS missing_patient_id,

    SUM(first_name IS NULL OR TRIM(first_name) = '') 
        AS missing_first_name,

    SUM(last_name IS NULL OR TRIM(last_name) = '') 
        AS missing_last_name,

    SUM(gender IS NULL OR TRIM(gender) = '') 
        AS missing_gender,

    SUM(date_of_birth IS NULL OR TRIM(date_of_birth) = '') 
        AS missing_date_of_birth,

    SUM(contact_number IS NULL OR TRIM(contact_number) = '') 
        AS missing_contact_number,

    SUM(address IS NULL OR TRIM(address) = '') 
        AS missing_address,

    SUM(registration_date IS NULL OR TRIM(registration_date) = '') 
        AS missing_registration_date,

    SUM(insurance_provider IS NULL OR TRIM(insurance_provider) = '') 
        AS missing_insurance_provider,

    SUM(insurance_number IS NULL OR TRIM(insurance_number) = '') 
        AS missing_insurance_number,

    SUM(email IS NULL OR TRIM(email) = '') 
        AS missing_email

FROM stg_patients;

SELECT
    SUM(doctor_id IS NULL OR TRIM(doctor_id) = '')
        AS missing_doctor_id,

    SUM(first_name IS NULL OR TRIM(first_name) = '')
        AS missing_first_name,

    SUM(last_name IS NULL OR TRIM(last_name) = '')
        AS missing_last_name,

    SUM(specialization IS NULL OR TRIM(specialization) = '')
        AS missing_specialization,

    SUM(phone_number IS NULL OR TRIM(phone_number) = '')
        AS missing_phone_number,

    SUM(years_experience IS NULL OR TRIM(years_experience) = '')
        AS missing_years_experience,

    SUM(hospital_branch IS NULL OR TRIM(hospital_branch) = '')
        AS missing_hospital_branch,

    SUM(email IS NULL OR TRIM(email) = '')
        AS missing_email

FROM stg_doctors;

SELECT
    SUM(appointment_id IS NULL OR TRIM(appointment_id) = '')
        AS missing_appointment_id,

    SUM(patient_id IS NULL OR TRIM(patient_id) = '')
        AS missing_patient_id,

    SUM(doctor_id IS NULL OR TRIM(doctor_id) = '')
        AS missing_doctor_id,

    SUM(appointment_date IS NULL OR TRIM(appointment_date) = '')
        AS missing_appointment_date,

    SUM(appointment_time IS NULL OR TRIM(appointment_time) = '')
        AS missing_appointment_time,

    SUM(reason_for_visit IS NULL OR TRIM(reason_for_visit) = '')
        AS missing_reason_for_visit,

    SUM(status IS NULL OR TRIM(status) = '')
        AS missing_status

FROM stg_appointments;

SELECT
    SUM(treatment_id IS NULL OR TRIM(treatment_id) = '')
        AS missing_treatment_id,

    SUM(appointment_id IS NULL OR TRIM(appointment_id) = '')
        AS missing_appointment_id,

    SUM(treatment_type IS NULL OR TRIM(treatment_type) = '')
        AS missing_treatment_type,

    SUM(description IS NULL OR TRIM(description) = '')
        AS missing_description,

    SUM(cost IS NULL OR TRIM(cost) = '')
        AS missing_cost,

    SUM(treatment_date IS NULL OR TRIM(treatment_date) = '')
        AS missing_treatment_date

FROM stg_treatments;

SELECT
    SUM(bill_id IS NULL OR TRIM(bill_id) = '')
        AS missing_bill_id,

    SUM(patient_id IS NULL OR TRIM(patient_id) = '')
        AS missing_patient_id,

    SUM(treatment_id IS NULL OR TRIM(treatment_id) = '')
        AS missing_treatment_id,

    SUM(bill_date IS NULL OR TRIM(bill_date) = '')
        AS missing_bill_date,

    SUM(amount IS NULL OR TRIM(amount) = '')
        AS missing_amount,

    SUM(payment_method IS NULL OR TRIM(payment_method) = '')
        AS missing_payment_method,

    SUM(payment_status IS NULL OR TRIM(payment_status) = '')
        AS missing_payment_status

FROM stg_billing;





/* Duplicate in each table */

SELECT
    TRIM(patient_id) AS patient_id,
    COUNT(*) AS occurrence_count
FROM stg_patients
GROUP BY TRIM(patient_id)
HAVING COUNT(*) > 1;




SELECT
    TRIM(doctor_id) AS doctor_id,
    COUNT(*) AS occurrence_count
FROM stg_doctors
GROUP BY TRIM(doctor_id)
HAVING COUNT(*) > 1;



SELECT
    TRIM(appointment_id) AS appointment_id,
    COUNT(*) AS occurrence_count
FROM stg_appointments
GROUP BY TRIM(appointment_id)
HAVING COUNT(*) > 1;



SELECT
    TRIM(treatment_id) AS treatment_id,
    COUNT(*) AS occurrence_count
FROM stg_treatments
GROUP BY TRIM(treatment_id)
HAVING COUNT(*) > 1;



SELECT
    TRIM(bill_id) AS bill_id,
    COUNT(*) AS occurrence_count
FROM stg_billing
GROUP BY TRIM(bill_id)
HAVING COUNT(*) > 1;

/*
 * Appointment status
 */


SELECT
    TRIM(status) AS appointment_status,
    COUNT(*) AS appointment_count
FROM stg_appointments
GROUP BY TRIM(status)
ORDER BY appointment_count DESC;

/*
 * Unexpected Appointment status
 */


SELECT *
FROM stg_appointments
WHERE TRIM(status) NOT IN (
    'Scheduled',
    'Completed',
    'No-show',
    'Cancelled'
);

/*
 * billing status
 */

SELECT
    TRIM(payment_status) AS payment_status,
    COUNT(*) AS bill_count
FROM stg_billing
GROUP BY TRIM(payment_status)
ORDER BY bill_count DESC;

/*
 * Unexpected Billing status
 */


SELECT *
FROM stg_billing
WHERE TRIM(payment_status) NOT IN (
    'Paid',
    'Pending',
    'Failed'
);

/*
 * payment status
 */


SELECT
    TRIM(payment_method) AS payment_method,
    COUNT(*) AS bill_count
FROM stg_billing
GROUP BY TRIM(payment_method)
ORDER BY bill_count DESC;

/*
 * unexpected payment status
 */


SELECT *
FROM stg_billing
WHERE TRIM(payment_method) NOT IN (
    'Cash',
    'Credit Card',
    'Insurance'
);


/*
 * Test patient date conversion
 */


SELECT
    date_of_birth AS raw_date_of_birth,

    STR_TO_DATE(
        TRIM(date_of_birth),
        '%d-%m-%Y'
    ) AS converted_date_of_birth

FROM stg_patients
LIMIT 10;


/*
 * Find invalid patient dates
 */


SELECT *
FROM stg_patients
WHERE STR_TO_DATE(
    TRIM(date_of_birth),
    '%d-%m-%Y'
) IS NULL;


/*
 * Find invalid registration dates 
 */


SELECT *
FROM stg_patients
WHERE STR_TO_DATE(
    TRIM(registration_date),
    '%d-%m-%Y'
) IS NULL;



/*
 * Find invalid appointment dates
 */

SELECT *
FROM stg_appointments
WHERE STR_TO_DATE(
    TRIM(appointment_date),
    '%d-%m-%Y'
) IS NULL;

/*
 * Find invalid treatment dates
 */

SELECT *
FROM stg_treatments
WHERE STR_TO_DATE(
    TRIM(treatment_date),
    '%d-%m-%Y'
) IS NULL;

/* 
 * Find invalid billing dates 
 */

SELECT *
FROM stg_billing
WHERE STR_TO_DATE(
    TRIM(bill_date),
    '%d-%m-%Y'
) IS NULL;


/*
 * Check appointment coverage
*/

SELECT
    MIN(
        STR_TO_DATE(
            TRIM(appointment_date),
            '%d-%m-%Y'
        )
    ) AS earliest_appointment,

    MAX(
        STR_TO_DATE(
            TRIM(appointment_date),
            '%d-%m-%Y'
        )
    ) AS latest_appointment

FROM stg_appointments;

/*
 * Validate appointment times
 */

SELECT *
FROM stg_appointments
WHERE STR_TO_DATE(
    TRIM(appointment_time),
    '%H:%i:%s'
) IS NULL;

SELECT
    appointment_time AS raw_time,

    TIME(
        STR_TO_DATE(
            TRIM(appointment_time),
            '%H:%i:%s'
        )
    ) AS converted_time

FROM stg_appointments

LIMIT 10;


/*
 * Validate numeric values
 */

/* 1.Doctor experience*/

SELECT *
FROM stg_doctors
WHERE TRIM(years_experience)
      NOT REGEXP '^[0-9]+$';

/* Experience average*/

SELECT
    MIN(CAST(years_experience AS UNSIGNED))
        AS minimum_experience,

    MAX(CAST(years_experience AS UNSIGNED))
        AS maximum_experience,

    ROUND(
        AVG(CAST(years_experience AS UNSIGNED)),
        1
    ) AS average_experience

FROM stg_doctors;


/* Treatment costs*/
SELECT *
FROM stg_treatments
WHERE TRIM(cost)
      NOT REGEXP '^[0-9]+([.][0-9]{1,2})?$';


/* Checking if cost is not a negative value or 0 */

SELECT *
FROM stg_treatments
WHERE CAST(cost AS DECIMAL(12,2)) <= 0;

/*
 * Billing Amounts
 */
SELECT *
FROM stg_billing
WHERE TRIM(amount)
      NOT REGEXP '^[0-9]+([.][0-9]{1,2})?$';


SELECT *
FROM stg_billing
WHERE CAST(amount AS DECIMAL(12,2)) <= 0;


/*
 *Check foreign-key or orphan records
 *
 *An orphan is a child record whose parent does not exist.
 */
SELECT
    'Appointments without patient' AS quality_check,
    COUNT(*) AS exception_count
FROM stg_appointments a

LEFT JOIN stg_patients p
    ON TRIM(a.patient_id) = TRIM(p.patient_id)

WHERE p.patient_id IS NULL


UNION ALL


SELECT
    'Appointments without doctor',
    COUNT(*)
FROM stg_appointments a

LEFT JOIN stg_doctors d
    ON TRIM(a.doctor_id) = TRIM(d.doctor_id)

WHERE d.doctor_id IS NULL


UNION ALL


SELECT
    'Treatments without appointment',
    COUNT(*)
FROM stg_treatments t

LEFT JOIN stg_appointments a
    ON TRIM(t.appointment_id)
       = TRIM(a.appointment_id)

WHERE a.appointment_id IS NULL


UNION ALL


SELECT
    'Bills without treatment',
    COUNT(*)
FROM stg_billing b

LEFT JOIN stg_treatments t
    ON TRIM(b.treatment_id)
       = TRIM(t.treatment_id)

WHERE t.treatment_id IS NULL


UNION ALL


SELECT
    'Bills without patient',
    COUNT(*)
FROM stg_billing b

LEFT JOIN stg_patients p
    ON TRIM(b.patient_id)
       = TRIM(p.patient_id)

WHERE p.patient_id IS NULL;

/*
 * Check appointment patient versus billing patient
 * 
 * to check no appointments exist without bills
 */

SELECT
    a.appointment_id,
    a.patient_id AS appointment_patient,
    b.patient_id AS billing_patient,
    t.treatment_id,
    b.bill_id

FROM stg_appointments a

JOIN stg_treatments t
    ON TRIM(a.appointment_id)
       = TRIM(t.appointment_id)

JOIN stg_billing b
    ON TRIM(t.treatment_id)
       = TRIM(b.treatment_id)

WHERE TRIM(a.patient_id)
      <> TRIM(b.patient_id);

/* Count the mismatches*/

SELECT
    COUNT(*) AS patient_mismatch_count

FROM stg_appointments a

JOIN stg_treatments t
    ON TRIM(a.appointment_id)
       = TRIM(t.appointment_id)

JOIN stg_billing b
    ON TRIM(t.treatment_id)
       = TRIM(b.treatment_id)

WHERE TRIM(a.patient_id)
      <> TRIM(b.patient_id);

/*
 * Compare treatment cost with bill amount
 */
SELECT
    t.treatment_id,
    b.bill_id,

    CAST(t.cost AS DECIMAL(12,2))
        AS treatment_cost,

    CAST(b.amount AS DECIMAL(12,2))
        AS billed_amount,

    CAST(b.amount AS DECIMAL(12,2))
    - CAST(t.cost AS DECIMAL(12,2))
        AS difference

FROM stg_treatments t

JOIN stg_billing b
    ON TRIM(t.treatment_id)
       = TRIM(b.treatment_id)

WHERE ABS(
    CAST(t.cost AS DECIMAL(12,2))
    - CAST(b.amount AS DECIMAL(12,2))
) > 0.01;

/* Cost count mistmatch */

SELECT
    COUNT(*) AS cost_mismatch_count

FROM stg_treatments t

JOIN stg_billing b
    ON TRIM(t.treatment_id)
       = TRIM(b.treatment_id)

WHERE ABS(
    CAST(t.cost AS DECIMAL(12,2))
    - CAST(b.amount AS DECIMAL(12,2))
) > 0.01;

/*
 * Compare encounter dates
 * 
 * This checks whether the appointment, treatment and billing dates match
 */
SELECT
    a.appointment_id,
    t.treatment_id,
    b.bill_id,

    a.appointment_date,
    t.treatment_date,
    b.bill_date

FROM stg_appointments a

JOIN stg_treatments t
    ON TRIM(a.appointment_id)
       = TRIM(t.appointment_id)

JOIN stg_billing b
    ON TRIM(t.treatment_id)
       = TRIM(b.treatment_id)

WHERE STR_TO_DATE(
          TRIM(a.appointment_date),
          '%d-%m-%Y'
      )
      <> STR_TO_DATE(
          TRIM(t.treatment_date),
          '%d-%m-%Y'
      )

   OR STR_TO_DATE(
          TRIM(t.treatment_date),
          '%d-%m-%Y'
      )
      <> STR_TO_DATE(
          TRIM(b.bill_date),
          '%d-%m-%Y'
      );

/*
 * Find treatments linked to non-completed appointments
 */
   
SELECT
    TRIM(a.status) AS appointment_status,

    COUNT(DISTINCT t.treatment_id)
        AS treatment_count,

    COUNT(DISTINCT b.bill_id)
        AS bill_count,

    ROUND(
        SUM(
            CAST(b.amount AS DECIMAL(12,2))
        ),
        2
    ) AS billed_value

FROM stg_appointments a

JOIN stg_treatments t
    ON TRIM(a.appointment_id)
       = TRIM(t.appointment_id)

JOIN stg_billing b
    ON TRIM(t.treatment_id)
       = TRIM(b.treatment_id)

WHERE TRIM(a.status) <> 'Completed'

GROUP BY TRIM(a.status)

ORDER BY treatment_count DESC;

/*
 * Get the overall total
*/
SELECT
    COUNT(DISTINCT t.treatment_id)
        AS invalid_treatment_count,

    COUNT(DISTINCT b.bill_id)
        AS invalid_bill_count,

    ROUND(
        SUM(
            CAST(b.amount AS DECIMAL(12,2))
        ),
        2
    ) AS invalid_billed_value

FROM stg_appointments a

JOIN stg_treatments t
    ON TRIM(a.appointment_id)
       = TRIM(t.appointment_id)

JOIN stg_billing b
    ON TRIM(t.treatment_id)
       = TRIM(b.treatment_id)

WHERE TRIM(a.status) <> 'Completed';


/*
 * Reconcile the raw financial totals
*/
SELECT
    ROUND(
        SUM(
            CAST(amount AS DECIMAL(12,2))
        ),
        2
    ) AS raw_billed_value,

    ROUND(
        SUM(
            CASE
                WHEN TRIM(payment_status) = 'Paid'
                THEN CAST(amount AS DECIMAL(12,2))
                ELSE 0
            END
        ),
        2
    ) AS raw_paid_value,

    ROUND(
        SUM(
            CASE
                WHEN TRIM(payment_status) <> 'Paid'
                THEN CAST(amount AS DECIMAL(12,2))
                ELSE 0
            END
        ),
        2
    ) AS raw_outstanding_value,

    ROUND(
        100.0 *
        SUM(
            CASE
                WHEN TRIM(payment_status) = 'Paid'
                THEN CAST(amount AS DECIMAL(12,2))
                ELSE 0
            END
        )
        /
        SUM(
            CAST(amount AS DECIMAL(12,2))
        ),
        1
    ) AS raw_collection_rate

FROM stg_billing;



/*
 
 
Audit done for:
All 660 source rows were successfully loaded.

No missing mandatory values were found.
No duplicate primary IDs were found.
No invalid dates or numeric values were found.
No orphan records were found.
No patient mismatches were found.
No bill-versus-treatment-cost mismatches were found.
No appointment-versus-treatment-versus-bill date mismatches were found.

However, 154 of 200 treatments and bills were linked to
appointments that were not completed. These records represent
₹427,149.39 of raw billed value.

*/


