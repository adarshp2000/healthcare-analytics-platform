# Architecture

## Layer-by-layer

### 1. Ingestion layer
- **Source**: Public CSV (Kaggle diabetic data), simulating multi-source healthcare ingestion
- **Tool**: Manual download for development; AWS Lambda for automated S3-triggered ingestion
- **Output**: Raw CSV in `s3://bucket/raw/`

### 2. Transformation layer
- **Tool**: Python + Pandas (local) or AWS Lambda (cloud)
- **Operations**: schema validation, ICD-9 chapter grouping, derived target (readmit_30d), null handling, duplicate removal
- **Output**: Parquet files in `s3://bucket/staged/`

### 3. Warehouse layer
- **Tool**: Snowflake (X-Small warehouse)
- **Schemas**:
  - `STAGING` — raw landed data
  - `MARTS` — modeled star-schema tables for reporting

### 4. Optimization layer
- Clustering keys on common filter columns
- Materialized views for repeat dashboard aggregations
- Query Profile analysis to identify bottlenecks

### 5. Consumption layer
- **Power BI Desktop** — connects via Snowflake ODBC driver; dashboards on MARTS schema
- **AWS QuickSight** — direct query or SPICE; dashboards on same MARTS
- **Jupyter notebooks** — for ad-hoc analysis and model training

### 6. ML layer
- **Tool**: Scikit-learn + XGBoost
- **Target**: Binary 30-day readmission
- **Interpretability**: SHAP values for individual prediction explanations
- **Deployment**: Scored predictions written back to Snowflake as a column on FACT_ENCOUNTERS

### 7. Governance layer
- Role-based access (Snowflake roles)
- Data quality monitoring view
- Documented data dictionary
- Audit logging via Snowflake ACCESS_HISTORY
