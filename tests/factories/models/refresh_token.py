from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory
from polyfactory.fields import Use

from app.models import RefreshToken
from app.utils import get_refresh_token_expires_at


class RefreshTokenFactory(SQLAlchemyFactory[RefreshToken]):
    __model__ = RefreshToken
    __async_session__ = None
    __set_relationships__ = False
    __set_foreign_keys__ = True

    token_hash = Use(SQLAlchemyFactory.__faker__.sha256)

    @classmethod
    def expires_at(cls):
        return get_refresh_token_expires_at()
