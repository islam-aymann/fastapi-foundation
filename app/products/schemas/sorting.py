from enum import StrEnum

from pydantic import BaseModel, Field


class ProductSortField(StrEnum):
    NAME = "name"
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"

    @property
    def is_name(self) -> bool:
        return self == ProductSortField.NAME

    @property
    def is_created_at(self) -> bool:
        return self == ProductSortField.CREATED_AT

    @property
    def is_updated_at(self) -> bool:
        return self == ProductSortField.UPDATED_AT


class ProductVariantSortField(StrEnum):
    NAME = "name"
    SKU = "sku"
    PRICE = "price"
    CREATED_AT = "created_at"

    @property
    def is_name(self) -> bool:
        return self == ProductVariantSortField.NAME

    @property
    def is_sku(self) -> bool:
        return self == ProductVariantSortField.SKU

    @property
    def is_price(self) -> bool:
        return self == ProductVariantSortField.PRICE

    @property
    def is_created_at(self) -> bool:
        return self == ProductVariantSortField.CREATED_AT


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"

    @property
    def is_asc(self) -> bool:
        return self == SortOrder.ASC

    @property
    def is_desc(self) -> bool:
        return self == SortOrder.DESC


class ProductSortParams(BaseModel):
    sort_by: ProductSortField = Field(default=ProductSortField.CREATED_AT)
    sort_order: SortOrder = Field(default=SortOrder.DESC)


class ProductVariantSortParams(BaseModel):
    sort_by: ProductVariantSortField = Field(default=ProductVariantSortField.CREATED_AT)
    sort_order: SortOrder = Field(default=SortOrder.ASC)
