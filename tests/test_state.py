"""Unit tests untuk khizana.core.state.AppState."""

from khizana.core.state import READ_ONLY, READ_WRITE, AppState


class _FakeProc:
    def __init__(self, name: str) -> None:
        self.info = {"name": name}


def test_defaults_to_read_write_when_no_zotero(monkeypatch):
    monkeypatch.setattr(
        "khizana.core.state.psutil.process_iter", lambda *a, **k: []
    )
    state = AppState()
    state.refresh()
    assert state.mode == READ_WRITE
    assert state.is_read_only() is False


def test_detects_zotero_and_switches_to_read_only(monkeypatch):
    monkeypatch.setattr(
        "khizana.core.state.psutil.process_iter",
        lambda *a, **k: [_FakeProc("zotero")],
    )
    state = AppState()
    state.refresh()
    assert state.mode == READ_ONLY
    assert state.is_read_only() is True


def test_force_mode_changes_mode():
    state = AppState()
    state.force_mode(READ_ONLY)
    assert state.mode == READ_ONLY
    state.force_mode(READ_WRITE)
    assert state.mode == READ_WRITE


def test_snapshot_flag_starts_false():
    state = AppState()
    assert state.snapshot_taken_this_session() is False


def test_mark_snapshot_taken():
    state = AppState()
    state.mark_snapshot_taken()
    assert state.snapshot_taken_this_session() is True


def test_stop_monitoring_after_start():
    state = AppState(interval=1)
    state.start_monitoring()
    assert state._monitor_thread is not None
    state.stop_monitoring()
    assert state._monitor_thread is None
