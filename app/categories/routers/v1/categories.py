from fastapi import APIRouter, HTTPException, status

from app.categories.dependencies import (
    CategoryDep,
    CategorySelectorDep,
    CategoryServiceDep,
)
from app.categories.models import Category
from app.categories.schemas import (
    CategoryCreate,
    CategoryMinimal,
    CategoryRead,
    CategoryUpdate,
)
from app.common.schemas import ItemsListRead

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post(
    path="",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    response_model_exclude_none=True,
    name="v1:categories:create",
)
async def create_category(
    data: CategoryCreate,
    service: CategoryServiceDep,
) -> Category:
    try:
        return await service.create(data)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err


@router.get(
    path="",
    response_model=ItemsListRead[CategoryMinimal],
    response_model_exclude_none=True,
    name="v1:categories:list",
)
async def list_categories(
    selector: CategorySelectorDep = None,
) -> dict[str, int | list[Category]]:
    items = await selector.list_all()

    return {"total": len(items), "items": items}


@router.get(
    path="/{id}",
    response_model=CategoryRead,
    response_model_exclude_none=True,
    name="v1:categories:get",
)
async def get_category(category: CategoryDep) -> Category:
    return category


@router.patch(
    path="/{id}",
    response_model=CategoryRead,
    response_model_exclude_none=True,
    name="v1:categories:update",
)
async def update_category(
    category: CategoryDep,
    data: CategoryUpdate,
    service: CategoryServiceDep,
) -> Category:
    try:
        return await service.update(category, data)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err


@router.delete(
    path="/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    name="v1:categories:delete",
)
async def delete_category(
    category: CategoryDep,
    service: CategoryServiceDep,
) -> None:
    try:
        await service.delete(category)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
