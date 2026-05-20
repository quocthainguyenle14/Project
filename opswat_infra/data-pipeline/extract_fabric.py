import os
import sys
import json
import logging
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import boto3

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

LOCKFILE = "/tmp/data_pipeline.lock"
SSM_PARAM_LAST_ID = "/cto-hub/pipeline/last_id"
MINISTACK_ENDPOINT = os.getenv("AWS_ENDPOINT_URL", "http://ministack:4566")

def check_lock():
    if os.path.exists(LOCKFILE):
        logger.error("Lockfile exists! Another instance of the pipeline is running or failed abruptly.")
        sys.exit(1)
    with open(LOCKFILE, 'w') as f:
        f.write("LOCKED")

def release_lock():
    if os.path.exists(LOCKFILE):
        os.remove(LOCKFILE)

def msal_auth_mock():
    logger.info("Authenticating with Microsoft Fabric via MSAL (Mock)")
    # Normally we'd use msal.ConfidentialClientApplication here
    return "mock_access_token_12345"

def extract_data_mock(last_id):
    logger.info(f"Extracting data starting from ID {last_id}")
    # Mock extracting data from Fabric
    data = [
        {"id": last_id + 1, "metric": "cpu_usage", "value": 45.2},
        {"id": last_id + 2, "metric": "mem_usage", "value": 78.1},
        {"id": last_id + 3, "metric": "disk_io", "value": 10.5},
    ]
    return pd.DataFrame(data)

def save_to_parquet(df, filename):
    logger.info(f"Saving dataframe to {filename}")
    table = pa.Table.from_pandas(df)
    pq.write_table(table, filename)

def upload_to_s3(filename):
    logger.info(f"Uploading {filename} to S3 bucket in Ministack")
    s3 = boto3.client('s3', endpoint_url=MINISTACK_ENDPOINT)
    bucket = "cto-hub-data-bucket"
    
    # Try creating bucket just in case terraform hasn't run
    try:
        s3.create_bucket(Bucket=bucket)
    except Exception:
        pass

    s3.upload_file(filename, bucket, f"fabric_extracts/{os.path.basename(filename)}")

def update_resume_state(last_id):
    logger.info(f"Updating last_id to {last_id} in SSM Parameter Store")
    ssm = boto3.client('ssm', endpoint_url=MINISTACK_ENDPOINT)
    ssm.put_parameter(
        Name=SSM_PARAM_LAST_ID,
        Value=str(last_id),
        Type='String',
        Overwrite=True
    )

def get_last_state():
    try:
        ssm = boto3.client('ssm', endpoint_url=MINISTACK_ENDPOINT)
        response = ssm.get_parameter(Name=SSM_PARAM_LAST_ID)
        return int(response['Parameter']['Value'])
    except Exception:
        logger.info("No previous state found in SSM, defaulting to 0.")
        return 0

def main():
    check_lock()
    try:
        # 1. Auth
        token = msal_auth_mock()
        
        # 2. Get last state for resume logic
        last_id = get_last_state()
        
        # 3. Extract
        df = extract_data_mock(last_id)
        if df.empty:
            logger.info("No new data to process.")
            return

        # 4. Parquet conversion
        filename = f"/tmp/fabric_data_{last_id}.parquet"
        save_to_parquet(df, filename)

        # 5. Upload to S3
        upload_to_s3(filename)

        # 6. Update state
        new_last_id = df['id'].max()
        update_resume_state(new_last_id)

        logger.info("Pipeline completed successfully.")
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        # Not removing lock file intentionally if we want watchdog to catch it,
        # or we could remove it depending on requirements.
        raise
    finally:
        release_lock()

if __name__ == "__main__":
    main()
