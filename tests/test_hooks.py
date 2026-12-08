"""Unit tests untuk khizana.core.hooks."""

from khizana.core.events import EventBus
from khizana.core.hooks import HookDispatcher


def _make_dispatcher():
    bus = EventBus()
    received: dict[str, list[dict]] = {"on_item_added": [], "on_pdf_indexed": [], "on_mode_changed": []}

    def factory(name):
        def handler(data):
            received[name].append(data)
        return handler

    for name in received:
        bus.subscribe(name, factory(name))
    return HookDispatcher(bus), received


def test_on_item_added():
    dispatcher, received = _make_dispatcher()
    dispatcher.on_item_added({"key": "ABC123", "title": "Contoh"})
    assert received["on_item_added"] == [{"key": "ABC123", "title": "Contoh"}]


def test_on_pdf_indexed():
    dispatcher, received = _make_dispatcher()
    dispatcher.on_pdf_indexed({"path": "a.pdf", "item_key": "ABC123"})
    assert received["on_pdf_indexed"][0]["item_key"] == "ABC123"


def test_on_mode_changed():
    dispatcher, received = _make_dispatcher()
    dispatcher.on_mode_changed({"mode": "READ_ONLY"})
    assert received["on_mode_changed"][0]["mode"] == "READ_ONLY"
