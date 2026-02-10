from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.student_parent import StudentParent
from app.models.user.student import Student
from app.models.user.parent import Parent
from app.models.user.user import User
from app.models.grade import Grade
from app.models.absence import Absence
from app.models.homework import Homework
from app.models.homework_submission import HomeworkSubmission
from app.schemas.grade import GradeResponse
from app.schemas.absence import AbsenceResponse
from app.schemas.homework import HomeworkWithSubmissionResponse
from app.schemas.common import ProfileResponse, ChildResponse


router = APIRouter(prefix="/parents", tags=["parents"])


def _verify_parent_child_link(
    db: Session, current_user: User, student_id: UUID
) -> Student:
    if current_user.role != Role.PARENT:
        raise HTTPException(status_code=403, detail="Not a parent")

    parent = db.query(Parent).filter(Parent.user_id == current_user.id).first()
    if not parent:
        raise HTTPException(status_code=404, detail="Parent record not found")

    link = (
        db.query(StudentParent)
        .filter(
            StudentParent.student_id == student_id, StudentParent.parent_id == parent.id
        )
        .first()
    )
    if not link:
        raise HTTPException(status_code=403, detail="Not your child")

    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


@router.get("/me/profile", response_model=ProfileResponse, response_model_exclude_none=True)
def get_my_profile(current_user: User = Depends(get_current_user)):
    if current_user.role != Role.PARENT:
        raise HTTPException(status_code=403, detail="Not a parent")

    return ProfileResponse(
        name=current_user.name,
        date_of_birth=current_user.date_of_birth,
    )


@router.post("/link-child")
def link_child(
    student_id: UUID,
    parent_user_id: UUID,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Only admin can do this action!")

    parent = db.query(Parent).filter(Parent.user_id == parent_user_id).first()
    if not parent:
        parent = Parent(user_id=parent_user_id)
        db.add(parent)
        db.flush()

    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    existing = (
        db.query(StudentParent)
        .filter(
            StudentParent.student_id == student_id, StudentParent.parent_id == parent.id
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Already linked")

    link = StudentParent(student_id=student_id, parent_id=parent.id)
    db.add(link)
    db.commit()
    return {"message": "Child linked successfully"}


@router.get("/my-children", response_model=list[ChildResponse])
def get_my_children(db: DB, current_user: User = Depends(get_current_user)):
    if current_user.role != Role.PARENT:
        raise HTTPException(status_code=403, detail="Not a parent")

    parent = db.query(Parent).filter(Parent.user_id == current_user.id).first()
    if not parent:
        return []

    results = (
        db.query(Student, User)
        .join(StudentParent, StudentParent.student_id == Student.id)
        .join(User, User.id == Student.user_id)
        .filter(StudentParent.parent_id == parent.id)
        .all()
    )

    return [
        ChildResponse(student_id=student.id, name=user.name, class_id=student.class_id)
        for student, user in results
    ]


@router.get("/child/{student_id}/grades", response_model=list[GradeResponse])
def get_child_grades(
    student_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    _verify_parent_child_link(db, current_user, student_id)
    return db.query(Grade).filter(Grade.student_id == student_id).all()


@router.get("/child/{student_id}/absences", response_model=list[AbsenceResponse])
def get_child_absences(
    student_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    _verify_parent_child_link(db, current_user, student_id)
    return db.query(Absence).filter(Absence.student_id == student_id).all()


@router.get(
    "/child/{student_id}/homework", response_model=list[HomeworkWithSubmissionResponse]
)
def get_child_homework(
    student_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    student = _verify_parent_child_link(db, current_user, student_id)

    results = (
        db.query(Homework, HomeworkSubmission)
        .outerjoin(
            HomeworkSubmission,
            (HomeworkSubmission.homework_id == Homework.id)
            & (HomeworkSubmission.student_id == student_id),
        )
        .filter(
            (Homework.class_id == student.class_id) | (Homework.class_id.is_(None))
        )
        .all()
    )

    return [
        HomeworkWithSubmissionResponse.model_validate(
            hw, from_attributes=True
        ).model_copy(update={"submission": submission})
        for hw, submission in results
    ]
