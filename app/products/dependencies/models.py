from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.common.utils import PathID
from app.products.dependencies.query_params import ProductExpandIncludeDep
from app.products.dependencies.selectors import (
    ProductSelectorDep,
    ProductVariantMediaSelectorDep,
    ProductVariantSelectorDep,
)
from app.products.dependencies.services import ProductMediaServiceDep
from app.products.models import (
    Product,
    ProductMedia,
    ProductVariant,
    ProductVariantMedia,
)


async def get_product_by_id(
    id_: PathID,
    selector: ProductSelectorDep,
    query_options: ProductExpandIncludeDep,
) -> Product:
    product = await selector.get_by_id(id_, params=query_options)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product


async def get_product_variant_by_id(
    id_: PathID,
    selector: ProductVariantSelectorDep,
) -> ProductVariant:
    variant = await selector.get_by_id(id_)
    if not variant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant not found",
        )
    return variant


async def get_product_media_by_id(
    id_: PathID,
    service: ProductMediaServiceDep,
) -> ProductMedia:
    media = await service.selector.get_by_id(id_)
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    return media


async def get_product_variant_media_by_id(
    id_: PathID,
    selector: ProductVariantMediaSelectorDep,
) -> ProductVariantMedia:
    association = await selector.get_by_id(id_)
    if not association:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant media association not found",
        )
    return association


ProductDep = Annotated[Product, Depends(get_product_by_id)]
ProductVariantDep = Annotated[ProductVariant, Depends(get_product_variant_by_id)]
ProductMediaDep = Annotated[ProductMedia, Depends(get_product_media_by_id)]
ProductVariantMediaDep = Annotated[
    ProductVariantMedia, Depends(get_product_variant_media_by_id)
]
