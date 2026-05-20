# Data Dictionary

## STAGING.ENCOUNTERS (raw cleansed)
| Column | Type | Description | Sensitivity |
|---|---|---|---|
| encounter_id | NUMBER | Unique hospital encounter ID | None |
| patient_nbr | NUMBER | Anonymized patient identifier | Quasi-identifier |
| race | STRING | Patient race | Demographic |
| gender | STRING | Patient gender (Male/Female) | Demographic |
| age | STRING | Age bucket (e.g., "[70-80)") | Demographic |
| age_midpoint | FLOAT | Numeric midpoint of age bucket | Derived |
| admission_type_id | NUMBER | Type of admission (1=emergency, etc.) | None |
| discharge_disposition_id | NUMBER | Discharge type code | None |
| time_in_hospital | NUMBER | Length of stay in days | None |
| num_lab_procedures | NUMBER | Count of lab procedures | None |
| num_medications | NUMBER | Count of medications | None |
| diag_1 | STRING | Primary ICD-9 diagnosis code | Clinical |
| diag_2 | STRING | Secondary ICD-9 diagnosis code | Clinical |
| diag_3 | STRING | Tertiary ICD-9 diagnosis code | Clinical |
| diag_1_chapter | STRING | Clinical chapter grouping | Derived |
| readmitted | STRING | Original target (NO / <30 / >30) | Outcome |
| readmit_30d | NUMBER | Binary: 1 if readmitted within 30 days | Derived target |

## MARTS.FACT_ENCOUNTERS
Subset of STAGING.ENCOUNTERS used for analytical reporting.

## MARTS.DIM_PATIENT
One row per unique patient. Joins to FACT_ENCOUNTERS on patient_nbr.

## MARTS.DIM_DIAGNOSIS
One row per unique ICD-9 code with its clinical chapter grouping.

## Access policy
- DIM_PATIENT access limited to ANALYST_LEAD role (RBAC enforced in Snowflake)
- All Quasi-identifier columns logged on access via Snowflake ACCESS_HISTORY
- No data exported to non-BAA-covered destinations
- Data refresh accuracy target: 99.6% (matches J&J production target)

## Note on data source
This project uses the public Kaggle "Diabetes 130-US hospitals for years 1999-2008" dataset (synthetic / de-identified). No real PHI is in this repo.
