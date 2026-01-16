from __future__ import annotations

from typing import TYPE_CHECKING, Any

import aioboto3
import boto3
from aiobotocore.config import AioConfig
from botocore.config import Config
from botocore.exceptions import ClientError

from config import settings

if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client as Boto3S3Client
    from types_aiobotocore_s3.client import S3Client as AioS3Client


class S3Client:
    _session: aioboto3.Session | None = None
    _client: AioS3Client | None = None
    _client_cm: Any | None = None
    _sync_client: Boto3S3Client | None = None

    @classmethod
    async def initialize(cls) -> None:
        if cls._client is not None:
            return

        cls._session = aioboto3.Session(
            aws_access_key_id=settings.s3.access_key,
            aws_secret_access_key=settings.s3.secret_key.get_secret_value(),
            region_name=settings.s3.region,
        )

        s3_config = {"addressing_style": "path"} if settings.s3.endpoint_url else None
        async_config = AioConfig(
            signature_version="s3v4",
            s3=s3_config,
        )

        cls._client_cm = cls._session.client(
            service_name="s3",
            endpoint_url=settings.s3.endpoint_url,
            config=async_config,
        )
        cls._client = await cls._client_cm.__aenter__()

        sync_config = Config(
            signature_version="s3v4",
            s3=s3_config,
        )
        cls._sync_client = boto3.client(
            service_name="s3",
            endpoint_url=settings.s3.endpoint_url,
            aws_access_key_id=settings.s3.access_key,
            aws_secret_access_key=settings.s3.secret_key.get_secret_value(),
            region_name=settings.s3.region,
            config=sync_config,
        )

    @classmethod
    async def cleanup(cls) -> None:
        if cls._client_cm:
            await cls._client_cm.__aexit__(None, None, None)
            cls._client = None
            cls._client_cm = None
            cls._session = None
        cls._sync_client = None

    @classmethod
    async def ensure_bucket_exists(cls, bucket_name: str) -> None:
        try:
            await cls._client.head_bucket(Bucket=bucket_name)
        except ClientError:
            await cls._client.create_bucket(Bucket=bucket_name)

    @classmethod
    async def upload_file(
        cls,
        bucket_name: str,
        file_key: str,
        file_content: bytes,
        content_type: str,
    ) -> None:
        await cls._client.put_object(
            Bucket=bucket_name,
            Key=file_key,
            Body=file_content,
            ContentType=content_type,
        )

    @classmethod
    async def delete_file(cls, bucket_name: str, file_key: str) -> None:
        await cls._client.delete_object(
            Bucket=bucket_name,
            Key=file_key,
        )

    @classmethod
    def get_url(cls, file_key: str, bucket_name: str | None = None) -> str:
        bucket = bucket_name or settings.s3.bucket_name

        if settings.s3.public_url:
            return f"{settings.s3.public_url}/{bucket}/{file_key}"

        if settings.s3.endpoint_url:
            return f"{settings.s3.endpoint_url}/{bucket}/{file_key}"

        return f"https://{bucket}.s3.{settings.s3.region}.amazonaws.com/{file_key}"

    @classmethod
    def generate_presigned_url(
        cls,
        file_key: str,
        bucket_name: str | None = None,
        expires_in: int = 3600,
        http_method: str = "get_object",
    ) -> str:
        if cls._sync_client is None:
            raise RuntimeError(
                "S3Client not initialized. Call S3Client.initialize() first."
            )

        bucket = bucket_name or settings.s3.bucket_name
        return cls._sync_client.generate_presigned_url(
            ClientMethod=http_method,
            Params={"Bucket": bucket, "Key": file_key},
            ExpiresIn=expires_in,
        )
