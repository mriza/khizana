"""Model tabel item ala Zotero: Judul, Pembuat, Tanggal, Tipe Item, Tags."""

import re

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

COLUMNS = ["Judul", "Pembuat", "Tanggal", "Tipe Item", "Tags"]

_TYPE_LABELS = {
    "journalArticle": "Journal Article",
    "book": "Book",
    "bookSection": "Book Section",
    "conferencePaper": "Conference Paper",
    "dissertation": "Dissertation",
    "thesis": "Thesis",
    "preprint": "Preprint",
    "report": "Report",
    "webPage": "Web Page",
    "magazineArticle": "Magazine Article",
    "newspaperArticle": "Newspaper Article",
    "artwork": "Artwork",
    "other": "Other",
}


def _field(item, name: str):
    if isinstance(item, dict):
        return item.get(name, "")
    return getattr(item, name, "")


def creators_display(item) -> str:
    creators = _field(item, "creators") or []
    names: list[str] = []
    for c in creators:
        if isinstance(c, dict):
            last = c.get("lastName") or c.get("name") or ""
            first = c.get("firstName") or ""
            display = f"{last}, {first}".strip(", ") if last else first
        else:
            display = str(c)
        if display:
            names.append(display)
    return "; ".join(names)


def year_display(item) -> str:
    for candidate in (_field(item, "date"), _field(item, "date_added")):
        text = str(candidate or "")
        match = re.search(r"(1[5-9]\d\d|20\d\d)", text)
        if match:
            return match.group(1)
    return ""


def type_display(item) -> str:
    raw = str(_field(item, "item_type") or _field(item, "type") or "other")
    return _TYPE_LABELS.get(raw, raw)


def tags_display(item) -> str:
    tags = _field(item, "tags") or []
    return ", ".join(str(t) for t in tags)


def _column_value(item, column: int) -> str:
    if column == 0:
        return str(_field(item, "title") or "")
    if column == 1:
        return creators_display(item)
    if column == 2:
        return year_display(item)
    if column == 3:
        return type_display(item)
    if column == 4:
        return tags_display(item)
    return ""


class ItemTableModel(QAbstractTableModel):
    """Model read-only atas daftar item (objek Item atau dict), dapat diurutkan."""

    def __init__(self, items: list | None = None) -> None:
        super().__init__()
        self._items = list(items or [])

    def set_items(self, items: list) -> None:
        self.beginResetModel()
        self._items = list(items)
        self.endResetModel()

    def rowCount(self, parent: QModelIndex | None = None) -> int:
        return 0 if (parent is not None and parent.isValid()) else len(self._items)

    def columnCount(self, parent: QModelIndex | None = None) -> int:
        return 0 if (parent is not None and parent.isValid()) else len(COLUMNS)

    def headerData(self, section: int, orientation, role=Qt.ItemDataRole.DisplayRole):
        if (
            orientation == Qt.Orientation.Horizontal
            and role == Qt.ItemDataRole.DisplayRole
            and 0 <= section < len(COLUMNS)
        ):
            return COLUMNS[section]
        return None

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole or not index.isValid():
            return None
        if not (0 <= index.row() < len(self._items)):
            return None
        return _column_value(self._items[index.row()], index.column())

    def sort(self, column: int, order: Qt.SortOrder = Qt.SortOrder.AscendingOrder) -> None:
        reverse = order == Qt.SortOrder.DescendingOrder
        self.layoutAboutToBeChanged.emit()
        self._items.sort(key=lambda it: _column_value(it, column).lower(), reverse=reverse)
        self.layoutChanged.emit()

    def item_at(self, row: int):
        if 0 <= row < len(self._items):
            return self._items[row]
        return None
