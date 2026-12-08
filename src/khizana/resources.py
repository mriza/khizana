"""Resolusi path resource untuk mode source maupun frozen binary (Nuitka)."""

import sys
from pathlib import Path


def get_resource_path(relative_path: str | None = None) -> Path:
    """Kembalikan path dasar resource.

    Saat dijalankan sebagai biner frozen (Nuitka: ``__compiled__``,
    ``sys.frozen``, atau ``sys._MEIPASS``), gunakan lokasi biner.
    Saat berjalan dari source, gunakan root direktori proyek.
    """
    if getattr(sys, "frozen", False) or getattr(sys, "__compiled__", False):
        base = Path(sys.executable).resolve().parent
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            base = Path(meipass)
    else:
        # File ini ada di src/khizana/resources.py -> naik dua level ke root proyek
        base = Path(__file__).resolve().parent.parent.parent

    if relative_path:
        return base / relative_path
    return base
