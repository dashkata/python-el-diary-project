from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.common import NestedSubject, NestedTeacher, NestedSchoolClass, NestedStudent


class HomeworkCreate(BaseModel):
    title: str
    description: str | None = None
    subject_id: UUID
    class_id: UUID | None = None
    due_date: datetime


class HomeworkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str | None
    file_path: str | None
    subject: NestedSubject
    teacher: NestedTeacher
    school_class: NestedSchoolClass | None
    due_date: datetime
    created_at: datetime


class HomeworkSubmissionCreate(BaseModel):
    homework_id: UUID
    file_path: str


class HomeworkSubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    student: NestedStudent
    homework_id: UUID
    file_path: str
    grade: float | None
    created_at: datetime


class HomeworkSubmissionGrade(BaseModel):
    grade: float = Field(ge=2, le=6, description="Grade value between 2 and 6")


class HomeworkWithSubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str | None
    file_path: str | None
    subject: NestedSubject
    teacher: NestedTeacher
    school_class: NestedSchoolClass | None
    due_date: datetime
    created_at: datetime
    submission: HomeworkSubmissionResponse | None = None
