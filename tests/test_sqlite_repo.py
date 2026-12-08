"""Unit tests untuk khizana.db.sqlite_repo.ZoteroRepo."""

import sqlite3
from pathlib import Path

from khizana.core.state import READ_ONLY, READ_WRITE, AppState
from khizana.db.sqlite_repo import ZoteroRepo


def _make_test_db(path: Path) -> None:
    conn = sqlite3.connect(str(path))
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE itemTypes (itemTypeID INTEGER PRIMARY KEY, typeName TEXT)"
    )
    cur.execute(
        "CREATE TABLE items (itemID INTEGER PRIMARY KEY, itemTypeID INTEGER, "
        "key TEXT, libraryID INTEGER, dateAdded TEXT, dateModified TEXT)"
    )
    cur.execute(
        "CREATE TABLE fields (fieldID INTEGER PRIMARY KEY, fieldName TEXT)"
    )
    cur.execute(
        "CREATE TABLE itemData (itemID INTEGER, fieldID INTEGER, valueID INTEGER)"
    )
    cur.execute(
        "CREATE TABLE itemDataValues (valueID INTEGER PRIMARY KEY, value TEXT)"
    )
    cur.execute(
        "CREATE TABLE collections (collectionID INTEGER PRIMARY KEY, "
        "collectionName TEXT, key TEXT, parentCollectionID INTEGER, libraryID INTEGER)"
    )
    cur.execute(
        "CREATE TABLE creators (creatorID INTEGER PRIMARY KEY, firstName TEXT, lastName TEXT)"
    )
    cur.execute(
        "CREATE TABLE itemCreators (itemID INTEGER, creatorID INTEGER, creatorTypeID INTEGER, orderIndex INTEGER)"
    )
    cur.execute("CREATE TABLE tags (tagID INTEGER PRIMARY KEY, name TEXT, type INTEGER)")
    cur.execute("CREATE TABLE itemTags (itemID INTEGER, tagID INTEGER)")
    cur.execute(
        "CREATE TABLE collectionItems (collectionID INTEGER, itemID INTEGER, orderIndex INTEGER)"
    )
    cur.execute(
        "CREATE TABLE itemAttachments (itemID INTEGER, parentItemID INTEGER, path TEXT, contentType TEXT)"
    )
    cur.execute("INSERT INTO itemTypes VALUES (1, 'journalArticle')")
    cur.execute("INSERT INTO itemTypes VALUES (2, 'book')")
    cur.execute(
        "INSERT INTO items VALUES (1, 1, 'ABC123', 1, '2024-01-01', '2024-01-01')"
    )
    cur.execute(
        "INSERT INTO items VALUES (2, 2, 'DEF456', 1, '2024-01-02', '2024-01-02')"
    )
    cur.execute("INSERT INTO fields VALUES (1, 'title')")
    cur.execute("INSERT INTO itemData VALUES (1, 1, 1)")
    cur.execute("INSERT INTO itemData VALUES (2, 1, 2)")
    cur.execute("INSERT INTO itemDataValues VALUES (1, 'Contoh Artikel')")
    cur.execute("INSERT INTO itemDataValues VALUES (2, 'Contoh Buku')")
    cur.execute("INSERT INTO creators VALUES (1, 'John', 'Smith')")
    cur.execute("INSERT INTO itemCreators VALUES (1, 1, 1, 0)")
    cur.execute("INSERT INTO tags VALUES (1, 'riset', 0)")
    cur.execute("INSERT INTO itemTags VALUES (1, 1)")
    cur.execute("INSERT INTO collections VALUES (10, 'Koleksi Uji', 'COLKEY1', NULL, 1)")
    cur.execute("INSERT INTO collectionItems VALUES (10, 1, 0)")
    cur.execute("INSERT INTO fields VALUES (2, 'date')")
    cur.execute("INSERT INTO itemData VALUES (1, 2, 3)")
    cur.execute("INSERT INTO itemDataValues VALUES (3, '2024-05-01')")
    conn.commit()
    conn.close()


def test_get_items(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    items = repo.get_items()
    assert len(items) == 2
    assert items[0].key == "ABC123"
    assert items[0].title == "Contoh Artikel"
    assert items[1].key == "DEF456"
    assert items[1].title == "Contoh Buku"
    # enrichment ala Zotero
    assert items[0].creators == [{"firstName": "John", "lastName": "Smith"}]
    assert items[0].tags == ["riset"]
    assert items[0].collections == ["Koleksi Uji"]
    assert items[0].collection_keys == ["COLKEY1"]
    assert items[0].date == "2024-05-01"
    assert items[1].creators == []
    repo.close()


def test_get_collections_and_tags(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    collections = repo.get_collections()
    assert len(collections) == 1
    assert collections[0]["name"] == "Koleksi Uji"
    assert collections[0]["key"] == "COLKEY1"
    assert collections[0]["item_count"] == 1
    assert repo.get_tags() == [("riset", 1)]
    repo.close()


def test_open_nonexistent_db_does_not_crash(tmp_path):
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = ZoteroRepo(state)
    repo.open(tmp_path / "tidak_ada.sqlite")
    assert repo.get_items() == []
    repo.close()


def test_write_blocked_when_read_only(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_ONLY)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    assert repo.write_blocked() is True
    repo.close()


def test_write_blocked_false_when_read_write(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    assert repo.write_blocked() is False
    repo.close()


def test_write_item_raises_when_read_only(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_ONLY)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    from khizana.core.models import Item

    item = Item(item_id=99, key="NEW1")
    try:
        repo.write_item(item)
    except PermissionError:
        repo.close()
        return
    repo.close()
    raise AssertionError("write_item harus menolak saat READ_ONLY")


def test_write_item_success_and_snapshot(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    from khizana.core.models import Item, ItemType

    item = Item(item_id=0, key="NEW001", title="Item Baru", item_type=ItemType.JOURNAL_ARTICLE)
    repo.write_item(item)
    assert item.item_id not in (0, None)
    items = repo.get_items()
    assert len(items) == 3
    assert any(i.key == "NEW001" and i.title == "Item Baru" for i in items)
    assert state.snapshot_taken_this_session() is True
    baks = list(tmp_path.glob("zotero.sqlite.bak.*"))
    assert len(baks) == 1
    repo.close()


def test_write_item_snapshot_only_once(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    from khizana.core.models import Item

    repo.write_item(Item(item_id=0, key="Satu1", title="Satu"))
    repo.write_item(Item(item_id=0, key="Dua22", title="Dua"))
    baks = list(tmp_path.glob("zotero.sqlite.bak.*"))
    assert len(baks) == 1
    assert len(repo.get_items()) == 4
    repo.close()


def test_open_wal_database_readonly(tmp_path):
    """DB WAL (seperti milik Zotero) harus bisa dibaca dalam mode READ_ONLY."""
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.close()

    state = AppState()
    state.force_mode(READ_ONLY)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    items = repo.get_items()
    assert len(items) == 2
    repo.close()
