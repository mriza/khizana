"""Unit tests untuk khizana.db.sqlite_repo.ZoteroRepo."""

import sqlite3
from pathlib import Path

from khizana.core.state import AppState, READ_ONLY, READ_WRITE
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
        "CREATE TABLE itemData (itemID INTEGER, fieldID INTEGER, value TEXT)"
    )
    cur.execute(
        "CREATE TABLE collections (collectionID INTEGER PRIMARY KEY, "
        "collectionName TEXT, key TEXT, parentCollectionID INTEGER, libraryID INTEGER)"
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
    cur.execute("INSERT INTO itemData VALUES (1, 1, 'Contoh Artikel')")
    cur.execute("INSERT INTO itemData VALUES (2, 1, 'Contoh Buku')")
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
