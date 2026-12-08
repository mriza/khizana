"""Unit tests untuk khizana.sync.byoc_rclone."""

import hashlib
from pathlib import Path

import pytest

from khizana.core.state import AppState, READ_ONLY, READ_WRITE
from khizana.sync.byoc_rclone import (
    ByocRcloneSync,
    compress_bytes,
    decompress_bytes,
    sha256_bytes,
)


def _state(mode):
    s = AppState()
    s.force_mode(mode)
    return s


def test_compress_roundtrip():
    raw = b"zotero sqlite dummy content " * 100
    assert decompress_bytes(compress_bytes(raw)) == raw


def test_sha256_bytes():
    assert sha256_bytes(b"hello") == hashlib.sha256(b"hello").hexdigest()


def test_read_only_blocks_backup(tmp_path):
    src = tmp_path / "zotero.sqlite"
    src.write_bytes(b"data")
    sync = ByocRcloneSync(_state(READ_ONLY))
    with pytest.raises(PermissionError):
        sync.backup_sqlite("gdrive:khizana", src)


def test_backup_sqlite_uploads_zst_and_lock(tmp_path):
    src = tmp_path / "zotero.sqlite"
    raw = b"SQLite format 3 dummy"
    src.write_bytes(raw)

    sync = ByocRcloneSync(_state(READ_WRITE))
    uploads: dict[str, bytes] = {}

    def fake_copy(local_path: Path, remote_path: str) -> None:
        uploads[remote_path] = local_path.read_bytes()

    sync._copy_file = fake_copy  # type: ignore[method-assign]
    result = sync.backup_sqlite("gdrive:khizana", src)

    assert result["sha256"] == hashlib.sha256(raw).hexdigest()
    assert result["remote_path"].endswith("zotero.sqlite.zst")
    assert decompress_bytes(uploads[result["remote_path"]]) == raw
    assert any(k.endswith("sync.lock") for k in uploads)


def test_backup_missing_source(tmp_path):
    sync = ByocRcloneSync(_state(READ_WRITE))
    with pytest.raises(FileNotFoundError):
        sync.backup_sqlite("gdrive:khizana", tmp_path / "tidak_ada.sqlite")
