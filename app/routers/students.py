from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.school_class import SchoolClass
from app.models.user.student import Student
from app.models.user.user import User
from app.schemas.student import StudentCreate, StudentResponse
from app.schemas.common import ProfileResponse


router = APIRouter(prefix="/students", tags=["students"])


@router.post("/", response_model=StudentResponse)
def create_student(
    data: StudentCreate, db: DB, current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role != Role.STUDENT:
        raise HTTPException(status_code=400, detail="User is not a student")

    school_class = db.query(SchoolClass).filter(SchoolClass.id == data.class_id).first()
    if not school_class:
        raise HTTPException(status_code=404, detail="Class not found")

    existing = db.query(Student).filter(Student.user_id == data.user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Student record already exists")

    student = Student(user_id=data.user_id, class_id=data.class_id)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("/me/profile", response_model=ProfileResponse, response_model_exclude_none=True)
def get_my_profile(db: DB, current_user: User = Depends(get_current_user)):
    if current_user.role != Role.STUDENT:
        raise HTTPException(status_code=403, detail="Not a student")

    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student record not found")

    school_class = (
        db.query(SchoolClass).filter(SchoolClass.id == student.class_id).first()
    )

    return ProfileResponse(
        name=current_user.name,
        date_of_birth=current_user.date_of_birth,
        grade_level=school_class.grade_level if school_class else None,
        class_group=school_class.class_group if school_class else None,
    )


@router.get("/", response_model=list[StudentResponse])
def get_students(
    db: DB,
    current_user: User = Depends(get_current_user),
    class_id: str | None = None,
):
    query = db.query(Student)
    if class_id:
        query = query.filter(Student.class_id == UUID(class_id))
    return query.all()


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student
