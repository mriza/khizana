"""Unit tests untuk khizana.db.integrity_auditor.IntegrityAuditor."""

import sqlite3
from pathlib import Path

from khizana.core.state import READ_WRITE, AppState
from khizana.db.integrity_auditor import IntegrityAuditor
from khizana.db.sidecar_db import SidecarDB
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
    conn.commit()
    conn.close()


def test_audit_returns_dict(tmp_path):
    db_path = tmp_path / "zotero.sqlite"
    _make_test_db(db_path)
    state = AppState()
    state.force_mode(READ_WRITE)
    repo = ZoteroRepo(state)
    repo.open(db_path)
    sidecar = SidecarDB(data_dir=tmp_path)
    auditor = IntegrityAuditor(repo, sidecar)
    report = auditor.audit()
    assert isinstance(report, dict)
    assert report["zotero_accessible"] is True
    assert report["item_count"] == 2
    assert report["read_only"] is False
    assert report["sidecar_accessible"] is True
    assert report["ok"] is True
    repo.close()
    sidecar.close()
