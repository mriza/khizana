"""Unit tests untuk khizana.ui.main_window dan khizana.main."""

from khizana.core.models import Item, ItemType
from khizana.core.state import AppState, READ_ONLY, READ_WRITE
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
