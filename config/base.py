from enum import Enum
from pathlib import Path

from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Environment(str, Enum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"

    @classmethod
    def _missing_(cls, value: str) -> "Environment":
        value = value.lower()
        if "dev" in value:
            return cls.DEVELOPMENT
        elif "pro" in value or "main" in value:
            return cls.PRODUCTION
        return cls.DEVELOPMENT

    @property
    def is_development(self) -> bool:
        return self == self.DEVELOPMENT


class DBSettings(BaseModel):
    host: str
    port: int = 5432
    username: str
    password: SecretStr
    name: str

    echo: bool = False
    echo_pool: bool = False
    pool_size: int = 5
    max_overflow: int = 10
    pool_pre_ping: bool = True


class Settings(BaseSettings):
    app_name: str = "FastAPI Foundation"
    version: str = "0.1.0"
    environment: Environment = Environment.PRODUCTION
    secret_key: SecretStr

    db: DBSettings

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",
    )
