"""Unit tests untuk khizana.ui.pdf_viewer_pane."""

import fitz  # PyMuPDF

from khizana.ui.pdf_viewer_pane import PdfViewerPane


def test_open_missing_file_no_crash(qapp, tmp_path):
    pane = PdfViewerPane()
    ok = pane.open_pdf(tmp_path / "tidak_ada.pdf")
    assert ok is False
    assert "tidak_ada.pdf" in pane.title_text()
    assert "tidak ditemukan" in pane.placeholder_text().lower()


def test_open_real_pdf(qapp, tmp_path):
    pdf_path = tmp_path / "contoh.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Halo Khizana")
    doc.save(str(pdf_path))
    doc.close()

    pane = PdfViewerPane()
    ok = pane.open_pdf(pdf_path)
    assert ok is True
    assert pane.current_path == pdf_path
    assert pane.title_text() == "contoh.pdf"


def test_initial_placeholder(qapp):
    pane = PdfViewerPane()
    assert pane.current_path is None
    assert "Tidak ada dokumen" in pane.title_text()
