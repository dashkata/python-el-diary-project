from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.models.homework import Homework
from app.models.homework_submission import HomeworkSubmission
from app.models.user.student import Student
from app.models.user.teacher import Teacher
from app.models.user.user import User
from app.models.subject import Subject
from app.models.school_class import SchoolClass
from app.schemas.homework import (
    HomeworkCreate,
    HomeworkResponse,
    HomeworkSubmissionCreate,
    HomeworkSubmissionGrade,
    HomeworkSubmissionResponse,
)


router = APIRouter(prefix="/homework", tags=["homework"])


@router.post("/", response_model=HomeworkResponse)
def create_homework(
    data: HomeworkCreate, db: DB, current_user: User = Depends(get_current_user)
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=403, detail="Only a teacher can create homework!"
        )

    subject = db.query(Subject).filter(Subject.id == data.subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    if data.class_id:
        school_class = (
            db.query(SchoolClass).filter(SchoolClass.id == data.class_id).first()
        )
        if not school_class:
            raise HTTPException(status_code=404, detail="Class not found")

    homework = Homework(
        title=data.title,
        description=data.description,
        subject_id=subject.id,
        teacher_id=teacher.id,
        class_id=data.class_id,
        due_date=data.due_date,
        created_at=datetime.now(timezone.utc),
    )

    db.add(homework)
    db.commit()
    db.refresh(homework)
    return homework


@router.get("/", response_model=list[HomeworkResponse])
def get_homework(
    db: DB,
    current_user: User = Depends(get_current_user),
    subject_id: str | None = None,
    class_id: str | None = None,
):
    query = db.query(Homework)
    if subject_id:
        query = query.filter(Homework.subject_id == UUID(subject_id))
    if class_id:
        query = query.filter(Homework.class_id == UUID(class_id))
    return query.all()


@router.get("/my", response_model=list[HomeworkResponse])
def get_my_homework(
    db: DB,
    current_user: User = Depends(get_current_user),
    subject_id: str | None = None,
):
    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=403, detail="Not a student")

    query = db.query(Homework).filter(
        (Homework.class_id == student.class_id) | (Homework.class_id.is_(None))
    )
    if subject_id:
        query = query.filter(Homework.subject_id == UUID(subject_id))
    return query.all()


@router.get("/{homework_id}", response_model=HomeworkResponse)
def get_homework_by_id(
    homework_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    homework = db.query(Homework).filter(Homework.id == homework_id).first()
    if not homework:
        raise HTTPException(status_code=404, detail="Homework not found")
    return homework


@router.post("/submission", response_model=HomeworkSubmissionResponse)
def submit_homework(
    data: HomeworkSubmissionCreate,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=403, detail="Not a student")

    homework = db.query(Homework).filter(Homework.id == data.homework_id).first()
    if not homework:
        raise HTTPException(status_code=404, detail="Homework not found")

    submission = HomeworkSubmission(
        student_id=student.id,
        homework_id=data.homework_id,
        file_path=data.file_path,
        created_at=datetime.now(timezone.utc),
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


@router.get(
    "/{homework_id}/submission/", response_model=list[HomeworkSubmissionResponse]
)
def get_submissions(
    homework_id: UUID, db: DB, current_user: User = Depends(get_current_user)
):
    return (
        db.query(HomeworkSubmission)
        .filter(HomeworkSubmission.homework_id == homework_id)
        .all()
    )


@router.patch(
    "/submission/{submission_id}/grade", response_model=HomeworkSubmissionResponse
)
def grade_submission(
    submission_id: UUID,
    data: HomeworkSubmissionGrade,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=403, detail="Only a teacher can grade a homework!"
        )

    submission = (
        db.query(HomeworkSubmission)
        .filter(HomeworkSubmission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    submission.grade = data.grade
    db.commit()
    db.refresh(submission)
    return submission
