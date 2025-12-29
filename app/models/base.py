import uuid
from datetime import datetime
from uuid import UUID

from pydantic.alias_generators import to_snake
from sqlalchemy import MetaData, func, text, true
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column

from app.utils import now


class Base(DeclarativeBase, AsyncAttrs):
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
            f"{pk.name}={str(getattr(self, pk.name))}"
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


class TimeStampedModelMixin:
    created: Mapped[datetime] = mapped_column(
        default=now,
        server_default=func.now(),
    )

    updated: Mapped[datetime] = mapped_column(
        default=now,
        server_default=func.now(),
        onupdate=now,
    )


class ActiveModelMixin:
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
