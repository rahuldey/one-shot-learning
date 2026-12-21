"""Optional S3 export using the standard AWS credential chain."""

import os
from functools import cache

import boto3


@cache
def get_s3_client():
    endpoint = (
        "http://localhost:9000" if os.getenv("ENVIRON") == "DEVELOPMENT" else None
    )
    return boto3.client("s3", endpoint_url=endpoint)


def upload_data(bucket_name, file_name, key):
    get_s3_client().upload_file(file_name, bucket_name, key)
