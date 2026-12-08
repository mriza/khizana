"""Statistik deskriptif untuk corpus Khizana."""

from khizana.db.duckdb_engine import DuckDBEngine


class CorpusStatistics:
    """Menghitung statistik deskriptif dari tabel korpus melalui DuckDB."""

    def __init__(self, engine: DuckDBEngine) -> None:
        self._engine = engine

    def _table_exists(self, table_name: str) -> bool:
        result = self._engine.execute(
            "SELECT COUNT(*) FROM information_schema.tables "
            "WHERE table_name = ?",
            [table_name],
        )
        return result[0][0] > 0 if result else False

    def doc_count(self, table_name: str = "corpus") -> int:
        if not self._table_exists(table_name):
            return 0
        result = self._engine.execute(f"SELECT COUNT(*) FROM {table_name}")
        return result[0][0] if result else 0

    def total_tokens(self, table_name: str = "corpus") -> int:
        if not self._table_exists(table_name):
            return 0
        result = self._engine.execute(
            f"SELECT SUM(token_count) FROM {table_name}"
        )
        return int(result[0][0]) if result and result[0][0] is not None else 0

    def avg_tokens_per_doc(self, table_name: str = "corpus") -> float:
        count = self.doc_count(table_name)
        if count == 0:
            return 0.0
        total = self.total_tokens(table_name)
        return total / count

    def top_terms(
        self, table_name: str = "corpus", n: int = 20
    ) -> list[tuple[str, int]]:
        if not self._table_exists(table_name):
            return []
        result = self._engine.execute(
            f"SELECT term, COUNT(*) AS freq FROM {table_name} "
            f"GROUP BY term ORDER BY freq DESC LIMIT {n}"
        )
        return [(row[0], int(row[1])) for row in result]
