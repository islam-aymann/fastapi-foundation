from typing import Annotated

from fastapi import Depends

from app.categories.selectors import CategorySelector
from app.common.database import SessionDep


def get_category_selector(db: SessionDep) -> CategorySelector:
    return CategorySelector(db)


CategorySelectorDep = Annotated[CategorySelector, Depends(get_category_selector)]
