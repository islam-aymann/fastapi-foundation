from unittest.mock import AsyncMock, patch

import pytest


@pytest.mark.asyncio
class TestLifespan:
    async def test_lifespan_initializes_storage(self):
        from app.main import lifespan

        app_mock = AsyncMock()

        with (
            patch(
                "app.main.StorageService.initialize", new_callable=AsyncMock
            ) as mock_init,
            patch(
                "app.main.StorageService.cleanup", new_callable=AsyncMock
            ) as mock_cleanup,
        ):
            async with lifespan(app_mock):
                mock_init.assert_called_once()

            mock_cleanup.assert_called_once()

    async def test_lifespan_cleanup_called_on_shutdown(self):
        from app.main import lifespan

        app_mock = AsyncMock()

        with (
            patch("app.main.StorageService.initialize", new_callable=AsyncMock),
            patch(
                "app.main.StorageService.cleanup", new_callable=AsyncMock
            ) as mock_cleanup,
        ):
            async with lifespan(app_mock):
                pass

            mock_cleanup.assert_called_once()
