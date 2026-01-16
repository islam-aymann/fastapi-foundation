from uuid import UUID

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.services import StorageService
from app.products.models import ProductMedia
from app.products.schemas import ProductMediaCreate
from app.products.selectors import ProductMediaSelector, ProductSelector


class ProductMediaService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.selector = ProductMediaSelector(db)
        self.product_selector = ProductSelector(db)

    async def create(self, data: ProductMediaCreate) -> ProductMedia:
        media = ProductMedia(**data.model_dump_for_db())
        self.db.add(media)
        await self.db.flush()
        return media

    async def create_with_upload(
        self,
        product_id: UUID,
        file: UploadFile,
        alt_text: str | None = None,
        display_order: int = 0,
        is_featured: bool = False,
    ) -> ProductMedia:
        if not await self.product_selector.exists_by_id(product_id):
            raise ValueError("Product not found")

        content = await file.read()
        content_type = file.content_type or "application/octet-stream"

        storage_key = await StorageService.upload_product_media(
            product_id=product_id,
            filename=file.filename or "upload",
            content=content,
            content_type=content_type,
        )

        metadata = StorageService.extract_image_metadata(content)

        media = ProductMedia(
            product_id=product_id,
            storage_key=storage_key,
            media_type="image",
            alt_text=alt_text,
            display_order=display_order,
            is_featured=is_featured,
            width=metadata["width"],
            height=metadata["height"],
        )

        if is_featured:
            current_featured = await self.selector.get_featured_by_product_id(
                product_id
            )
            if current_featured:
                current_featured.is_featured = False

        self.db.add(media)
        await self.db.flush()
        return media

    async def update_metadata(
        self,
        media: ProductMedia,
        alt_text: str | None = None,
        display_order: int | None = None,
        is_featured: bool | None = None,
    ) -> ProductMedia:
        if alt_text is not None:
            media.alt_text = alt_text
        if display_order is not None:
            media.display_order = display_order
        if is_featured is not None:
            if is_featured:
                current_featured = await self.selector.get_featured_by_product_id(
                    media.product_id
                )
                if current_featured and current_featured.id != media.id:
                    current_featured.is_featured = False
            media.is_featured = is_featured

        await self.db.flush()
        return media

    async def delete(self, media: ProductMedia) -> None:
        await self.db.delete(media)
        await self.db.flush()
