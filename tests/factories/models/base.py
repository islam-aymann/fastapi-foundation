from typing import TypeVar

from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from tests.factories.utils import faker

T = TypeVar("T")


class BaseSQLAlchemyFactory(SQLAlchemyFactory[T]):
    __is_base_factory__ = True
    __faker__ = faker
    __async_session__ = None
    __set_relationships__ = False
