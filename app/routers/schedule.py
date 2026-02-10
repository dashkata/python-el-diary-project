from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.schedule import Schedule
from app.models.school_class import SchoolClass
from app.models.user.student import Student
from app.models.user.user import User
from app.schemas.schedule import ScheduleCreate, ScheduleResponse


router = APIRouter(prefix="/schedules", tags=["schedules"])


@router.post("/", response_model=ScheduleResponse)
def create_schedule(
    data: ScheduleCreate, db: DB, current_user: User = Depends(get_current_user)
):
    if current_user.role not in [Role.ADMIN, Role.DIRECTOR]:
        raise HTTPException(status_code=403, detail="Admin or Director only")

    school_class = db.query(SchoolClass).filter(SchoolClass.id == data.class_id).first()
    if not school_class:
        raise HTTPException(status_code=404, detail="Class not found")

    schedule = Schedule(
        school_class_id=data.class_id,
        file_path=data.file_path,
        created_at=datetime.now(timezone.utc),
    )

    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


@router.get("/my", response_model=ScheduleResponse)
def get_my_schedule(db: DB, current_user: User = Depends(get_current_user)):
    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=403, detail="Not a student")

    schedule = (
        db.query(Schedule)
        .filter(Schedule.school_class_id == student.class_id)
        .order_by(Schedule.created_at.desc())
        .first()
    )
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return schedule


@router.get("/class/{class_id}", response_model=ScheduleResponse)
def get_schedule_by_class(
    class_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    schedule = (
        db.query(Schedule)
        .filter(Schedule.school_class_id == class_id)
        .order_by(Schedule.created_at.desc())
        .first()
    )
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return schedule


@router.get("/", response_model=list[ScheduleResponse])
def get_all_schedules(db: DB, current_user: User = Depends(get_current_user)):
    return db.query(Schedule).all()
