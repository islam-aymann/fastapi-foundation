from uuid import UUID

from pydantic import BaseModel


class ProductFilterParams(BaseModel):
    search: str | None = None
    category_id: UUID | None = None
    is_active: bool | None = None


class ProductMediaFilterParams(BaseModel):
    product_id: UUID | None = None


class ProductVariantFilterParams(BaseModel):
    product_id: UUID | None = None
