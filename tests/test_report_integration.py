"""Integration: report endpoint, database changes, JWT, and user isolation."""
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import User
from app.users import get_engine


def _new_user(client):
    name = "report_" + uuid4().hex[:12]
    email = name + "@example.com"
    data = {"username": name, "email": email, "password": "SecureTest#2026"}
    registration = client.post("/register", json=data)
    assert registration.status_code == 201
    login = client.post("/login", json={"email": email, "password": data["password"]})
    assert login.status_code == 200
    token = login.json()["access_token"]
    return registration.json()["user_id"], {"Authorization": "Bearer " + token}


def test_report_endpoint_security_and_database_updates():
    client = TestClient(app)
    created_user_ids = []
    try:
        first_id, first_headers = _new_user(client)
        created_user_ids.append(first_id)
        second_id, second_headers = _new_user(client)
        created_user_ids.append(second_id)

        assert client.get("/reports/summary").status_code == 401
        assert client.get("/reports/summary", headers={"Authorization": "Bearer bad.token"}).status_code == 401

        empty = client.get("/reports/summary", headers=first_headers)
        assert empty.status_code == 200
        assert empty.json()["total_calculations"] == 0

        first_a = client.post("/calculations", headers=first_headers,
                              json={"a": 10, "b": 5, "type": "Add"})
        first_b = client.post("/calculations", headers=first_headers,
                              json={"a": 10, "b": 2, "type": "Divide"})
        other = client.post("/calculations", headers=second_headers,
                            json={"a": 50, "b": 2, "type": "Multiply"})
        assert first_a.status_code == first_b.status_code == other.status_code == 201

        report = client.get("/reports/summary", headers=first_headers).json()
        assert report["total_calculations"] == 2
        assert report["average_result"] == 10
        assert report["operation_counts"]["Add"] == 1
        assert report["operation_counts"]["Divide"] == 1
        assert report["operation_counts"]["Multiply"] == 0

        # Another user's database row never contributes to this report.
        report_other = client.get("/reports/summary", headers=second_headers).json()
        assert report_other["total_calculations"] == 1
        assert report_other["average_result"] == 100

        calc_id = first_a.json()["id"]
        updated = client.put(f"/calculations/{calc_id}", headers=first_headers,
                             json={"a": 10, "b": 10, "type": "Multiply"})
        assert updated.status_code == 200
        changed = client.get("/reports/summary", headers=first_headers).json()
        assert changed["average_result"] == 52.5
        assert changed["operation_counts"]["Add"] == 0
        assert changed["operation_counts"]["Multiply"] == 1

        deleted = client.delete(f"/calculations/{calc_id}", headers=first_headers)
        assert deleted.status_code == 204
        remaining = client.get("/reports/summary", headers=first_headers).json()
        assert remaining["total_calculations"] == 1
        assert remaining["average_result"] == 5
    finally:
        # Remove test users and their calculations, preserving real accounts.
        with Session(get_engine()) as session:
            for user_id in created_user_ids:
                user = session.get(User, user_id)
                if user is not None:
                    session.delete(user)
            session.commit()
