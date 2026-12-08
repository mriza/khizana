"""Unit tests untuk khizana.ui.item_detail_pane."""

from khizana.core.models import Item, ItemType
from khizana.ui.item_detail_pane import ItemDetailPane


def test_set_item_populates_fields(qapp):
    pane = ItemDetailPane()
    item = Item(
        item_id=1,
        key="ABC123",
        title="Judul Uji",
        item_type=ItemType.JOURNAL_ARTICLE,
        creators=[{"lastName": "Smith", "firstName": "John"}],
        collections=["Koleksi Uji"],
        tags=["riset", "python"],
        date="2024-05-01",
        doi="10.1000/xyz",
        abstract="Abstrak singkat.",
    )
    pane.set_item(item)
    assert pane.title_text() == "Judul Uji"
    assert pane.field_text("Tipe Item") == "Journal Article"
    assert "Smith" in pane.field_text("Pembuat")
    assert pane.field_text("Tanggal") == "2024"
    assert pane.field_text("DOI") == "10.1000/xyz"
    assert pane.field_text("Koleksi") == "Koleksi Uji"
    assert pane.field_text("Tags") == "riset, python"
    assert pane.field_text("Abstrak") == "Abstrak singkat."


def test_set_none_clears(qapp):
    pane = ItemDetailPane()
    pane.set_item(Item(item_id=1, key="A", title="T"))
    pane.set_item(None)
    assert "Tidak ada item" in pane.title_text()
    assert pane.field_text("Pembuat") == ""


def test_open_attachment_missing_file(qapp):
    pane = ItemDetailPane()
    pane.set_item(Item(item_id=1, key="A", title="T"))
    assert pane.open_attachment() is False
