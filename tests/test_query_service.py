"""Unit tests untuk khizana.search.query_service."""

from pathlib import Path

import fitz  # PyMuPDF

from khizana.search.pdf_indexer import PdfIndexer
from khizana.search.query_service import QueryService


def _make_pdf(path: Path, text: str) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    doc.save(str(path))
    doc.close()


def test_search_empty_query_returns_empty(tmp_path):
    indexer = PdfIndexer(index_dir=tmp_path / "tantivy_idx")
    qs = QueryService(index_dir=tmp_path / "tantivy_idx")
    assert qs.search("") == []
    assert qs.search("   ") == []


def test_search_returns_results(tmp_path):
    pdf_path = tmp_path / "contoh.pdf"
    _make_pdf(pdf_path, "Khizana adalah manajer referensi riset buatan Indonesia.")

    indexer = PdfIndexer(index_dir=tmp_path / "tantivy_idx")
    indexer.index_pdf(
        path=pdf_path,
        item_key="ABC123",
        title="Panduan Khizana",
        item_type="book",
    )
    indexer._index.reload()

    qs = QueryService(index_dir=tmp_path / "tantivy_idx")
    results = qs.search("Khizana", limit=10)
    assert len(results) >= 1
    assert results[0]["item_key"] == "ABC123"
    assert results[0]["title"] == "Panduan Khizana"
    assert "score" in results[0]


def test_search_no_match_returns_empty(tmp_path):
    indexer = PdfIndexer(index_dir=tmp_path / "tantivy_idx")
    qs = QueryService(index_dir=tmp_path / "tantivy_idx")
    results = qs.search("katayangtidakada", limit=10)
    assert results == []
