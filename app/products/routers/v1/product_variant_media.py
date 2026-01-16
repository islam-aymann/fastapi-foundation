from fastapi import APIRouter, HTTPException, status

from app.products.dependencies import (
    ProductMediaSelectorDep,
    ProductVariantMediaDep,
    ProductVariantSelectorDep,
    ProductVariantServiceDep,
)
from app.products.models import ProductVariantMedia
from app.products.schemas import (
    ProductVariantMediaAssociation,
    ProductVariantMediaRead,
    ProductVariantMediaUpdate,
)

router = APIRouter(prefix="/product-variant-media", tags=["Product Variant Media"])


@router.post(
    path="",
    response_model=ProductVariantMediaRead,
    status_code=status.HTTP_201_CREATED,
    response_model_exclude_none=True,
    name="v1:product_variant_media:create",
)
async def create_product_variant_media(
    data: ProductVariantMediaAssociation,
    service: ProductVariantServiceDep,
    variant_selector: ProductVariantSelectorDep,
    media_selector: ProductMediaSelectorDep,
) -> ProductVariantMedia:
    variant = await variant_selector.get_by_id(data.variant_id)
    if not variant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant not found",
        )

    media = await media_selector.get_by_id(data.media_id)
    if not media:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Media not found",
        )

    try:
        return await service.associate_media(
            variant=variant,
            media=media,
            display_order=data.display_order,
            is_primary=data.is_primary,
        )
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err


@router.patch(
    path="/{id}",
    response_model=ProductVariantMediaRead,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    name="v1:product_variant_media:update",
)
async def update_product_variant_media(
    association: ProductVariantMediaDep,
    data: ProductVariantMediaUpdate,
    service: ProductVariantServiceDep,
) -> ProductVariantMedia:
    return await service.update_association(
        association=association,
        display_order=data.display_order,
        is_primary=data.is_primary,
    )


@router.delete(
    path="/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    name="v1:product_variant_media:delete",
)
async def delete_product_variant_media(
    association: ProductVariantMediaDep,
    service: ProductVariantServiceDep,
) -> None:
    await service.delete_association(association)
