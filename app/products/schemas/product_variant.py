from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import Field

from app.common.schemas import BaseSchemaModel
from app.common.types import PriceAmount


class ProductVariantBase(BaseSchemaModel):
    name: Annotated[str, Field(min_length=1, max_length=200)]
    sku: Annotated[str, Field(min_length=1, max_length=100)]
    price: PriceAmount
    stock_quantity: Annotated[int, Field(ge=0)]


class ProductVariantCreate(ProductVariantBase):
    product_id: UUID


class ProductVariantUpdate(BaseSchemaModel):
    name: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    sku: Annotated[str, Field(min_length=1, max_length=100)] | None = None
    price: PriceAmount | None = None
    stock_quantity: Annotated[int, Field(ge=0)] | None = None
    is_active: bool | None = None


class ProductVariantRead(ProductVariantBase):
    id: UUID
    product_id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
