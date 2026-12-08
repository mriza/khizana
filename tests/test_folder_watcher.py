"""Unit tests untuk khizana.ingest.folder_watcher."""

from pathlib import Path

from watchdog.events import FileCreatedEvent, FileDeletedEvent

from khizana.ingest.folder_watcher import FolderWatcher, PdfFileHandler


class _Event:
    def __init__(self, src_path: str, is_directory: bool = False):
        self.src_path = src_path
        self.is_directory = is_directory


def test_handler_calls_back_for_pdf():
    seen: list[Path] = []
    handler = PdfFileHandler(seen.append)
    handler.on_created(_Event("baru.pdf"))
    assert seen == [Path("baru.pdf")]


def test_handler_ignores_other_extensions():
    seen: list[Path] = []
    handler = PdfFileHandler(seen.append)
    handler.on_created(_Event("catatan.txt"))
    assert seen == []


def test_handler_ignores_directories():
    seen: list[Path] = []
    handler = PdfFileHandler(seen.append)
    handler.on_created(_Event("folder.pdf", is_directory=True))
    assert seen == []


def test_handler_case_insensitive_extension():
    seen: list[Path] = []
    handler = PdfFileHandler(seen.append)
    handler.on_created(_Event("MAKALAH.PDF"))
    assert len(seen) == 1


def test_watcher_start_stop(tmp_path):
    watcher = FolderWatcher(tmp_path, lambda p: None)
    assert watcher.is_running is False
    watcher.start()
    try:
        assert watcher.is_running is True
    finally:
        watcher.stop()
    assert watcher.is_running is False
