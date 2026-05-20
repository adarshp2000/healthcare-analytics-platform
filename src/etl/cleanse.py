"""ETL pipeline for healthcare encounter data.

Mirrors the J&J validation framework: extract -> cleanse -> transform ->
validate -> load. Each step logs its action for traceability.
"""
import pandas as pd
import numpy as np
from pathlib import Path

RAW = Path('data/raw')
STAGED = Path('data/staged')


def load_raw() -> pd.DataFrame:
    """Read the raw Kaggle Diabetes Hospital Readmission CSV.

    The dataset uses '?' as the missing-value marker. We declare it so
    Pandas reads those as NaN instead of literal strings.
    """
    df = pd.read_csv(RAW / 'diabetic_data.csv', na_values=['?'])
    print(f"[Extract] Loaded {len(df):,} rows from raw CSV")
    return df


def clean_demographics(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows with invalid gender; fill race nulls; derive numeric age."""
    before = len(df)
    df = df[df['gender'].isin(['Male', 'Female'])].copy()
    print(f"[Cleanse] Dropped {before - len(df):,} rows with invalid gender")

    df['race'] = df['race'].fillna('Unknown')

    # Age comes as buckets like '[70-80)' — extract the lower bound + 5 as midpoint
    df['age_midpoint'] = df['age'].str.extract(r'\[(\d+)-').astype(float) + 5
    return df


def _icd9_chapter(code) -> str:
    """Map an ICD-9 code to a clinical chapter."""
    if pd.isna(code):
        return 'Unknown'
    s = str(code).split('.')[0]
    if s.startswith('250'):
        return 'Diabetes'
    if s.startswith(('E', 'V')):
        return 'External/Supplementary'
    try:
        n = int(s[:3])
    except (ValueError, TypeError):
        return 'Other'
    if 140 <= n <= 239:
        return 'Neoplasms'
    if 390 <= n <= 459:
        return 'Circulatory'
    if 460 <= n <= 519:
        return 'Respiratory'
    if 520 <= n <= 579:
        return 'Digestive'
    if 580 <= n <= 629:
        return 'Genitourinary'
    if 800 <= n <= 999:
        return 'Injury'
    return 'Other'


def clean_diagnosis_codes(df: pd.DataFrame) -> pd.DataFrame:
    """Group ICD-9 codes into clinically meaningful chapters."""
    for col in ['diag_1', 'diag_2', 'diag_3']:
        df[f'{col}_chapter'] = df[col].apply(_icd9_chapter)
    print("[Transform] Grouped ICD-9 codes into clinical chapters")
    return df


def derive_target(df: pd.DataFrame) -> pd.DataFrame:
    """Binary target: 1 if readmitted within 30 days, else 0."""
    df['readmit_30d'] = (df['readmitted'] == '<30').astype(int)
    rate = df['readmit_30d'].mean()
    print(f"[Transform] Derived readmit_30d target (positive class rate: {rate:.3f})")
    return df


def validate(df: pd.DataFrame) -> pd.DataFrame:
    """Data quality checks — mirrors the J&J anomaly detection framework."""
    issues = []
    if df['patient_nbr'].isna().any():
        issues.append(f"{df['patient_nbr'].isna().sum()} rows missing patient_nbr")
    if (df['time_in_hospital'] < 0).any():
        issues.append("Found negative length of stay (impossible)")
    too_long = (df['time_in_hospital'] > 30).sum()
    if too_long > 0:
        issues.append(f"{too_long} rows with LOS > 30 days (review)")

    if issues:
        print(f"[Validate] WARNINGS: {issues}")
    else:
        print("[Validate] All quality checks passed")

    completeness = 1 - df.isna().mean().mean()
    print(f"[Validate] Overall data completeness: {completeness:.4f}")
    return df


def load_staged(df: pd.DataFrame) -> None:
    """Write cleansed data to Parquet for fast warehouse ingestion."""
    STAGED.mkdir(parents=True, exist_ok=True)
    out = STAGED / 'encounters.parquet'
    df.to_parquet(out, compression='snappy', index=False)
    print(f"[Load] Wrote {len(df):,} rows to {out}")


def run_pipeline() -> None:
    df = load_raw()
    df = clean_demographics(df)
    df = clean_diagnosis_codes(df)
    df = derive_target(df)
    df = validate(df)
    load_staged(df)
    print("[Pipeline] Complete")


if __name__ == '__main__':
    run_pipeline()
