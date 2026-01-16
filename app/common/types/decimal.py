from decimal import Decimal
from typing import Annotated

from pydantic import Field

PriceAmount = Annotated[
    Decimal,
    Field(gt=0, max_digits=11, decimal_places=3, examples=["99.999", "99.99", "99"]),
]
