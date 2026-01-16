from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    BackgroundTasks,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)

from app.common.schemas import ItemsListRead
from app.common.tasks import delete_media_from_storage_task
from app.products.dependencies import (
    ProductMediaDep,
    ProductMediaFilterDep,
    ProductMediaSelectorDep,
    ProductMediaServiceDep,
)
from app.products.models import ProductMedia
from app.products.schemas import ProductMediaRead, ProductMediaUpdate

router = APIRouter(prefix="/product-media", tags=["Product Media"])


@router.post(
    path="",
    response_model=ProductMediaRead,
    status_code=status.HTTP_201_CREATED,
    response_model_exclude_none=True,
    name="v1:product_media:create",
)
async def create_product_media(
    product_id: Annotated[UUID, Form(alias="productId")],
    file: Annotated[UploadFile, File()],
    service: ProductMediaServiceDep,
    alt_text: Annotated[str | None, Form(max_length=255, alias="altText")] = None,
    display_order: Annotated[int, Form(alias="displayOrder")] = 0,
    is_featured: Annotated[bool, Form(alias="isFeatured")] = False,
) -> ProductMedia:
    try:
        return await service.create_with_upload(
            product_id=product_id,
            file=file,
            alt_text=alt_text,
            display_order=display_order,
            is_featured=is_featured,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e


@router.get(
    path="",
    response_model=ItemsListRead[ProductMediaRead],
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    name="v1:product_media:list",
)
async def list_product_media(
    selector: ProductMediaSelectorDep,
    filters: ProductMediaFilterDep,
) -> dict[str, int | list[ProductMedia]]:
    total, items = await selector.list_by_filters(filters)
    return {"total": total, "items": items}


@router.get(
    path="/{id}",
    response_model=ProductMediaRead,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    name="v1:product_media:get",
)
async def get_product_media(media: ProductMediaDep) -> ProductMedia:
    return media


@router.patch(
    path="/{id}",
    response_model=ProductMediaRead,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    name="v1:product_media:update",
)
async def update_product_media(
    media: ProductMediaDep,
    data: ProductMediaUpdate,
    service: ProductMediaServiceDep,
) -> ProductMedia:
    return await service.update_metadata(
        media=media,
        alt_text=data.alt_text,
        display_order=data.display_order,
        is_featured=data.is_featured,
    )


@router.delete(
    path="/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    name="v1:product_media:delete",
)
async def delete_product_media(
    media: ProductMediaDep,
    service: ProductMediaServiceDep,
    background_tasks: BackgroundTasks,
) -> None:
    storage_key = media.storage_key
    await service.delete(media)
    background_tasks.add_task(delete_media_from_storage_task, storage_key)
