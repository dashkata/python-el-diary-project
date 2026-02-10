from datetime import datetime, timezone, date
from uuid import uuid4

from app.models.absence import Absence


def test_create_absence(client, db, teacher_record, teacher_token, student_record, subject):
    response = client.post(
        "/absences/",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={
            "student_id": str(student_record.id),
            "subject_id": str(subject.id),
            "date": "2024-01-15",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["date"] == "2024-01-15"


def test_create_absence_not_teacher(client, student_token):
    response = client.post(
        "/absences/",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "student_id": str(uuid4()),
            "subject_id": str(uuid4()),
            "date": "2024-01-15",
        },
    )
    assert response.status_code == 403


def test_get_absences(client, admin_token):
    response = client.get(
        "/absences/",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_my_absences(client, db, student_record, student_token, subject, teacher_record):
    absence = Absence(
        student_id=student_record.id,
        subject_id=subject.id,
        teacher_id=teacher_record.id,
        date=date(2024, 1, 20),
        created_at=datetime.now(timezone.utc),
    )
    db.add(absence)
    db.commit()

    response = client.get(
        "/absences/my",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_update_absence(client, db, teacher_record, teacher_token, student_record, subject):
    absence = Absence(
        student_id=student_record.id,
        subject_id=subject.id,
        teacher_id=teacher_record.id,
        date=date(2024, 1, 10),
        created_at=datetime.now(timezone.utc),
    )
    db.add(absence)
    db.commit()

    response = client.patch(
        f"/absences/{absence.id}",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={"date": "2024-01-11"},
    )
    assert response.status_code == 200
    assert response.json()["date"] == "2024-01-11"


def test_delete_absence(client, db, teacher_record, teacher_token, student_record, subject):
    absence = Absence(
        student_id=student_record.id,
        subject_id=subject.id,
        teacher_id=teacher_record.id,
        date=date(2024, 2, 1),
        created_at=datetime.now(timezone.utc),
    )
    db.add(absence)
    db.commit()

    response = client.delete(
        f"/absences/{absence.id}",
        headers={"Authorization": f"Bearer {teacher_token}"},
    )
    assert response.status_code == 200
    assert "deleted" in response.json()["message"]
