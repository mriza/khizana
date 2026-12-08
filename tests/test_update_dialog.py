"""Unit tests untuk khizana.ui.update_dialog."""

from khizana.ui.update_dialog import UpdateDialog


class _FakeChecker:
    def __init__(self, payload):
        self.payload = payload
        self.calls = 0

    def check_for_update(self):
        self.calls += 1
        return self.payload


def test_show_update_available(qapp):
    dialog = UpdateDialog()
    dialog.show_result({"update_available": True, "latest_version": "1.0.0", "current_version": "0.0.1"})
    assert "1.0.0" in dialog.label_text()


def test_show_up_to_date(qapp):
    dialog = UpdateDialog()
    dialog.show_result({"update_available": False, "current_version": "0.0.1"})
    assert "terbaru" in dialog.label_text().lower()


def test_show_error(qapp):
    dialog = UpdateDialog()
    dialog.show_result({"update_available": False, "error": "network_unavailable"})
    assert "Tidak dapat" in dialog.label_text()


def test_check_now_with_checker(qapp):
    checker = _FakeChecker({"update_available": True, "latest_version": "2.0.0", "current_version": "0.0.1"})
    dialog = UpdateDialog(checker=checker)
    result = dialog.check_now()
    assert checker.calls == 1
    assert result["update_available"] is True
    assert "2.0.0" in dialog.label_text()


def test_check_now_without_checker(qapp):
    dialog = UpdateDialog()
    result = dialog.check_now()
    assert result["update_available"] is False
