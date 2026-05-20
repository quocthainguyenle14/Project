import os
import boto3
import random
import string
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

MINISTACK_ENDPOINT = os.getenv("AWS_ENDPOINT_URL", "http://ministack:4566")
SSM_PARAM_GITHUB_PAT = "/cto-hub/secrets/github_pat"

def generate_dummy_pat():
    return "ghp_" + "".join(random.choices(string.ascii_letters + string.digits, k=36))

def rotate_pat():
    logger.info("Starting GitHub PAT rotation process...")
    new_pat = generate_dummy_pat()
    
    # Normally we would call GitHub APIs to create a new token and invalidate the old one.
    # Here we simulate the rotation by just updating SSM Parameter Store.
    logger.info(f"Generated new dummy PAT: {new_pat[:10]}...")
    
    ssm = boto3.client('ssm', endpoint_url=MINISTACK_ENDPOINT)
    
    logger.info("Updating SSM Parameter Store with new PAT")
    ssm.put_parameter(
        Name=SSM_PARAM_GITHUB_PAT,
        Value=new_pat,
        Type='SecureString',
        Overwrite=True
    )
    
    logger.info("PAT rotated successfully.")

if __name__ == "__main__":
    rotate_pat()
