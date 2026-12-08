"""Repositori read-only untuk zotero.sqlite (tidak mengubah skema asli)."""

import shutil
import sqlite3
from datetime import datetime, timezone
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
        """Menulis item baru — ditolak saat READ_ONLY.

        Pada transaksi tulis pertama sesi (mode READ_WRITE), buat snapshot
        backup `zotero.sqlite.bak.<timestamp>` terlebih dahulu.
        """
        if self.write_blocked():
            raise PermissionError(
                "Tulis zotero.sqlite diblokir: Zotero sedang berjalan (READ_ONLY)"
            )
        if self._conn is None:
            raise RuntimeError("Database belum dibuka")
        self._ensure_snapshot()
        cur = self._conn.cursor()
        type_value = item.item_type.value if hasattr(item.item_type, "value") else str(item.item_type)
        cur.execute("SELECT itemTypeID FROM itemTypes WHERE typeName = ?", (type_value,))
        row = cur.fetchone()
        if row is None:
            cur.execute("SELECT itemTypeID FROM itemTypes ORDER BY itemTypeID LIMIT 1")
            row = cur.fetchone()
        type_id = row[0] if row else 1
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        cur.execute(
            "INSERT INTO items (itemTypeID, key, libraryID, dateAdded, dateModified) "
            "VALUES (?, ?, ?, ?, ?)",
            (type_id, item.key, item.library_id, now, now),
        )
        new_id = cur.lastrowid
        try:
            item.item_id = new_id  # type: ignore[assignment]
        except Exception:  # noqa: BLE001
            pass
        if item.title:
            try:
                cur.execute("SELECT fieldID FROM fields WHERE fieldName = 'title'")
                frow = cur.fetchone()
                if frow is not None:
                    cur.execute(
                        "INSERT INTO itemData (itemID, fieldID, value) VALUES (?, ?, ?)",
                        (new_id, frow[0], item.title),
                    )
            except sqlite3.Error:
                pass
        self._conn.commit()

    def _ensure_snapshot(self) -> None:
        """Buat snapshot backup sebelum transaksi tulis pertama sesi."""
        if self._path is None or not self._path.exists():
            return
        if self._app_state.snapshot_taken_this_session():
            return
        dest = self._app_state.snapshot_path(self._path)
        self._conn.commit() if self._conn else None
        shutil.copy2(self._path, dest)
        self._app_state.mark_snapshot_taken()
