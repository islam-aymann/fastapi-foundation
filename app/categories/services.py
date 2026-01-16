from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from tenacity import retry, retry_if_exception_type, stop_after_attempt

from app.categories.models import Category
from app.categories.schemas import CategoryCreate, CategoryUpdate
from app.categories.selectors import CategorySelector
from app.common.services import SlugService
from app.products.selectors import ProductSelector


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.selector = CategorySelector(db)
        self.product_selector = ProductSelector(db)
        self.slug_service = SlugService(db)

    @retry(
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type(IntegrityError),
        reraise=True,
    )
    async def create(self, data: CategoryCreate) -> Category:
        if await self.selector.check_name_exists_at_level(data.name, data.parent_id):
            msg = f"Category with name '{data.name}' already exists at this level"
            raise ValueError(msg)

        if (
            data.parent_id is not None
            and await self.product_selector.exists_by_category_id(data.parent_id)
        ):
            msg = "Cannot add children to a category that has products assigned"
            raise ValueError(msg)

        slug = await self.slug_service.generate_unique_slug(data.name, Category)
        category = Category(**data.model_dump_for_db(), slug=slug)

        self.db.add(category)
        await self.db.flush()
        await self.db.refresh(category)

        return category

    @retry(
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type(IntegrityError),
        reraise=True,
    )
    async def update(self, category: Category, data: CategoryUpdate) -> Category:
        if data.parent_id is not None and data.parent_id != category.parent_id:
            if await self._check_circular_reference(category.id, data.parent_id):
                msg = "Cannot move category: circular reference detected"
                raise ValueError(msg)

            if await self.product_selector.exists_by_category_id(data.parent_id):
                msg = "Cannot move category to a parent that has products assigned"
                raise ValueError(msg)

        if data.name is not None and data.name != category.name:
            if await self.selector.check_name_exists_at_level(
                data.name,
                data.parent_id if data.parent_id is not None else category.parent_id,
                exclude_id=category.id,
            ):
                msg = f"Category with name '{data.name}' already exists at this level"
                raise ValueError(msg)

            slug = await self.slug_service.generate_unique_slug(
                data.name,
                Category,
                exclude_id=category.id,
            )
            category.slug = slug

        update_data = data.model_dump_for_schema()
        for key, value in update_data.items():
            setattr(category, key, value)

        await self.db.flush()
        return category

    async def delete(self, category: Category) -> None:
        if await self.selector.has_children(category.id):
            msg = "Cannot delete category with children"
            raise ValueError(msg)

        await self.db.delete(category)
        await self.db.flush()

    async def _check_circular_reference(
        self,
        category_id: UUID,
        new_parent_id: UUID,
    ) -> bool:
        ancestors = await self.selector.get_ancestors(new_parent_id)
        return any(ancestor.id == category_id for ancestor in ancestors)
