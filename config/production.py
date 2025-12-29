from config.base import Environment, Settings


class ProductionSettings(Settings):
    environment: Environment = Environment.PRODUCTION
