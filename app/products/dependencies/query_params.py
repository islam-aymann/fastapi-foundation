from typing import Annotated

from fastapi import Depends, Query

from app.common.types import (
    ProductExpandIncludeParams,
    ProductExpandOption,
    ProductIncludeOption,
)


def get_product_expand_include_params(
    expand: Annotated[list[ProductExpandOption], Query(default_factory=list)],
    include: Annotated[list[ProductIncludeOption], Query(default_factory=list)],
) -> ProductExpandIncludeParams:
    return ProductExpandIncludeParams(expand=expand, include=include)


ProductExpandIncludeDep = Annotated[
    ProductExpandIncludeParams,
    Depends(get_product_expand_include_params),
]
