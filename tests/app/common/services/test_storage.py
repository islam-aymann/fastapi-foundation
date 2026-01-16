from io import BytesIO
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import httpx
import pytest
from PIL import Image

from app.common.integrations.s3 import S3Client
from app.common.services import StorageService
from config import settings


@pytest.fixture
def valid_jpeg_content() -> bytes:
    img = Image.new("RGB", (100, 100), color="red")
    buffer = BytesIO()
    img.save(buffer, format="JPEG")
    return buffer.getvalue()


@pytest.fixture
def valid_png_content() -> bytes:
    img = Image.new("RGB", (100, 100), color="blue")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.mark.asyncio
class TestStorageService:
    async def test_initialize_creates_client_and_ensures_bucket(self):
        with (
            patch(
                "app.common.services.storage.S3Client.initialize",
                new_callable=AsyncMock,
            ) as mock_init,
            patch(
                "app.common.services.storage.S3Client.ensure_bucket_exists",
                new_callable=AsyncMock,
            ) as mock_ensure,
        ):
            await StorageService.initialize()

            mock_init.assert_called_once()
            mock_ensure.assert_called_once_with(settings.s3.bucket_name)

    async def test_initialize_handles_bucket_creation_failure(self):
        with (
            patch(
                "app.common.services.storage.S3Client.initialize",
                new_callable=AsyncMock,
            ),
            patch(
                "app.common.services.storage.S3Client.ensure_bucket_exists",
                new_callable=AsyncMock,
                side_effect=Exception("Bucket creation failed"),
            ),
        ):
            await StorageService.initialize()

    async def test_cleanup_closes_client(self):
        with patch(
            "app.common.services.storage.S3Client.cleanup", new_callable=AsyncMock
        ) as mock_cleanup:
            await StorageService.cleanup()

            mock_cleanup.assert_called_once()

    def test_validate_image_valid_jpeg(self, valid_jpeg_content: bytes):
        StorageService._validate_image(valid_jpeg_content, "image/jpeg")

    def test_validate_image_valid_png(self, valid_png_content: bytes):
        StorageService._validate_image(valid_png_content, "image/png")

    def test_validate_image_invalid_type(self, valid_jpeg_content: bytes):
        with pytest.raises(ValueError, match="Invalid image type"):
            StorageService._validate_image(valid_jpeg_content, "image/gif")

    def test_validate_image_file_too_large(self):
        large_content = b"x" * (11 * 1024 * 1024)

        with pytest.raises(ValueError, match="File too large"):
            StorageService._validate_image(large_content, "image/jpeg")

    def test_validate_image_corrupted_file(self):
        corrupted_content = b"not a real image"

        with pytest.raises(ValueError, match="Invalid image file"):
            StorageService._validate_image(corrupted_content, "image/jpeg")

    async def test_upload_product_media_success(self, valid_jpeg_content: bytes):
        product_id = uuid4()
        filename = "test.jpg"
        content_type = "image/jpeg"

        with patch(
            "app.common.services.storage.S3Client.upload_file", new_callable=AsyncMock
        ) as mock_upload:
            result = await StorageService.upload_product_media(
                product_id=product_id,
                filename=filename,
                content=valid_jpeg_content,
                content_type=content_type,
            )

            assert isinstance(result, str)
            assert result.startswith("products/")
            assert str(product_id) in result
            assert result.endswith(".jpg")

            mock_upload.assert_called_once()
            call_args = mock_upload.call_args
            assert call_args.kwargs["bucket_name"] == settings.s3.bucket_name
            assert call_args.kwargs["file_content"] == valid_jpeg_content
            assert call_args.kwargs["content_type"] == content_type

    async def test_upload_product_media_invalid_type(self, valid_jpeg_content: bytes):
        with pytest.raises(ValueError, match="Invalid image type"):
            await StorageService.upload_product_media(
                product_id=uuid4(),
                filename="test.txt",
                content=valid_jpeg_content,
                content_type="text/plain",
            )

    async def test_delete_product_media_success(self):
        storage_key = "products/2026/01/12/test.jpg"

        with patch(
            "app.common.services.storage.S3Client.delete_file", new_callable=AsyncMock
        ) as mock_delete:
            await StorageService.delete_product_media(storage_key)

            mock_delete.assert_called_once_with(
                bucket_name=settings.s3.bucket_name,
                file_key=storage_key,
            )

    async def test_upload_and_delete_real_s3_integration(
        self,
        valid_jpeg_content: bytes,
    ):
        await StorageService.initialize()

        try:
            product_id = uuid4()
            filename = "integration-test.jpg"
            content_type = "image/jpeg"

            storage_key = await StorageService.upload_product_media(
                product_id=product_id,
                filename=filename,
                content=valid_jpeg_content,
                content_type=content_type,
            )

            assert isinstance(storage_key, str)
            assert storage_key.startswith("products/")
            assert str(product_id) in storage_key
            assert storage_key.endswith(".jpg")

            public_url = S3Client.get_url(storage_key)
            assert public_url.startswith("http")
            assert storage_key in public_url

            presigned_url = await S3Client._client.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": settings.s3.bucket_name,
                    "Key": storage_key,
                },
                ExpiresIn=60,
            )

            async with httpx.AsyncClient() as client:
                response = await client.get(presigned_url)
                assert response.status_code == 200
                assert response.content == valid_jpeg_content
                assert response.headers.get("content-type") == "image/jpeg"

            Image.open(BytesIO(response.content)).verify()

            await StorageService.delete_product_media(storage_key)

        finally:
            await StorageService.cleanup()
