from app.products.models import Product
from tests.factories.models.base import BaseSQLAlchemyFactory


class ProductFactory(BaseSQLAlchemyFactory[Product]):
    __model__ = Product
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
    def category_id(cls) -> None:
        return None

    @classmethod
    def is_active(cls) -> bool:
        return True
