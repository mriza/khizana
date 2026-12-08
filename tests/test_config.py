"""Unit tests untuk khizana.config."""

from khizana.config import APP_NAME, APP_VERSION, DEFAULT_MODE, ZOTERO_PROCESS_NAMES


def test_app_name():
    assert APP_NAME == "khizana"


def test_app_version():
    assert APP_VERSION == "0.0.1"


def test_default_mode_is_valid():
    assert DEFAULT_MODE in ("READ_ONLY", "READ_WRITE")


def test_zotero_process_names_non_empty():
    assert isinstance(ZOTERO_PROCESS_NAMES, set)
    assert len(ZOTERO_PROCESS_NAMES) > 0
    assert "zotero" in ZOTERO_PROCESS_NAMES
    assert "zotero.exe" in ZOTERO_PROCESS_NAMES
