from app.enums import Role


def test_register_student(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test Student",
            "email": "newstudent@test.com",
            "password": "password123",
            "role": "student",
            "date_of_birth": "2005-01-15",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "newstudent@test.com"
    assert data["name"] == "Test Student"


def test_register_parent(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test Parent",
            "email": "newparent@test.com",
            "password": "password123",
            "role": "parent",
            "date_of_birth": "1980-06-20",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "parent"


def test_register_teacher_fails(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test Teacher",
            "email": "teacher@test.com",
            "password": "password123",
            "role": "teacher",
            "date_of_birth": "1985-03-10",
        },
    )
    assert response.status_code == 400
    assert "student or parent" in response.json()["detail"]


def test_register_duplicate_email(client):
    client.post(
        "/auth/register",
        json={
            "name": "First User",
            "email": "duplicate@test.com",
            "password": "password123",
            "role": "student",
            "date_of_birth": "2005-01-15",
        },
    )
    response = client.post(
        "/auth/register",
        json={
            "name": "Second User",
            "email": "duplicate@test.com",
            "password": "password456",
            "role": "student",
            "date_of_birth": "2005-02-20",
        },
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "name": "Login Test",
            "email": "login@test.com",
            "password": "mypassword",
            "role": "student",
            "date_of_birth": "2005-01-15",
        },
    )
    response = client.post(
        "/auth/login",
        json={"email": "login@test.com", "password": "mypassword"},
    )
    assert response.status_code == 200
    assert "token" in response.json()


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "name": "Login Test",
            "email": "wrongpass@test.com",
            "password": "correctpassword",
            "role": "student",
            "date_of_birth": "2005-01-15",
        },
    )
    response = client.post(
        "/auth/login",
        json={"email": "wrongpass@test.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post(
        "/auth/login",
        json={"email": "nouser@test.com", "password": "password"},
    )
    assert response.status_code == 401


def test_get_me(client, admin_user, admin_token):
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Admin User"
    assert data["role"] == "admin"
