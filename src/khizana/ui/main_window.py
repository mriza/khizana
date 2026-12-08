"""Jendela utama Khizana (PySide6)."""

from collections import Counter

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDockWidget,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QSplitter,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from khizana.core.state import AppState
from khizana.ui.corpus_dock import CorpusDock
from khizana.ui.facet_sidebar import FacetSidebar
from khizana.ui.item_table_model import ItemTableModel
from khizana.ui.pdf_viewer_pane import PdfViewerPane
from khizana.ui.script_console import ScriptConsole


def _item_type(item) -> str:
    if isinstance(item, dict):
        return str(item.get("item_type") or item.get("type") or "other")
    return str(getattr(item, "item_type", "other") or "other")


class MainWindow(QMainWindow):
    """Jendela utama: tabel item, facet, PDF, korpus, dan konsol skrip."""

    def __init__(
        self,
        app_state: AppState | None = None,
        repo=None,
        query_service=None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Khizana")
        self.resize(1280, 800)
        self._app_state = app_state
        self._repo = repo
        self._query_service = query_service

        central = QWidget()
        layout = QVBoxLayout(central)

        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Cari:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Cari judul/kunci…")
        self.search_input.textChanged.connect(self.apply_search)
        search_row.addWidget(self.search_input)
        layout.addLayout(search_row)

        self.mode_label = QLabel("Mode: READ_WRITE")
        self._model = ItemTableModel()
        self._table = QTableView()
        self._table.setModel(self._model)
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self._table.doubleClicked.connect(self._on_item_double_clicked)

        self.facet_sidebar = FacetSidebar()
        self.pdf_pane = PdfViewerPane()

        splitter = QSplitter()
        splitter.addWidget(self.facet_sidebar)
        splitter.addWidget(self._table)
        splitter.addWidget(self.pdf_pane)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 2)
        splitter.setSizes([190, 560, 360])
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter)
        self.setCentralWidget(central)

        # Bar status menampilkan mode
        self.statusBar().addPermanentWidget(self.mode_label)

        self.corpus_dock = CorpusDock()
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.corpus_dock)

        self.script_console = ScriptConsole()
        script_dock = QDockWidget("Script Console", self)
        script_dock.setWidget(self.script_console)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, script_dock)
        self.script_dock = script_dock

        self.resizeDocks([self.corpus_dock], [170], Qt.Orientation.Vertical)
        self.resizeDocks([self.script_dock], [320], Qt.Orientation.Horizontal)

        self._all_items: list = []
        self._load_error: str | None = None
        self.refresh_mode()
        if self._repo is not None:
            try:
                self.refresh_items()
            except Exception as exc:  # noqa: BLE001 - tampilkan, jangan telan diam-diam
                self._load_error = f"Gagal memuat pustaka: {exc}"
                self._all_items = []
                self.facet_sidebar.set_facets({})
                self.statusBar().showMessage(self._load_error)

    @property
    def model(self) -> ItemTableModel:
        return self._model

    def load_error(self) -> str | None:
        return self._load_error

    def mode_text(self) -> str:
        return self.mode_label.text()

    def refresh_mode(self) -> str:
        mode = self._app_state.mode if self._app_state is not None else "READ_WRITE"
        self.mode_label.setText(f"Mode: {mode}")
        return mode

    def refresh_items(self, items: list | None = None) -> int:
        if items is None:
            items = self._repo.get_items() if self._repo is not None else []
        self._all_items = list(items)
        self._model.set_items(self._all_items)
        counts = Counter(_item_type(item) for item in self._all_items)
        self.facet_sidebar.set_facets(dict(counts))
        return len(self._all_items)

    def apply_search(self, text: str = "") -> int:
        """Filter item yang sedang dimuat berdasarkan judul/kunci."""
        query = (text or "").strip().lower()
        if not query:
            filtered = list(self._all_items)
        else:
            filtered = []
            for item in self._all_items:
                title = item.get("title", "") if isinstance(item, dict) else getattr(item, "title", "")
                key = item.get("key", "") if isinstance(item, dict) else getattr(item, "key", "")
                if query in str(title).lower() or query in str(key).lower():
                    filtered.append(item)
        self._model.set_items(filtered)
        counts = Counter(_item_type(item) for item in filtered)
        self.facet_sidebar.set_facets(dict(counts))
        return len(filtered)

    def _on_item_double_clicked(self, index) -> None:
        item = self._model.item_at(index.row())
        if item is None:
            return
        path = item.get("attachment_path") if isinstance(item, dict) else getattr(item, "attachment_path", None)
        if path:
            self.pdf_pane.open_pdf(path)
