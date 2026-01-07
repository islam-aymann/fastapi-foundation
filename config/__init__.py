import logging
import os
from logging import config as logging_config
from pathlib import Path

from dotenv import load_dotenv

from config.base import Environment
from config.development import DevelopmentSettings
from config.production import ProductionSettings
from config.test import TestSettings
from config.utils import LOGGING

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
ENV_FILE = BASE_DIR / ".env"

logging_config.dictConfig(LOGGING)

log = logging.getLogger("fastapi")


def get_settings() -> ProductionSettings | DevelopmentSettings | TestSettings:
    if ENV_FILE.exists() and os.getenv("LOAD_ENV_FILE", "1") == "1":
        load_dotenv(ENV_FILE)

    environment = Environment(os.getenv("ENVIRONMENT", "development"))

    if environment.is_development:
        return DevelopmentSettings()

    if environment.is_test:
        return TestSettings()

    return ProductionSettings()


settings = get_settings()

__all__ = [
    "APP_DIR",
    "BASE_DIR",
    "LOGGING",
    "DevelopmentSettings",
    "Environment",
    "ProductionSettings",
    "TestSettings",
    "log",
    "settings",
]
