"""Model tabel item untuk tampilan daftar referensi (Qt)."""

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

COLUMNS = ["Key", "Judul", "Tipe", "Tahun"]


def _field(item, name: str) -> str:
    if isinstance(item, dict):
        value = item.get(name, "")
    else:
        value = getattr(item, name, "")
    return "" if value is None else str(value)


class ItemTableModel(QAbstractTableModel):
    """Model read-only atas daftar item (objek Item atau dict)."""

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
        item = self._items[index.row()]
        col = index.column()
        if col == 0:
            return _field(item, "key")
        if col == 1:
            return _field(item, "title")
        if col == 2:
            return _field(item, "item_type")
        if col == 3:
            # Tahun dari date_added bila tersedia (Item) atau field year (dict)
            year = _field(item, "year")
            if year:
                return year[:4]
            added = _field(item, "date_added")
            return added[:4] if added else ""
        return None

    def item_at(self, row: int):
        if 0 <= row < len(self._items):
            return self._items[row]
        return None
