from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import (
    ActiveModelMixin,
    BaseSQLModel,
    TimeStampedModelMixin,
    UUIDSlugMixin,
)

if TYPE_CHECKING:
    from app.products.models import Product


class Category(BaseSQLModel, UUIDSlugMixin, TimeStampedModelMixin, ActiveModelMixin):
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)
    parent_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("category.id", ondelete="CASCADE"),
        index=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, default=0)

    parent: Mapped[Category | None] = relationship(
        back_populates="children",
        remote_side="Category.id",
    )
    children: Mapped[list[Category]] = relationship(
        back_populates="parent",
        cascade="all, delete-orphan",
    )

    products: Mapped[list[Product]] = relationship(
        back_populates="category",
        cascade="all, delete-orphan",
    )

    __table_args__ = (UniqueConstraint("name", "parent_id"),)
