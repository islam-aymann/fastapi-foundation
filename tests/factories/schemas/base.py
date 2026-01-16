from typing import TypeVar

from polyfactory.factories.pydantic_factory import ModelFactory

from tests.factories.utils import faker

T = TypeVar("T")


class BasePydanticFactory(ModelFactory[T]):
    __is_base_factory__ = True
    __faker__ = faker
