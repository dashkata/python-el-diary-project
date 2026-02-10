from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.school_class import SchoolClass
from app.models.user.teacher import Teacher
from app.models.user.user import User
from app.schemas.school_class import SchoolClassCreate, SchoolClassResponse, SchoolClassUpdate


router = APIRouter(prefix="/classes", tags=["classes"])


@router.post("/", response_model=SchoolClassResponse)
def create_class(
    data: SchoolClassCreate, db: DB, current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    teacher = db.query(Teacher).filter(Teacher.id == data.teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=403, detail="Not a valid teacher id!")

    school_class = SchoolClass(
        grade_level=data.grade_level,
        class_group=data.class_group,
        created_at=datetime.now(timezone.utc),
        teacher_id=teacher.id,
    )
    db.add(school_class)
    db.commit()
    db.refresh(school_class)
    return school_class


@router.get("/", response_model=list[SchoolClassResponse])
def get_classes(db: DB, current_user: User = Depends(get_current_user)):
    return db.query(SchoolClass).all()


@router.get("/{class_id}", response_model=SchoolClassResponse)
def get_class(class_id: UUID, db: DB, current_user: User = Depends(get_current_user)):
    school_class = db.query(SchoolClass).filter(SchoolClass.id == class_id).first()
    if not school_class:
        raise HTTPException(status_code=404, detail="Class not found")
    return school_class


@router.patch("/{class_id}", response_model=SchoolClassResponse)
def update_class(
    class_id: UUID,
    data: SchoolClassUpdate,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    school_class = db.query(SchoolClass).filter(SchoolClass.id == class_id).first()
    if not school_class:
        raise HTTPException(status_code=404, detail="Class not found")

    if data.teacher_id is not None:
        teacher = db.query(Teacher).filter(Teacher.id == data.teacher_id).first()
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher not found")
        school_class.teacher_id = data.teacher_id

    if data.grade_level is not None:
        school_class.grade_level = data.grade_level

    if data.class_group is not None:
        school_class.class_group = data.class_group

    db.commit()
    db.refresh(school_class)
    return school_class


@router.delete("/{class_id}")
def delete_class(
    class_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    school_class = db.query(SchoolClass).filter(SchoolClass.id == class_id).first()
    if not school_class:
        raise HTTPException(status_code=404, detail="Class not found")

    db.delete(school_class)
    db.commit()
    return {"message": "Class deleted"}
