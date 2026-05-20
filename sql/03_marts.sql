-- Phase 5: Star-schema marts
-- Fact table: FACT_ENCOUNTERS
-- Dimension tables: DIM_PATIENT, DIM_DIAGNOSIS

USE SCHEMA HEALTHCARE_ANALYTICS.MARTS;

-- DIM_PATIENT: one row per unique patient
CREATE OR REPLACE TABLE DIM_PATIENT AS
SELECT
    patient_nbr,
    MIN(gender)         AS gender,
    MIN(race)           AS race,
    MIN(age)            AS age_bucket,
    MIN(age_midpoint)   AS age_midpoint,
    COUNT(*)            AS encounter_count
FROM HEALTHCARE_ANALYTICS.STAGING.ENCOUNTERS
GROUP BY patient_nbr;

-- DIM_DIAGNOSIS: one row per ICD-9 code
CREATE OR REPLACE TABLE DIM_DIAGNOSIS AS
SELECT DISTINCT
    diag_1            AS diag_code,
    diag_1_chapter    AS chapter
FROM HEALTHCARE_ANALYTICS.STAGING.ENCOUNTERS
WHERE diag_1 IS NOT NULL;

-- FACT_ENCOUNTERS: the central fact
CREATE OR REPLACE TABLE FACT_ENCOUNTERS AS
SELECT
    encounter_id,
    patient_nbr,
    admission_type_id,
    discharge_disposition_id,
    time_in_hospital            AS length_of_stay,
    num_lab_procedures,
    num_medications,
    diag_1                       AS primary_diag,
    diag_1_chapter               AS primary_chapter,
    readmit_30d
FROM HEALTHCARE_ANALYTICS.STAGING.ENCOUNTERS;

-- Executive KPI view
CREATE OR REPLACE VIEW VW_EXEC_KPIS AS
SELECT
    COUNT(*)                                AS total_encounters,
    COUNT(DISTINCT patient_nbr)             AS unique_patients,
    ROUND(AVG(length_of_stay), 2)           AS avg_los,
    SUM(readmit_30d)                        AS readmits_30d,
    ROUND(100.0 * SUM(readmit_30d) / COUNT(*), 2) AS readmit_rate_pct
FROM FACT_ENCOUNTERS;

-- Readmit rate by primary chapter (the canonical question)
CREATE OR REPLACE VIEW VW_READMIT_BY_CHAPTER AS
SELECT
    primary_chapter,
    COUNT(*)                                AS total_encounters,
    SUM(readmit_30d)                        AS readmits,
    ROUND(100.0 * SUM(readmit_30d) / COUNT(*), 2) AS readmit_rate_pct
FROM FACT_ENCOUNTERS
GROUP BY primary_chapter
ORDER BY readmit_rate_pct DESC;

-- Synthetic monthly trend (dataset has no real dates, so we generate one)
CREATE OR REPLACE VIEW VW_MONTHLY_READMITS AS
WITH dated AS (
    SELECT
        encounter_id,
        primary_chapter,
        readmit_30d,
        DATEADD(day, MOD(encounter_id, 730), DATE '2024-01-01') AS synthetic_date
    FROM FACT_ENCOUNTERS
)
SELECT
    DATE_TRUNC('month', synthetic_date) AS month,
    primary_chapter,
    COUNT(*)                            AS encounters,
    ROUND(100.0 * AVG(readmit_30d), 2)  AS readmit_rate_pct
FROM dated
GROUP BY month, primary_chapter
ORDER BY month, primary_chapter;
