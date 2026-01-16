from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import (
    ActiveModelMixin,
    BaseSQLModel,
    TimeStampedModelMixin,
    UUIDModelMixin,
)
from app.common.integrations.s3 import S3Client
from app.common.types import MediaType

if TYPE_CHECKING:
    from app.products.models.product import Product
    from app.products.models.product_variant import ProductVariant
    from app.products.models.product_variant_media import ProductVariantMedia


class ProductMedia(
    BaseSQLModel,
    UUIDModelMixin,
    TimeStampedModelMixin,
    ActiveModelMixin,
):
    __tablename__ = "product_media"

    product_id: Mapped[UUID] = mapped_column(
        ForeignKey("product.id", ondelete="CASCADE"),
        index=True,
    )
    media_type: Mapped[str] = mapped_column(
        String(20),
        default=MediaType.IMAGE,
        index=True,
    )
    storage_key: Mapped[str] = mapped_column(String(500))
    alt_text: Mapped[str | None] = mapped_column(String(255))
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    duration: Mapped[int | None] = mapped_column(Integer)
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)

    product: Mapped[Product] = relationship(back_populates="media")
    variant_media: Mapped[list[ProductVariantMedia]] = relationship(
        back_populates="media",
        cascade="all, delete-orphan",
    )
    variants: Mapped[list[ProductVariant]] = relationship(
        secondary="product_variant_media",
        viewonly=True,
    )

    @property
    def url(self) -> str:
        return S3Client.generate_presigned_url(self.storage_key)

    @property
    def thumbnail_url(self) -> str | None:
        return None
