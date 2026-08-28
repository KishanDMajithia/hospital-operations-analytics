CREATE DATABASE IF NOT EXISTS hospital_analytics;
USE hospital_analytics;


/* =====================================================
   1. PATIENTS — RAW STAGING TABLE
   ===================================================== */

CREATE TABLE stg_patients (
    patient_id             VARCHAR(50),
    first_name             VARCHAR(100),
    last_name              VARCHAR(100),
    gender                 VARCHAR(50),
    date_of_birth          VARCHAR(50),
    contact_number         VARCHAR(50),
    address                VARCHAR(255),
    registration_date      VARCHAR(50),
    insurance_provider     VARCHAR(150),
    insurance_number       VARCHAR(100),
    email                  VARCHAR(255)
);


/* =====================================================
   2. DOCTORS — RAW STAGING TABLE
   ===================================================== */

CREATE TABLE stg_doctors (
    doctor_id              VARCHAR(50),
    first_name             VARCHAR(100),
    last_name              VARCHAR(100),
    specialization         VARCHAR(150),
    phone_number           VARCHAR(50),
    years_experience       VARCHAR(50),
    hospital_branch        VARCHAR(150),
    email                  VARCHAR(255)
);


/* =====================================================
   3. APPOINTMENTS — RAW STAGING TABLE
   ===================================================== */

CREATE TABLE stg_appointments (
    appointment_id         VARCHAR(50),
    patient_id             VARCHAR(50),
    doctor_id              VARCHAR(50),
    appointment_date       VARCHAR(50),
    appointment_time       VARCHAR(50),
    reason_for_visit       VARCHAR(255),
    status                 VARCHAR(50)
);


/* =====================================================
   4. TREATMENTS — RAW STAGING TABLE
   ===================================================== */

CREATE TABLE stg_treatments (
    treatment_id           VARCHAR(50),
    appointment_id         VARCHAR(50),
    treatment_type         VARCHAR(150),
    description            VARCHAR(255),
    cost                   VARCHAR(50),
    treatment_date         VARCHAR(50)
);


/* =====================================================
   5. BILLING — RAW STAGING TABLE
   ===================================================== */

CREATE TABLE stg_billing (
    bill_id                VARCHAR(50),
    patient_id             VARCHAR(50),
    treatment_id           VARCHAR(50),
    bill_date              VARCHAR(50),
    amount                 VARCHAR(50),
    payment_method         VARCHAR(100),
    payment_status         VARCHAR(50)
);