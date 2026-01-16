import asyncio
import sys
from datetime import UTC, datetime


def now() -> datetime:
    return datetime.now(UTC)


def now_timestamp() -> int:
    return int(now().timestamp() * 1000000)


def setup_windows_event_loop() -> None:
    if sys.platform.startswith("win"):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
