"""Unit tests untuk khizana.core.events."""

from khizana.core.events import EventBus


def test_event_bus_publish_subscribe():
    bus = EventBus()
    received: list[dict] = []

    def handler(data: dict) -> None:
        received.append(data)

    bus.subscribe("item_added", handler)
    bus.publish("item_added", {"key": "ABC123"})
    assert len(received) == 1
    assert received[0]["key"] == "ABC123"


def test_event_bus_multiple_subscribers():
    bus = EventBus()
    received_1: list[dict] = []
    received_2: list[dict] = []

    def handler_1(data: dict) -> None:
        received_1.append(data)

    def handler_2(data: dict) -> None:
        received_2.append(data)

    bus.subscribe("mode_changed", handler_1)
    bus.subscribe("mode_changed", handler_2)
    bus.publish("mode_changed", {"mode": "READ_ONLY"})
    assert len(received_1) == 1
    assert len(received_2) == 1


def test_event_bus_unsubscribe():
    bus = EventBus()
    received: list[dict] = []

    def handler(data: dict) -> None:
        received.append(data)

    bus.subscribe("test_event", handler)
    bus.publish("test_event", {"x": 1})
    assert len(received) == 1

    bus.unsubscribe("test_event", handler)
    bus.publish("test_event", {"x": 2})
    assert len(received) == 1  # tidak bertambah


def test_event_bus_publish_no_subscribers():
    bus = EventBus()
    # tidak boleh crash saat tidak ada subscriber
    bus.publish("nonexistent", {"key": "value"})
