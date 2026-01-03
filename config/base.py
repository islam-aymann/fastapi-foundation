from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.utils import Environment, RegionCode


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


class JWTSettings(BaseModel):
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7


class CookieSettings(BaseModel):
    secure: bool = True
    samesite: str = "lax"
    domain: str | None = None
    access_token_name: str = "access_token"
    refresh_token_name: str = "refresh_token"


class CORSSettings(BaseModel):
    allow_origins: list[str] = ["*"]
    allow_credentials: bool = True
    allow_methods: list[str] = ["*"]
    allow_headers: list[str] = ["*"]


class Settings(BaseSettings):
    app_name: str = "Core"
    version: str = "0.1.0"
    environment: Environment = Environment.PRODUCTION
    secret_key: SecretStr
    default_region: RegionCode | None = None

    db: DBSettings
    jwt: JWTSettings
    cookie: CookieSettings
    cors: CORSSettings

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",
    )
