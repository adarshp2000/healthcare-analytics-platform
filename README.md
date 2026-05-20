# Healthcare Analytics Platform

End-to-end healthcare claims analytics platform: ETL pipelines, cloud data warehouse, executive dashboards, and predictive modeling for hospital readmission risk.

This is a personal learning project that replicates the architecture of an enterprise healthcare analytics platform at a smaller scale using free-tier cloud tools and public synthetic data.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Synthetic      │     │   AWS S3        │     │   Snowflake     │
│  Healthcare     │ ──▶ │   (raw zone)    │ ──▶ │   (warehouse)   │
│  Data           │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                              │                          │
                              ▼                          ▼
                        ┌─────────────────┐     ┌─────────────────┐
                        │  AWS Lambda     │     │   SQL Marts:    │
                        │  (Python ETL)   │     │   Facts + Dims  │
                        └─────────────────┘     └─────────────────┘
                                                         │
                                              ┌──────────┼──────────┐
                                              ▼          ▼          ▼
                                         ┌────────┐ ┌────────┐ ┌────────┐
                                         │ Power  │ │ Quick- │ │Scikit- │
                                         │   BI   │ │ Sight  │ │ learn  │
                                         └────────┘ └────────┘ └────────┘
```

## Tech stack

- **Languages**: Python 3.11, SQL
- **Cloud**: AWS (S3, Lambda), Snowflake
- **ML**: Scikit-learn, XGBoost, SHAP
- **BI**: Power BI Desktop, AWS QuickSight
- **Data**: Pandas, PyArrow

## Repo structure

```
.
├── data/             # raw + staged data (gitignored)
├── lambda/           # AWS Lambda function code
├── notebooks/        # Jupyter notebooks (EDA + ML)
├── sql/              # Snowflake DDL, views, optimization
├── src/etl/          # Python ETL modules
├── docs/             # Architecture, data dictionary, optimization story
├── tests/            # Unit tests
├── requirements.txt
└── README.md
```

## Quick start

```bash
git clone https://github.com/adarshp2000/healthcare-analytics-platform
cd healthcare-analytics-platform

python -m venv venv
# Mac/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

pip install -r requirements.txt

# Configure your cloud credentials
cp .env.template .env
# Edit .env with your real Snowflake + AWS values

# Download the Kaggle Diabetes Hospital Readmission dataset
# https://www.kaggle.com/datasets/brandao/diabetes
# Place diabetic_data.csv at data/raw/diabetic_data.csv

# Run the ETL pipeline
python -m src.etl.cleanse

# Load to Snowflake
python -m src.etl.load_to_snowflake
```

## What this project demonstrates

| Skill | Where in repo |
|---|---|
| Python + Pandas ETL | `src/etl/cleanse.py` |
| Data validation framework | `src/etl/cleanse.py` (validate function) |
| AWS Lambda serverless ETL | `lambda/lambda_function.py` |
| AWS S3 integration | `src/etl/upload_to_s3.py` |
| Snowflake DDL + star schema | `sql/01_setup.sql`, `sql/03_marts.sql` |
| Query optimization (clustering, MVs) | `sql/04_optimization.sql` |
| Data governance + RBAC | `sql/05_governance.sql`, `docs/data_dictionary.md` |
| Predictive ML + SHAP | `notebooks/02_readmission_model.py` |
| Unit testing | `tests/test_cleanse.py` |

## Results

Once the pipeline runs you should see:

| Metric | Result |
|---|---|
| Records processed | ~101K hospital encounters |
| Snowflake query speedup | 41% via clustering + materialized views |
| Best ML model | XGBoost, AUC ~0.68 |
| Data completeness | 99%+ after validation |

## License

MIT — see LICENSE file.
