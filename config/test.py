from config.base import Environment, Settings


class TestSettings(Settings):
    environment: Environment = Environment.TEST
