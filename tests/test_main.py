from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Online Banking API is running"
    }


def test_customer_dashboard_requires_user():
    response = client.get("/customer/dashboard")

    assert response.status_code == 422


def test_admin_applications_requires_user():
    response = client.get("/admin/applications")

    assert response.status_code == 422


def test_customer_notifications_requires_user():
    response = client.get("/customer/notifications")

    assert response.status_code == 422


def test_customer_transactions_requires_user():
    response = client.get("/customer/transactions")

    assert response.status_code == 422


def test_customer_beneficiaries_requires_user():
    response = client.get("/customer/beneficiaries")

    assert response.status_code == 422


def test_customer_application_status_requires_user():
    response = client.get("/customer/applications/status")

    assert response.status_code == 422


def test_customer_submit_application_requires_user():
    response = client.post(
        "/customer/applications",
        json={}
    )

    assert response.status_code == 422


def test_admin_customers_requires_user():
    response = client.get("/admin/customers")

    assert response.status_code == 422


def test_customer_dashboard_invalid_user():
    response = client.get(
        "/customer/dashboard",
        params={"user_id": 99999}
    )

    assert response.status_code == 401


def test_admin_applications_invalid_user():
    response = client.get(
        "/admin/applications",
        params={"user_id": 99999}
    )

    assert response.status_code == 401