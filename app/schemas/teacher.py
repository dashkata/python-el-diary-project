from uuid import UUID
from pydantic import BaseModel, ConfigDict

from app.schemas.common import NestedUser, NestedSchoolClass


class TeacherCreate(BaseModel):
    user_id: UUID
    subject_id: UUID | None = None


class TeacherResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user_id: UUID
    user: NestedUser
    classes: list[NestedSchoolClass]
