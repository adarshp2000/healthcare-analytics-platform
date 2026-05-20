"""Load the staged Parquet file into Snowflake STAGING.ENCOUNTERS.

Requires credentials in .env (see .env.template). Uses Snowflake's
write_pandas helper which COPYs efficiently via internal stages.
"""
import os
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
from dotenv import load_dotenv


def get_conn() -> snowflake.connector.SnowflakeConnection:
    load_dotenv()
    return snowflake.connector.connect(
        account=os.environ['SNOWFLAKE_ACCOUNT'],
        user=os.environ['SNOWFLAKE_USER'],
        password=os.environ['SNOWFLAKE_PASSWORD'],
        warehouse=os.environ['SNOWFLAKE_WAREHOUSE'],
        database=os.environ['SNOWFLAKE_DATABASE'],
        schema=os.environ['SNOWFLAKE_SCHEMA'],
    )


def main() -> None:
    df = pd.read_parquet('data/staged/encounters.parquet')
    df.columns = [c.upper() for c in df.columns]  # Snowflake convention
    print(f"Loading {len(df):,} rows to Snowflake...")

    conn = get_conn()
    try:
        success, nchunks, nrows, _ = write_pandas(
            conn, df, 'ENCOUNTERS', auto_create_table=False
        )
        print(f"Loaded {nrows:,} rows in {nchunks} chunks (success={success})")
    finally:
        conn.close()


if __name__ == '__main__':
    main()
