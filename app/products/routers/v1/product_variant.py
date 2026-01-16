from fastapi import APIRouter, HTTPException, status

from app.common.dependencies import PaginationDep
from app.common.schemas import ItemsListRead
from app.products.dependencies import (
    ProductVariantDep,
    ProductVariantFilterDep,
    ProductVariantSelectorDep,
    ProductVariantServiceDep,
    ProductVariantSortDep,
)
from app.products.models import ProductVariant
from app.products.schemas import (
    ProductVariantCreate,
    ProductVariantRead,
    ProductVariantUpdate,
)

router = APIRouter(prefix="/product-variants", tags=["Product Variants"])


@router.post(
    path="",
    response_model=ProductVariantRead,
    status_code=status.HTTP_201_CREATED,
    name="v1:product_variants:create",
)
async def create_variant(
    data: ProductVariantCreate,
    service: ProductVariantServiceDep,
) -> ProductVariant:
    try:
        return await service.create(data)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err


@router.get(
    path="",
    response_model=ItemsListRead[ProductVariantRead],
    response_model_exclude_none=True,
    name="v1:product_variants:paginate",
)
async def paginate_variants(
    pagination: PaginationDep,
    filters: ProductVariantFilterDep,
    sorting: ProductVariantSortDep,
    selector: ProductVariantSelectorDep,
) -> dict[str, int | list[ProductVariant]]:
    total, items = await selector.paginate(pagination, filters, sorting)

    return {"total": total, "items": items}


@router.get(
    path="/{id}",
    response_model=ProductVariantRead,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    name="v1:product_variants:get",
)
async def get_variant(variant: ProductVariantDep) -> ProductVariant:
    return variant


@router.patch(
    path="/{id}",
    response_model=ProductVariantRead,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    name="v1:product_variants:update",
)
async def update_variant(
    variant: ProductVariantDep,
    data: ProductVariantUpdate,
    service: ProductVariantServiceDep,
) -> ProductVariant:
    try:
        return await service.update(variant, data)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err


@router.delete(
    path="/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    name="v1:product_variants:delete",
)
async def delete_variant(
    variant: ProductVariantDep,
    service: ProductVariantServiceDep,
) -> None:
    try:
        await service.delete(variant)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
