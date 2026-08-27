from fastapi.testclient import TestClient

from app.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_empty_article_list():
    with TestClient(app) as client:
        response = client.get("/api/articles")
    assert response.status_code == 200
    assert "items" in response.json()


def test_rejects_unknown_sort():
    with TestClient(app) as client:
        response = client.get("/api/articles?sort=drop_table")
    assert response.status_code == 422


def test_research_run_times_are_explicit_utc():
    with TestClient(app) as client:
        items = client.get("/api/research-runs").json()["items"]
    if items:
        assert items[0]["started_at"].endswith("+00:00")
