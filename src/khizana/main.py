"""Entry point aplikasi Khizana (`khizana` console script)."""

import sys
from pathlib import Path

from khizana import __version__
from khizana.config import DATA_DIR
from khizana.core.models import Item, ItemType
from khizana.core.state import AppState
from khizana.db.sqlite_repo import ZoteroRepo
from khizana.ui.main_window import MainWindow


def candidate_zotero_paths(home: Path | None = None) -> list[Path]:
    """Lokasi umum berkas zotero.sqlite milik pengguna."""
    home = home or Path.home()
    return [
        home / "Zotero" / "zotero.sqlite",
        home / ".zotero" / "zotero.sqlite",
        DATA_DIR / "zotero.sqlite",
    ]


def find_zotero_db(home: Path | None = None) -> Path | None:
    for candidate in candidate_zotero_paths(home):
        if candidate.exists():
            return candidate
    return None


def _sample_items() -> list[Item]:
    """Item contoh agar UI tidak kosong saat pustaka Zotero belum ditemukan."""
    return [
        Item(item_id=1, key="CONTOH001", title="Contoh Artikel Jurnal (demo)", item_type=ItemType.JOURNAL_ARTICLE),
        Item(item_id=2, key="CONTOH002", title="Contoh Buku (demo)", item_type=ItemType.BOOK),
        Item(item_id=3, key="CONTOH003", title="Contoh Prosiding (demo)", item_type=ItemType.CONFERENCE_PAPER),
    ]


def run() -> int:
    """Luncurkan aplikasi desktop Khizana."""
    if "--version" in sys.argv or "-V" in sys.argv:
        print(f"Khizana {__version__}")
        return 0
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    app.setApplicationName("Khizana")
    state = AppState()
    state.refresh()
    state.start_monitoring()
    try:
        db_path = find_zotero_db()
        repo = None
        if db_path is not None:
            repo = ZoteroRepo(state)
            repo.open(db_path)
        window = MainWindow(app_state=state, repo=repo)
        if repo is None:
            window.refresh_items(_sample_items())
            window.statusBar().showMessage(
                "Pustaka Zotero tidak ditemukan - menampilkan item contoh"
            )
        window.show()
        return app.exec()
    finally:
        state.stop_monitoring()


if __name__ == "__main__":
    raise SystemExit(run())
