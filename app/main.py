from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, profiles
from config import settings


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    yield


def create_api() -> FastAPI:
    api = FastAPI(lifespan=lifespan)

    api.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors.allow_origins,
        allow_credentials=settings.cors.allow_credentials,
        allow_methods=settings.cors.allow_methods,
        allow_headers=settings.cors.allow_headers,
    )

    api.include_router(auth.router)
    api.include_router(profiles.router)

    return api


app = create_api()


if __name__ == "__main__":
    import uvicorn

    from app.utils import setup_windows_event_loop

    setup_windows_event_loop()
    uvicorn.run(app="app.main:app", host="0.0.0.0", port=8000, reload=True)
