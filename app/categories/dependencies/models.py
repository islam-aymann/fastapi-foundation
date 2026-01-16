from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.categories.dependencies.selectors import CategorySelectorDep
from app.categories.models import Category
from app.common.utils import PathID


async def get_category_by_id(
    id_: PathID,
    selector: CategorySelectorDep,
) -> Category:
    category = await selector.get_by_id(id_)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return category


CategoryDep = Annotated[Category, Depends(get_category_by_id)]
