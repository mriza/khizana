"""Klien Zotero Cloud API v3 dengan delta sync via httpx."""

import httpx

from khizana.core.state import AppState

BASE_URL = "https://api.zotero.org"


class ZoteroApiClient:
    """Klien API Zotero. Seluruh sync/write diblokir saat mode READ_ONLY."""

    def __init__(
        self,
        app_state: AppState,
        user_id: str = "",
        api_key: str = "",
        base_url: str = BASE_URL,
        http_client: httpx.Client | None = None,
    ) -> None:
        self._app_state = app_state
        self._user_id = user_id
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._client = http_client

    def _ensure_writable(self) -> None:
        if self._app_state.is_read_only():
            raise PermissionError(
                "Sync Zotero diblokir: Zotero sedang berjalan (READ_ONLY)"
            )

    def _headers(self, since_version: str | None = None) -> dict[str, str]:
        headers = {"Zotero-API-Version": "3"}
        if self._api_key:
            headers["Zotero-API-Key"] = self._api_key
        if since_version is not None:
            headers["If-Modified-Since-Version"] = str(since_version)
        return headers

    def delta_sync(self, since_version: str = "0", limit: int = 100) -> dict:
        """Ambil metadata yang berubah sejak `since_version` (delta sync)."""
        self._ensure_writable()
        url = f"{self._base_url}/users/{self._user_id}/items"
        params = {"since": since_version, "limit": limit}
        client = self._client or httpx.Client(timeout=30.0)
        owns = self._client is None
        try:
            resp = client.get(url, params=params, headers=self._headers(since_version))
            resp.raise_for_status()
            items = resp.json()
        finally:
            if owns:
                client.close()
        new_version = resp.headers.get("Last-Modified-Version", since_version)
        return {
            "items": items if isinstance(items, list) else [],
            "version": new_version,
            "since_version": since_version,
            "up_to_date": len(items) == 0 if isinstance(items, list) else False,
        }

    def sync_metadata(self) -> dict:
        """Sync metadata penuh (dari versi 0); delegasi ke delta_sync."""
        return self.delta_sync(since_version="0")
