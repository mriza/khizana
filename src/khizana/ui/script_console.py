"""Konsol skrip: jalankan skrip `khz` dan tampilkan output/error."""

from PySide6.QtWidgets import QPlainTextEdit, QPushButton, QVBoxLayout, QWidget

from khizana.scripting.public_sdk import KhzSdk
from khizana.scripting.script_runner import run_script_source


class ScriptConsole(QWidget):
    """Widget konsol untuk menjalankan skrip pengguna via KhzSdk."""

    def __init__(self, sdk: KhzSdk | None = None, parent=None) -> None:
        super().__init__(parent)
        self._sdk = sdk or KhzSdk()
        layout = QVBoxLayout(self)
        self._input = QPlainTextEdit()
        self._input.setPlaceholderText("print(khz.ping())")
        self._run_button = QPushButton("Jalankan Skrip")
        self._run_button.clicked.connect(self.execute)
        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setPlaceholderText("(output skrip tampil di sini)")
        layout.addWidget(self._input)
        layout.addWidget(self._run_button)
        layout.addWidget(self._output)

    def set_source(self, source: str) -> None:
        self._input.setPlainText(source)

    def output_text(self) -> str:
        return self._output.toPlainText()

    def execute(self) -> dict:
        result = run_script_source(self._input.toPlainText(), self._sdk)
        if result["ok"]:
            text = result["output"].rstrip("\n") or "(tanpa output)"
        else:
            text = f"Error: {result['error']}"
            if result["output"]:
                text += f"\n{result['output'].rstrip()}"
        self._output.setPlainText(text)
        return result
