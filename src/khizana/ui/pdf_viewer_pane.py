"""Panel penampil PDF (halaman pertama via PyMuPDF, fallback teks)."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class PdfViewerPane(QWidget):
    """Tampilkan halaman pertama PDF sebagai gambar; beri keterangan bila gagal."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self._title_label = QLabel("Tidak ada dokumen")
        self._title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._image_label = QLabel("(belum ada PDF)")
        self._image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._image_label.setMinimumSize(260, 320)
        nav_row = QHBoxLayout()
        self._prev_button = QPushButton("‹ Sebelumnya")
        self._prev_button.clicked.connect(self.prev_page)
        self._page_label = QLabel("Halaman 0 dari 0")
        self._next_button = QPushButton("Berikutnya ›")
        self._next_button.clicked.connect(self.next_page)
        nav_row.addWidget(self._prev_button)
        nav_row.addWidget(self._page_label)
        nav_row.addWidget(self._next_button)
        layout.addWidget(self._title_label)
        layout.addWidget(self._image_label)
        layout.addLayout(nav_row)
        self._current_path: Path | None = None
        self._page_count = 0
        self._page_index = 0

    @property
    def current_path(self) -> Path | None:
        return self._current_path

    @property
    def page_count(self) -> int:
        return self._page_count

    @property
    def current_page(self) -> int:
        """Nomor halaman 1-based yang sedang ditampilkan."""
        return self._page_index + 1 if self._page_count else 0

    def page_label_text(self) -> str:
        return self._page_label.text()

    def _update_page_label(self) -> None:
        self._page_label.setText(f"Halaman {self.current_page} dari {self._page_count}")

    def title_text(self) -> str:
        return self._title_label.text()

    def placeholder_text(self) -> str:
        return self._image_label.text()

    def open_pdf(self, path: Path) -> bool:
        """Buka PDF dan render halaman pertama. False bila gagal/tidak ditemukan."""
        path = Path(path)
        self._current_path = path
        self._title_label.setText(path.name)
        self._page_count = 0
        self._page_index = 0
        self._update_page_label()
        if not path.exists():
            self._image_label.setText(f"Berkas tidak ditemukan: {path}")
            return False
        try:
            import pymupdf
        except ImportError:  # pragma: no cover
            import fitz as pymupdf

        try:
            with pymupdf.open(str(path)) as doc:
                self._page_count = doc.page_count
            if self._page_count == 0:
                self._image_label.setText("PDF kosong (tidak ada halaman)")
                self._update_page_label()
                return False
        except Exception as exc:  # noqa: BLE001
            self._image_label.setText(f"Gagal membuka PDF: {exc}")
            return False
        return self._render_page(0)

    def _render_page(self, index: int) -> bool:
        if self._current_path is None or not (0 <= index < self._page_count):
            return False
        try:
            import pymupdf
        except ImportError:  # pragma: no cover
            import fitz as pymupdf

        try:
            with pymupdf.open(str(self._current_path)) as doc:
                page = doc.load_page(index)
                pix = page.get_pixmap(dpi=100)
        except Exception as exc:  # noqa: BLE001
            self._image_label.setText(f"Gagal membuka PDF: {exc}")
            return False
        image = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888)
        self._image_label.setPixmap(QPixmap.fromImage(image))
        self._page_index = index
        self._update_page_label()
        return True

    def next_page(self) -> bool:
        if self._page_index + 1 >= self._page_count:
            return False
        return self._render_page(self._page_index + 1)

    def prev_page(self) -> bool:
        if self._page_index <= 0:
            return False
        return self._render_page(self._page_index - 1)
