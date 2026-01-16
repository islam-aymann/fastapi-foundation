from typing import Annotated

from fastapi import Depends

from app.products.schemas import ProductSortParams, ProductVariantSortParams

ProductSortDep = Annotated[ProductSortParams, Depends()]
ProductVariantSortDep = Annotated[ProductVariantSortParams, Depends()]
