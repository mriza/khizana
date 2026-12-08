"""Unit tests untuk khizana.sync.sync_orchestrator."""

import pytest

from khizana.core.events import EventBus
from khizana.core.hooks import HookDispatcher
from khizana.core.state import AppState, READ_ONLY, READ_WRITE
from khizana.sync.sync_orchestrator import SyncOrchestrator


def _state(mode):
    s = AppState()
    s.force_mode(mode)
    return s


class _FakeZotero:
    def __init__(self):
        self.calls = 0

    def delta_sync(self, since_version="0"):
        self.calls += 1
        return {"items": [{"key": "ABC123"}], "version": "1", "since_version": since_version, "up_to_date": False}


class _FakeByoc:
    def __init__(self):
        self.calls = 0

    def backup_sqlite(self, remote, source):
        self.calls += 1
        return {"remote_path": f"{remote}/zotero.sqlite.zst", "sha256": "x", "compressed_size": 1}


def test_read_only_blocks_full_sync():
    orch = SyncOrchestrator(_state(READ_ONLY), zotero_client=_FakeZotero())
    with pytest.raises(PermissionError):
        orch.full_sync()


def test_full_sync_zotero_and_hooks():
    bus = EventBus()
    received = []
    bus.subscribe("on_item_added", received.append)
    hooks = HookDispatcher(bus)
    zotero = _FakeZotero()
    orch = SyncOrchestrator(_state(READ_WRITE), zotero_client=zotero, hooks=hooks)
    result = orch.full_sync(since_version="0")
    assert zotero.calls == 1
    assert result["zotero"]["version"] == "1"
    assert received == [{"key": "ABC123"}]
    assert orch.is_syncing() is False


def test_full_sync_byoc(tmp_path):
    src = tmp_path / "zotero.sqlite"
    src.write_bytes(b"data")
    byoc = _FakeByoc()
    orch = SyncOrchestrator(_state(READ_WRITE), byoc_sync=byoc)
    result = orch.full_sync(remote="gdrive:khizana", sqlite_path=src)
    assert byoc.calls == 1
    assert result["byoc"]["remote_path"].endswith("zotero.sqlite.zst")
    assert orch.is_syncing() is False


def test_full_sync_no_providers():
    orch = SyncOrchestrator(_state(READ_WRITE))
    assert orch.full_sync() == {}
