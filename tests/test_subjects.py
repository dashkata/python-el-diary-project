def test_create_subject(client, admin_token):
    response = client.post(
        "/subjects/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Biology"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Biology"


def test_get_subjects(client, admin_token):
    client.post(
        "/subjects/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Geography"},
    )
    response = client.get(
        "/subjects/",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert len(response.json()) >= 1
