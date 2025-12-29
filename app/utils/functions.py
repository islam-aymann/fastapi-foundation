import asyncio
import sys
from datetime import UTC, datetime


def now() -> datetime:
    return datetime.now(UTC)


def setup_windows_event_loop() -> None:
    if sys.platform.startswith("win"):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
