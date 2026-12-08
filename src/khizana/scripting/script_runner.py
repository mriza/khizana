"""Runner untuk skrip Python pengguna dengan akses ke SDK `khz`."""

import builtins
import io
from contextlib import redirect_stdout
from pathlib import Path

from khizana.scripting.public_sdk import KhzSdk

_SAFE_BUILTINS = {
    name: getattr(builtins, name)
    for name in (
        "print", "len", "range", "str", "int", "float", "bool", "list", "dict",
        "set", "tuple", "enumerate", "zip", "sorted", "min", "max", "sum",
        "abs", "round", "isinstance", "repr",
    )
}


def run_script_source(source: str, sdk: KhzSdk) -> dict:
    """Jalankan sumber skrip. Error ditangkap dan dikembalikan terstruktur."""
    output = io.StringIO()
    globals_dict = {
        "__name__": "__user_script__",
        "__builtins__": _SAFE_BUILTINS,
        "khz": sdk,
    }
    try:
        code = compile(source, "<khz-script>", "exec")
        with redirect_stdout(output):
            exec(code, globals_dict)  # noqa: S102 - skrip pengguna lokal by design
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "output": output.getvalue(), "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "output": output.getvalue(), "error": None}


def run_script(path: Path, sdk: KhzSdk) -> dict:
    """Jalankan berkas skrip dari disk."""
    if not path.exists():
        return {"ok": False, "output": "", "error": f"FileNotFoundError: {path}"}
    try:
        source = path.read_text(encoding="utf-8")
    except OSError as exc:
        return {"ok": False, "output": "", "error": f"OSError: {exc}"}
    return run_script_source(source, sdk)
