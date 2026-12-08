"""Unit tests untuk khizana.api.research_api."""

from fastapi.testclient import TestClient

from khizana.api.research_api import ResearchApi
from khizana.core.state import READ_ONLY, READ_WRITE, AppState


class _FakeQueryService:
    def search(self, query, limit=10):
        return [{"item_key": "ABC123", "title": "Hasil", "snippet": query, "score": 1.0}]


def _client(mode=READ_WRITE, query_service=None):
    state = AppState()
    state.force_mode(mode)
    api = ResearchApi(state, query_service=query_service)
    return TestClient(api.app), api


def test_research_api_app_creation():
    client, _ = _client()
    assert client is not None


def test_health_endpoint():
    client, _ = _client(READ_WRITE)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "mode": "READ_WRITE"}


def test_health_reflects_read_only():
    client, _ = _client(READ_ONLY)
    assert client.get("/health").json()["mode"] == "READ_ONLY"


def test_search_endpoint_with_service():
    client, _ = _client(query_service=_FakeQueryService())
    resp = client.get("/search", params={"q": "khizana", "limit": 5})
    assert resp.status_code == 200
    data = resp.json()
    assert data["query"] == "khizana"
    assert data["results"][0]["item_key"] == "ABC123"


def test_search_empty_query():
    client, _ = _client(query_service=_FakeQueryService())
    resp = client.get("/search", params={"q": ""})
    assert resp.json()["results"] == []


def test_search_without_service():
    client, _ = _client(query_service=None)
    resp = client.get("/search", params={"q": "khizana"})
    assert resp.json()["results"] == []


def test_events_sse_connects():
    client, _ = _client()
    with client.stream("GET", "/events") as resp:
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers.get("content-type", "")
        first_lines = []
        for line in resp.iter_lines():
            if line:
                first_lines.append(line)
                break
    assert first_lines and "connected" in first_lines[0]
