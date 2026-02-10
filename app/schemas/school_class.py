from uuid import UUID
from pydantic import BaseModel, ConfigDict

from app.schemas.common import NestedTeacher


class SchoolClassCreate(BaseModel):
    grade_level: int
    class_group: str
    teacher_id: UUID


class SchoolClassUpdate(BaseModel):
    grade_level: int | None = None
    class_group: str | None = None
    teacher_id: UUID | None = None


class SchoolClassResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    grade_level: int
    class_group: str
    teacher: NestedTeacher
