from io import BytesIO
from uuid import uuid4

from minio import Minio

from rcpm_common.config import get_settings


def get_minio_client() -> Minio:
    settings = get_settings()
    return Minio(
        settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_secure,
    )


async def upload_boq_file(content: bytes, filename: str, bucket: str = "boq-files") -> str:
    client = get_minio_client()
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)
    object_key = f"{uuid4()}/{filename}"
    client.put_object(bucket, object_key, BytesIO(content), length=len(content))
    return f"{bucket}/{object_key}"
