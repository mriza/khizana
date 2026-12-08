"""Unit tests untuk khizana.scripting.script_runner."""

from khizana.scripting.public_sdk import KhzSdk
from khizana.scripting.script_runner import run_script, run_script_source


def test_run_script_source_ok():
    result = run_script_source("print(khz.ping()['khizana'])\n", KhzSdk())
    assert result["ok"] is True
    assert "True" in result["output"]
    assert result["error"] is None


def test_run_script_source_error_captured():
    result = run_script_source("raise ValueError('boom')\n", KhzSdk())
    assert result["ok"] is False
    assert "ValueError" in result["error"]


def test_run_script_file(tmp_path):
    path = tmp_path / "myscript.py"
    path.write_text("print('halo khizana')\n", encoding="utf-8")
    result = run_script(path, KhzSdk())
    assert result["ok"] is True
    assert "halo khizana" in result["output"]


def test_run_script_missing_file(tmp_path):
    result = run_script(tmp_path / "tidak_ada.py", KhzSdk())
    assert result["ok"] is False
    assert "FileNotFoundError" in result["error"]
