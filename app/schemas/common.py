from datetime import date
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class NestedUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str


class NestedSubject(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str


class NestedSchoolClass(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    grade_level: int
    class_group: str


class NestedStudent(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user: NestedUser


class NestedTeacher(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user: NestedUser


class ProfileResponse(BaseModel):
    name: str
    date_of_birth: date
    grade_level: int | None = None
    class_group: str | None = None
    classes: list[NestedSchoolClass] | None = None


class ChildResponse(BaseModel):
    student_id: UUID
    name: str
    class_id: UUID


class GradeHistoryItem(BaseModel):
    value: float
    date: str


class AbsenceByMonth(BaseModel):
    month: int
    count: int


class SubjectAverage(BaseModel):
    subject: str
    average: float


class AverageResponse(BaseModel):
    average: float | None


class TopStudentResponse(BaseModel):
    student_id: UUID
    name: str
    average: float


class AbsenceCountResponse(BaseModel):
    student_id: UUID
    name: str
    absence_count: int
