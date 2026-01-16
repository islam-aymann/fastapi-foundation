from decimal import Decimal

from app.products.models import ProductVariant
from tests.factories.models.base import BaseSQLAlchemyFactory


class ProductVariantFactory(BaseSQLAlchemyFactory[ProductVariant]):
    __model__ = ProductVariant
    __set_foreign_keys__ = False

    @classmethod
    def sku(cls) -> str:
        return cls.__faker__.product_sku()

    @classmethod
    def name(cls) -> str:
        return cls.__faker__.word()

    @classmethod
    def price(cls) -> Decimal:
        return cls.__faker__.product_price()

    @classmethod
    def stock_quantity(cls) -> int:
        return cls.__faker__.stock_quantity()

    @classmethod
    def is_active(cls) -> bool:
        return True
