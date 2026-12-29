from tests.conftest import auth_header, create_business_user


def test_register_and_login(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "new@example.com",
            "password": "Password123!",
            "full_name": "New Owner",
            "business_name": "New Store",
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["business_name"] == "New Store"

    login = client.post("/api/auth/login", json={"email": "new@example.com", "password": "Password123!"})
    assert login.status_code == 200


def test_login_rejects_bad_password(client, db_session):
    create_business_user(db_session, "shop@example.com", "Test Shop")
    response = client.post("/api/auth/login", json={"email": "shop@example.com", "password": "wrong-password"})
    assert response.status_code == 401


def test_business_data_isolation(client, db_session):
    create_business_user(db_session, "one@example.com", "Shop One")
    create_business_user(db_session, "two@example.com", "Shop Two")
    headers_one = auth_header(client, "one@example.com")
    headers_two = auth_header(client, "two@example.com")

    created = client.post(
        "/api/customers",
        headers=headers_one,
        json={"name": "Secret Customer", "phone": "111"},
    )
    assert created.status_code == 200
    customer_id = created.json()["id"]

    listed_two = client.get("/api/customers", headers=headers_two)
    assert listed_two.status_code == 200
    assert listed_two.json() == []

    stolen = client.get(f"/api/customers/{customer_id}", headers=headers_two)
    assert stolen.status_code == 404
