"""Unit tests untuk khizana.search.pdf_indexer."""

from pathlib import Path

import fitz  # PyMuPDF

from khizana.search.pdf_indexer import PdfIndexer


def _make_pdf(path: Path, text: str) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    doc.save(str(path))
    doc.close()


def test_index_pdf_creates_index(tmp_path):
    pdf_path = tmp_path / "contoh.pdf"
    _make_pdf(pdf_path, "Ini adalah isi contoh untuk pengujian pencarian.")

    index_dir = tmp_path / "tantivy_idx"
    indexer = PdfIndexer(index_dir=index_dir)
    ok = indexer.index_pdf(
        path=pdf_path,
        item_key="ABC123",
        title="Contoh Dokumen",
        item_type="journalArticle",
    )
    assert ok is True
    assert index_dir.exists()


def test_index_nonexistent_pdf_returns_false(tmp_path):
    indexer = PdfIndexer(index_dir=tmp_path / "tantivy_idx")
    ok = indexer.index_pdf(
        path=tmp_path / "tidak_ada.pdf",
        item_key="XYZ",
        title="Tidak Ada",
    )
    assert ok is False


def test_rebuild_index_from_items(tmp_path):
    pdf_path = tmp_path / "contoh.pdf"
    _make_pdf(pdf_path, "Konten untuk rebuild index.")

    index_dir = tmp_path / "tantivy_idx"
    indexer = PdfIndexer(index_dir=index_dir)
    count = indexer.rebuild_index_from_items(
        [
            {
                "item_key": "ABC123",
                "title": "Contoh Dokumen",
                "path": str(pdf_path),
                "item_type": "journalArticle",
            }
        ]
    )
    assert count == 1
