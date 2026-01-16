from fastapi import APIRouter, HTTPException, status

from app.common.dependencies import PaginationDep
from app.common.schemas import ItemsListRead
from app.products.dependencies import (
    ProductDep,
    ProductExpandIncludeDep,
    ProductFilterDep,
    ProductSelectorDep,
    ProductServiceDep,
    ProductSortDep,
)
from app.products.models import Product
from app.products.schemas import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


@router.get(
    path="",
    response_model=ItemsListRead[ProductRead],
    response_model_exclude_none=True,
    name="v1:products:paginate",
)
async def paginate_products(
    pagination: PaginationDep,
    filters: ProductFilterDep,
    sorting: ProductSortDep,
    query_options: ProductExpandIncludeDep,
    selector: ProductSelectorDep,
) -> dict[str, int | list[Product]]:
    total, items = await selector.paginate(pagination, filters, sorting, query_options)

    return {
        "total": total,
        "items": items,
    }


@router.post(
    path="",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    response_model_exclude_none=True,
    name="v1:products:create",
)
async def create_product(data: ProductCreate, service: ProductServiceDep) -> Product:
    try:
        return await service.create(data)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err


@router.get(
    path="/{id}",
    response_model=ProductRead,
    response_model_exclude_none=True,
    name="v1:products:get",
)
async def get_product(product: ProductDep) -> Product:
    return product


@router.patch(
    path="/{id}",
    response_model=ProductRead,
    response_model_exclude_none=True,
    name="v1:products:update",
)
async def update_product(
    product: ProductDep,
    data: ProductUpdate,
    service: ProductServiceDep,
) -> Product:
    try:
        return await service.update(product, data)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err


@router.delete(
    path="/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    name="v1:products:delete",
)
async def delete_product(product: ProductDep, service: ProductServiceDep) -> None:
    try:
        await service.delete(product)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
