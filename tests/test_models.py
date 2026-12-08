"""Unit tests untuk khizana.core.models."""

from khizana.core.models import Collection, Item, ItemType


def test_item_creation():
    item = Item(
        item_id=1,
        key="ABC123",
        title="Contoh Judul",
        item_type=ItemType.JOURNAL_ARTICLE,
    )
    assert item.key == "ABC123"
    assert item.title == "Contoh Judul"
    assert item.item_type == ItemType.JOURNAL_ARTICLE


def test_item_defaults():
    item = Item(item_id=1, key="XYZ999")
    assert item.title == ""
    assert item.item_type == ItemType.OTHER
    assert item.creators == []


def test_collection_creation():
    col = Collection(collection_id=1, key="COL1", name="Koleksi Saya")
    assert col.name == "Koleksi Saya"
    assert col.parent_id is None


def test_collection_with_parent():
    col = Collection(
        collection_id=2, key="COL2", name="Subkoleksi", parent_id=1
    )
    assert col.parent_id == 1
