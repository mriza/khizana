"""Unit tests untuk khizana.ingest.connector_server."""

from fastapi.testclient import TestClient

from khizana.core.events import EventBus
from khizana.core.hooks import HookDispatcher
from khizana.core.state import AppState, READ_ONLY, READ_WRITE
from khizana.ingest.connector_server import ConnectorServer


def _make(mode, hooks=None):
    state = AppState()
    state.force_mode(mode)
    server = ConnectorServer(state, hooks=hooks)
    return TestClient(server.app), server


def test_ping():
    client, _ = _make(READ_WRITE)
    resp = client.get("/connector/ping")
    assert resp.status_code == 200
    assert resp.json()["khizana"] is True


def test_save_items_ok():
    bus = EventBus()
    received: list[dict] = []
    bus.subscribe("on_item_added", received.append)
    client, server = _make(READ_WRITE, hooks=HookDispatcher(bus))
    resp = client.post("/connector/saveItems", json={"items": [{"key": "ABC123", "title": "T"}]})
    assert resp.status_code == 200
    assert resp.json()["saved"] == 1
    assert server.received_items[0]["key"] == "ABC123"
    assert received and received[0]["key"] == "ABC123"


def test_save_items_blocked_read_only():
    client, server = _make(READ_ONLY)
    resp = client.post("/connector/saveItems", json={"items": [{"key": "ABC123"}]})
    assert resp.status_code == 403
    assert server.received_items == []


def test_save_items_list_payload():
    client, _ = _make(READ_WRITE)
    resp = client.post("/connector/saveItems", json=[{"key": "A"}, {"key": "B"}])
    assert resp.json()["saved"] == 2


def test_save_items_empty():
    client, _ = _make(READ_WRITE)
    resp = client.post("/connector/saveItems", json={"items": []})
    assert resp.json()["saved"] == 0


class _FakeRepo:
    def __init__(self):
        self.written = []

    def write_item(self, item):
        self.written.append(item)


def test_save_items_persists_via_repo():
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = _FakeRepo()
    server = ConnectorServer(state, repo=repo)
    client = TestClient(server.app)
    resp = client.post(
        "/connector/saveItems",
        json={"items": [{"key": "ABC123", "title": "Dari Connector", "itemType": "book"}]},
    )
    assert resp.status_code == 200
    assert resp.json()["saved"] == 1
    assert len(repo.written) == 1
    assert repo.written[0].key == "ABC123"
    assert repo.written[0].title == "Dari Connector"
