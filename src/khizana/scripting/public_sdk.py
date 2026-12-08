"""SDK publik `khz` untuk skrip analisis kustom pengguna."""

from khizana import __version__
from khizana.core.state import AppState


def _to_dict(item) -> dict:
    if isinstance(item, dict):
        return item
    if hasattr(item, "model_dump"):
        return item.model_dump(mode="json")
    return {"value": str(item)}


class KhzSdk:
    """Fasad aman ke layanan Khizana untuk skrip pengguna."""

    def __init__(
        self,
        app_state: AppState | None = None,
        repo=None,
        query_service=None,
    ) -> None:
        self._app_state = app_state
        self._repo = repo
        self._query_service = query_service

    def ping(self) -> dict:
        return {
            "khizana": True,
            "version": __version__,
            "mode": self.mode(),
        }

    def mode(self) -> str | None:
        return self._app_state.mode if self._app_state is not None else None

    def search(self, query: str, limit: int = 10) -> list[dict]:
        if self._query_service is None:
            return []
        return self._query_service.search(query, limit=limit)

    def list_items(self) -> list[dict]:
        if self._repo is None:
            return []
        return [_to_dict(item) for item in self._repo.get_items()]

    def get_item(self, key: str) -> dict | None:
        for item in self.list_items():
            if str(item.get("key", "")) == key:
                return item
        return None
