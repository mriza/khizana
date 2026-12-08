"""SQLite sidecar Khizana untuk fitur tambahan (Smart Collections, dst.)."""

import sqlite3
from pathlib import Path

from khizana.config import DATA_DIR, SIDECAR_DB_NAME


class SidecarDB:
    """Key-value sidecar di direktori data Khizana. Tidak terkena batasan READ_ONLY zotero.sqlite."""

    def __init__(self, data_dir: Path | None = None) -> None:
        self._data_dir = data_dir or DATA_DIR
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._db_path = self._data_dir / SIDECAR_DB_NAME
        self._conn: sqlite3.Connection | None = None

    def _connect(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(str(self._db_path))
            self.init_schema()
        return self._conn

    def init_schema(self) -> None:
        conn = self._connect()
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS kv_store (
                key   TEXT PRIMARY KEY,
                value TEXT
            )
            """
        )
        conn.commit()

    def get(self, key: str) -> str | None:
        conn = self._connect()
        cur = conn.execute("SELECT value FROM kv_store WHERE key = ?", (key,))
        row = cur.fetchone()
        return row[0] if row else None

    def set(self, key: str, value: str) -> None:
        conn = self._connect()
        conn.execute(
            "INSERT OR REPLACE INTO kv_store (key, value) VALUES (?, ?)",
            (key, value),
        )
        conn.commit()

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
