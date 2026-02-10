from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.models.material import Material
from app.models.user.teacher import Teacher
from app.models.user.user import User
from app.models.subject import Subject
from app.schemas.material import MaterialCreate, MaterialResponse


router = APIRouter(prefix="/materials", tags=["materials"])


@router.post("/", response_model=MaterialResponse)
def create_material(
    data: MaterialCreate, db: DB, current_user: User = Depends(get_current_user)
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=403, detail="Only a teacher can create material!"
        )

    subject = db.query(Subject).filter(Subject.id == data.subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    material = Material(
        title=data.title,
        description=data.description,
        file_path=data.file_path,
        subject_id=subject.id,
        teacher_id=teacher.id,
        created_at=datetime.now(timezone.utc),
    )

    db.add(material)
    db.commit()
    db.refresh(material)
    return material


@router.get("/", response_model=list[MaterialResponse])
def get_materials(
    db: DB,
    current_user: User = Depends(get_current_user),
    subject_id: str | None = None,
):
    query = db.query(Material)
    if subject_id:
        query = query.filter(Material.subject_id == UUID(subject_id))
    return query.all()
