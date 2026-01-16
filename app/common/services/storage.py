from io import BytesIO
from pathlib import Path
from typing import ClassVar
from uuid import UUID, uuid4

from PIL import Image

from app.common.integrations import S3Client
from app.common.utils import now
from config import log, settings


class StorageService:
    ALLOWED_IMAGE_TYPES: ClassVar[set[str]] = {"image/jpeg", "image/png", "image/webp"}
    MAX_FILE_SIZE: ClassVar[int] = 10 * 1024 * 1024

    @classmethod
    async def initialize(cls) -> None:
        await S3Client.initialize()
        try:
            await S3Client.ensure_bucket_exists(settings.s3.bucket_name)
        except Exception as e:
            log.warning("Could not ensure S3 bucket exists: %s", e)

    @classmethod
    async def cleanup(cls) -> None:
        await S3Client.cleanup()

    @classmethod
    def _validate_image(cls, content: bytes, content_type: str) -> None:
        if content_type not in cls.ALLOWED_IMAGE_TYPES:
            raise ValueError(
                f"Invalid image type. Allowed: {', '.join(cls.ALLOWED_IMAGE_TYPES)}"
            )

        if len(content) > cls.MAX_FILE_SIZE:
            raise ValueError(
                f"File too large. Maximum size: {cls.MAX_FILE_SIZE / 1024 / 1024}MB"
            )

        try:
            img = Image.open(BytesIO(content))
            img.verify()
        except Exception as e:
            raise ValueError(f"Invalid image file: {e}") from e

    @classmethod
    def extract_image_metadata(cls, content: bytes) -> dict[str, int]:
        try:
            img = Image.open(BytesIO(content))
            return {"width": img.width, "height": img.height}
        except (OSError, ValueError):
            return {"width": 0, "height": 0}

    @classmethod
    def _generate_storage_key(
        cls,
        model_type: str,
        model_id: UUID,
        filename: str,
    ) -> str:
        date_path = now().date().isoformat().replace("-", "/")
        file_uuid = uuid4()
        extension = Path(filename).suffix or ".jpg"

        return f"{model_type}/{date_path}/{model_id}/{file_uuid}{extension}"

    @classmethod
    async def upload_product_media(
        cls,
        product_id: UUID,
        filename: str,
        content: bytes,
        content_type: str,
    ) -> str:
        cls._validate_image(content, content_type)

        storage_key = cls._generate_storage_key("products", product_id, filename)

        await S3Client.upload_file(
            bucket_name=settings.s3.bucket_name,
            file_key=storage_key,
            file_content=content,
            content_type=content_type,
        )

        return storage_key

    @classmethod
    async def delete_product_media(cls, storage_key: str) -> None:
        await S3Client.delete_file(
            bucket_name=settings.s3.bucket_name,
            file_key=storage_key,
        )
