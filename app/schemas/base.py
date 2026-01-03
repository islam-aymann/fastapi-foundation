from typing import Any, ClassVar, Literal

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
        mode: Literal["json", "python"] | str = "json",
        **kwargs: Any,
    ) -> dict:
        kwargs.pop("by_alias", None)
        return self.model_dump(mode=mode, by_alias=False, **kwargs)
