from sqlalchemy.ext.asyncio import AsyncSession

from app.products.models import ProductMedia, ProductVariant, ProductVariantMedia
from app.products.schemas import ProductVariantCreate, ProductVariantUpdate
from app.products.selectors import ProductVariantMediaSelector, ProductVariantSelector


class ProductVariantService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.selector = ProductVariantSelector(db)
        self.variant_media_selector = ProductVariantMediaSelector(db)

    async def create(self, data: ProductVariantCreate) -> ProductVariant:
        if await self.selector.check_sku_exists(data.sku):
            raise ValueError(f"SKU '{data.sku}' already exists") from None

        variant = ProductVariant(**data.model_dump_for_db())

        self.db.add(variant)
        await self.db.flush()
        await self.db.refresh(variant)

        return variant

    async def update(
        self,
        variant: ProductVariant,
        data: ProductVariantUpdate,
    ) -> ProductVariant:
        if (
            data.sku is not None
            and data.sku != variant.sku
            and await self.selector.check_sku_exists(data.sku, exclude_id=variant.id)
        ):
            raise ValueError(f"SKU '{data.sku}' already exists") from None

        update_data = data.model_dump_for_schema()
        for key, value in update_data.items():
            setattr(variant, key, value)

        await self.db.flush()

        return variant

    async def delete(self, variant: ProductVariant) -> None:
        count = await self.selector.count_by_product_id(variant.product_id)
        if count <= 1:
            raise ValueError("Cannot delete the last variant of a product") from None

        await self.db.delete(variant)
        await self.db.flush()

    async def associate_media(
        self,
        variant: ProductVariant,
        media: ProductMedia,
        display_order: int = 0,
        is_primary: bool = False,
    ) -> ProductVariantMedia:
        if media.product_id != variant.product_id:
            raise ValueError(
                "Media must belong to the same product as the variant"
            ) from None

        if await self.variant_media_selector.exists_association(variant.id, media.id):
            raise ValueError("Media is already associated with this variant") from None

        if is_primary:
            current_primary = (
                await self.variant_media_selector.get_primary_by_variant_id(variant.id)
            )
            if current_primary:
                current_primary.is_primary = False

        association = ProductVariantMedia(
            variant_id=variant.id,
            media_id=media.id,
            display_order=display_order,
            is_primary=is_primary,
        )
        self.db.add(association)
        await self.db.flush()
        return association

    async def update_association(
        self,
        association: ProductVariantMedia,
        display_order: int | None = None,
        is_primary: bool | None = None,
    ) -> ProductVariantMedia:
        if is_primary is not None:
            if is_primary:
                current_primary = (
                    await self.variant_media_selector.get_primary_by_variant_id(
                        association.variant_id
                    )
                )
                if current_primary and current_primary.id != association.id:
                    current_primary.is_primary = False
            association.is_primary = is_primary

        if display_order is not None:
            association.display_order = display_order

        await self.db.flush()
        return association

    async def delete_association(self, association: ProductVariantMedia) -> None:
        await self.db.delete(association)
        await self.db.flush()
