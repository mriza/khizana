"""BYOC sync via rclone (bundled) + zstandard + SHA-256 + sync.lock."""

import hashlib
import json
import tempfile
from pathlib import Path

import zstandard as zstd

from khizana.config import SYNC_LOCK_NAME
from khizana.core.state import AppState
from khizana.resources import get_resource_path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compress_bytes(data: bytes, level: int = 3) -> bytes:
    return zstd.ZstdCompressor(level=level).compress(data)


def decompress_bytes(data: bytes) -> bytes:
    return zstd.ZstdDecompressor().decompress(data, max_output_size=1024 * 1024 * 1024)


class ByocRcloneSync:
    """Sinkronisasi BYOC: backup zotero.sqlite terkompresi ke remote pengguna."""

    def __init__(self, app_state: AppState, rclone_path: Path | None = None) -> None:
        self._app_state = app_state
        self._rclone_path = rclone_path or self._resolve_rclone()

    @staticmethod
    def _resolve_rclone() -> Path:
        import platform
        fname = "rclone.exe" if platform.system().lower() == "windows" else "rclone"
        bundled = get_resource_path(f"bin/{fname}")
        return bundled if bundled.exists() else Path(fname)

    def _ensure_writable(self) -> None:
        if self._app_state.is_read_only():
            raise PermissionError(
                "BYOC sync diblokir: Zotero sedang berjalan (READ_ONLY)"
            )

    def _configure_rclone(self) -> None:
        import rclone_python.rclone as rclone

        if self._rclone_path.exists():
            rclone.set_executable_file(str(self._rclone_path))
        if not rclone.is_installed():
            raise RuntimeError("Biner rclone tidak ditemukan")

    def _copy_file(self, local_path: Path, remote_path: str) -> None:
        """Salin satu berkas ke remote via rclone-python (dapat di-mock di tes)."""
        self._configure_rclone()
        import rclone_python.rclone as rclone

        rclone.copyto(str(local_path), remote_path)

    def backup_sqlite(self, remote: str, source: Path) -> dict:
        """Kompresi zotero.sqlite (.zst), hitung SHA-256, unggah + sync.lock."""
        self._ensure_writable()
        if not source.exists():
            raise FileNotFoundError(f"Sumber tidak ditemukan: {source}")
        raw = source.read_bytes()
        compressed = compress_bytes(raw)
        digest = sha256_bytes(raw)
        remote_db = f"{remote.rstrip('/')}/zotero.sqlite.zst"

        with tempfile.TemporaryDirectory() as tmp:
            local_zst = Path(tmp) / "zotero.sqlite.zst"
            local_zst.write_bytes(compressed)
            self._copy_file(local_zst, remote_db)

            lock_path = Path(tmp) / SYNC_LOCK_NAME
            lock_path.write_text(
                json.dumps({"sha256": digest, "file": "zotero.sqlite.zst"}),
                encoding="utf-8",
            )
            self._copy_file(lock_path, f"{remote.rstrip('/')}/{SYNC_LOCK_NAME}")

        return {"remote_path": remote_db, "sha256": digest, "compressed_size": len(compressed)}

    def restore_sqlite(self, remote: str, dest: Path) -> Path:
        """Unduh zotero.sqlite.zst dari remote dan dekompresi ke dest."""
        self._ensure_writable()
        self._configure_rclone()
        import rclone_python.rclone as rclone

        with tempfile.TemporaryDirectory() as tmp:
            local_zst = Path(tmp) / "zotero.sqlite.zst"
            rclone.copyto(f"{remote.rstrip('/')}/zotero.sqlite.zst", str(local_zst))
            raw = decompress_bytes(local_zst.read_bytes())
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        return dest
