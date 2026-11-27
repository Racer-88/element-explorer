import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.main import app


@pytest.fixture
def client():
    # Each test gets a fresh in-memory SQLite database, not the real database.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    def test_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def iron():
    return {"atomic_number": 26, "name": "Iron", "symbol": "Fe", "atomic_mass": 55.845,
            "category": "Transition metal", "state": "Solid", "notes": "Test notes"}


@pytest.fixture
def saved_element(client, iron):
    response = client.post("/api/elements", json=iron)
    assert response.status_code == 201
    return response.json()


def test_create(client, iron):
    response = client.post("/api/elements", json=iron)
    assert response.status_code == 201
    element = response.json()
    assert isinstance(element["id"], int)
    assert element == {**iron, "id": element["id"]}
    # Confirm that the new data can actually be retrieved from the database.
    assert client.get(f"/api/elements/{element['id']}").json() == element


def test_read_all(client, saved_element, iron):
    carbon = {**iron, "atomic_number": 6, "name": "Carbon", "symbol": "C", "atomic_mass": 12.011, "category": "Nonmetal"}
    created = client.post("/api/elements", json=carbon).json()
    response = client.get("/api/elements")
    assert response.status_code == 200
    assert response.json() == [created, saved_element]


def test_read_one(client, saved_element):
    response = client.get(f"/api/elements/{saved_element['id']}")
    assert response.status_code == 200
    assert response.json() == saved_element


def test_update(client, saved_element, iron):
    updated = {**iron, "notes": "Iron is used in steel."}
    url = f"/api/elements/{saved_element['id']}"
    response = client.put(url, json=updated)
    assert response.status_code == 200
    assert response.json() == {**updated, "id": saved_element["id"]}
    assert client.get(url).json() == response.json()


def test_delete(client, saved_element):
    url = f"/api/elements/{saved_element['id']}"
    response = client.delete(url)
    assert response.status_code == 204
    assert response.content == b""
    missing = client.get(url)
    assert missing.status_code == 404
    assert missing.json() == {"detail": "Element not found."}
    assert client.get("/api/elements").json() == []


def test_duplicate(client, saved_element, iron):
    response = client.post("/api/elements", json=iron)
    assert response.status_code == 409
    assert client.get("/api/elements").json() == [saved_element]


def test_invalid_data(client, iron):
    response = client.post("/api/elements", json={**iron, "atomic_number": 0})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "atomic_number"]
    assert client.get("/api/elements").json() == []


def test_search(client, saved_element):
    response = client.get("/api/elements", params={"search": "fe"})
    assert response.status_code == 200
    assert response.json() == [saved_element]
    assert client.get("/api/elements", params={"search": "missing"}).json() == []


def test_update_missing(client, iron):
    response = client.put("/api/elements/999", json=iron)
    assert response.status_code == 404
    assert response.json() == {"detail": "Element not found."}


def test_update_conflict(client, saved_element, iron):
    other = {**iron, "atomic_number": 6, "symbol": "C", "name": "Carbon"}
    created = client.post("/api/elements", json=other).json()
    response = client.put(f"/api/elements/{created['id']}", json=iron)
    assert response.status_code == 409
    assert client.get(f"/api/elements/{created['id']}").json() == created
