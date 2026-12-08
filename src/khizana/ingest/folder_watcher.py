"""Folder watcher Khizana untuk ingest PDF baru (watchdog)."""

from pathlib import Path
from typing import Callable

from watchdog.events import FileCreatedEvent, FileSystemEventHandler
from watchdog.observers import Observer

DEFAULT_EXTENSIONS = {".pdf"}


class PdfFileHandler(FileSystemEventHandler):
    """Panggil callback untuk berkas baru dengan ekstensi terdaftar."""

    def __init__(
        self,
        callback: Callable[[Path], None],
        extensions: set[str] | None = None,
    ) -> None:
        super().__init__()
        self._callback = callback
        self._extensions = extensions or DEFAULT_EXTENSIONS

    def on_created(self, event) -> None:
        if event.is_directory:
            return
        path = Path(event.src_path)
        if path.suffix.lower() in self._extensions:
            self._callback(path)


class FolderWatcher:
    """Pantau direktori yang dipilih pengguna untuk berkas baru."""

    def __init__(
        self,
        directory: Path,
        callback: Callable[[Path], None],
        extensions: set[str] | None = None,
    ) -> None:
        self._directory = Path(directory)
        self._callback = callback
        self._extensions = extensions or DEFAULT_EXTENSIONS
        self._observer: Observer | None = None

    def start(self) -> None:
        if self._observer is not None:
            return
        self._directory.mkdir(parents=True, exist_ok=True)
        handler = PdfFileHandler(self._callback, self._extensions)
        self._observer = Observer()
        self._observer.schedule(handler, str(self._directory), recursive=False)
        self._observer.start()

    def stop(self) -> None:
        if self._observer is not None:
            self._observer.stop()
            self._observer.join(timeout=5)
            self._observer = None

    @property
    def is_running(self) -> bool:
        return self._observer is not None and self._observer.is_alive()
