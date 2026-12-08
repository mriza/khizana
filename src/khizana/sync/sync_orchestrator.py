"""Orkestrator dual cloud sync (Zotero API + BYOC rclone)."""

from pathlib import Path

from khizana.core.hooks import HookDispatcher
from khizana.core.state import AppState


class SyncOrchestrator:
    """Menjalankan Zotero delta sync dan/atau BYOC backup, hanya saat READ_WRITE."""

    def __init__(
        self,
        app_state: AppState,
        zotero_client=None,
        byoc_sync=None,
        hooks: HookDispatcher | None = None,
    ) -> None:
        self._app_state = app_state
        self._zotero = zotero_client
        self._byoc = byoc_sync
        self._hooks = hooks
        self._syncing = False

    def is_syncing(self) -> bool:
        return self._syncing

    def full_sync(
        self,
        since_version: str = "0",
        remote: str | None = None,
        sqlite_path: Path | None = None,
    ) -> dict:
        """Jalankan sync yang dikonfigurasi. Hasil berisi kunci per penyedia."""
        if self._app_state.is_read_only():
            raise PermissionError(
                "Sync diblokir: Zotero sedang berjalan (READ_ONLY)"
            )
        self._syncing = True
        result: dict = {}
        try:
            if self._zotero is not None:
                zresult = self._zotero.delta_sync(since_version)
                result["zotero"] = zresult
                if self._hooks is not None:
                    for item in zresult.get("items", []):
                        self._hooks.on_item_added(item if isinstance(item, dict) else {"item": item})
            if self._byoc is not None and remote and sqlite_path:
                result["byoc"] = self._byoc.backup_sqlite(remote, sqlite_path)
        finally:
            self._syncing = False
        return result
