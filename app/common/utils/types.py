from typing import Annotated
from uuid import UUID

from fastapi import Path

PathID = Annotated[UUID, Path(alias="id")]
