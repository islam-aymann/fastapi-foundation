from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    yield


app = FastAPI(lifespan=lifespan)


if __name__ == "__main__":
    import uvicorn

    from app.utils import setup_windows_event_loop

    setup_windows_event_loop()
    uvicorn.run(app="app.main:app", host="0.0.0.0", port=8000, reload=True)
