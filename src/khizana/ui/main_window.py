"""Jendela utama Khizana (PySide6) — tata letak ala Zotero.

Kiri: Koleksi + Tags. Tengah: tabel item. Kanan: panel Info item + PDF.
Bawah: dock Corpus Workbench. Kanan: dock Script Console.
"""

from collections import Counter

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDockWidget,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSplitter,
    QTableView,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from khizana.core.state import AppState
from khizana.ui.corpus_dock import CorpusDock
from khizana.ui.facet_sidebar import FacetSidebar
from khizana.ui.item_detail_pane import ItemDetailPane
from khizana.ui.item_table_model import ItemTableModel, creators_display
from khizana.ui.pdf_viewer_pane import PdfViewerPane
from khizana.ui.script_console import ScriptConsole
from khizana.ui.update_dialog import UpdateDialog

_KEY_ROLE = Qt.ItemDataRole.UserRole
_NAME_ROLE = Qt.ItemDataRole.UserRole + 1


def _item_type(item) -> str:
    if isinstance(item, dict):
        return str(item.get("item_type") or item.get("type") or "other")
    return str(getattr(item, "item_type", "other") or "other")


def _field(item, name: str):
    if isinstance(item, dict):
        return item.get(name, "")
    return getattr(item, name, "")


class MainWindow(QMainWindow):
    """Jendela utama ala Zotero: Koleksi | Item | Info, + dock bawah/kanan."""

    def __init__(
        self,
        app_state: AppState | None = None,
        repo=None,
        query_service=None,
        update_checker=None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Khizana")
        self.resize(1280, 800)
        self._app_state = app_state
        self._repo = repo
        self._query_service = query_service
        self._update_checker = update_checker

        central = QWidget()
        layout = QVBoxLayout(central)

        # --- baris pencarian + aksi -------------------------------------
        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Cari:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Cari judul, pembuat, kunci…")
        self.search_input.textChanged.connect(self.apply_search)
        search_row.addWidget(self.search_input)
        self._refresh_button = QPushButton("Muat Ulang")
        self._refresh_button.clicked.connect(lambda: self.refresh_items())
        self._update_button = QPushButton("Periksa Pembaruan")
        self._update_button.clicked.connect(self.open_update_dialog)
        search_row.addWidget(self._refresh_button)
        search_row.addWidget(self._update_button)
        layout.addLayout(search_row)

        self.mode_label = QLabel("Mode: READ_WRITE")

        # --- tabel item (tengah) -----------------------------------------
        self._model = ItemTableModel()
        self._table = QTableView()
        self._table.setModel(self._model)
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self._table.setSortingEnabled(True)
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Judul melebar
        self._table.doubleClicked.connect(self._on_item_double_clicked)
        selection_model = self._table.selectionModel()
        if selection_model is not None:
            selection_model.currentChanged.connect(self._on_current_changed)

        # --- panel kiri: Koleksi + Tags ----------------------------------
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.addWidget(QLabel("<b>Koleksi</b>"))
        self._collections_tree = QTreeWidget()
        self._collections_tree.setHeaderHidden(True)
        self._collections_tree.currentItemChanged.connect(self._on_collection_changed)
        left_layout.addWidget(self._collections_tree)
        self.facet_sidebar = FacetSidebar(title="Tags")
        self.facet_sidebar.facet_selected.connect(self._on_tag_selected)
        left_layout.addWidget(self.facet_sidebar)
        self._clear_filter_button = QPushButton("Hapus Semua Filter")
        self._clear_filter_button.clicked.connect(self.clear_all_filters)
        left_layout.addWidget(self._clear_filter_button)

        # --- panel kanan: Info item + PDF --------------------------------
        self.detail_pane = ItemDetailPane()
        self.pdf_pane = PdfViewerPane()
        right_splitter = QSplitter(Qt.Orientation.Vertical)
        right_splitter.addWidget(self.detail_pane)
        right_splitter.addWidget(self.pdf_pane)
        right_splitter.setStretchFactor(0, 2)
        right_splitter.setStretchFactor(1, 3)
        right_splitter.setChildrenCollapsible(False)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(self._table)
        splitter.addWidget(right_splitter)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 2)
        splitter.setSizes([220, 640, 340])
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter)
        self.setCentralWidget(central)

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
        self._search_text = ""
        self._collection_key: str | None = None
        self._collection_name: str | None = None
        self._tag_filter: str | None = None
        self.set_collections([], total=0)
        self.facet_sidebar.set_facets({}, all_label="Semua Tag")
        self.refresh_mode()
        if self._repo is not None:
            try:
                self.refresh_items()
            except Exception as exc:  # noqa: BLE001 - tampilkan, jangan telan diam-diam
                self._load_error = f"Gagal memuat pustaka: {exc}"
                self._all_items = []
                self.set_collections([], total=0)
                self.facet_sidebar.set_facets({}, all_label="Semua Tag")
                self.statusBar().showMessage(self._load_error)

    # --- properti dasar ---------------------------------------------------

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

    # --- koleksi ------------------------------------------------------------

    def set_collections(self, collections: list[dict], total: int) -> None:
        tree = self._collections_tree
        tree.clear()
        root = QTreeWidgetItem([f"My Library ({total})"])
        root.setData(0, _KEY_ROLE, None)
        root.setData(0, _NAME_ROLE, "")
        tree.addTopLevelItem(root)

        by_id: dict = {}
        nodes: dict = {}
        for col in collections:
            cid = col.get("collection_id")
            by_id[cid] = col
            item = QTreeWidgetItem([f"{col.get('name', '')} ({col.get('item_count', 0)})"])
            item.setData(0, _KEY_ROLE, col.get("key", ""))
            item.setData(0, _NAME_ROLE, col.get("name", ""))
            nodes[cid] = item
        for col in collections:
            cid = col.get("collection_id")
            parent_id = col.get("parent_id")
            node = nodes[cid]
            if parent_id in nodes:
                nodes[parent_id].addChild(node)
            else:
                root.addChild(node)
        tree.expandAll()

    def collection_names(self) -> list[str]:
        names: list[str] = []

        def walk(item):
            names.append(item.text(0))
            for i in range(item.childCount()):
                walk(item.child(i))

        for i in range(self._collections_tree.topLevelItemCount()):
            walk(self._collections_tree.topLevelItem(i))
        return names

    def _find_collection_item(self, key: str):
        def walk(item):
            if str(item.data(0, _KEY_ROLE) or "") == str(key):
                return item
            for i in range(item.childCount()):
                found = walk(item.child(i))
                if found is not None:
                    return found
            return None

        for i in range(self._collections_tree.topLevelItemCount()):
            found = walk(self._collections_tree.topLevelItem(i))
            if found is not None:
                return found
        return None

    def select_collection(self, key: str | None) -> None:
        """Pilih koleksi berdasarkan key (None = My Library/semua)."""
        if key is None:
            self._collection_key = None
            self._collection_name = None
            root = self._collections_tree.topLevelItem(0)
            if root is not None:
                self._collections_tree.setCurrentItem(root)
            self.apply_filters()
            return
        node = self._find_collection_item(str(key))
        if node is None:
            return
        self._collections_tree.setCurrentItem(node)
        self._collection_key = str(key)
        self._collection_name = str(node.data(0, _NAME_ROLE) or "")
        self.apply_filters()

    def _on_collection_changed(self, current, _previous) -> None:
        if current is None:
            return
        self._collection_key = current.data(0, _KEY_ROLE)
        self._collection_name = str(current.data(0, _NAME_ROLE) or "") or None
        if self._collection_key is not None:
            self._collection_key = str(self._collection_key)
        self.apply_filters()

    def selected_collection_key(self) -> str | None:
        return self._collection_key

    # --- tags -----------------------------------------------------------------

    def _on_tag_selected(self, tag: str) -> None:
        if tag.startswith("Semua Tag"):
            self.select_tag(None)
            self.facet_sidebar.set_current_row(0)
            self.statusBar().showMessage("Filter tag dibersihkan - menampilkan semua tag")
            return
        self.select_tag(tag)

    def select_tag(self, tag: str | None) -> None:
        """Pilih tag untuk filter (klik tag yang sama lagi = bersihkan)."""
        if tag is None or tag.startswith("Semua Tag"):
            self._tag_filter = None
            self.facet_sidebar.clear_selection()
        elif tag == self._tag_filter:
            self._tag_filter = None
            self.facet_sidebar.clear_selection()
        else:
            self._tag_filter = tag
        self.apply_filters()

    def selected_tag(self) -> str | None:
        return self._tag_filter

    def clear_all_filters(self) -> None:
        """Bersihkan semua filter: koleksi, tag, dan teks pencarian."""
        self._tag_filter = None
        self.facet_sidebar.clear_selection()
        self._collection_key = None
        self._collection_name = None
        root = self._collections_tree.topLevelItem(0)
        if root is not None:
            self._collections_tree.setCurrentItem(root)
        if self.search_input.text():
            self.search_input.clear()  # memicu apply_search("") -> apply_filters
        else:
            self.apply_filters()
        self.statusBar().showMessage("Semua filter dibersihkan - menampilkan seluruh pustaka")

    # --- pemuatan & penyaringan ------------------------------------------------

    def _derive_collections(self, items: list) -> list[dict]:
        counts: Counter = Counter()
        for item in items:
            for name in (_field(item, "collections") or []):
                counts[str(name)] += 1
        return [
            {
                "collection_id": i + 1,
                "key": name,
                "name": name,
                "parent_id": None,
                "item_count": counts[name],
            }
            for i, name in enumerate(sorted(counts))
        ]

    def _derive_tag_counts(self, items: list) -> dict[str, int]:
        counts: Counter = Counter()
        for item in items:
            for tag in (_field(item, "tags") or []):
                counts[str(tag)] += 1
        return dict(counts)

    def refresh_items(self, items: list | None = None) -> int:
        from_repo = items is None
        if from_repo:
            items = self._repo.get_items() if self._repo is not None else []
        self._all_items = list(items)

        collections: list[dict] = []
        if from_repo and self._repo is not None and hasattr(self._repo, "get_collections"):
            try:
                collections = self._repo.get_collections()
            except Exception:  # noqa: BLE001
                collections = []
        if not collections:
            collections = self._derive_collections(self._all_items)
        self.set_collections(collections, total=len(self._all_items))

        tag_counts: dict[str, int] = {}
        if from_repo and self._repo is not None and hasattr(self._repo, "get_tags"):
            try:
                tag_counts = dict(self._repo.get_tags())
            except Exception:  # noqa: BLE001
                tag_counts = {}
        if not tag_counts:
            tag_counts = self._derive_tag_counts(self._all_items)
        self.facet_sidebar.set_facets(tag_counts, all_label="Semua Tag")

        return self.apply_filters()

    def _matches(self, item) -> bool:
        if self._collection_key is not None:
            keys = [str(k) for k in (_field(item, "collection_keys") or [])]
            names = [str(c) for c in (_field(item, "collections") or [])]
            if self._collection_key not in keys and (self._collection_name or "") not in names:
                return False
        if self._tag_filter is not None:
            tags = [str(t).lower() for t in (_field(item, "tags") or [])]
            if self._tag_filter.lower() not in tags:
                return False
        query = self._search_text.strip().lower()
        if query:
            haystack = " ".join(
                [
                    str(_field(item, "title") or ""),
                    str(_field(item, "key") or ""),
                    creators_display(item),
                ]
            ).lower()
            if query not in haystack:
                return False
        return True

    def apply_filters(self) -> int:
        filtered = [item for item in self._all_items if self._matches(item)]
        self._model.set_items(filtered)
        return len(filtered)

    def apply_search(self, text: str | None = None) -> int:
        """Terapkan teks pencarian (default: teks pada kotak cari)."""
        self._search_text = self.search_input.text() if text is None else text
        return self.apply_filters()

    # --- seleksi item ------------------------------------------------------------

    def _on_current_changed(self, current, _previous) -> None:
        if not current.isValid():
            self.detail_pane.set_item(None)
            return
        item = self._model.item_at(current.row())
        self.detail_pane.set_item(item)
        if item is not None:
            path = _field(item, "attachment_path")
            if path:
                self.pdf_pane.open_pdf(path)
            text = " ".join(
                p for p in [str(_field(item, "title") or ""), str(_field(item, "abstract") or "")] if p
            )
            self.corpus_dock.set_corpus_text(text)

    def _on_item_double_clicked(self, index) -> None:
        item = self._model.item_at(index.row())
        if item is None:
            return
        path = _field(item, "attachment_path")
        if path:
            self.pdf_pane.open_pdf(path)

    # --- dialog pembaruan -----------------------------------------------------------

    def create_update_dialog(self) -> UpdateDialog:
        return UpdateDialog(checker=self._update_checker, parent=self)

    def open_update_dialog(self) -> None:
        dialog = self.create_update_dialog()
        dialog.exec()
