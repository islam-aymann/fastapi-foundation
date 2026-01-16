from datetime import datetime

from app.auth.models import RefreshToken
from app.common.utils import get_refresh_token_expires_at
from tests.factories.models.base import BaseSQLAlchemyFactory


class RefreshTokenFactory(BaseSQLAlchemyFactory[RefreshToken]):
    __model__ = RefreshToken
    __set_foreign_keys__ = True

    @classmethod
    def token_hash(cls) -> str:
        return cls.__faker__.sha256()

    @classmethod
    def expires_at(cls) -> datetime:
        return get_refresh_token_expires_at()
