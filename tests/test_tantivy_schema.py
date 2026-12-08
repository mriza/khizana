"""Unit tests untuk khizana.search.tantivy_schema."""

from khizana.search.tantivy_schema import build_schema


def test_build_schema_returns_schema():
    schema = build_schema()
    assert schema is not None
