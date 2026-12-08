"""Dialog pembaruan: tampilkan status versi terbaru dari GitHub."""

from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout


class UpdateDialog(QDialog):
    """Dialog cek pembaruan Khizana."""

    def __init__(self, checker=None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Cek Pembaruan")
        self._checker = checker
        layout = QVBoxLayout(self)
        self._label = QLabel("Belum diperiksa.")
        layout.addWidget(self._label)
        self._button = QPushButton("Periksa Sekarang")
        self._button.clicked.connect(self.check_now)
        layout.addWidget(self._button)
        self._close_button = QPushButton("Tutup")
        self._close_button.clicked.connect(self.reject)
        layout.addWidget(self._close_button)

    def label_text(self) -> str:
        return self._label.text()

    def show_result(self, result: dict) -> None:
        if result.get("error"):
            self._label.setText(f"Tidak dapat memeriksa pembaruan ({result['error']}).")
        elif result.get("update_available"):
            self._label.setText(
                f"Tersedia versi {result.get('latest_version', '?')} "
                f"(saat ini {result.get('current_version', '?')})."
            )
        else:
            self._label.setText(
                f"Khizana sudah versi terbaru ({result.get('current_version', '?')})."
            )

    def check_now(self) -> dict:
        if self._checker is None:
            result = {"update_available": False, "error": "checker_unavailable"}
        else:
            try:
                result = self._checker.check_for_update()
            except Exception as exc:  # noqa: BLE001
                result = {"update_available": False, "error": str(exc)}
        self.show_result(result)
        return result
