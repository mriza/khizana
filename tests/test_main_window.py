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
    assert any("book" in n for n in window.facet_sidebar.facet_names())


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
    assert header.sectionResizeMode(1) == QHeaderView.ResizeMode.Stretch


def test_load_error_surfaced(qapp):
    class _BadRepo:
        def get_items(self):
            raise RuntimeError("boom db")

    window = MainWindow(repo=_BadRepo())
    assert window.load_error() is not None
    assert "boom db" in window.load_error()
