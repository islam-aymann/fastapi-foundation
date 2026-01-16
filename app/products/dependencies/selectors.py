from typing import Annotated

from fastapi import Depends

from app.common.database import SessionDep
from app.products.selectors import (
    ProductMediaSelector,
    ProductSelector,
    ProductVariantMediaSelector,
    ProductVariantSelector,
)


def get_product_selector(db: SessionDep) -> ProductSelector:
    return ProductSelector(db)


def get_product_variant_selector(db: SessionDep) -> ProductVariantSelector:
    return ProductVariantSelector(db)


def get_product_media_selector(db: SessionDep) -> ProductMediaSelector:
    return ProductMediaSelector(db)


def get_product_variant_media_selector(
    db: SessionDep,
) -> ProductVariantMediaSelector:
    return ProductVariantMediaSelector(db)


ProductSelectorDep = Annotated[ProductSelector, Depends(get_product_selector)]
ProductVariantSelectorDep = Annotated[
    ProductVariantSelector, Depends(get_product_variant_selector)
]
ProductMediaSelectorDep = Annotated[
    ProductMediaSelector, Depends(get_product_media_selector)
]
ProductVariantMediaSelectorDep = Annotated[
    ProductVariantMediaSelector, Depends(get_product_variant_media_selector)
]
