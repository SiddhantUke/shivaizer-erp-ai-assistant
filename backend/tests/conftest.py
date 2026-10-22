import pytest
from fastapi.testclient import TestClient

from app.main import app

PASSWORDS = {
    "admin_a": "AdminA@123",
    "sales_a": "SalesA@123",
    "purchase_a": "PurchaseA@123",
    "manager_a": "ManagerA@123",
    "admin_b": "AdminB@123",
    "sales_b": "SalesB@123",
}


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def login(client, username):
    response = client.post(
        "/auth/login",
        data={"username": username, "password": PASSWORDS[username]},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": "Bearer " + response.json()["access_token"]}


@pytest.fixture(scope="session")
def admin_a(client):
    return login(client, "admin_a")


@pytest.fixture(scope="session")
def sales_a(client):
    return login(client, "sales_a")


@pytest.fixture(scope="session")
def purchase_a(client):
    return login(client, "purchase_a")


@pytest.fixture(scope="session")
def admin_b(client):
    return login(client, "admin_b")


@pytest.fixture(scope="session")
def sales_b(client):
    return login(client, "sales_b")
