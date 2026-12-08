"""Sistem event bus untuk Khizana — publish/subscribe antar modul."""

from collections import defaultdict
from collections.abc import Callable

EventType = str
EventData = dict
EventCallback = Callable[[EventData], None]


class EventBus:
    """Bus event sederhana untuk komunikasi antar komponen internal."""

    def __init__(self) -> None:
        self._subscribers: dict[EventType, list[EventCallback]] = defaultdict(list)

    def subscribe(self, event: EventType, callback: EventCallback) -> None:
        """Daftarkan callback untuk event tertentu."""
        self._subscribers[event].append(callback)

    def publish(self, event: EventType, data: EventData | None = None) -> None:
        """Terbitkan event ke semua subscriber yang terdaftar."""
        if data is None:
            data = {}
        for callback in self._subscribers.get(event, []):
            callback(data)

    def unsubscribe(self, event: EventType, callback: EventCallback) -> None:
        """Hapus subscriber dari event tertentu."""
        if event in self._subscribers:
            self._subscribers[event] = [
                cb for cb in self._subscribers[event] if cb != callback
            ]
