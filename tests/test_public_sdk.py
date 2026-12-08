"""Unit tests untuk khizana.scripting.public_sdk."""

from khizana.core.models import Item
from khizana.core.state import AppState, READ_WRITE
from khizana.scripting.public_sdk import KhzSdk


class _FakeRepo:
    def get_items(self):
        return [Item(item_id=1, key="ABC123", title="Contoh")]


class _FakeQuery:
    def search(self, query, limit=10):
        return [{"item_key": "ABC123", "title": "Contoh"}]


def _sdk():
    state = AppState()
    state.force_mode(READ_WRITE)
    return KhzSdk(app_state=state, repo=_FakeRepo(), query_service=_FakeQuery())


def test_ping():
    result = _sdk().ping()
    assert result["khizana"] is True
    assert result["mode"] == "READ_WRITE"


def test_search_delegates():
    assert _sdk().search("contoh")[0]["item_key"] == "ABC123"


def test_list_items():
    items = _sdk().list_items()
    assert len(items) == 1
    assert items[0]["key"] == "ABC123"


def test_get_item_found_and_missing():
    sdk = _sdk()
    assert sdk.get_item("ABC123") is not None
    assert sdk.get_item("TIDAKADA") is None


def test_sdk_without_services():
    sdk = KhzSdk()
    assert sdk.search("x") == []
    assert sdk.list_items() == []
    assert sdk.mode() is None
