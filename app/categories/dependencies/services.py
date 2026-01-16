from typing import Annotated

from fastapi import Depends

from app.categories.services import CategoryService
from app.common.database import SessionDep


def get_category_service(db: SessionDep) -> CategoryService:
    return CategoryService(db)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]
