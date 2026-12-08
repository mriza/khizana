"""Formatter kutipan CSL/author-date/numeric untuk Khizana."""

from pathlib import Path


def _authors_str(item: dict) -> str:
    creators = item.get("creators") or item.get("authors") or []
    names: list[str] = []
    for c in creators:
        if isinstance(c, dict):
            name = c.get("lastName") or c.get("name") or c.get("last_name") or ""
        else:
            name = str(c)
        if name:
            names.append(str(name))
    if not names:
        return item.get("author", "") or "Anonim"
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} & {names[1]}"
    return f"{names[0]} et al."


def _year_str(item: dict) -> str:
    year = item.get("year") or item.get("date") or ""
    return str(year)[:4] if year else "t.t."


def format_citation(item: dict, style: str = "author-date", index: int | None = None) -> str:
    """Format kutipan dari dict item. Gagal-aman: field kosong menghasilkan string minimal."""
    authors = _authors_str(item)
    year = _year_str(item)
    title = item.get("title", "")
    if style == "numeric":
        label = f"[{index}]" if index is not None else "[?]"
        parts = [label, f"{authors}.", f'"{title}."' if title else "", f"{year}."]
        return " ".join(p for p in parts if p)
    # author-date bawaan
    base = f"({authors}, {year})"
    return f"{base} {title}".strip() if title else base


def format_bibliography(items: list[dict], style: str = "author-date") -> str:
    """Format daftar pustaka, satu entri per baris."""
    lines = []
    for i, item in enumerate(items, start=1):
        entry = format_citation(item, style=style, index=i)
        title = item.get("title", "")
        if style != "numeric" and title:
            entry = f"{_authors_str(item)} ({_year_str(item)}). {title}."
        lines.append(entry)
    return "\n".join(lines)
