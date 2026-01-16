from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import Field

from app.common.schemas import BaseSchemaModel


class ProductMediaBase(BaseSchemaModel):
    media_type: str
    storage_key: str
    alt_text: Annotated[str | None, Field(max_length=255)] = None
    display_order: int = 0
    duration: int | None = None
    width: int | None = None
    height: int | None = None
    is_featured: bool = False


class ProductMediaCreate(BaseSchemaModel):
    product_id: UUID
    alt_text: Annotated[str | None, Field(max_length=255)] = None
    display_order: int = 0
    is_featured: bool = False


class ProductMediaUpdate(BaseSchemaModel):
    alt_text: Annotated[str | None, Field(max_length=255)] = None
    display_order: int | None = None
    is_featured: bool | None = None


class ProductMediaRead(ProductMediaBase):
    id: UUID
    product_id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    url: str
    thumbnail_url: str | None


class ProductVariantMediaAssociation(BaseSchemaModel):
    variant_id: UUID
    media_id: UUID
    display_order: int = 0
    is_primary: bool = False


class ProductVariantMediaUpdate(BaseSchemaModel):
    display_order: int | None = None
    is_primary: bool | None = None


class ProductVariantMediaRead(BaseSchemaModel):
    id: UUID
    variant_id: UUID
    media_id: UUID
    display_order: int
    is_primary: bool
