from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.grade import Grade
from app.models.user.student import Student
from app.models.user.parent import Parent
from app.models.user.user import User
from app.models.user.teacher import Teacher
from app.models.subject import Subject
from app.models.teacher_subject import TeacherSubject
from app.models.student_parent import StudentParent
from app.models.audit_log import AuditAction
from app.schemas.grade import GradeCreate, GradeResponse, GradeUpdate
from app.services.audit import log_action


router = APIRouter(prefix="/grades", tags=["grades"])


@router.post("/", response_model=GradeResponse)
def create_grade(
    grade_data: GradeCreate, db: DB, current_user: User = Depends(get_current_user)
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=403, detail="Only a teacher can create a grade!"
        )

    student = db.query(Student).filter(Student.id == grade_data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found!")

    subject = db.query(Subject).filter(Subject.id == grade_data.subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found!")

    teacher_subject = (
        db.query(TeacherSubject)
        .filter(
            TeacherSubject.teacher_id == teacher.id,
            TeacherSubject.subject_id == grade_data.subject_id,
        )
        .first()
    )
    if not teacher_subject:
        raise HTTPException(
            status_code=403, detail="You are not assigned to teach this subject!"
        )

    grade = Grade(
        student_id=student.id,
        subject_id=subject.id,
        teacher_id=teacher.id,
        value=grade_data.value,
        created_at=datetime.now(timezone.utc),
    )

    db.add(grade)
    db.flush()
    log_action(
        db,
        current_user.id,
        AuditAction.CREATE,
        "grade",
        str(grade.id),
        f"Grade {grade.value} for student {student.id}",
    )
    db.commit()
    db.refresh(grade)
    return grade


@router.get("/", response_model=list[GradeResponse])
def get_grades(
    db: DB,
    current_user: User = Depends(get_current_user),
    student_id: str | None = None,
    subject_id: str | None = None,
):
    query = db.query(Grade)
    if student_id:
        query = query.filter(Grade.student_id == UUID(student_id))
    if subject_id:
        query = query.filter(Grade.subject_id == UUID(subject_id))
    return query.all()


@router.get("/my", response_model=list[GradeResponse])
def get_my_grades(
    db: DB,
    current_user: User = Depends(get_current_user),
    subject_id: str | None = None,
):
    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=403, detail="Not a student")

    query = db.query(Grade).filter(Grade.student_id == student.id)
    if subject_id:
        query = query.filter(Grade.subject_id == UUID(subject_id))
    return query.all()


@router.patch("/{grade_id}", response_model=GradeResponse)
def update_grade(
    grade_id: UUID,
    data: GradeUpdate,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(status_code=403, detail="Only a teacher can update grades")

    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")

    if grade.teacher_id != teacher.id:
        raise HTTPException(
            status_code=403,
            detail="Teacher can only edit the grades they have created!",
        )

    old_value = grade.value
    if data.value is not None:
        grade.value = data.value

    log_action(
        db,
        current_user.id,
        AuditAction.UPDATE,
        "grade",
        str(grade_id),
        f"Grade changed from {old_value} to {grade.value}",
    )
    db.commit()
    db.refresh(grade)
    return grade


@router.delete("/{grade_id}")
def delete_grade(
    grade_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(status_code=403, detail="Only a teacher can delete grades")

    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")

    if grade.teacher_id != teacher.id:
        raise HTTPException(
            status_code=403,
            detail="Teacher can only delete the grades they have created!",
        )

    log_action(
        db,
        current_user.id,
        AuditAction.DELETE,
        "grade",
        str(grade_id),
        f"Grade {grade.value} deleted",
    )
    db.delete(grade)
    db.commit()
    return {"message": "Grade deleted"}
