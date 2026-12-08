"""Unit tests untuk khizana.corpus.snapshot."""

from pathlib import Path

from khizana.db.duckdb_engine import DuckDBEngine
from khizana.corpus.snapshot import CorpusSnapshot


def _setup_corpus_table(engine: DuckDBEngine) -> None:
    engine.execute("""
        CREATE TABLE corpus (
            doc_id VARCHAR,
            title VARCHAR,
            content VARCHAR
        )
    """)
    engine.execute(
        "INSERT INTO corpus VALUES "
        "('d1', 'Judul Satu', 'Isi konten dokumen pertama'), "
        "('d2', 'Judul Dua', 'Isi konten dokumen kedua')"
    )


def test_corpus_snapshot_save_and_load(tmp_path):
    db_path = tmp_path / "snapshot.duckdb"
    engine = DuckDBEngine(db_path=db_path)
    _setup_corpus_table(engine)

    snapshot = CorpusSnapshot(engine=engine)
    parquet_path = tmp_path / "corpus.parquet"
    saved_path = snapshot.save("corpus", path=parquet_path)

    assert saved_path == parquet_path
    assert parquet_path.exists()

    loaded = snapshot.load(parquet_path)
    assert len(loaded) == 2
    assert loaded[0]["doc_id"] == "d1"
    assert loaded[0]["title"] == "Judul Satu"
    assert loaded[1]["doc_id"] == "d2"
    assert loaded[1]["title"] == "Judul Dua"

    engine.close()


def test_corpus_snapshot_default_path(tmp_path):
    db_path = tmp_path / "default.duckdb"
    engine = DuckDBEngine(db_path=db_path)
    _setup_corpus_table(engine)

    snapshot = CorpusSnapshot(engine=engine)
    saved_path = snapshot.save("corpus")

    assert saved_path.name == "corpus.parquet"
    assert saved_path.exists()

    loaded = snapshot.load(saved_path)
    assert len(loaded) == 2

    engine.close()
