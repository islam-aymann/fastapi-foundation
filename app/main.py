from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.routers import router as auth_router
from app.categories.routers import router as categories_router
from app.common.services import StorageService
from app.products.routers import router as products_router
from app.profiles.routers import router as profiles_router
from config import settings


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    await StorageService.initialize()

    yield

    await StorageService.cleanup()


def create_api() -> FastAPI:
    api = FastAPI(lifespan=lifespan)

    api.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors.allow_origins,
        allow_credentials=settings.cors.allow_credentials,
        allow_methods=settings.cors.allow_methods,
        allow_headers=settings.cors.allow_headers,
    )

    api.include_router(auth_router)
    api.include_router(profiles_router)
    api.include_router(categories_router)
    api.include_router(products_router)

    return api


app = create_api()


if __name__ == "__main__":
    import uvicorn

    from app.common.utils import setup_windows_event_loop

    setup_windows_event_loop()
    uvicorn.run(app="app.main:app", host="0.0.0.0", port=8000, reload=True)
