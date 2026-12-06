import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db.database import Base, get_db
from main import app


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-only-secret-that-is-long-enough")
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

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
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def register_and_login(client, email):
    response = client.post("/api/auth/register", json={
        "email": email,
        "full_name": "Test Customer",
        "password": "secure-test-password-123",
    })
    assert response.status_code == 201
    response = client.post("/api/auth/login", json={
        "email": email,
        "password": "secure-test-password-123",
    })
    assert response.status_code == 200
    return response.json()["access_token"]


def test_authentication_and_customer_cart_isolation(client):
    token_a = register_and_login(client, "customer-a@example.com")
    token_b = register_and_login(client, "customer-b@example.com")

    add = client.post(
        "/api/cart/items",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"product_name": "Keyboard", "unit_price": 2500, "quantity": 2},
    )
    assert add.status_code == 201
    assert add.json()["subtotal"] == 5000

    cart_a = client.get("/api/cart", headers={"Authorization": f"Bearer {token_a}"})
    cart_b = client.get("/api/cart", headers={"Authorization": f"Bearer {token_b}"})
    assert len(cart_a.json()["items"]) == 1
    assert cart_b.json()["items"] == []


def test_cart_requires_authentication(client):
    response = client.get("/api/cart")
    assert response.status_code == 401


def test_duplicate_registration_is_rejected(client):
    register_and_login(client, "same@example.com")
    response = client.post("/api/auth/register", json={
        "email": "same@example.com",
        "full_name": "Another Customer",
        "password": "secure-test-password-123",
    })
    assert response.status_code == 409
