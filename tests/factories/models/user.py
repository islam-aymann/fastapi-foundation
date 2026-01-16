from app.auth.models import User
from app.common.utils import hash_password
from tests.factories.models.base import BaseSQLAlchemyFactory


class UserFactory(BaseSQLAlchemyFactory[User]):
    __model__ = User
    __set_foreign_keys__ = True

    @classmethod
    def email(cls) -> str:
        return cls.__faker__.unique.email()

    @classmethod
    def phone_number(cls) -> str | None:
        return cls.__faker__.optional_egyptian_mobile()

    @classmethod
    def first_name(cls) -> str:
        return cls.__faker__.first_name()

    @classmethod
    def last_name(cls) -> str:
        return cls.__faker__.last_name()

    @classmethod
    def hashed_password(cls) -> str:
        return hash_password("TestPassword123!")

    @classmethod
    def is_active(cls) -> bool:
        return True
