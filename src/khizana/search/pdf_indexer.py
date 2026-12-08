"""Pengindeks PDF untuk Khizana menggunakan PyMuPDF dan Tantivy."""

from pathlib import Path

try:
    import pymupdf
except ImportError:  # pragma: no cover - dependensi lama
    import fitz as pymupdf

import tantivy

from khizana.config import DATA_DIR
from khizana.search.tantivy_schema import SEARCH_INDEX_DIR, build_schema


class PdfIndexer:
    """Mengindeks berkas PDF ke dalam indeks Tantivy."""

    def __init__(self, index_dir: Path | None = None) -> None:
        self._index_dir = index_dir or SEARCH_INDEX_DIR
        self._index_dir.mkdir(parents=True, exist_ok=True)
        self._schema = build_schema()
        self._index = tantivy.Index(self._schema, str(self._index_dir))

    def _extract_text(self, path: Path) -> str:
        """Ekstrak teks dari berkas PDF. Mengembalikan string kosong jika gagal."""
        try:
            doc = pymupdf.open(str(path))
            parts: list[str] = []
            for page in doc:
                parts.append(page.get_text())
            doc.close()
            return "\n".join(parts)
        except Exception:  # noqa: BLE001
            return ""

    def index_pdf(
        self,
        path: Path,
        item_key: str,
        title: str,
        item_type: str = "other",
    ) -> bool:
        """Indeks satu berkas PDF. Kembalikan True jika berhasil."""
        if not path.exists():
            return False
        content = self._extract_text(path)
        writer = self._index.writer()
        doc = tantivy.Document()
        doc.add_text("item_key", item_key)
        doc.add_text("title", title)
        doc.add_text("content", content)
        doc.add_text("path", str(path))
        doc.add_text("item_type", item_type)
        writer.add_document(doc)
        writer.commit()
        return True

    def rebuild_index_from_items(
        self, items: list[dict]
    ) -> int:
        """Indeks ulang sejumlah item dari daftar dict.

        Setiap dict harus memiliki kunci: item_key, title, path, item_type.
        Kembalikan jumlah dokumen yang berhasil diindeks.
        """
        writer = self._index.writer()
        count = 0
        for item in items:
            path = Path(item.get("path", ""))
            content = self._extract_text(path) if path.exists() else ""
            doc = tantivy.Document()
            doc.add_text("item_key", item.get("item_key", ""))
            doc.add_text("title", item.get("title", ""))
            doc.add_text("content", content)
            doc.add_text("path", str(path))
            doc.add_text("item_type", item.get("item_type", "other"))
            writer.add_document(doc)
            count += 1
        writer.commit()
        return count
