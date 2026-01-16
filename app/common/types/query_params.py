from typing import Annotated, Generic, TypeVar

from pydantic import BaseModel, Field

ExpandT = TypeVar("ExpandT")
IncludeT = TypeVar("IncludeT")


class ExpandIncludeParams(BaseModel, Generic[ExpandT, IncludeT]):
    expand: Annotated[list[ExpandT], Field(default_factory=list)]
    include: Annotated[list[IncludeT], Field(default_factory=list)]
