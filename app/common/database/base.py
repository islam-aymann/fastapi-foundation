import uuid
from datetime import datetime
from uuid import UUID

from pydantic.alias_generators import to_snake
from sqlalchemy import DateTime, MetaData, String, func, text, true
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column

from app.common.utils import now


class BaseSQLModel(DeclarativeBase, AsyncAttrs):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s__%(column_0_N_name)s",
            "uq": "uq_%(table_name)s__%(column_0_N_name)s",
            "ck": "ck_%(table_name)s__%(constraint_name)s",
            "fk": "fk_%(table_name)s__%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )

    @declared_attr.directive
    def __tablename__(self) -> str:
        return to_snake(self.__name__)

    def __repr__(self) -> str:
        pks = ", ".join(
            f"{pk.name}={getattr(self, pk.name)!s}"
            for pk in self.__mapper__.primary_key
        )
        return f"{self.__class__.__name__}({pks})"


class UUIDModelMixin:
    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        index=True,
        autoincrement=False,
        server_default=text("gen_random_uuid()"),
        default=uuid.uuid4,
        unique=True,
    )


class CreatedAtModelMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=now,
        server_default=func.now(),
    )


class UpdatedAtModelMixin:
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=now,
        server_default=func.now(),
        onupdate=now,
    )


class TimeStampedModelMixin(CreatedAtModelMixin, UpdatedAtModelMixin):
    pass


class ActiveModelMixin:
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())


class SlugModelMixin:
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True)


class UUIDSlugMixin(UUIDModelMixin, SlugModelMixin):
    pass
