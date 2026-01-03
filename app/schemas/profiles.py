from app.schemas.auth import UserRead
from app.schemas.base import BaseSchemaModel


class ProfileMeRead(BaseSchemaModel):
    user: UserRead
