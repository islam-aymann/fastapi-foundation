from app.auth.schemas import UserRegister
from tests.factories.schemas.base import BasePydanticFactory


class UserRegisterFactory(BasePydanticFactory[UserRegister]):
    __model__ = UserRegister

    @classmethod
    def phone_number(cls) -> str | None:
        return cls.__faker__.optional_egyptian_mobile()

    @classmethod
    def first_name(cls) -> str | None:
        return cls.__faker__.optional_name("first_name")

    @classmethod
    def last_name(cls) -> str | None:
        return cls.__faker__.optional_name("last_name")

    @classmethod
    def password(cls) -> str:
        return "TestPassword123!"
