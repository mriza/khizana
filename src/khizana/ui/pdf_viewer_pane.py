"""Panel penampil PDF (halaman pertama via PyMuPDF, fallback teks)."""

from pathlib import Path

from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class PdfViewerPane(QWidget):
    """Tampilkan halaman pertama PDF sebagai gambar; beri keterangan bila gagal."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self._title_label = QLabel("Tidak ada dokumen")
        self._image_label = QLabel("(belum ada PDF)")
        layout.addWidget(self._title_label)
        layout.addWidget(self._image_label)
        self._current_path: Path | None = None

    @property
    def current_path(self) -> Path | None:
        return self._current_path

    def title_text(self) -> str:
        return self._title_label.text()

    def placeholder_text(self) -> str:
        return self._image_label.text()

    def open_pdf(self, path: Path) -> bool:
        """Buka PDF; kembalikan True bila halaman pertama berhasil dirender."""
        path = Path(path)
        self._current_path = path
        self._title_label.setText(path.name)
        if not path.exists():
            self._image_label.setText(f"Berkas tidak ditemukan: {path}")
            return False
        try:
            try:
                import pymupdf
            except ImportError:  # pragma: no cover
                import fitz as pymupdf

            doc = pymupdf.open(str(path))
            if doc.page_count == 0:
                doc.close()
                self._image_label.setText("PDF kosong (tidak ada halaman)")
                return False
            page = doc.load_page(0)
            pix = page.get_pixmap(dpi=100)
            doc.close()
            image = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888)
            self._image_label.setPixmap(QPixmap.fromImage(image))
            return True
        except Exception as exc:  # noqa: BLE001
            self._image_label.setText(f"Gagal membuka PDF: {exc}")
            return False
