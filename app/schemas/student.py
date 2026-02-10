from uuid import UUID
from pydantic import BaseModel, ConfigDict
from app.schemas.common import NestedUser, NestedSchoolClass


class StudentCreate(BaseModel):
    user_id: UUID
    class_id: UUID


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user: NestedUser
    school_class: NestedSchoolClass
