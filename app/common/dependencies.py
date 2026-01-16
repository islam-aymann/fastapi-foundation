from typing import Annotated

from fastapi import Depends

from app.common.schemas import PaginationParams

PaginationDep = Annotated[PaginationParams, Depends()]
