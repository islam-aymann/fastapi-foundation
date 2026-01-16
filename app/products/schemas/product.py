from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import Field

from app.categories.schemas import CategoryRead
from app.common.schemas import BaseSchemaModel
from app.products.schemas.product_media import ProductMediaRead
from app.products.schemas.product_variant import ProductVariantRead


class ProductBase(BaseSchemaModel):
    name: Annotated[str, Field(min_length=1, max_length=200)]
    description: str | None = None
    category_id: UUID | None = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ProductBase):
    name: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    is_active: bool | None = None


class ProductReadBase(ProductBase):
    id: UUID
    slug: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ProductRead(ProductReadBase):
    variants: Annotated[list[ProductVariantRead], Field(default_factory=list)]
    media: Annotated[list[ProductMediaRead], Field(default_factory=list)]
    category: CategoryRead | None = None
    variants_count: int | None = None
    media_count: int | None = None


class ProductListRead(ProductReadBase):
    variant_count: int
    primary_image: str | None = None
