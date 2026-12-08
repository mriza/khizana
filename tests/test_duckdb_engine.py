"""Unit tests untuk khizana.db.duckdb_engine."""

from pathlib import Path

from khizana.db.duckdb_engine import DuckDBEngine


def test_duckdb_engine_execute(tmp_path):
    db_path = tmp_path / "test.duckdb"
    engine = DuckDBEngine(db_path=db_path)
    result = engine.execute("SELECT 1 AS angka")
    assert result == [(1,)]
    engine.close()


def test_duckdb_engine_params(tmp_path):
    db_path = tmp_path / "test.duckdb"
    engine = DuckDBEngine(db_path=db_path)
    result = engine.execute("SELECT ? AS angka", [42])
    assert result == [(42,)]
    engine.close()


def test_duckdb_engine_register_parquet(tmp_path):
    db_path = tmp_path / "test.duckdb"
    engine = DuckDBEngine(db_path=db_path)
    import pyarrow as pa
    import pyarrow.parquet as pq

    table = pa.table({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    parquet_path = tmp_path / "data.parquet"
    pq.write_table(table, str(parquet_path))

    engine.register_parquet(parquet_path, "my_table")
    result = engine.execute("SELECT COUNT(*) FROM my_table")
    assert result == [(3,)]
    engine.close()
