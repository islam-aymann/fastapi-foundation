from fastapi import APIRouter, status

from app.auth.dependencies import CurrentActiveUser
from app.auth.models import User
from app.profiles import ProfileMeRead

router = APIRouter(prefix="/profiles", tags=["Profiles"])


@router.get(
    path="/me",
    response_model=ProfileMeRead,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    name="v1:profiles:me",
)
async def get_current_user_profile(current_user: CurrentActiveUser) -> dict[str, User]:
    return {"user": current_user}
