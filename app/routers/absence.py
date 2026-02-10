from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.models.absence import Absence
from app.models.user.student import Student
from app.models.user.teacher import Teacher
from app.models.user.user import User
from app.models.subject import Subject
from app.models.audit_log import AuditAction
from app.schemas.absence import AbsenceCreate, AbsenceResponse, AbsenceUpdate
from app.services.audit import log_action


router = APIRouter(prefix="/absences", tags=["absences"])


@router.post("/", response_model=AbsenceResponse)
def create_absence(
    data: AbsenceCreate, db: DB, current_user: User = Depends(get_current_user)
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=403, detail="Only a teacher can create an absence!"
        )

    student = db.query(Student).filter(Student.id == data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    subject = db.query(Subject).filter(Subject.id == data.subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    absence = Absence(
        student_id=student.id,
        subject_id=subject.id,
        teacher_id=teacher.id,
        date=data.date,
        created_at=datetime.now(timezone.utc),
    )

    db.add(absence)
    db.flush()
    log_action(
        db,
        current_user.id,
        AuditAction.CREATE,
        "absence",
        str(absence.id),
        f"Absence on {data.date} for student {student.id}",
    )
    db.commit()
    db.refresh(absence)
    return absence


@router.get("/", response_model=list[AbsenceResponse])
def get_absences(
    db: DB,
    current_user: User = Depends(get_current_user),
    student_id: str | None = None,
    subject_id: str | None = None,
):
    query = db.query(Absence)
    if student_id:
        query = query.filter(Absence.student_id == UUID(student_id))
    if subject_id:
        query = query.filter(Absence.subject_id == UUID(subject_id))
    return query.all()


@router.get("/my", response_model=list[AbsenceResponse])
def get_my_absences(
    db: DB,
    current_user: User = Depends(get_current_user),
    subject_id: str | None = None,
):
    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=403, detail="Not a student")

    query = db.query(Absence).filter(Absence.student_id == student.id)
    if subject_id:
        query = query.filter(Absence.subject_id == UUID(subject_id))
    return query.all()


@router.patch("/{absence_id}", response_model=AbsenceResponse)
def update_absence(
    absence_id: UUID,
    data: AbsenceUpdate,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=403, detail="Only a teacher can update an absence!"
        )

    absence = db.query(Absence).filter(Absence.id == absence_id).first()
    if not absence:
        raise HTTPException(status_code=404, detail="Absence not found")

    if absence.teacher_id != teacher.id:
        raise HTTPException(
            status_code=403,
            detail="Teacher can only edit the absences they have created!",
        )

    old_date = absence.date
    if data.date is not None:
        absence.date = data.date

    log_action(
        db,
        current_user.id,
        AuditAction.UPDATE,
        "absence",
        str(absence_id),
        f"Absence date changed from {old_date} to {absence.date}",
    )
    db.commit()
    db.refresh(absence)
    return absence


@router.delete("/{absence_id}")
def delete_absence(
    absence_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=403, detail="Only a teacher can update an absence!"
        )

    absence = db.query(Absence).filter(Absence.id == absence_id).first()
    if not absence:
        raise HTTPException(status_code=404, detail="Absence not found")

    if absence.teacher_id != teacher.id:
        raise HTTPException(
            status_code=403,
            detail="Teacher can only edit the absences they have created!",
        )

    log_action(
        db,
        current_user.id,
        AuditAction.DELETE,
        "absence",
        str(absence_id),
        f"Absence on {absence.date} deleted",
    )
    db.delete(absence)
    db.commit()
    return {"message": "Absence deleted"}
