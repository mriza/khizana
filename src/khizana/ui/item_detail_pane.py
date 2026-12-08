"""Panel detail item ala Zotero (tab Info): metadata item terpilih."""

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from khizana.ui.item_table_model import (
    creators_display,
    tags_display,
    type_display,
    year_display,
)


def _field(item, name: str):
    if isinstance(item, dict):
        return item.get(name, "")
    return getattr(item, name, "")


class ItemDetailPane(QWidget):
    """Tampilkan detail item terpilih persis seperti panel Info Zotero."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._current = None
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        layout = QVBoxLayout(inner)
        self._title_label = QLabel("Tidak ada item dipilih")
        font = self._title_label.font()
        font.setPointSize(13)
        font.setBold(True)
        self._title_label.setFont(font)
        self._title_label.setWordWrap(True)
        layout.addWidget(self._title_label)
        self._rows: dict[str, QLabel] = {}
        for label in ("Tipe Item", "Pembuat", "Tanggal", "DOI", "Koleksi", "Tags", "Abstrak"):
            value_label = QLabel("")
            value_label.setWordWrap(True)
            value_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            row_layout = QVBoxLayout()
            row_layout.addWidget(QLabel(f"<b>{label}</b>"))
            row_layout.addWidget(value_label)
            layout.addLayout(row_layout)
            self._rows[label] = value_label
        self._open_button = QPushButton("Buka Lampiran (PDF)")
        self._open_button.setEnabled(False)
        self._open_button.clicked.connect(self.open_attachment)
        layout.addWidget(self._open_button)
        layout.addStretch(1)
        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def current_item(self):
        return self._current

    def title_text(self) -> str:
        return self._title_label.text()

    def field_text(self, label: str) -> str:
        widget = self._rows.get(label)
        return widget.text() if widget is not None else ""

    def attachment_path(self) -> Path | None:
        if self._current is None:
            return None
        raw = _field(self._current, "attachment_path")
        return Path(raw) if raw else None

    def set_item(self, item) -> None:
        self._current = item
        if item is None:
            self._title_label.setText("Tidak ada item dipilih")
            for label in self._rows:
                self._rows[label].setText("")
            self._open_button.setEnabled(False)
            return
        self._title_label.setText(str(_field(item, "title") or "(tanpa judul)"))
        creators = creators_display(item)
        collections = _field(item, "collections") or []
        self._rows["Tipe Item"].setText(type_display(item))
        self._rows["Pembuat"].setText(creators)
        self._rows["Tanggal"].setText(year_display(item) or str(_field(item, "date") or ""))
        self._rows["DOI"].setText(str(_field(item, "doi") or ""))
        self._rows["Koleksi"].setText(", ".join(str(c) for c in collections))
        self._rows["Tags"].setText(tags_display(item))
        self._rows["Abstrak"].setText(str(_field(item, "abstract") or ""))
        path = self.attachment_path()
        self._open_button.setEnabled(path is not None and path.exists())

    def open_attachment(self) -> bool:
        path = self.attachment_path()
        if path is None or not path.exists():
            return False
        return QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))
