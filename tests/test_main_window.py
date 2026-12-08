"""Unit tests untuk khizana.ui.main_window dan khizana.main."""

from khizana.core.models import Item, ItemType
from khizana.core.state import READ_ONLY, READ_WRITE, AppState
from khizana.ui.main_window import MainWindow


def test_main_window_constructs(qapp):
    window = MainWindow()
    assert window.windowTitle() == "Khizana"
    assert window.model.rowCount() == 0


def test_mode_label_reflects_state(qapp):
    state = AppState()
    state.force_mode(READ_ONLY)
    window = MainWindow(app_state=state)
    assert window.mode_text() == "Mode: READ_ONLY"
    state.force_mode(READ_WRITE)
    window.refresh_mode()
    assert window.mode_text() == "Mode: READ_WRITE"


def test_refresh_items_updates_model_and_facets(qapp):
    window = MainWindow()
    count = window.refresh_items(
        [
            Item(item_id=1, key="A1", title="Satu", item_type=ItemType.BOOK),
            Item(item_id=2, key="B2", title="Dua", item_type=ItemType.BOOK),
        ]
    )
    assert count == 2
    assert window.model.rowCount() == 2
    assert any("My Library (2)" in n for n in window.collection_names())
    assert "semua tag" in window.facet_sidebar.facet_names()[0].lower()


def test_main_run_callable():
    from khizana.main import run

    assert callable(run)


def test_window_has_components(qapp):
    window = MainWindow()
    assert window.pdf_pane is not None
    assert window.corpus_dock is not None
    assert window.script_console is not None


class _FakeRepo:
    def get_items(self):
        return [
            Item(item_id=1, key="A1", title="Satu", item_type=ItemType.BOOK),
            Item(item_id=2, key="B2", title="Dua", item_type=ItemType.BOOK),
        ]


def test_autoload_from_repo(qapp):
    window = MainWindow(repo=_FakeRepo())
    assert window.model.rowCount() == 2


def test_search_filters_items(qapp):
    window = MainWindow()
    window.refresh_items(
        [
            Item(item_id=1, key="A1", title="Satu", item_type=ItemType.BOOK),
            Item(item_id=2, key="B2", title="Dua", item_type=ItemType.BOOK),
        ]
    )
    assert window.apply_search("satu") == 1
    assert window.model.rowCount() == 1
    window.search_input.setText("B2")
    assert window.model.rowCount() == 1
    assert window.apply_search("") == 2


def test_version_flag(capsys, monkeypatch):
    from khizana.main import run

    monkeypatch.setattr("sys.argv", ["khizana", "--version"])
    assert run() == 0
    assert "Khizana" in capsys.readouterr().out


def test_find_zotero_db(tmp_path):
    from khizana.main import find_zotero_db

    assert find_zotero_db(home=tmp_path) is None
    db = tmp_path / "Zotero" / "zotero.sqlite"
    db.parent.mkdir(parents=True)
    db.write_bytes(b"")
    found = find_zotero_db(home=tmp_path)
    assert found is not None and found.name == "zotero.sqlite"


def test_table_header_stretch_mode(qapp):
    from PySide6.QtWidgets import QHeaderView

    window = MainWindow()
    header = window._table.horizontalHeader()
    assert header.sectionResizeMode(0) == QHeaderView.ResizeMode.Stretch


def test_load_error_surfaced(qapp):
    class _BadRepo:
        def get_items(self):
            raise RuntimeError("boom db")

    window = MainWindow(repo=_BadRepo())
    assert window.load_error() is not None
    assert "boom db" in window.load_error()


class _RichRepo:
    def get_items(self):
        return [
            Item(
                item_id=1,
                key="A1",
                title="Satu",
                item_type=ItemType.BOOK,
                creators=[{"lastName": "Smith", "firstName": "John"}],
                collections=["Koleksi Uji"],
                collection_keys=["COLKEY1"],
                tags=["riset"],
                date="2024-01-01",
            ),
            Item(
                item_id=2,
                key="B2",
                title="Dua",
                item_type=ItemType.JOURNAL_ARTICLE,
                collections=["Koleksi Lain"],
                collection_keys=["COLKEY2"],
                tags=["python"],
                date="2023-01-01",
            ),
        ]

    def get_collections(self):
        return [
            {"collection_id": 10, "key": "COLKEY1", "name": "Koleksi Uji", "parent_id": None, "item_count": 1},
            {"collection_id": 11, "key": "COLKEY2", "name": "Koleksi Lain", "parent_id": None, "item_count": 1},
        ]

    def get_tags(self):
        return [("riset", 1), ("python", 1)]


def test_collections_tree_populated(qapp):
    window = MainWindow(repo=_RichRepo())
    names = window.collection_names()
    assert any("My Library (2)" in n for n in names)
    assert any("Koleksi Uji (1)" in n for n in names)
    assert any("riset (1)" in n for n in window.facet_sidebar.facet_names())


def test_collection_filter(qapp):
    window = MainWindow(repo=_RichRepo())
    assert window.model.rowCount() == 2
    window.select_collection("COLKEY1")
    assert window.selected_collection_key() == "COLKEY1"
    assert window.model.rowCount() == 1
    assert window.model.data(window.model.index(0, 0)) == "Satu"
    window.select_collection(None)
    assert window.model.rowCount() == 2


def test_tag_filter(qapp):
    window = MainWindow(repo=_RichRepo())
    window.select_tag("python")
    assert window.selected_tag() == "python"
    assert window.model.rowCount() == 1
    assert window.model.data(window.model.index(0, 0)) == "Dua"
    window.select_tag("python")  # klik lagi = bersihkan
    assert window.selected_tag() is None
    assert window.model.rowCount() == 2


def test_selection_updates_detail(qapp):
    window = MainWindow(repo=_RichRepo())
    item = window._all_items[0]
    window.detail_pane.set_item(item)
    assert window.detail_pane.title_text() == "Satu"
    assert "Smith" in window.detail_pane.field_text("Pembuat")
    assert window.detail_pane.field_text("Koleksi") == "Koleksi Uji"
    assert window.detail_pane.field_text("Tags") == "riset"


def test_semua_tag_item_clears_filter(qapp):
    window = MainWindow(repo=_RichRepo())
    window.select_tag("python")
    assert window.model.rowCount() == 1
    first_item = window.facet_sidebar._list.item(0)
    assert first_item.text().startswith("Semua Tag")
    window.facet_sidebar._on_clicked(first_item)
    assert window.selected_tag() is None
    assert window.model.rowCount() == 2


def test_clear_all_filters_button(qapp):
    window = MainWindow(repo=_RichRepo())
    window.select_collection("COLKEY1")
    window.select_tag("riset")
    window.search_input.setText("Satu")
    assert window.model.rowCount() == 1
    window._clear_filter_button.click()
    assert window.selected_tag() is None
    assert window.selected_collection_key() is None
    assert window.search_input.text() == ""
    assert window.model.rowCount() == 2
