from pydantic_settings import SettingsConfigDict

from config.base import ENV_FILE, Environment, Settings


class DevelopmentSettings(Settings):
    environment: Environment = Environment.DEVELOPMENT

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_nested_delimiter="__",
    )
