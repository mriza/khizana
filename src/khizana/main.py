"""Entry point aplikasi Khizana (`khizana` console script)."""

import sys

from khizana import __version__
from khizana.core.state import AppState
from khizana.ui.main_window import MainWindow


def run() -> int:
    """Luncurkan aplikasi desktop Khizana."""
    if "--version" in sys.argv or "-V" in sys.argv:
        print(f"Khizana {__version__}")
        return 0
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    app.setApplicationName("Khizana")
    state = AppState()
    state.refresh()
    state.start_monitoring()
    try:
        window = MainWindow(app_state=state)
        window.show()
        return app.exec()
    finally:
        state.stop_monitoring()


if __name__ == "__main__":
    raise SystemExit(run())
