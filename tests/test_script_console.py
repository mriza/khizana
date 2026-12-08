"""Unit tests untuk khizana.ui.script_console."""

from khizana.scripting.public_sdk import KhzSdk
from khizana.ui.script_console import ScriptConsole


def test_execute_print(qapp):
    console = ScriptConsole(KhzSdk())
    console.set_source("print('halo')\n")
    result = console.execute()
    assert result["ok"] is True
    assert "halo" in console.output_text()


def test_execute_error_shown(qapp):
    console = ScriptConsole(KhzSdk())
    console.set_source("raise ValueError('boom')\n")
    result = console.execute()
    assert result["ok"] is False
    assert "ValueError" in console.output_text()


def test_execute_ping(qapp):
    console = ScriptConsole(KhzSdk())
    console.set_source("print(khz.ping()['khizana'])\n")
    console.execute()
    assert "True" in console.output_text()
