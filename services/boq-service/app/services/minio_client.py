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
    settings = get_settings()
    if settings.storage_backend == "gcs":
        from google.cloud import storage

        bucket_name = settings.gcs_bucket_boq or bucket
        object_key = f"{uuid4()}/{filename}"
        client = storage.Client()
        blob = client.bucket(bucket_name).blob(object_key)
        blob.upload_from_string(content)
        return f"gs://{bucket_name}/{object_key}"

    client = get_minio_client()
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)
    object_key = f"{uuid4()}/{filename}"
    client.put_object(bucket, object_key, BytesIO(content), length=len(content))
    return f"{bucket}/{object_key}"


def read_boq_file(file_path: str) -> bytes:
    settings = get_settings()
    if file_path.startswith("gs://") or settings.storage_backend == "gcs":
        from google.cloud import storage

        path = file_path.removeprefix("gs://")
        bucket_name, object_key = path.split("/", 1)
        client = storage.Client()
        return client.bucket(bucket_name).blob(object_key).download_as_bytes()

    bucket, object_key = file_path.split("/", 1)
    client = get_minio_client()
    response = client.get_object(bucket, object_key)
    try:
        return response.read()
    finally:
        response.close()
