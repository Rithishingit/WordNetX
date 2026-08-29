from fastapi.testclient import TestClient

from wordnetx.api.app import app
from wordnetx.core import workspace


def test_health_endpoint(monkeypatch, tmp_path):
    monkeypatch.setattr(workspace, "WORKSPACE_DB", tmp_path / "workspace.sqlite3")
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["name"] == "WordNetX"
    assert payload["wordnet"]["lexicon"] == "oewn:2025"


def test_workspace_note_api(monkeypatch, tmp_path):
    monkeypatch.setattr(workspace, "WORKSPACE_DB", tmp_path / "workspace.sqlite3")
    with TestClient(app) as client:
        response = client.post(
            "/api/workspace/notes",
            json={"title": "Test", "body": "Real workspace data."},
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Test"
