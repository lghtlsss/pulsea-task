from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from app import crud
from app.database import Base, get_db
from app.main import app
from app.models import Membership, Visit


@pytest.fixture
def db_session_factory(tmp_path):
    database_path = tmp_path / "test.db"
    test_engine = create_engine(
        URL.create("sqlite", database=str(database_path)),
        connect_args={"check_same_thread": False},
    )
    session_factory = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )
    Base.metadata.create_all(bind=test_engine)

    with session_factory() as db:
        crud.initialize_plans(db)

    yield session_factory
    test_engine.dispose()


@pytest.fixture
def api_client(db_session_factory):
    def override_get_db():
        with db_session_factory() as db:
            yield db

    original_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    try:
        yield client
    finally:
        client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)


def register_client(api_client: TestClient) -> dict:
    response = api_client.post(
        "/clients",
        json={"name": "Иван Петров", "phone": "+79991234567"},
    )
    assert response.status_code == 201
    return response.json()


def test_duplicate_phone_returns_conflict(api_client: TestClient):
    payload = {"name": "Иван Петров", "phone": "+79991234567"}

    first_response = api_client.post("/clients", json=payload)
    second_response = api_client.post(
        "/clients",
        json={"name": "Другой клиент", "phone": payload["phone"]},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_visit_decrements_limited_membership_and_rejects_when_empty(
    api_client: TestClient,
):
    client = register_client(api_client)
    membership_response = api_client.post(
        f"/clients/{client['id']}/memberships",
        json={"plan_id": 1},
    )
    assert membership_response.status_code == 201

    first_visit = api_client.post(f"/clients/{client['id']}/visits")
    second_visit = api_client.post(f"/clients/{client['id']}/visits")

    assert first_visit.status_code == 201
    assert first_visit.json()["remaining_visits"] == 0
    assert second_visit.status_code == 400
    assert second_visit.json()["detail"] == "Нет активного абонемента"


def test_unlimited_membership_does_not_decrement_visits(api_client: TestClient):
    client = register_client(api_client)
    membership_response = api_client.post(
        f"/clients/{client['id']}/memberships",
        json={"plan_id": 3},
    )
    assert membership_response.status_code == 201

    first_visit = api_client.post(f"/clients/{client['id']}/visits")
    second_visit = api_client.post(f"/clients/{client['id']}/visits")

    assert first_visit.status_code == 201
    assert first_visit.json()["remaining_visits"] is None
    assert second_visit.status_code == 201
    assert second_visit.json()["remaining_visits"] is None


def test_cannot_buy_second_active_membership(api_client: TestClient):
    client = register_client(api_client)

    first_response = api_client.post(
        f"/clients/{client['id']}/memberships",
        json={"plan_id": 1},
    )
    second_response = api_client.post(
        f"/clients/{client['id']}/memberships",
        json={"plan_id": 2},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_expired_membership_is_not_active(api_client: TestClient, db_session_factory):
    client = register_client(api_client)

    with db_session_factory() as db:
        db.add(
            Membership(
                client_id=client["id"],
                plan_id=1,
                start_date=date.today() - timedelta(days=8),
                end_date=date.today(),
                remaining_visits=1,
            )
        )
        db.commit()

    client_response = api_client.get(f"/clients/{client['id']}")
    visit_response = api_client.post(f"/clients/{client['id']}/visits")

    assert client_response.status_code == 200
    assert client_response.json()["active_membership"] is None
    assert visit_response.status_code == 400


def test_visit_history_is_newest_first(api_client: TestClient, db_session_factory):
    client = register_client(api_client)
    membership_response = api_client.post(
        f"/clients/{client['id']}/memberships",
        json={"plan_id": 2},
    )
    assert membership_response.status_code == 201
    membership_id = membership_response.json()["id"]

    with db_session_factory() as db:
        db.add_all(
            [
                Visit(
                    client_id=client["id"],
                    membership_id=membership_id,
                    visited_at=datetime(2026, 1, 1, 10, 0),
                ),
                Visit(
                    client_id=client["id"],
                    membership_id=membership_id,
                    visited_at=datetime(2026, 1, 2, 10, 0),
                ),
            ]
        )
        db.commit()

    response = api_client.get(f"/clients/{client['id']}/visits")

    assert response.status_code == 200
    visits = response.json()
    assert len(visits) == 2
    assert visits[0]["visited_at"] > visits[1]["visited_at"]


def test_invalid_client_payload_returns_validation_error(api_client: TestClient):
    response = api_client.post(
        "/clients",
        json={"name": "Иван", "phone": "not-a-phone"},
    )

    assert response.status_code == 422
