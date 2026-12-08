"""Engine DuckDB untuk analisis korpus Khizana."""

from pathlib import Path

import duckdb

from khizana.config import DATA_DIR

CORPUS_STORE_DIR = DATA_DIR / "corpus_store"


class DuckDBEngine:
    """Koneksi DuckDB terpadu untuk analisis korpus."""

    def __init__(self, db_path: Path | None = None) -> None:
        self._db_path = db_path or (CORPUS_STORE_DIR / "corpus.duckdb")
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: duckdb.DuckDBPyConnection | None = None

    def connect(self) -> duckdb.DuckDBPyConnection:
        if self._conn is None:
            self._conn = duckdb.connect(str(self._db_path))
        return self._conn

    def execute(self, query: str, params: list | None = None) -> list:
        conn = self.connect()
        if params:
            return conn.execute(query, params).fetchall()
        return conn.execute(query).fetchall()

    def register_parquet(self, path: Path, table_name: str) -> None:
        """Daftarkan berkas Parquet sebagai tabel DuckDB."""
        conn = self.connect()
        conn.execute(
            f"CREATE VIEW IF NOT EXISTS {table_name} AS "
            f"SELECT * FROM read_parquet('{path}')"
        )

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
