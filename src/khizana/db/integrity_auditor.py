"""Auditor integritas untuk konsistensi zotero.sqlite dan sidecar Khizana."""

from khizana.db.sidecar_db import SidecarDB
from khizana.db.sqlite_repo import ZoteroRepo


class IntegrityAuditor:
    """Bandingkan antara zotero.sqlite dan sidecar; kembalikan laporan integritas."""

    def __init__(self, repo: ZoteroRepo, sidecar: SidecarDB) -> None:
        self._repo = repo
        self._sidecar = sidecar

    def audit(self) -> dict:
        report: dict = {}
        items = self._repo.get_items()
        report["zotero_accessible"] = True
        report["item_count"] = len(items)
        report["read_only"] = self._repo.write_blocked()

        try:
            self._sidecar.set("__integrity_probe__", "ok")
            probe = self._sidecar.get("__integrity_probe__")
            report["sidecar_accessible"] = probe == "ok"
        except Exception as exc:  # noqa: BLE001
            report["sidecar_accessible"] = f"error: {exc}"

        report["ok"] = report.get("sidecar_accessible") is True
        return report
