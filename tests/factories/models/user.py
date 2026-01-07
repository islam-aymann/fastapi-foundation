from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory
from polyfactory.fields import Use

from app.models import User
from app.utils import hash_password


def _generate_phone_number() -> str | None:
    if SQLAlchemyFactory.__random__.choice([True, False]):
        mobile_number = SQLAlchemyFactory.__faker__.numerify("########")
        return f"+2010{mobile_number}"
    return None


class UserFactory(SQLAlchemyFactory[User]):
    __model__ = User
    __async_session__ = None
    __set_relationships__ = False
    __set_foreign_keys__ = True

    email = Use(SQLAlchemyFactory.__faker__.unique.email)
    phone_number = Use(_generate_phone_number)
    first_name = Use(SQLAlchemyFactory.__faker__.first_name)
    last_name = Use(SQLAlchemyFactory.__faker__.last_name)

    @classmethod
    def hashed_password(cls) -> str:
        return hash_password("TestPassword123!")

    @classmethod
    def is_active(cls) -> bool:
        return True
