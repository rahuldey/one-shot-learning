"""Optional local MinIO setup for the original S3 workflow."""

import os

from .aws_utils import get_s3_client, upload_data
from .processing import DATASET


def main():
    if os.getenv("ENVIRON") != "DEVELOPMENT":
        raise SystemExit("Set ENVIRON=DEVELOPMENT to seed local MinIO.")
    client = get_s3_client()
    for name in ("imageverificationbucket", "imageverificationbucketmodel"):
        client.create_bucket(Bucket=name)
    for path in DATASET.glob("*/*/*.pgm"):
        upload_data(
            "imageverificationbucket",
            str(path),
            path.relative_to(DATASET.parent).as_posix(),
        )


if __name__ == "__main__":
    main()
