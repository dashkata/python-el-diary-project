from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.user.user import User
from app.schemas.common import ProfileResponse


router = APIRouter(prefix="/directors", tags=["directors"])


@router.get("/me/profile", response_model=ProfileResponse, response_model_exclude_none=True)
def get_my_profile(db: DB, current_user: User = Depends(get_current_user)):
    if current_user.role != Role.DIRECTOR:
        raise HTTPException(status_code=403, detail="Not a director")

    return ProfileResponse(
        name=current_user.name,
        date_of_birth=current_user.date_of_birth,
    )
