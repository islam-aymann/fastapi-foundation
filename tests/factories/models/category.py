from app.categories.models import Category
from tests.factories.models.base import BaseSQLAlchemyFactory


class CategoryFactory(BaseSQLAlchemyFactory[Category]):
    __model__ = Category
    __set_foreign_keys__ = False

    @classmethod
    def name(cls) -> str:
        return cls.__faker__.unique.word().title()

    @classmethod
    def description(cls) -> str:
        return cls.__faker__.text()

    @classmethod
    def slug(cls) -> str:
        return cls.__faker__.unique.slug()

    @classmethod
    def parent_id(cls) -> None:
        return None

    @classmethod
    def display_order(cls) -> int:
        return 0

    @classmethod
    def is_active(cls) -> bool:
        return True
