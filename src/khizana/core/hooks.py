"""Hook dispatcher untuk Khizana — event on_item_added, on_pdf_indexed, on_mode_changed."""

from khizana.core.events import EventBus


class HookDispatcher:
    """Mengelola hook callback dan mempublish event ke EventBus."""

    def __init__(self, event_bus: EventBus) -> None:
        self._event_bus = event_bus

    def on_item_added(self, item_data: dict) -> None:
        """Event saat item baru ditambahkan ke pustaka."""
        self._event_bus.publish("on_item_added", item_data)

    def on_pdf_indexed(self, pdf_data: dict) -> None:
        """Event saat PDF berhasil diindeks."""
        self._event_bus.publish("on_pdf_indexed", pdf_data)

    def on_mode_changed(self, mode_data: dict) -> None:
        """Event saat mode aplikasi berubah (READ_ONLY <-> READ_WRITE)."""
        self._event_bus.publish("on_mode_changed", mode_data)
