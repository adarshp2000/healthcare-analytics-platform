# AWS Lambda function

## Deploy steps

1. AWS Console -> Lambda -> Create function
   - Author from scratch
   - Function name: `healthcare-etl-lambda`
   - Runtime: Python 3.11
2. Replace the default code with `lambda_function.py` (this directory)
3. Add the `AWSSDKPandas-Python311` AWS-managed layer for pandas + pyarrow
4. Add an S3 trigger:
   - Bucket: your healthcare-analytics bucket
   - Event type: All object create events
   - Prefix: `raw/`
   - Suffix: `.csv`
5. Give the execution role `AmazonS3FullAccess` (or scope tighter to your bucket)
6. Test: upload a CSV to `s3://bucket/raw/`. Within ~15 sec check `staged/` for the Parquet.

## Monitoring
View logs in CloudWatch -> Log groups -> `/aws/lambda/healthcare-etl-lambda`
