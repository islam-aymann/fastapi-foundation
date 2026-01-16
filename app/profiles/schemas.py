from app.auth.schemas import UserRead
from app.common.schemas import BaseSchemaModel


class ProfileMeRead(BaseSchemaModel):
    user: UserRead
