"""Skema Tantivy untuk pencarian teks lengkap Khizana."""

from pathlib import Path

import tantivy

from khizana.config import DATA_DIR

SEARCH_INDEX_DIR = DATA_DIR / "tantivy_idx"


def build_schema() -> tantivy.Schema:
    """Bangun skema Tantivy untuk indeks item referensi.

    Field:
      - item_key: teks yang disimpan (stored), kunci item Zotero (mis. ABC123)
      - title: teks yang diindeks dan disimpan (stored)
      - content: teks yang diindeks (isi PDF, abstrak, catatan)
      - path: path file yang disimpan (stored)
      - item_type: tipe item yang disimpan (stored)
    """
    builder = tantivy.SchemaBuilder()
    builder.add_text_field("item_key", stored=True)
    builder.add_text_field("title", stored=True)
    builder.add_text_field("content")
    builder.add_text_field("path", stored=True)
    builder.add_text_field("item_type", stored=True)
    return builder.build()
