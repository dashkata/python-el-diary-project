from datetime import datetime, timezone
from uuid import uuid4

from app.models.homework import Homework


def test_create_homework(client, db, teacher_record, teacher_token, subject):
    response = client.post(
        "/homework/",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={
            "title": "Read Chapter 5",
            "description": "Read and summarize",
            "subject_id": str(subject.id),
            "due_date": "2024-02-01T23:59:00",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Read Chapter 5"


def test_create_homework_not_teacher(client, student_token):
    response = client.post(
        "/homework/",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "title": "Test",
            "subject_id": str(uuid4()),
            "due_date": "2024-02-01T23:59:00",
        },
    )
    assert response.status_code == 403


def test_get_homework(client, admin_token):
    response = client.get(
        "/homework/",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_submit_homework(client, db, student_record, student_token, subject, teacher_record):
    homework = Homework(
        title="Draw something",
        description="Be creative",
        subject_id=subject.id,
        teacher_id=teacher_record.id,
        due_date=datetime(2024, 3, 1, 23, 59),
        created_at=datetime.now(timezone.utc),
    )
    db.add(homework)
    db.commit()

    response = client.post(
        "/homework/submission",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "homework_id": str(homework.id),
            "file_path": "/uploads/my_drawing.png",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["file_path"] == "/uploads/my_drawing.png"


def test_get_submissions(client, db, teacher_token, subject, teacher_record):
    homework = Homework(
        title="Test HW",
        subject_id=subject.id,
        teacher_id=teacher_record.id,
        due_date=datetime(2024, 3, 15, 23, 59),
        created_at=datetime.now(timezone.utc),
    )
    db.add(homework)
    db.commit()

    response = client.get(
        f"/homework/{homework.id}/submission/",
        headers={"Authorization": f"Bearer {teacher_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)
