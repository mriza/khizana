"""Dock korpus: input kata kunci dan tampilan hasil KWIC."""

from PySide6.QtWidgets import (
    QDockWidget,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from khizana.corpus.concordancer import Concordancer


class CorpusDock(QDockWidget):
    """Dock untuk concordance corpus (KWIC) Khizana."""

    def __init__(self, concordancer: Concordancer | None = None, parent=None) -> None:
        super().__init__("Corpus Workbench", parent)
        self._concordancer = concordancer or Concordancer()
        self._text = ""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        self._keyword_input = QLineEdit()
        self._keyword_input.setPlaceholderText("Kata kunci KWIC…")
        self._run_button = QPushButton("Jalankan KWIC")
        self._run_button.clicked.connect(self.run_kwic)
        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setPlaceholderText("(hasil KWIC tampil di sini)")
        layout.addWidget(self._keyword_input)
        layout.addWidget(self._run_button)
        layout.addWidget(self._output)
        self.setWidget(widget)

    def set_corpus_text(self, text: str) -> None:
        self._text = text

    def output_text(self) -> str:
        return self._output.toPlainText()

    def run_kwic(self) -> list[dict]:
        keyword = self._keyword_input.text()
        results = self._concordancer.kwic(self._text, keyword, context=40) if keyword else []
        lines = [
            f"...{r['left']} [{r['keyword']}] {r['right']}..." for r in results
        ]
        self._output.setPlainText("\n".join(lines) if lines else "Tidak ditemukan.")
        return results
