from fastapi import FastAPI, HTTPException
import boto3
import os

app = FastAPI(title="CTO Intelligence Hub Mock")

# Configure boto3 to use local ministack endpoint
endpoint_url = os.getenv("AWS_ENDPOINT_URL", "http://ministack:4566")
aws_region = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
aws_access_key = os.getenv("AWS_ACCESS_KEY_ID", "test")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY", "test")

boto3.setup_default_session(
    region_name=aws_region,
    aws_access_key_id=aws_access_key,
    aws_secret_access_key=aws_secret_key
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the CTO Intelligence Hub"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/s3/buckets")
def list_buckets():
    try:
        s3 = boto3.client('s3', endpoint_url=endpoint_url)
        response = s3.list_buckets()
        return {"buckets": [bucket['Name'] for bucket in response.get('Buckets', [])]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ssm/config")
def get_config():
    try:
        ssm = boto3.client('ssm', endpoint_url=endpoint_url)
        response = ssm.get_parameter(Name='/cto-hub/config', WithDecryption=True)
        return {"parameter": response['Parameter']['Value']}
    except Exception as e:
        # Fallback if not found during early testing
        return {"parameter": "Config not found or Ministack unreachable", "error": str(e)}
