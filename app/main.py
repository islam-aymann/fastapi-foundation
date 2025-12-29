from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield


app = FastAPI(lifespan=lifespan)


if __name__ == "__main__":
    import uvicorn

    from app.utils import setup_windows_event_loop

    setup_windows_event_loop()
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
