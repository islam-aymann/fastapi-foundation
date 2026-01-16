from typing import Annotated, Generic, TypeVar

from pydantic import BaseModel, Field

from app.common.schemas.base import BaseSchemaModel

T = TypeVar("T")


class PaginationParams(BaseModel):
    page: Annotated[int, Field(ge=1)] = 1
    page_size: Annotated[int, Field(ge=1, le=100)] = 50

    @property
    def limit(self) -> int:
        return self.page_size

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class ItemsListRead(BaseSchemaModel, Generic[T]):
    total: int
    items: list[T]
