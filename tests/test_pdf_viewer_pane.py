"""Unit tests untuk khizana.ui.pdf_viewer_pane."""

import pymupdf

from khizana.ui.pdf_viewer_pane import PdfViewerPane


def test_open_missing_file_no_crash(qapp, tmp_path):
    pane = PdfViewerPane()
    ok = pane.open_pdf(tmp_path / "tidak_ada.pdf")
    assert ok is False
    assert "tidak_ada.pdf" in pane.title_text()
    assert "tidak ditemukan" in pane.placeholder_text().lower()


def test_open_real_pdf(qapp, tmp_path):
    pdf_path = tmp_path / "contoh.pdf"
    doc = pymupdf.open()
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


def test_pagination(qapp, tmp_path):
    pdf_path = tmp_path / "multi.pdf"
    doc = pymupdf.open()
    for text in ("Halaman satu", "Halaman dua", "Halaman tiga"):
        page = doc.new_page()
        page.insert_text((72, 72), text)
    doc.save(str(pdf_path))
    doc.close()

    pane = PdfViewerPane()
    assert pane.open_pdf(pdf_path) is True
    assert pane.page_count == 3
    assert pane.current_page == 1
    assert "Halaman 1 dari 3" in pane.page_label_text()

    assert pane.next_page() is True
    assert pane.current_page == 2
    assert pane.next_page() is True
    assert pane.current_page == 3
    assert pane.next_page() is False
    assert pane.current_page == 3

    assert pane.prev_page() is True
    assert pane.current_page == 2
