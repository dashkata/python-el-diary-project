from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from app.schemas.common import NestedSubject, NestedTeacher


class MaterialCreate(BaseModel):
    title: str
    description: str | None = None
    file_path: str | None = None
    subject_id: UUID


class MaterialResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str | None
    file_path: str | None
    subject: NestedSubject
    teacher: NestedTeacher
    created_at: datetime
