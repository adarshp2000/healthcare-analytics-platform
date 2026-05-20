-- Phase 3: Staging table DDL
-- One row per hospital encounter (raw + cleansed).

USE SCHEMA HEALTHCARE_ANALYTICS.STAGING;

CREATE OR REPLACE TABLE ENCOUNTERS (
    encounter_id                NUMBER,
    patient_nbr                 NUMBER,
    race                        STRING,
    gender                      STRING,
    age                         STRING,
    age_midpoint                FLOAT,
    admission_type_id           NUMBER,
    discharge_disposition_id    NUMBER,
    time_in_hospital            NUMBER,
    num_lab_procedures          NUMBER,
    num_medications             NUMBER,
    diag_1                      STRING,
    diag_2                      STRING,
    diag_3                      STRING,
    diag_1_chapter              STRING,
    diag_2_chapter              STRING,
    diag_3_chapter              STRING,
    readmitted                  STRING,
    readmit_30d                 NUMBER
);

-- Sanity check after load
-- SELECT COUNT(*) FROM ENCOUNTERS;
-- SELECT * FROM ENCOUNTERS LIMIT 5;
