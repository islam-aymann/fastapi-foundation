from typing import Annotated

from fastapi import Depends

from app.products.schemas import (
    ProductFilterParams,
    ProductMediaFilterParams,
    ProductVariantFilterParams,
)

ProductFilterDep = Annotated[ProductFilterParams, Depends()]
ProductMediaFilterDep = Annotated[ProductMediaFilterParams, Depends()]
ProductVariantFilterDep = Annotated[ProductVariantFilterParams, Depends()]
