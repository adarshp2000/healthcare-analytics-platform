"""Upload raw CSVs from data/raw to S3 raw/ prefix.

Triggers the Lambda function (which watches the raw/ prefix).
"""
import os
from pathlib import Path
import boto3
from dotenv import load_dotenv


def main() -> None:
    load_dotenv()
    bucket = os.environ['S3_BUCKET']
    s3 = boto3.client('s3', region_name=os.environ.get('AWS_REGION', 'us-west-2'))

    for path in Path('data/raw').glob('*.csv'):
        key = f"raw/{path.name}"
        s3.upload_file(str(path), bucket, key)
        print(f"Uploaded {path.name} -> s3://{bucket}/{key}")


if __name__ == '__main__':
    main()
