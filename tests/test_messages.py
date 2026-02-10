from datetime import datetime, timezone, date
from app.models.user.user import User
from app.enums import Role
from app.security import get_password_hash


def test_send_message(client, db, admin_user, admin_token):
    receiver = User(
        name="Receiver",
        email="receiver@test.com",
        password_hash=get_password_hash("pass123"),
        role=Role.PARENT,
        date_of_birth=date(1980, 1, 1),
        created_at=datetime.now(timezone.utc),
    )
    db.add(receiver)
    db.commit()

    response = client.post(
        "/messages/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "receiver_id": str(receiver.id),
            "message": "Hello, this is a test message!",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Hello, this is a test message!"


def test_get_inbox(client, admin_token):
    response = client.get(
        "/messages/inbox",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_sent_messages(client, admin_token):
    response = client.get(
        "/messages/sent",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)
