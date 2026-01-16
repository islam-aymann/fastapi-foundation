from uuid import UUID

from sqlalchemy import and_, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.categories.models import Category


class CategorySelector:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, category_id: UUID) -> Category | None:
        stmt = select(Category).where(Category.id == category_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def check_name_exists_at_level(
        self,
        name: str,
        parent_id: UUID | None,
        exclude_id: UUID | None = None,
    ) -> bool:
        conditions = [
            func.lower(Category.name) == name.lower(),
            Category.parent_id == parent_id,
        ]

        if exclude_id:
            conditions.append(Category.id != exclude_id)

        stmt = select(exists().where(and_(*conditions)))
        result = await self.db.scalar(stmt)
        return bool(result)

    async def has_children(self, category_id: UUID) -> bool:
        stmt = select(exists().where(Category.parent_id == category_id))
        result = await self.db.scalar(stmt)
        return bool(result)

    async def is_leaf(self, category_id: UUID) -> bool:
        return not await self.has_children(category_id)

    async def get_ancestors(self, category_id: UUID) -> list[Category]:
        category_cte = (
            select(
                Category.id,
                Category.name,
                Category.slug,
                Category.description,
                Category.parent_id,
                Category.display_order,
                Category.is_active,
                Category.created_at,
                Category.updated_at,
            )
            .where(Category.id == category_id)
            .cte(name="category_ancestors", recursive=True)
        )

        category_alias = aliased(Category, name="c")
        category_cte = category_cte.union_all(
            select(
                category_alias.id,
                category_alias.name,
                category_alias.slug,
                category_alias.description,
                category_alias.parent_id,
                category_alias.display_order,
                category_alias.is_active,
                category_alias.created_at,
                category_alias.updated_at,
            ).where(category_alias.id == category_cte.c.parent_id)
        )

        stmt = select(Category).join(
            category_cte,
            Category.id == category_cte.c.id,
        )

        result = await self.db.execute(stmt)
        categories = list(result.scalars().all())

        return [c for c in categories if c.id != category_id]

    async def list_all(self) -> list[Category]:
        stmt = select(Category).order_by(Category.display_order, Category.name)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
