import datetime as dt
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from app.schemas.common import NestedStudent, NestedSubject, NestedTeacher


class AbsenceCreate(BaseModel):
    student_id: UUID
    subject_id: UUID
    date: dt.date


class AbsenceUpdate(BaseModel):
    date: dt.date | None = None


class AbsenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    student: NestedStudent
    subject: NestedSubject
    teacher: NestedTeacher
    date: dt.date
    created_at: dt.datetime
