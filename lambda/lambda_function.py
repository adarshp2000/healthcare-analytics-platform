"""AWS Lambda function: triggered when a CSV lands in s3://bucket/raw/.

Reads the CSV, applies a subset of the cleansing logic (Lambda has 15-min
and 10GB limits, so heavy work stays in the local pipeline), writes the
result as Parquet to s3://bucket/staged/.

Add the AWSSDKPandas-Python311 layer to your function so pandas/pyarrow
are available without packaging them yourself.
"""
import json
import boto3
import pandas as pd
from io import BytesIO

s3 = boto3.client('s3')


def lambda_handler(event, context):
    record = event['Records'][0]['s3']
    bucket = record['bucket']['name']
    key = record['object']['key']

    if not key.startswith('raw/') or not key.endswith('.csv'):
        return {'statusCode': 200, 'body': 'Skipped non-target file'}

    obj = s3.get_object(Bucket=bucket, Key=key)
    df = pd.read_csv(BytesIO(obj['Body'].read()), na_values=['?'])

    if 'gender' in df.columns:
        df = df[df['gender'].isin(['Male', 'Female'])]
    if 'readmitted' in df.columns:
        df['readmit_30d'] = (df['readmitted'] == '<30').astype(int)

    out_key = key.replace('raw/', 'staged/').replace('.csv', '.parquet')
    buf = BytesIO()
    df.to_parquet(buf, compression='snappy', index=False)
    buf.seek(0)
    s3.put_object(Bucket=bucket, Key=out_key, Body=buf.getvalue())

    return {
        'statusCode': 200,
        'body': json.dumps({
            'rows_processed': int(len(df)),
            'output': f's3://{bucket}/{out_key}',
        }),
    }
