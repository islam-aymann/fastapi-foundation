from config.base import Settings
from config.utils import Environment


class DevelopmentSettings(Settings):
    environment: Environment = Environment.DEVELOPMENT
