from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import (
    ActiveModelMixin,
    BaseSQLModel,
    TimeStampedModelMixin,
    UUIDSlugMixin,
)

if TYPE_CHECKING:
    from app.categories.models import Category
    from app.products.models.product_media import ProductMedia
    from app.products.models.product_variant import ProductVariant


class Product(BaseSQLModel, UUIDSlugMixin, TimeStampedModelMixin, ActiveModelMixin):
    __allow_unmapped__ = True

    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    category_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("category.id", ondelete="CASCADE"),
        index=True,
    )

    category: Mapped[Category | None] = relationship(back_populates="products")

    variants: Mapped[list[ProductVariant]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
    )

    media: Mapped[list[ProductMedia]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
    )

    # region Computed values
    variants_count: int | None = None
    media_count: int | None = None
    # endregion
