"""Corpus snapshot ke Parquet untuk Khizana."""

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from khizana.db.duckdb_engine import CORPUS_STORE_DIR, DuckDBEngine


class CorpusSnapshot:
    """Simpan dan muat snapshot korpus ke/from berkas Parquet."""

    def __init__(self, engine: DuckDBEngine | None = None) -> None:
        self._engine = engine or DuckDBEngine()
        self._store_dir = CORPUS_STORE_DIR
        self._store_dir.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        table_name: str,
        path: Path | None = None,
    ) -> Path:
        """Simpan tabel DuckDB ke berkas Parquet.

        Args:
            table_name: Nama tabel di DuckDB.
            path: Path tujuan berkas Parquet. Jika None, gunakan
                  default di corpus_store/<table_name>.parquet.

        Returns:
            Path berkas Parquet yang tersimpan.
        """
        if path is None:
            path = self._store_dir / f"{table_name}.parquet"
        path.parent.mkdir(parents=True, exist_ok=True)

        rows = self._engine.execute(f"SELECT * FROM {table_name}")
        if not rows:
            # Tulis tabel kosong dengan skema minimal
            table = pa.table({})
        else:
            # Ambil nama kolom dari deskripsi cursor (tidak tersedia via fetchall)
            # Gunakan pendekatan berbeda: query dengan LIMIT 0 untuk skema
            schema_rows = self._engine.execute(
                f"SELECT * FROM {table_name} LIMIT 0"
            )
            # DuckDB execute returns list of tuples; we need column names
            # Re-query using description via connection
            conn = self._engine.connect()
            cur = conn.execute(f"SELECT * FROM {table_name} LIMIT 0")
            col_names = [desc[0] for desc in cur.description]
            table = pa.table({col: [row[i] for row in rows] for i, col in enumerate(col_names)})

        pq.write_table(table, str(path))
        return path

    def load(self, path: Path) -> list[dict]:
        """Muat berkas Parquet dan kembalikan sebagai daftar dict."""
        table = pq.read_table(str(path))
        return table.to_pylist()
