"""Repositori read-only untuk zotero.sqlite (tidak mengubah skema asli)."""

import sqlite3
from pathlib import Path

from khizana.core.models import Item, ItemType
from khizana.core.state import AppState


class ZoteroRepo:
    """Akses baca ke zotero.sqlite. Tulis diblokir saat mode READ_ONLY."""

    def __init__(self, app_state: AppState) -> None:
        self._app_state = app_state
        self._conn: sqlite3.Connection | None = None
        self._path: Path | None = None

    def open(self, path: Path) -> None:
        self._path = path
        if not path.exists():
            self._conn = None
            return
        if self._app_state.is_read_only():
            uri = f"file:{path}?mode=ro&nolock=1"
            self._conn = sqlite3.connect(uri, uri=True)
        else:
            self._conn = sqlite3.connect(str(path))

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def write_blocked(self) -> bool:
        return self._app_state.is_read_only()

    def get_items(self) -> list[Item]:
        if self._conn is None:
            return []
        cur = self._conn.cursor()
        # Ambil item dengan tipe dan judul (fieldName='title')
        cur.execute(
            """
            SELECT i.itemID, i.key, it.typeName,
                   COALESCE(td.value, '') AS title
            FROM items i
            LEFT JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
            LEFT JOIN fields f ON f.fieldName = 'title'
            LEFT JOIN itemData td ON td.itemID = i.itemID AND td.fieldID = f.fieldID
            ORDER BY i.itemID
            """
        )
        rows = cur.fetchall()
        items: list[Item] = []
        for item_id, key, type_name, title in rows:
            try:
                item_type = ItemType(type_name or ItemType.OTHER)
            except ValueError:
                item_type = ItemType.OTHER
            items.append(
                Item(
                    item_id=item_id,
                    key=key or "",
                    title=title or "",
                    item_type=item_type,
                )
            )
        return items

    def write_item(self, item: Item) -> None:
        """Menulis item — ditolak saat mode READ_ONLY."""
        if self.write_blocked():
            raise PermissionError(
                "Tulis zotero.sqlite diblokir: Zotero sedang berjalan (READ_ONLY)"
            )
        if self._conn is None:
            raise RuntimeError("Database belum dibuka")
        # Placeholder untuk implementasi tulis lanjutan
        raise NotImplementedError("write_item belum diimplementasikan di Fase 1")
