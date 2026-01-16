from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import Field

from app.common.schemas import BaseSchemaModel


class CategoryBase(BaseSchemaModel):
    name: Annotated[str, Field(min_length=1, max_length=100)]
    description: str | None = None
    parent_id: UUID | None = None
    display_order: int = 0


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    name: Annotated[str, Field(min_length=1, max_length=100)] | None = None
    is_active: bool | None = None
    display_order: int | None = None


class CategoryReadBase(CategoryBase):
    id: UUID
    slug: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CategoryRead(CategoryReadBase):
    pass


class CategoryMinimal(BaseSchemaModel):
    id: UUID
    name: str
    slug: str
    parent_id: UUID | None = None
