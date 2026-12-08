"""GitHub Release Update Checker dengan cache TTL dan verifikasi SHA-256."""

import hashlib
import json
import time
from collections.abc import Callable
from pathlib import Path

import httpx
from packaging.version import Version
from packaging.version import parse as parse_version

from khizana.config import APP_VERSION, DATA_DIR

GITHUB_API_URL = "https://api.github.com/repos/mriza/khizana/releases/latest"
DEFAULT_TTL_SECONDS = 24 * 60 * 60  # 24 jam


def _default_fetcher() -> dict:
    resp = httpx.get(GITHUB_API_URL, timeout=10.0, follow_redirects=True)
    resp.raise_for_status()
    return resp.json()


def parse_version_str(tag: str) -> Version:
    return parse_version(tag.lstrip("v"))


def verify_sha256(data: bytes, expected_hex: str) -> bool:
    return hashlib.sha256(data).hexdigest().lower() == expected_hex.lower()


class UpdateChecker:
    """Cek rilis terbaru GitHub, dengan cache lokal dan perbandingan versi."""

    def __init__(
        self,
        fetcher: Callable[[], dict] | None = None,
        cache_path: Path | None = None,
        ttl_seconds: int = DEFAULT_TTL_SECONDS,
        current_version: str = APP_VERSION,
    ) -> None:
        self._fetcher = fetcher or _default_fetcher
        self._cache_path = cache_path or (DATA_DIR / "update_check.json")
        self._ttl = ttl_seconds
        self._current = current_version
        self._cached: dict | None = None

    def _load_cache(self) -> dict | None:
        if self._cache_path.exists():
            try:
                data = json.loads(self._cache_path.read_text(encoding="utf-8"))
                if time.time() - data.get("checked_at", 0) < self._ttl:
                    return data.get("payload")
            except (json.JSONDecodeError, OSError):
                return None
        return None

    def _save_cache(self, payload: dict) -> None:
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._cache_path.write_text(
                json.dumps({"checked_at": time.time(), "payload": payload}),
                encoding="utf-8",
            )
        except OSError:
            pass

    def check_for_update(self, force: bool = False) -> dict:
        """Kembalikan info rilis terbaru. Tidak crash saat jaringan gagal."""
        payload = None if force else self._load_cache()
        if payload is None:
            try:
                payload = self._fetcher()
                self._save_cache(payload)
            except Exception:  # noqa: BLE001 - jaringan tidak tersedia
                payload = self._load_cache()
                if payload is None:
                    return {"update_available": False, "error": "network_unavailable"}
        self._cached = payload
        latest = self.latest_version()
        return {
            "update_available": self.has_update(),
            "latest_version": latest,
            "current_version": self._current,
            "url": payload.get("html_url", ""),
            "assets": [a.get("name", "") for a in payload.get("assets", [])],
        }

    def latest_version(self) -> str | None:
        payload = self._cached or self._load_cache()
        if payload is None:
            try:
                payload = self._fetcher()
                self._save_cache(payload)
                self._cached = payload
            except Exception:  # noqa: BLE001
                return None
        tag = payload.get("tag_name")
        return tag.lstrip("v") if tag else None

    def has_update(self) -> bool:
        latest = self.latest_version()
        if latest is None:
            return False
        try:
            return parse_version_str(latest) > parse_version_str(self._current)
        except Exception:  # noqa: BLE001
            return False
