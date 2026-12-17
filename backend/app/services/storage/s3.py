from pathlib import Path

import boto3
from botocore.exceptions import ClientError

from .base import StorageService, UploadTarget


class S3Storage(StorageService):
    def __init__(self, bucket: str, region: str, client=None, url_expiry: int = 3600 * 24 * 7):
        if not bucket:
            raise ValueError("S3_BUCKET must be set when STORAGE_BACKEND=s3")
        self.bucket = bucket
        self.s3 = client or boto3.client("s3", region_name=region)
        self.expiry = url_expiry

    def create_upload_target(self, key, content_type):
        url = self.s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": self.bucket, "Key": key, "ContentType": content_type},
            ExpiresIn=3600,
        )
        return UploadTarget(url=url, headers={"Content-Type": content_type})

    def put_bytes(self, key, data, content_type="application/octet-stream"):
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=data, ContentType=content_type)

    def put_file(self, key, path: Path, content_type="application/octet-stream"):
        self.s3.upload_file(str(path), self.bucket, key, ExtraArgs={"ContentType": content_type})

    def get_bytes(self, key):
        return self.s3.get_object(Bucket=self.bucket, Key=key)["Body"].read()

    def download_to(self, key, dest: Path):
        dest.parent.mkdir(parents=True, exist_ok=True)
        self.s3.download_file(self.bucket, key, str(dest))
        return dest

    def exists(self, key):
        try:
            self.s3.head_object(Bucket=self.bucket, Key=key)
            return True
        except ClientError:
            return False

    def url_for(self, key):
        return self.s3.generate_presigned_url(
            "get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=self.expiry
        )

    def s3_uri(self, key: str) -> str:
        return f"s3://{self.bucket}/{key}"
