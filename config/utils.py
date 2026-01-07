from enum import Enum
from typing import Annotated

import phonenumbers
from pydantic import AfterValidator


class Environment(str, Enum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TEST = "test"

    @classmethod
    def _missing_(cls, value: str) -> "Environment":
        value = value.lower()
        if "dev" in value:
            return cls.DEVELOPMENT
        elif "pro" in value or "main" in value:
            return cls.PRODUCTION
        elif "test" in value:
            return cls.TEST
        return cls.DEVELOPMENT

    @property
    def is_development(self) -> bool:
        return self == self.DEVELOPMENT

    @property
    def is_production(self) -> bool:
        return self == self.PRODUCTION

    @property
    def is_test(self) -> bool:
        return self == self.TEST


def validate_region_code(v: str | None) -> str | None:
    if v is not None and v not in phonenumbers.SUPPORTED_REGIONS:
        raise ValueError(
            f"Invalid region code: {v}. Must be a valid ISO 3166-1 alpha-2 code."
        )
    return v


RegionCode = Annotated[str | None, AfterValidator(validate_region_code)]

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "()": "uvicorn.logging.DefaultFormatter",
            "fmt": (
                "%(levelprefix)s "
                "%(asctime)s "
                "%(filename)s/%(funcName)s[%(lineno)d]: "
                "%(message)s"
            ),
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    "handlers": {
        "default": {
            "formatter": "default",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stderr",
        },
    },
    "loggers": {
        "fastapi": {"handlers": ["default"], "level": "DEBUG"},
    },
}
