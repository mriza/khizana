"""Sidebar facet untuk filter item berdasarkan tipe/tag."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QLabel, QListWidget, QVBoxLayout, QWidget


class FacetSidebar(QWidget):
    """Panel facet: daftar kategori dengan jumlah item."""

    facet_selected = Signal(str)

    def __init__(self, title: str = "Facet", parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(title))
        self._list = QListWidget()
        self._list.itemClicked.connect(self._on_clicked)
        layout.addWidget(self._list)
        self.setMinimumWidth(160)

    def _on_clicked(self, item) -> None:
        text = item.text()
        name = text.rsplit("(", 1)[0].strip() if "(" in text else text
        self.facet_selected.emit(name)

    def set_facets(self, facets: dict[str, int], all_label: str | None = None) -> None:
        self._list.clear()
        if all_label:
            self._list.addItem(f"{all_label} ({sum(facets.values())})")
        if not facets and not all_label:
            self._list.addItem("(tidak ada facet)")
            self._list.item(self._list.count() - 1).setFlags(Qt.ItemFlag.NoItemFlags)
            return
        for name in sorted(facets):
            self._list.addItem(f"{name} ({facets[name]})")

    def clear_selection(self) -> None:
        self._list.setCurrentRow(-1)

    def set_current_row(self, row: int) -> None:
        if 0 <= row < self._list.count():
            self._list.setCurrentRow(row)

    def facet_names(self) -> list[str]:
        return [self._list.item(i).text() for i in range(self._list.count())]

    def count(self) -> int:
        return self._list.count()
