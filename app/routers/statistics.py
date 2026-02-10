from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, extract

from app.dependencies import DB, get_current_user
from app.models.grade import Grade
from app.models.absence import Absence
from app.models.user.student import Student
from app.models.user.user import User
from app.models.subject import Subject
from app.models.school_class import SchoolClass
from app.schemas.common import (
    GradeHistoryItem,
    AbsenceByMonth,
    SubjectAverage,
    AverageResponse,
    TopStudentResponse,
    AbsenceCountResponse,
)


router = APIRouter(prefix="/statistics", tags=["statistics"])


@router.get("/student/{student_id}/grades", response_model=list[GradeHistoryItem])
def get_student_grades_by_subject(
    student_id: UUID,
    subject_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    grades = (
        db.query(Grade)
        .filter(Grade.student_id == student_id, Grade.subject_id == subject_id)
        .order_by(Grade.created_at)
        .all()
    )
    return [
        GradeHistoryItem(value=g.value, date=g.created_at.isoformat())
        for g in grades
    ]


@router.get("/student/{student_id}/absences-by-month", response_model=list[AbsenceByMonth])
def get_absences_by_month(
    student_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    results = (
        db.query(
            extract("month", Absence.date).label("month"),
            func.count(Absence.id).label("count"),
        )
        .filter(Absence.student_id == student_id)
        .group_by(extract("month", Absence.date))
        .all()
    )
    return [AbsenceByMonth(month=int(r.month), count=r.count) for r in results]


@router.get("/student/{student_id}/average", response_model=list[SubjectAverage])
def get_student_average(
    student_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    results = (
        db.query(
            Subject.name,
            func.avg(Grade.value).label("average"),
        )
        .join(Grade, Grade.subject_id == Subject.id)
        .filter(Grade.student_id == student_id)
        .group_by(Subject.id, Subject.name)
        .all()
    )
    return [
        SubjectAverage(subject=r.name, average=round(float(r.average), 2))
        for r in results
    ]


@router.get("/class/{class_id}/average", response_model=list[SubjectAverage])
def get_class_average(
    class_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    results = (
        db.query(
            Subject.name,
            func.avg(Grade.value).label("average"),
        )
        .join(Grade, Grade.subject_id == Subject.id)
        .join(Student, Student.id == Grade.student_id)
        .filter(Student.class_id == class_id)
        .group_by(Subject.id, Subject.name)
        .all()
    )
    return [
        SubjectAverage(subject=r.name, average=round(float(r.average), 2))
        for r in results
    ]


@router.get("/subject/{subject_id}/average", response_model=AverageResponse)
def get_subject_average(
    subject_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    result = (
        db.query(func.avg(Grade.value)).filter(Grade.subject_id == subject_id).scalar()
    )
    return AverageResponse(average=round(float(result), 2) if result else None)


@router.get("/subject/{subject_id}/top-students", response_model=list[TopStudentResponse])
def get_top_students(
    subject_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
    limit: int = 10,
    order: str = "desc",
):
    query = (
        db.query(
            Student.id,
            User.name,
            func.avg(Grade.value).label("average"),
        )
        .join(Grade, Grade.student_id == Student.id)
        .join(User, User.id == Student.user_id)
        .filter(Grade.subject_id == subject_id)
        .group_by(Student.id, User.name)
    )

    if order == "desc":
        query = query.order_by(func.avg(Grade.value).desc())
    else:
        query = query.order_by(func.avg(Grade.value).asc())

    results = query.limit(limit).all()
    return [
        TopStudentResponse(student_id=r.id, name=r.name, average=round(float(r.average), 2))
        for r in results
    ]


@router.get("/subject/{subject_id}/most-absences", response_model=list[AbsenceCountResponse])
def get_most_absences(
    subject_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
    limit: int = 10,
):
    results = (
        db.query(
            Student.id,
            User.name,
            func.count(Absence.id).label("absence_count"),
        )
        .join(Absence, Absence.student_id == Student.id)
        .join(User, User.id == Student.user_id)
        .filter(Absence.subject_id == subject_id)
        .group_by(Student.id, User.name)
        .order_by(func.count(Absence.id).desc())
        .limit(limit)
        .all()
    )
    return [
        AbsenceCountResponse(student_id=r.id, name=r.name, absence_count=r.absence_count)
        for r in results
    ]
