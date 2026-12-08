"""Unit tests untuk khizana.ui.item_table_model."""

from khizana.core.models import Item, ItemType
from khizana.ui.item_table_model import ItemTableModel


def test_empty_model(qapp):
    model = ItemTableModel()
    assert model.rowCount() == 0
    assert model.columnCount() == 5


def test_set_items_and_data(qapp):
    model = ItemTableModel()
    model.set_items(
        [
            Item(
                item_id=1,
                key="ABC123",
                title="Contoh",
                item_type=ItemType.BOOK,
                creators=[{"lastName": "Smith", "firstName": "John"}],
                tags=["riset"],
                date="2023-05-01",
            ),
            {"key": "DEF456", "title": "Dict Item", "item_type": "book", "year": "2024", "date": "2024"},
        ]
    )
    assert model.rowCount() == 2
    assert model.data(model.index(0, 0)) == "Contoh"
    assert model.data(model.index(0, 1)) == "Smith, John"
    assert model.data(model.index(0, 2)) == "2023"
    assert model.data(model.index(0, 3)) == "Book"
    assert model.data(model.index(0, 4)) == "riset"
    assert model.data(model.index(1, 0)) == "Dict Item"
    assert model.data(model.index(1, 2)) == "2024"


def test_header_data(qapp):
    model = ItemTableModel()
    from PySide6.QtCore import Qt

    assert model.headerData(0, Qt.Orientation.Horizontal) == "Judul"
    assert model.headerData(99, Qt.Orientation.Horizontal) is None


def test_item_at_out_of_range(qapp):
    model = ItemTableModel()
    assert model.item_at(5) is None


def test_sort_by_title(qapp):
    from PySide6.QtCore import Qt

    model = ItemTableModel(
        [
            {"key": "B", "title": "Beta"},
            {"key": "A", "title": "Alpha"},
        ]
    )
    model.sort(0, Qt.SortOrder.AscendingOrder)
    assert model.data(model.index(0, 0)) == "Alpha"
    assert model.data(model.index(1, 0)) == "Beta"
