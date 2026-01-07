from fastapi import APIRouter, status

from app.dependencies.auth import CurrentActiveUser
from app.models import User
from app.schemas import ProfileMeRead

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get(
    path="/me",
    response_model=ProfileMeRead,
    status_code=status.HTTP_200_OK,
    name="profiles:me",
)
async def get_current_user_profile(current_user: CurrentActiveUser) -> dict[str, User]:
    return {"user": current_user}
