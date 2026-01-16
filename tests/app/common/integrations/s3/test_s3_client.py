from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.common.integrations.s3 import S3Client


@pytest.mark.asyncio
class TestS3Client:
    async def test_initialize_creates_client(self):
        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch(
                "app.common.integrations.s3.client.boto3.client"
            ) as mock_boto3_client,
        ):
            mock_client_cm = AsyncMock()
            mock_client = AsyncMock()
            mock_client_cm.__aenter__ = AsyncMock(return_value=mock_client)
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_client_cm)
            mock_session.return_value = mock_session_instance

            await S3Client.initialize()

            assert S3Client._client is not None
            assert S3Client._session is not None
            assert S3Client._sync_client is not None
            mock_session.assert_called_once()
            mock_boto3_client.assert_called_once()

            await S3Client.cleanup()

    async def test_initialize_idempotent(self):
        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch(
                "app.common.integrations.s3.client.boto3.client"
            ) as mock_boto3_client,
        ):
            mock_client_cm = AsyncMock()
            mock_client = AsyncMock()
            mock_client_cm.__aenter__ = AsyncMock(return_value=mock_client)
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_client_cm)
            mock_session.return_value = mock_session_instance

            await S3Client.initialize()
            await S3Client.initialize()

            mock_session.assert_called_once()
            mock_boto3_client.assert_called_once()

            await S3Client.cleanup()

    async def test_cleanup_closes_client(self):
        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch("app.common.integrations.s3.client.boto3.client"),
        ):
            mock_client_cm = AsyncMock()
            mock_client = AsyncMock()
            mock_client_cm.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_cm.__aexit__ = AsyncMock()
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_client_cm)
            mock_session.return_value = mock_session_instance

            await S3Client.initialize()
            await S3Client.cleanup()

            assert S3Client._client is None
            assert S3Client._session is None
            assert S3Client._sync_client is None
            mock_client_cm.__aexit__.assert_called_once()

    async def test_upload_file_success(self):
        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch("app.common.integrations.s3.client.boto3.client"),
        ):
            mock_client_cm = AsyncMock()
            mock_client = AsyncMock()
            mock_client.put_object = AsyncMock()
            mock_client_cm.__aenter__ = AsyncMock(return_value=mock_client)
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_client_cm)
            mock_session.return_value = mock_session_instance

            await S3Client.initialize()

            result = await S3Client.upload_file(
                bucket_name="test-bucket",
                file_key="test/key.jpg",
                file_content=b"test content",
                content_type="image/jpeg",
            )

            assert result is None
            mock_client.put_object.assert_called_once()

            await S3Client.cleanup()

    async def test_delete_file_success(self):
        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch("app.common.integrations.s3.client.boto3.client"),
        ):
            mock_client_cm = AsyncMock()
            mock_client = AsyncMock()
            mock_client.delete_object = AsyncMock()
            mock_client_cm.__aenter__ = AsyncMock(return_value=mock_client)
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_client_cm)
            mock_session.return_value = mock_session_instance

            await S3Client.initialize()

            await S3Client.delete_file(
                bucket_name="test-bucket", file_key="test/key.jpg"
            )

            mock_client.delete_object.assert_called_once_with(
                Bucket="test-bucket",
                Key="test/key.jpg",
            )

            await S3Client.cleanup()

    async def test_get_url_with_public_url(self):
        with patch("config.settings.s3.public_url", "https://cdn.example.com"):
            url = S3Client.get_url("test/key.jpg", "test-bucket")
            assert url == "https://cdn.example.com/test-bucket/test/key.jpg"

    async def test_get_url_with_endpoint_url_fallback(self):
        with (
            patch("config.settings.s3.public_url", None),
            patch("config.settings.s3.endpoint_url", "http://localhost:9000"),
        ):
            url = S3Client.get_url("test/key.jpg", "test-bucket")
            assert url == "http://localhost:9000/test-bucket/test/key.jpg"

    async def test_get_url_aws_s3_format(self):
        with (
            patch("config.settings.s3.public_url", None),
            patch("config.settings.s3.endpoint_url", None),
            patch("config.settings.s3.region", "us-east-1"),
        ):
            url = S3Client.get_url("test/key.jpg", "test-bucket")
            assert url == "https://test-bucket.s3.us-east-1.amazonaws.com/test/key.jpg"

    async def test_ensure_bucket_exists_creates_bucket_if_missing(self):
        from botocore.exceptions import ClientError

        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch("app.common.integrations.s3.client.boto3.client"),
        ):
            mock_client_cm = AsyncMock()
            mock_client = AsyncMock()
            mock_client.head_bucket = AsyncMock(
                side_effect=ClientError({"Error": {"Code": "404"}}, "head_bucket")
            )
            mock_client.create_bucket = AsyncMock()
            mock_client_cm.__aenter__ = AsyncMock(return_value=mock_client)
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_client_cm)
            mock_session.return_value = mock_session_instance

            await S3Client.initialize()
            await S3Client.ensure_bucket_exists("test-bucket")

            mock_client.create_bucket.assert_called_once_with(Bucket="test-bucket")

            await S3Client.cleanup()

    async def test_ensure_bucket_exists_does_nothing_if_exists(self):
        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch("app.common.integrations.s3.client.boto3.client"),
        ):
            mock_client_cm = AsyncMock()
            mock_client = AsyncMock()
            mock_client.head_bucket = AsyncMock()
            mock_client.create_bucket = AsyncMock()
            mock_client_cm.__aenter__ = AsyncMock(return_value=mock_client)
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_client_cm)
            mock_session.return_value = mock_session_instance

            await S3Client.initialize()
            await S3Client.ensure_bucket_exists("test-bucket")

            mock_client.create_bucket.assert_not_called()

            await S3Client.cleanup()

    async def test_generate_presigned_url_success(self):
        with (
            patch("app.common.integrations.s3.client.aioboto3.Session") as mock_session,
            patch(
                "app.common.integrations.s3.client.boto3.client"
            ) as mock_boto3_client,
        ):
            mock_async_client_cm = AsyncMock()
            mock_async_client = AsyncMock()
            mock_async_client_cm.__aenter__ = AsyncMock(return_value=mock_async_client)
            mock_session_instance = MagicMock()
            mock_session_instance.client = MagicMock(return_value=mock_async_client_cm)
            mock_session.return_value = mock_session_instance

            mock_sync_client = MagicMock()
            mock_sync_client.generate_presigned_url = MagicMock(
                return_value="https://signed-url.example.com/test.jpg"
            )
            mock_boto3_client.return_value = mock_sync_client

            await S3Client.initialize()

            url = S3Client.generate_presigned_url(
                file_key="test/key.jpg",
                bucket_name="test-bucket",
                expires_in=3600,
            )

            assert url == "https://signed-url.example.com/test.jpg"
            mock_sync_client.generate_presigned_url.assert_called_once_with(
                ClientMethod="get_object",
                Params={"Bucket": "test-bucket", "Key": "test/key.jpg"},
                ExpiresIn=3600,
            )

            await S3Client.cleanup()

    def test_generate_presigned_url_not_initialized(self):
        S3Client._sync_client = None

        with pytest.raises(RuntimeError, match="S3Client not initialized"):
            S3Client.generate_presigned_url(
                file_key="test/key.jpg",
            )
