from decimal import Decimal

from faker import Faker
from faker.providers import BaseProvider


class CustomProvider(BaseProvider):
    def egyptian_mobile(self) -> str:
        return f"+2010{self.numerify('########')}"

    def optional_egyptian_mobile(self) -> str | None:
        return self.egyptian_mobile() if self.random_element([True, False]) else None

    def product_sku(
        self,
        prefix_length: int = 3,
        number_length: int = 4,
        suffix_length: int = 2,
        separator: str = "-",
    ) -> str:
        prefix = self.lexify("?" * prefix_length).upper()
        number = self.numerify("#" * number_length)
        suffix = self.lexify("?" * suffix_length).upper()
        return f"{prefix}{separator}{number}{separator}{suffix}"

    def product_price(
        self,
        min_price: float = 10.0,
        max_price: float = 9999.999,
        decimal_places: int = 3,
    ) -> Decimal:
        price = self.generator.random.uniform(min_price, max_price)
        quantize = "0." + "0" * decimal_places
        return Decimal(str(price)).quantize(Decimal(quantize))

    def stock_quantity(self, min_stock: int = 0, max_stock: int = 1000) -> int:
        return self.random_int(min=min_stock, max=max_stock)

    def optional_name(self, method: str = "first_name") -> str | None:
        if self.random_element([True, False]):
            return getattr(self.generator, method)()
        return None


faker = Faker()
faker.add_provider(CustomProvider)
