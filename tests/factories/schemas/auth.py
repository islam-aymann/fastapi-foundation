from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory.fields import Use

from app.schemas import UserRegister


def _generate_phone_number() -> str | None:
    if ModelFactory.__random__.choice([True, False]):
        mobile_number = ModelFactory.__faker__.numerify("########")
        return f"+2010{mobile_number}"
    return None


def _generate_optional_name(faker_method) -> str | None:
    if ModelFactory.__random__.choice([True, False]):
        return faker_method()
    return None


class UserRegisterFactory(ModelFactory[UserRegister]):
    __model__ = UserRegister

    phone_number = Use(_generate_phone_number)
    first_name = Use(lambda: _generate_optional_name(ModelFactory.__faker__.first_name))
    last_name = Use(lambda: _generate_optional_name(ModelFactory.__faker__.last_name))

    @classmethod
    def password(cls) -> str:
        return "TestPassword123!"
