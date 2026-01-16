from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import (
    ActiveModelMixin,
    BaseSQLModel,
    TimeStampedModelMixin,
    UUIDModelMixin,
)

if TYPE_CHECKING:
    from app.products.models.product import Product
    from app.products.models.product_media import ProductMedia
    from app.products.models.product_variant_media import ProductVariantMedia


class ProductVariant(
    BaseSQLModel,
    UUIDModelMixin,
    TimeStampedModelMixin,
    ActiveModelMixin,
):
    product_id: Mapped[UUID] = mapped_column(
        ForeignKey("product.id", ondelete="CASCADE"),
        index=True,
    )
    sku: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    price: Mapped[Decimal] = mapped_column(Numeric(11, 3))
    stock_quantity: Mapped[int] = mapped_column(Integer, default=0)

    product: Mapped[Product] = relationship(back_populates="variants")
    variant_media: Mapped[list[ProductVariantMedia]] = relationship(
        back_populates="variant",
        cascade="all, delete-orphan",
    )
    media: Mapped[list[ProductMedia]] = relationship(
        secondary="product_variant_media",
        viewonly=True,
    )
