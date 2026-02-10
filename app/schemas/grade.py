from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.common import NestedStudent, NestedSubject, NestedTeacher


class GradeCreate(BaseModel):
    student_id: UUID
    subject_id: UUID
    value: float = Field(ge=2, le=6, description="Grade value between 2 and 6")


class GradeUpdate(BaseModel):
    value: float | None = Field(default=None, ge=2, le=6)


class GradeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    value: float
    student: NestedStudent
    subject: NestedSubject
    teacher: NestedTeacher
    created_at: datetime
