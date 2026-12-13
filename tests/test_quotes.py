
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app import models


# Create a temporary testing database
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Prepare a fresh database for each test
@pytest.fixture
def client():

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


# Test 1: Create quotation
def test_create_quote(client):

    response = client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": 12000,
            "description": "Business website"
        }
    )

    assert response.status_code == 200
    assert response.json()["version_number"] == 1
    assert response.json()["amount"] == 12000


# Test 2: Retrieve all quotations
def test_get_all_quotes(client):

    client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": 12000
        }
    )

    response = client.get("/api/quotes/")

    assert response.status_code == 200
    assert len(response.json()) == 1


# Test 3: Retrieve one quotation
def test_get_single_quote(client):

    client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": 12000
        }
    )

    response = client.get("/api/quotes/1")

    assert response.status_code == 200
    assert response.json()["customer_name"] == "Rahul"


# Test 4: Revise quotation
def test_revise_quote(client):

    client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": 12000
        }
    )

    response = client.post(
        "/api/quotes/1/revise",
        json={
            "amount": 15000,
            "description": "Updated website"
        }
    )

    assert response.status_code == 200
    assert response.json()["version_number"] == 2
    assert response.json()["amount"] == 15000


# Test 5: Accept quotation version
def test_accept_quote(client):

    client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": 12000
        }
    )

    response = client.post(
        "/api/quotes/1/versions/1/accept"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Accepted"
    assert response.json()["accepted_at"] is not None


# Test 6: Preserve accepted version
def test_preserve_accepted_version(client):

    client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": 12000
        }
    )

    client.post("/api/quotes/1/versions/1/accept")

    client.post(
        "/api/quotes/1/revise",
        json={
            "amount": 18000,
            "description": "New features"
        }
    )

    response = client.get(
        "/api/quotes/1/versions"
    )

    versions = response.json()

    assert len(versions) == 2
    assert versions[0]["amount"] == 12000
    assert versions[0]["status"] == "Accepted"
    assert versions[1]["amount"] == 18000
    assert versions[1]["status"] == "Draft"


# Test 7: Reject invalid amount
def test_invalid_amount(client):

    response = client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": -100
        }
    )

    assert response.status_code == 422


# Test 8: Handle missing quotation
def test_quote_not_found(client):

    response = client.get("/api/quotes/999")

    assert response.status_code == 404


# Test 9: Prevent modification of accepted version
def test_protect_accepted_version(client):

    client.post(
        "/api/quotes/",
        json={
            "customer_name": "Rahul",
            "service": "Website Development",
            "amount": 12000
        }
    )

    client.post("/api/quotes/1/versions/1/accept")

    db = TestingSessionLocal()

    try:
        version = db.query(models.QuoteVersion).filter(
            models.QuoteVersion.id == 1
        ).first()

        version.amount = 20000

        with pytest.raises(ValueError):
            db.commit()

        db.rollback()

    finally:
        db.close()
