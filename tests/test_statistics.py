"""Unit tests untuk khizana.corpus.statistics."""

from khizana.corpus.statistics import CorpusStatistics
from khizana.db.duckdb_engine import DuckDBEngine


def _setup_corpus_table(engine: DuckDBEngine) -> None:
    engine.execute("""
        CREATE TABLE corpus (
            doc_id VARCHAR,
            term VARCHAR,
            token_count INTEGER
        )
    """)
    engine.execute(
        "INSERT INTO corpus VALUES ('d1', 'khizana', 5), ('d1', 'riset', 3), "
        "('d2', 'khizana', 4), ('d2', 'python', 6)"
    )


def test_corpus_statistics_empty(tmp_path):
    engine = DuckDBEngine(db_path=tmp_path / "empty.duckdb")
    stats = CorpusStatistics(engine)
    assert stats.doc_count() == 0
    assert stats.total_tokens() == 0
    assert stats.avg_tokens_per_doc() == 0.0
    assert stats.top_terms() == []
    engine.close()


def test_corpus_statistics_with_data(tmp_path):
    engine = DuckDBEngine(db_path=tmp_path / "stats.duckdb")
    _setup_corpus_table(engine)
    stats = CorpusStatistics(engine)

    assert stats.doc_count() == 4
    assert stats.total_tokens() == 18
    assert stats.avg_tokens_per_doc() == 4.5

    top = stats.top_terms(n=5)
    assert len(top) > 0
    assert top[0][0] == "khizana"
    assert top[0][1] == 2
    engine.close()


def test_corpus_statistics_top_terms_limit(tmp_path):
    engine = DuckDBEngine(db_path=tmp_path / "limit.duckdb")
    _setup_corpus_table(engine)
    stats = CorpusStatistics(engine)

    top = stats.top_terms(n=1)
    assert len(top) == 1
    engine.close()
