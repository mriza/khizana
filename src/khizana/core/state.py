"""Manajemen state aplikasi: mode READ_ONLY/READ_WRITE dan pemantauan proses Zotero."""

import threading
from pathlib import Path

import psutil

from khizana.config import (
    DEFAULT_MODE,
    SNAPSHOT_PREFIX,
    ZOTERO_MONITOR_INTERVAL_SECONDS,
    ZOTERO_PROCESS_NAMES,
)

READ_ONLY = "READ_ONLY"
READ_WRITE = "READ_WRITE"


class AppState:
    """Sumber kebenaran tunggal untuk mode aplikasi dan pelindung tulis."""

    def __init__(self, interval: int | None = None) -> None:
        self._interval = interval or ZOTERO_MONITOR_INTERVAL_SECONDS
        self._mode: str = DEFAULT_MODE
        self._lock = threading.Lock()
        self._monitor_thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._snapshot_taken = False

    # --- mode -----------------------------------------------------------

    @property
    def mode(self) -> str:
        with self._lock:
            return self._mode

    def is_read_only(self) -> bool:
        return self.mode == READ_ONLY

    def refresh(self) -> str:
        """Deteksi ulang proses Zotero dan perbarui mode. Kembalikan mode baru."""
        zotero_running = self._detect_zotero()
        new_mode = READ_ONLY if zotero_running else READ_WRITE
        with self._lock:
            self._mode = new_mode
        return self._mode

    def force_mode(self, mode: str) -> None:
        """Override mode (hanya untuk pengujian)."""
        with self._lock:
            self._mode = mode

    # --- proses Zotero --------------------------------------------------

    @staticmethod
    def _detect_zotero() -> bool:
        try:
            for proc in psutil.process_iter(["name"]):
                if proc.info.get("name") in ZOTERO_PROCESS_NAMES:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
        return False

    # --- monitoring loop ------------------------------------------------

    def start_monitoring(self) -> None:
        if self._monitor_thread is not None:
            return
        self._stop_event.clear()
        self._monitor_thread = threading.Thread(
            target=self._monitor_loop, daemon=True
        )
        self._monitor_thread.start()

    def stop_monitoring(self) -> None:
        self._stop_event.set()
        if self._monitor_thread is not None:
            self._monitor_thread.join(timeout=5)
            self._monitor_thread = None

    def _monitor_loop(self) -> None:
        while not self._stop_event.wait(self._interval):
            self.refresh()

    # --- snapshot flag per sesi ----------------------------------------

    def snapshot_taken_this_session(self) -> bool:
        with self._lock:
            return self._snapshot_taken

    def mark_snapshot_taken(self) -> None:
        with self._lock:
            self._snapshot_taken = True

    # --- path helper ----------------------------------------------------

    @staticmethod
    def snapshot_path(zotero_sqlite: Path) -> Path:
        """Kembalikan path cadangan zotero.sqlite.bak.<timestamp>."""
        from datetime import datetime

        stamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return zotero_sqlite.with_name(f"{SNAPSHOT_PREFIX}{stamp}")
