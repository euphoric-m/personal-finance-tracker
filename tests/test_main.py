
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


@pytest.fixture
def client():
    # Create a temporary in-memory SQLite database
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Personal Finance Tracker!"
    }


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_summary(client):
    response = client.get("/summary")

    assert response.status_code == 200

    data = response.json()

    assert "total_income" in data
    assert "total_expenses" in data
    assert "balance" in data


def test_create_transaction(client):
    response = client.post(
        "/transactions",
        json={
            "title": "Test Salary",
            "amount": 3000.00,
            "transaction_type": "income",
            "category": "Salary",
            "description": "Testing transaction creation"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Test Salary"
    assert float(data["amount"]) == 3000.00
    assert data["transaction_type"] == "income"


def test_update_transaction(client):
    # First, create a transaction
    create_response = client.post(
        "/transactions",
        json={
            "title": "Old Salary",
            "amount": 2000.00,
            "transaction_type": "income",
            "category": "Salary"
        }
    )

    transaction_id = create_response.json()["id"]

    # Now update it
    update_response = client.put(
        f"/transactions/{transaction_id}",
        json={
            "title": "Updated Salary",
            "amount": 3500.00,
            "transaction_type": "income",
            "category": "Salary",
            "description": "Updated monthly salary"
        }
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Updated Salary"
    assert float(update_response.json()["amount"]) == 3500.00


def test_delete_transaction(client):
    # First, create a transaction
    create_response = client.post(
        "/transactions",
        json={
            "title": "Temporary Expense",
            "amount": 100.00,
            "transaction_type": "expense",
            "category": "Food"
        }
    )

    transaction_id = create_response.json()["id"]

    # Delete it
    delete_response = client.delete(
        f"/transactions/{transaction_id}"
    )

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == (
        "Transaction deleted successfully"
    )

    # Confirm it no longer exists
    get_response = client.get(
        f"/transactions/{transaction_id}"
    )

    assert get_response.status_code == 404
