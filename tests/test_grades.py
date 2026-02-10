from datetime import datetime, timezone
from uuid import uuid4

from app.models.grade import Grade


def test_create_grade(client, db, teacher_record, teacher_token, student_record, subject, teacher_subject):
    response = client.post(
        "/grades/",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={
            "student_id": str(student_record.id),
            "subject_id": str(subject.id),
            "value": 5.5,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["value"] == 5.5


def test_create_grade_not_teacher(client, student_token):
    response = client.post(
        "/grades/",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "student_id": str(uuid4()),
            "subject_id": str(uuid4()),
            "value": 5.0,
        },
    )
    assert response.status_code == 403


def test_get_grades(client, admin_token):
    response = client.get(
        "/grades/",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_my_grades(client, db, student_record, student_token, subject, teacher_record):
    grade = Grade(
        student_id=student_record.id,
        subject_id=subject.id,
        teacher_id=teacher_record.id,
        value=4.5,
        created_at=datetime.now(timezone.utc),
    )
    db.add(grade)
    db.commit()

    response = client.get(
        "/grades/my",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["value"] == 4.5


def test_update_grade(client, db, teacher_record, teacher_token, subject, student_record):
    grade = Grade(
        student_id=student_record.id,
        subject_id=subject.id,
        teacher_id=teacher_record.id,
        value=3.0,
        created_at=datetime.now(timezone.utc),
    )
    db.add(grade)
    db.commit()

    response = client.patch(
        f"/grades/{grade.id}",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={"value": 4.0},
    )
    assert response.status_code == 200
    assert response.json()["value"] == 4.0


def test_delete_grade(client, db, teacher_record, teacher_token):
    grade = Grade(
        student_id=uuid4(),
        subject_id=uuid4(),
        teacher_id=teacher_record.id,
        value=2.0,
        created_at=datetime.now(timezone.utc),
    )
    db.add(grade)
    db.commit()

    response = client.delete(
        f"/grades/{grade.id}",
        headers={"Authorization": f"Bearer {teacher_token}"},
    )
    assert response.status_code == 200
    assert "deleted" in response.json()["message"]
