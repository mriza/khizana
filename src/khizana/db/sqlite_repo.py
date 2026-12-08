"""Repositori read-only untuk zotero.sqlite (tidak mengubah skema asli)."""

import shutil
import sqlite3
from datetime import UTC, datetime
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
            self._conn = self._open_readonly(path)
        else:
            self._conn = sqlite3.connect(str(path))

    @staticmethod
    def _open_readonly(path: Path) -> sqlite3.Connection:
        """Buka DB read-only dengan fallback berlapis.

        `nolock=1` gagal pada database WAL yang sedang aktif (mis. milik
        Zotero), jadi urutannya: ro+nolock -> ro -> immutable.
        """
        uris = [
            f"file:{path}?mode=ro&nolock=1",
            f"file:{path}?mode=ro",
            f"file:{path}?immutable=1",
        ]
        last_exc: Exception | None = None
        for uri in uris:
            conn = None
            try:
                conn = sqlite3.connect(uri, uri=True)
                conn.execute("PRAGMA schema_version").fetchone()
                return conn
            except sqlite3.Error as exc:
                last_exc = exc
                if conn is not None:
                    conn.close()
        assert last_exc is not None
        raise last_exc

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def write_blocked(self) -> bool:
        return self._app_state.is_read_only()

    def _safe_rows(self, sql: str, params: tuple = ()) -> list[tuple]:
        """Jalankan query; kegagalan skema menghasilkan daftar kosong."""
        if self._conn is None:
            return []
        try:
            cur = self._conn.cursor()
            cur.execute(sql, params)
            return cur.fetchall()
        except sqlite3.Error:
            return []

    def get_items(self) -> list[Item]:
        if self._conn is None:
            return []
        cur = self._conn.cursor()
        cur.execute(
            """
            SELECT i.itemID, i.key, it.typeName,
                   COALESCE(idv.value, '') AS title,
                   i.dateAdded, i.dateModified
            FROM items i
            LEFT JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
            LEFT JOIN fields f ON f.fieldName = 'title'
            LEFT JOIN itemData td ON td.itemID = i.itemID AND td.fieldID = f.fieldID
            LEFT JOIN itemDataValues idv ON idv.valueID = td.valueID
            ORDER BY i.itemID
            """
        )
        rows = cur.fetchall()

        # Field tambahan (date, DOI, abstractNote) dalam satu query batch
        extra_fields: dict[int, dict[str, str]] = {}
        for item_id, field_name, value in self._safe_rows(
            """
            SELECT td.itemID, f.fieldName, idv.value
            FROM itemData td
            JOIN fields f ON f.fieldID = td.fieldID
            JOIN itemDataValues idv ON idv.valueID = td.valueID
            WHERE f.fieldName IN ('date', 'DOI', 'abstractNote', 'url')
            """
        ):
            extra_fields.setdefault(item_id, {})[field_name] = value or ""

        creators_by_item: dict[int, list[dict]] = {}
        for item_id, first, last in self._safe_rows(
            """
            SELECT ic.itemID, c.firstName, c.lastName
            FROM itemCreators ic
            JOIN creators c ON c.creatorID = ic.creatorID
            ORDER BY ic.itemID, ic.orderIndex
            """
        ):
            creators_by_item.setdefault(item_id, []).append(
                {"firstName": first or "", "lastName": last or ""}
            )

        tags_by_item: dict[int, list[str]] = {}
        for item_id, tag_name in self._safe_rows(
            """
            SELECT it.itemID, t.name
            FROM itemTags it
            JOIN tags t ON t.tagID = it.tagID
            ORDER BY it.itemID, t.name
            """
        ):
            tags_by_item.setdefault(item_id, []).append(tag_name or "")

        collections_by_item: dict[int, list[str]] = {}
        collection_keys_by_item: dict[int, list[str]] = {}
        for item_id, col_key, col_name in self._safe_rows(
            """
            SELECT ci.itemID, c.key, c.collectionName
            FROM collectionItems ci
            JOIN collections c ON c.collectionID = ci.collectionID
            ORDER BY ci.itemID, c.collectionName
            """
        ):
            collections_by_item.setdefault(item_id, []).append(col_name or "")
            collection_keys_by_item.setdefault(item_id, []).append(col_key or "")

        attachments_by_parent: dict[int, Path] = {}
        if self._path is not None:
            storage_dir = self._path.parent / "storage"
            for parent_id, att_key, att_path in self._safe_rows(
                """
                SELECT ia.parentItemID, ai.key, ia.path
                FROM itemAttachments ia
                JOIN items ai ON ai.itemID = ia.itemID
                WHERE ia.parentItemID IS NOT NULL AND ia.path IS NOT NULL
                """
            ):
                filename = str(att_path).split(":", 1)[-1].split("/")[-1]
                if filename:
                    attachments_by_parent[parent_id] = storage_dir / str(att_key) / filename

        items: list[Item] = []
        for item_id, key, type_name, title, date_added, date_modified in rows:
            try:
                item_type = ItemType(type_name or ItemType.OTHER.value)
            except ValueError:
                item_type = ItemType.OTHER
            extra = extra_fields.get(item_id, {})
            items.append(
                Item(
                    item_id=item_id,
                    key=key or "",
                    title=title or "",
                    item_type=item_type,
                    creators=creators_by_item.get(item_id, []),
                    collections=collections_by_item.get(item_id, []),
                    collection_keys=collection_keys_by_item.get(item_id, []),
                    tags=tags_by_item.get(item_id, []),
                    date_added=date_added,
                    date_modified=date_modified,
                    date=extra.get("date") or None,
                    doi=extra.get("DOI") or None,
                    abstract=extra.get("abstractNote", ""),
                    attachment_path=attachments_by_parent.get(item_id),
                )
            )
        return items

    def get_collections(self) -> list[dict]:
        """Daftar koleksi beserta jumlah item langsung di dalamnya."""
        rows = self._safe_rows(
            """
            SELECT c.collectionID, c.key, c.collectionName, c.parentCollectionID,
                   COUNT(ci.itemID) AS item_count
            FROM collections c
            LEFT JOIN collectionItems ci ON ci.collectionID = c.collectionID
            GROUP BY c.collectionID
            ORDER BY c.collectionName
            """
        )
        return [
            {
                "collection_id": r[0],
                "key": r[1] or "",
                "name": r[2] or "",
                "parent_id": r[3],
                "item_count": int(r[4] or 0),
            }
            for r in rows
        ]

    def get_tags(self) -> list[tuple[str, int]]:
        """Daftar tag beserta jumlah item, terurut jumlah terbanyak."""
        rows = self._safe_rows(
            """
            SELECT t.name, COUNT(it.itemID) AS n
            FROM tags t
            JOIN itemTags it ON it.tagID = t.tagID
            GROUP BY t.tagID
            ORDER BY n DESC, t.name
            """
        )
        return [(r[0] or "", int(r[1] or 0)) for r in rows if r[0]]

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
        now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")
        cur.execute(
            "INSERT INTO items (itemTypeID, key, libraryID, dateAdded, dateModified) "
            "VALUES (?, ?, ?, ?, ?)",
            (type_id, item.key, item.library_id, now, now),
        )
        new_id = cur.lastrowid
        object.__setattr__(item, "item_id", new_id)
        if item.title:
            try:
                cur.execute("SELECT fieldID FROM fields WHERE fieldName = 'title'")
                frow = cur.fetchone()
                if frow is not None:
                    # Skema asli Zotero: itemDataValues(valueID, value) + itemData(..., valueID)
                    cur.execute("INSERT INTO itemDataValues (value) VALUES (?)", (item.title,))
                    value_id = cur.lastrowid
                    cur.execute(
                        "INSERT INTO itemData (itemID, fieldID, valueID) VALUES (?, ?, ?)",
                        (new_id, frow[0], value_id),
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
