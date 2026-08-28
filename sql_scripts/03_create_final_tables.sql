USE hospital_analytics;

SELECT DATABASE() AS current_database;


/* Creating final tables */

CREATE TABLE patients (
    patient_id             VARCHAR(10) PRIMARY KEY,
    first_name             VARCHAR(50) NOT NULL,
    last_name              VARCHAR(50) NOT NULL,
    gender                 VARCHAR(10) NOT NULL,
    date_of_birth          DATE NOT NULL,
    contact_number         VARCHAR(20) NOT NULL,
    address                VARCHAR(255) NOT NULL,
    registration_date      DATE NOT NULL,
    insurance_provider     VARCHAR(100) NOT NULL,
    insurance_number       VARCHAR(30) NOT NULL,
    email                  VARCHAR(150) NOT NULL
);



CREATE TABLE doctors (
    doctor_id              VARCHAR(10) PRIMARY KEY,
    first_name             VARCHAR(50) NOT NULL,
    last_name              VARCHAR(50) NOT NULL,
    specialization         VARCHAR(100) NOT NULL,
    phone_number           VARCHAR(20) NOT NULL,
    years_experience       INT NOT NULL,
    hospital_branch        VARCHAR(100) NOT NULL,
    email                  VARCHAR(150) NOT NULL,

    CONSTRAINT chk_doctor_experience
        CHECK (years_experience >= 0)
);

CREATE TABLE appointments (
    appointment_id         VARCHAR(10) PRIMARY KEY,
    patient_id             VARCHAR(10) NOT NULL,
    doctor_id              VARCHAR(10) NOT NULL,
    appointment_date       DATE NOT NULL,
    appointment_time       TIME NOT NULL,
    reason_for_visit       VARCHAR(100) NOT NULL,
    status                 VARCHAR(20) NOT NULL,

    CONSTRAINT fk_appointment_patient
        FOREIGN KEY (patient_id)
        REFERENCES patients(patient_id),

    CONSTRAINT fk_appointment_doctor
        FOREIGN KEY (doctor_id)
        REFERENCES doctors(doctor_id),

    CONSTRAINT chk_appointment_status
        CHECK (
            status IN (
                'Scheduled',
                'Completed',
                'No-show',
                'Cancelled'
            )
        )
);



CREATE TABLE treatments (
    treatment_id           VARCHAR(10) PRIMARY KEY,
    appointment_id         VARCHAR(10) NOT NULL,
    treatment_type         VARCHAR(100) NOT NULL,
    description            VARCHAR(255) NOT NULL,
    cost                   DECIMAL(12,2) NOT NULL,
    treatment_date         DATE NOT NULL,

    CONSTRAINT fk_treatment_appointment
        FOREIGN KEY (appointment_id)
        REFERENCES appointments(appointment_id),

    CONSTRAINT uq_treatment_appointment
        UNIQUE (appointment_id),

    CONSTRAINT chk_treatment_cost
        CHECK (cost > 0)
);



CREATE TABLE billing (
    bill_id                VARCHAR(10) PRIMARY KEY,
    patient_id             VARCHAR(10) NOT NULL,
    treatment_id           VARCHAR(10) NOT NULL,
    bill_date              DATE NOT NULL,
    amount                 DECIMAL(12,2) NOT NULL,
    payment_method         VARCHAR(30) NOT NULL,
    payment_status         VARCHAR(20) NOT NULL,

    CONSTRAINT fk_billing_patient
        FOREIGN KEY (patient_id)
        REFERENCES patients(patient_id),

    CONSTRAINT fk_billing_treatment
        FOREIGN KEY (treatment_id)
        REFERENCES treatments(treatment_id),

    CONSTRAINT uq_billing_treatment
        UNIQUE (treatment_id),

    CONSTRAINT chk_billing_amount
        CHECK (amount > 0),

    CONSTRAINT chk_payment_method
        CHECK (
            payment_method IN (
                'Cash',
                'Credit Card',
                'Insurance'
            )
        ),

    CONSTRAINT chk_payment_status
        CHECK (
            payment_status IN (
                'Paid',
                'Pending',
                'Failed'
            )
        )
);


show tables;

/* Loading data into tables */

INSERT INTO patients (
    patient_id,
    first_name,
    last_name,
    gender,
    date_of_birth,
    contact_number,
    address,
    registration_date,
    insurance_provider,
    insurance_number,
    email
)

SELECT
    TRIM(patient_id),
    TRIM(first_name),
    TRIM(last_name),
    UPPER(TRIM(gender)),

    STR_TO_DATE(
        TRIM(date_of_birth),
        '%d-%m-%Y'
    ),

    TRIM(contact_number),
    TRIM(address),

    STR_TO_DATE(
        TRIM(registration_date),
        '%d-%m-%Y'
    ),

    TRIM(insurance_provider),
    TRIM(insurance_number),
    LOWER(TRIM(email))

FROM stg_patients;


INSERT INTO doctors (
    doctor_id,
    first_name,
    last_name,
    specialization,
    phone_number,
    years_experience,
    hospital_branch,
    email
)

SELECT
    TRIM(doctor_id),
    TRIM(first_name),
    TRIM(last_name),
    TRIM(specialization),
    TRIM(phone_number),

    CAST(
        TRIM(years_experience)
        AS UNSIGNED
    ),

    TRIM(hospital_branch),
    LOWER(TRIM(email))

FROM stg_doctors;


INSERT INTO appointments (
    appointment_id,
    patient_id,
    doctor_id,
    appointment_date,
    appointment_time,
    reason_for_visit,
    status
)

SELECT
    TRIM(appointment_id),
    TRIM(patient_id),
    TRIM(doctor_id),

    STR_TO_DATE(
        TRIM(appointment_date),
        '%d-%m-%Y'
    ),

    TIME(
        STR_TO_DATE(
            TRIM(appointment_time),
            '%H:%i:%s'
        )
    ),

    TRIM(reason_for_visit),
    TRIM(status)

FROM stg_appointments;


INSERT INTO treatments (
    treatment_id,
    appointment_id,
    treatment_type,
    description,
    cost,
    treatment_date
)

SELECT
    TRIM(treatment_id),
    TRIM(appointment_id),
    TRIM(treatment_type),
    TRIM(description),

    CAST(
        TRIM(cost)
        AS DECIMAL(12,2)
    ),

    STR_TO_DATE(
        TRIM(treatment_date),
        '%d-%m-%Y'
    )

FROM stg_treatments;

INSERT INTO billing (
    bill_id,
    patient_id,
    treatment_id,
    bill_date,
    amount,
    payment_method,
    payment_status
)

SELECT
    TRIM(bill_id),
    TRIM(patient_id),
    TRIM(treatment_id),

    STR_TO_DATE(
        TRIM(bill_date),
        '%d-%m-%Y'
    ),

    CAST(
        TRIM(amount)
        AS DECIMAL(12,2)
    ),

    TRIM(payment_method),
    TRIM(payment_status)

FROM stg_billing;

/* Viewing data loaded tables */


select * from appointments 
limit 5;


select * from billing 
limit 5;


select * from patients 
limit 5;


select * from doctors 
limit 5;


select * from treatments 
limit 5;



/* Checking if all data was loaded completely */


SELECT
    'Patients' AS table_name,
    (SELECT COUNT(*) FROM stg_patients)
        AS staging_rows,
    (SELECT COUNT(*) FROM patients)
        AS final_rows

UNION ALL

SELECT
    'Doctors',
    (SELECT COUNT(*) FROM stg_doctors),
    (SELECT COUNT(*) FROM doctors)

UNION ALL

SELECT
    'Appointments',
    (SELECT COUNT(*) FROM stg_appointments),
    (SELECT COUNT(*) FROM appointments)

UNION ALL

SELECT
    'Treatments',
    (SELECT COUNT(*) FROM stg_treatments),
    (SELECT COUNT(*) FROM treatments)

UNION ALL

SELECT
    'Billing',
    (SELECT COUNT(*) FROM stg_billing),
    (SELECT COUNT(*) FROM billing);


/* Checking date conversion */


SELECT
    s.appointment_id,
    s.appointment_date AS staging_date,
    f.appointment_date AS final_date

FROM stg_appointments s

JOIN appointments f
    ON TRIM(s.appointment_id)
       = f.appointment_id

LIMIT 10;


/* Amount Conversion */

SELECT
    s.bill_id,
    s.amount AS staging_amount,
    f.amount AS final_amount

FROM stg_billing s

JOIN billing f
    ON TRIM(s.bill_id)
       = f.bill_id

LIMIT 10;


/*   Audit view */


CREATE VIEW encounter_audit AS

SELECT
    a.appointment_id,
    a.patient_id AS appointment_patient_id,
    a.doctor_id,
    a.appointment_date,
    a.appointment_time,
    a.reason_for_visit,
    a.status AS appointment_status,

    t.treatment_id,
    t.treatment_type,
    t.description AS treatment_description,
    t.treatment_date,
    t.cost AS treatment_cost,

    b.bill_id,
    b.patient_id AS billing_patient_id,
    b.bill_date,
    b.amount AS billed_amount,
    b.payment_method,
    b.payment_status,

    CASE
        WHEN t.treatment_id IS NOT NULL
        THEN 1
        ELSE 0
    END AS has_treatment_flag,

    CASE
        WHEN b.bill_id IS NOT NULL
        THEN 1
        ELSE 0
    END AS has_bill_flag,

    CASE
        WHEN a.status = 'Completed'
        THEN 1
        ELSE 0
    END AS completed_appointment_flag,

    CASE
        WHEN a.patient_id = b.patient_id
        THEN 1
        ELSE 0
    END AS patient_match_flag,

    CASE
        WHEN ABS(t.cost - b.amount) <= 0.01
        THEN 1
        ELSE 0
    END AS cost_match_flag,

    CASE
        WHEN a.appointment_date = t.treatment_date
         AND t.treatment_date = b.bill_date
        THEN 1
        ELSE 0
    END AS date_match_flag,

    CASE
        WHEN t.treatment_id IS NOT NULL
         AND b.bill_id IS NOT NULL
         AND a.status = 'Completed'
         AND a.patient_id = b.patient_id
         AND ABS(t.cost - b.amount) <= 0.01
         AND a.appointment_date = t.treatment_date
         AND t.treatment_date = b.bill_date
        THEN 1
        ELSE 0
    END AS dq_pass_flag

FROM appointments a

LEFT JOIN treatments t
    ON a.appointment_id
       = t.appointment_id

LEFT JOIN billing b
    ON t.treatment_id
       = b.treatment_id;



SELECT COUNT(*) AS audited_encounters
FROM encounter_audit;

SELECT *
FROM encounter_audit
LIMIT 10;


/* data quality(dq) pass rate
 *
 * pass rate is only 23% 
 */

SELECT
    COUNT(*) AS audited_encounters,

    SUM(dq_pass_flag) AS passed_encounters,

    COUNT(*) - SUM(dq_pass_flag)
        AS failed_encounters,

    ROUND(
        100.0 * SUM(dq_pass_flag) / COUNT(*),
        1
    ) AS data_quality_pass_rate

FROM encounter_audit;


/* Reconcile data */

SELECT
    ROUND(
        SUM(billed_amount),
        2
    ) AS raw_billed_value,

    ROUND(
        SUM(
            CASE
                WHEN payment_status = 'Paid'
                THEN billed_amount
                ELSE 0
            END
        ),
        2
    ) AS raw_paid_value,

    ROUND(
        SUM(
            CASE
                WHEN dq_pass_flag = 1
                THEN billed_amount
                ELSE 0
            END
        ),
        2
    ) AS valid_billed_value,

    ROUND(
        SUM(
            CASE
                WHEN dq_pass_flag = 1
                 AND payment_status = 'Paid'
                THEN billed_amount
                ELSE 0
            END
        ),
        2
    ) AS valid_paid_value

FROM encounter_audit;

/*

Completion checkpoint


Five staging tables exist.
Five final tables exist.
Final row counts match staging row counts.
Dates are stored as DATE.
Appointment times are stored as TIME.
Costs and amounts are stored as DECIMAL.
Primary keys and foreign keys are active.
encounter_audit contains 200 rows.
dq_pass_flag = 1 for 46 encounters.
dq_pass_flag = 0 for 154 encounters.

*/