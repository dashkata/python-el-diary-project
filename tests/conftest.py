import pytest
from datetime import datetime, timezone, date
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.enums import Role
from app.models.user.user import User
from app.models.user.teacher import Teacher
from app.models.user.student import Student
from app.models.school_class import SchoolClass
from app.models.subject import Subject
from app.models.teacher_subject import TeacherSubject
from app.security import get_password_hash, create_access_token


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def admin_user(db) -> User:
    user = User(
        name="Admin User",
        email="admin@test.com",
        password_hash=get_password_hash("admin123"),
        role=Role.ADMIN,
        date_of_birth=date(1990, 1, 1),
        created_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def admin_token(admin_user) -> str:
    return create_access_token({"sub": str(admin_user.id), "role": admin_user.role.value})


@pytest.fixture
def teacher_user(db) -> User:
    user = User(
        name="Teacher User",
        email="teacher@test.com",
        password_hash=get_password_hash("teacher123"),
        role=Role.TEACHER,
        date_of_birth=date(1985, 5, 15),
        created_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def teacher_record(db, teacher_user) -> Teacher:
    teacher = Teacher(user_id=teacher_user.id)
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher


@pytest.fixture
def teacher_token(teacher_user) -> str:
    return create_access_token({"sub": str(teacher_user.id), "role": teacher_user.role.value})


@pytest.fixture
def student_user(db) -> User:
    user = User(
        name="Student User",
        email="student@test.com",
        password_hash=get_password_hash("student123"),
        role=Role.STUDENT,
        date_of_birth=date(2005, 3, 20),
        created_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def student_token(student_user) -> str:
    return create_access_token({"sub": str(student_user.id), "role": student_user.role.value})


@pytest.fixture
def school_class(db, teacher_record) -> SchoolClass:
    sc = SchoolClass(
        grade_level=10,
        class_group="A",
        teacher_id=teacher_record.id,
        created_at=datetime.now(timezone.utc),
    )
    db.add(sc)
    db.commit()
    db.refresh(sc)
    return sc


@pytest.fixture
def student_record(db, student_user, school_class) -> Student:
    student = Student(user_id=student_user.id, class_id=school_class.id)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@pytest.fixture
def subject(db) -> Subject:
    subj = Subject(name="Mathematics", created_at=datetime.now(timezone.utc))
    db.add(subj)
    db.commit()
    db.refresh(subj)
    return subj


@pytest.fixture
def teacher_subject(db, teacher_record, subject) -> TeacherSubject:
    ts = TeacherSubject(teacher_id=teacher_record.id, subject_id=subject.id)
    db.add(ts)
    db.commit()
    return ts
