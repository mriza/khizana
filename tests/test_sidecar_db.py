"""Unit tests untuk khizana.db.sidecar_db.SidecarDB."""

from pathlib import Path

from khizana.db.sidecar_db import SidecarDB


def test_set_and_get(tmp_path):
    db = SidecarDB(data_dir=tmp_path)
    db.set("smart_collection_1", "query:year>2020")
    assert db.get("smart_collection_1") == "query:year>2020"
    db.close()


def test_get_missing_key_returns_none(tmp_path):
    db = SidecarDB(data_dir=tmp_path)
    assert db.get("tidak_ada") is None
    db.close()


def test_set_overwrites(tmp_path):
    db = SidecarDB(data_dir=tmp_path)
    db.set("key", "lama")
    db.set("key", "baru")
    assert db.get("key") == "baru"
    db.close()


def test_persists_across_instances(tmp_path):
    db_path = tmp_path / "khizana_sidecar.sqlite"
    db1 = SidecarDB(data_dir=tmp_path)
    db1.set("persist", "ya")
    db1.close()

    db2 = SidecarDB(data_dir=tmp_path)
    assert db2.get("persist") == "ya"
    db2.close()
    assert db_path.exists()
