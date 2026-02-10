from datetime import datetime, timezone, date
from uuid import uuid4

from app.models.grade import Grade
from app.models.absence import Absence


def test_student_average(client, db, admin_token, student_record, subject):
    for value in [4.0, 5.0, 6.0]:
        grade = Grade(
            student_id=student_record.id,
            subject_id=subject.id,
            teacher_id=uuid4(),
            value=value,
            created_at=datetime.now(timezone.utc),
        )
        db.add(grade)
    db.commit()

    response = client.get(
        f"/statistics/student/{student_record.id}/average",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["average"] == 5.0


def test_class_average(client, db, admin_token, school_class):
    response = client.get(
        f"/statistics/class/{school_class.id}/average",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_top_students(client, db, admin_token, subject, student_record):
    grade = Grade(
        student_id=student_record.id,
        subject_id=subject.id,
        teacher_id=uuid4(),
        value=5.5,
        created_at=datetime.now(timezone.utc),
    )
    db.add(grade)
    db.commit()

    response = client.get(
        f"/statistics/subject/{subject.id}/top-students?limit=5",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_absences_by_month(client, db, admin_token, student_record, subject):
    for month in [1, 1, 2, 3]:
        absence = Absence(
            student_id=student_record.id,
            subject_id=subject.id,
            teacher_id=uuid4(),
            date=date(2024, month, 15),
            created_at=datetime.now(timezone.utc),
        )
        db.add(absence)
    db.commit()

    response = client.get(
        f"/statistics/student/{student_record.id}/absences-by-month",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
