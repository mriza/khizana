"""Unit tests untuk khizana.sync.zotero_api."""

import httpx
import pytest

from khizana.core.state import READ_ONLY, READ_WRITE, AppState
from khizana.sync.zotero_api import ZoteroApiClient


def _state(mode):
    s = AppState()
    s.force_mode(mode)
    return s


def test_read_only_blocks_sync():
    client = ZoteroApiClient(_state(READ_ONLY), user_id="123")
    with pytest.raises(PermissionError):
        client.delta_sync("42")


def test_read_only_blocks_sync_metadata():
    client = ZoteroApiClient(_state(READ_ONLY), user_id="123")
    with pytest.raises(PermissionError):
        client.sync_metadata()


def test_delta_sync_parses_response():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("If-Modified-Since-Version") == "42"
        return httpx.Response(
            200,
            json=[{"key": "ABC123"}],
            headers={"Last-Modified-Version": "43"},
        )

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = ZoteroApiClient(_state(READ_WRITE), user_id="123", http_client=http_client)
    result = client.delta_sync("42")
    assert result["version"] == "43"
    assert result["since_version"] == "42"
    assert result["items"] == [{"key": "ABC123"}]
    assert result["up_to_date"] is False
    http_client.close()


def test_delta_sync_up_to_date():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=[], headers={"Last-Modified-Version": "42"})

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = ZoteroApiClient(_state(READ_WRITE), user_id="123", http_client=http_client)
    result = client.delta_sync("42")
    assert result["up_to_date"] is True
    http_client.close()
