"""Unit tests untuk khizana.core.update_checker."""

from khizana.core.update_checker import UpdateChecker, parse_version_str, verify_sha256


def _fake_payload(tag: str) -> dict:
    return {"tag_name": tag, "html_url": "https://example.test/r", "assets": [{"name": "khizana-linux-x86_64"}]}


def test_parse_version_str():
    assert str(parse_version_str("v0.1.0")) == "0.1.0"
    assert parse_version_str("1.0.0") > parse_version_str("0.9.0")


def test_has_update_when_newer(tmp_path):
    checker = UpdateChecker(fetcher=lambda: _fake_payload("v1.0.0"), cache_path=tmp_path / "c.json", current_version="0.0.1")
    assert checker.latest_version() == "1.0.0"
    assert checker.has_update() is True


def test_no_update_when_same(tmp_path):
    checker = UpdateChecker(fetcher=lambda: _fake_payload("v0.0.1"), cache_path=tmp_path / "c.json", current_version="0.0.1")
    assert checker.has_update() is False


def test_network_failure_no_crash(tmp_path):
    def boom():
        raise ConnectionError("offline")

    checker = UpdateChecker(fetcher=boom, cache_path=tmp_path / "c.json", current_version="0.0.1")
    result = checker.check_for_update()
    assert result["update_available"] is False


def test_verify_sha256():
    import hashlib
    data = b"hello"
    assert verify_sha256(data, hashlib.sha256(data).hexdigest()) is True
    assert verify_sha256(data, "0" * 64) is False


def test_cache_used(tmp_path):
    calls = {"n": 0}

    def fetcher():
        calls["n"] += 1
        return _fake_payload("v2.0.0")

    checker = UpdateChecker(fetcher=fetcher, cache_path=tmp_path / "c.json", current_version="0.0.1")
    assert checker.check_for_update()["latest_version"] == "2.0.0"
    assert checker.check_for_update()["latest_version"] == "2.0.0"
    assert calls["n"] == 1
