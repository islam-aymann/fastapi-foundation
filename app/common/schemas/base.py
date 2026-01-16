from typing import Any, ClassVar

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class BaseSchemaModel(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        alias_generator=to_camel,
    )

    def model_dump_for_db(
        self,
        **kwargs: Any,
    ) -> dict:
        kwargs.pop("mode", None)
        kwargs.pop("by_alias", None)
        return self.model_dump(mode="json", by_alias=False, **kwargs)

    def model_dump_for_schema(
        self,
        **kwargs: Any,
    ) -> dict:
        kwargs.pop("mode", None)
        kwargs.pop("by_alias", None)
        kwargs.pop("exclude_unset", None)
        return self.model_dump(
            mode="python",
            by_alias=False,
            exclude_unset=True,
            **kwargs,
        )
