from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.user.teacher import Teacher
from app.models.user.user import User
from app.models.teacher_class import TeacherClass
from app.models.teacher_subject import TeacherSubject
from app.models.school_class import SchoolClass
from app.models.subject import Subject
from app.schemas.teacher import TeacherCreate, TeacherResponse
from app.schemas.common import ProfileResponse, NestedSchoolClass


router = APIRouter(prefix="/teachers", tags=["teachers"])


@router.get("/me/profile", response_model=ProfileResponse, response_model_exclude_none=True)
def get_my_profile(db: DB, current_user: User = Depends(get_current_user)):
    if current_user.role != Role.TEACHER:
        raise HTTPException(status_code=403, detail="Not a teacher")

    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    classes = []
    if teacher:
        results = (
            db.query(SchoolClass)
            .join(TeacherClass, TeacherClass.school_class_id == SchoolClass.id)
            .filter(TeacherClass.teacher_id == teacher.id)
            .all()
        )
        classes = [
            NestedSchoolClass.model_validate(sc, from_attributes=True)
            for sc in results
        ]

    return ProfileResponse(
        name=current_user.name,
        date_of_birth=current_user.date_of_birth,
        classes=classes,
    )


@router.post("/", response_model=TeacherResponse)
def create_teacher(
    data: TeacherCreate, db: DB, current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role != Role.TEACHER:
        raise HTTPException(status_code=400, detail="User is not a teacher")

    existing = db.query(Teacher).filter(Teacher.user_id == data.user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Teacher record already exists")

    teacher = Teacher(user_id=data.user_id)
    db.add(teacher)
    db.flush()

    if data.subject_id:
        subject = db.query(Subject).filter(Subject.id == data.subject_id).first()
        if not subject:
            raise HTTPException(status_code=404, detail="Subject not found")
        db.add(TeacherSubject(teacher_id=teacher.id, subject_id=data.subject_id))

    db.commit()
    db.refresh(teacher)
    return teacher


@router.get("/", response_model=list[TeacherResponse])
def get_teachers(db: DB, current_user: User = Depends(get_current_user)):
    return db.query(Teacher).all()


@router.post("/{teacher_id}/assign-class")
def assign_teacher_to_class(
    teacher_id: UUID,
    class_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    school_class = db.query(SchoolClass).filter(SchoolClass.id == class_id).first()
    if not school_class:
        raise HTTPException(status_code=404, detail="Class not found")

    existing = (
        db.query(TeacherClass)
        .filter(
            TeacherClass.teacher_id == teacher_id,
            TeacherClass.school_class_id == class_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=400, detail="Teacher already assigned to this class"
        )

    db.add(TeacherClass(teacher_id=teacher_id, school_class_id=class_id))
    db.commit()
    return {"message": "Teacher assigned to class successfully"}


@router.post("/{teacher_id}/assign-subject")
def assign_teacher_to_subject(
    teacher_id: UUID,
    subject_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    existing = (
        db.query(TeacherSubject)
        .filter(
            TeacherSubject.teacher_id == teacher_id,
            TeacherSubject.subject_id == subject_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=400, detail="Teacher already assigned to this subject"
        )

    db.add(TeacherSubject(teacher_id=teacher_id, subject_id=subject_id))
    db.commit()
    return {"message": "Teacher assigned to subject successfully"}
