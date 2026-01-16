from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import BaseSQLModel, UUIDModelMixin

if TYPE_CHECKING:
    from app.products.models.product_media import ProductMedia
    from app.products.models.product_variant import ProductVariant


class ProductVariantMedia(UUIDModelMixin, BaseSQLModel):
    __tablename__ = "product_variant_media"

    variant_id: Mapped[UUID] = mapped_column(
        ForeignKey("product_variant.id", ondelete="CASCADE"),
    )
    media_id: Mapped[UUID] = mapped_column(
        ForeignKey("product_media.id", ondelete="CASCADE"),
    )
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)

    variant: Mapped[ProductVariant] = relationship(back_populates="variant_media")
    media: Mapped[ProductMedia] = relationship(back_populates="variant_media")

    __table_args__ = (UniqueConstraint("variant_id", "media_id"),)
