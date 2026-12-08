"""Layanan kueri untuk pencarian Tantivy."""

from pathlib import Path

import tantivy

from khizana.config import DATA_DIR
from khizana.search.tantivy_schema import SEARCH_INDEX_DIR, build_schema


class QueryService:
    """Telusuri indeks Tantivy dan kembalikan hasil terstruktur."""

    def __init__(self, index_dir: Path | None = None) -> None:
        self._index_dir = index_dir or SEARCH_INDEX_DIR
        self._schema = build_schema()
        self._index_dir.mkdir(parents=True, exist_ok=True)
        if tantivy.Index.exists(str(self._index_dir)):
            self._index = tantivy.Index.open(str(self._index_dir))
        else:
            self._index = tantivy.Index(self._schema, str(self._index_dir))
        self._searcher = self._index.searcher()
        self._index.reload()

    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Telusuri indeks dan kembalikan daftar hasil.

        Setiap hasil berisi: item_key, title, snippet, score.
        """
        if not query or not query.strip():
            return []
        try:
            q = self._index.parse_query(
                query.strip(),
                default_field_names=["title", "content"],
            )
        except Exception:  # noqa: BLE001
            return []

        result = self._searcher.search(q, limit)
        hits: list[dict] = []
        if not result.hits:
            return hits

        snippet_gen = tantivy.SnippetGenerator.create(
            self._searcher, q, self._schema, "content"
        )

        for score, addr in result.hits:
            doc = self._searcher.doc(addr)
            item_key = doc.get_first("item_key") or ""
            title = doc.get_first("title") or ""
            snippet_obj = snippet_gen.snippet_from_doc(doc)
            snippet_text = snippet_obj.fragment() if snippet_obj else ""
            hits.append(
                {
                    "item_key": str(item_key),
                    "title": str(title),
                    "snippet": str(snippet_text),
                    "score": float(score),
                }
            )
        return hits

    def refresh(self) -> None:
        """Muat ulang indeks agar perubahan terbaru terlihat oleh pencarian."""
        self._index.reload()
        self._searcher = self._index.searcher()
