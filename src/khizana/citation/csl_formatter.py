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


_CSL_TYPE_MAP = {
    "journalArticle": "article-journal",
    "book": "book",
    "bookSection": "chapter",
    "conferencePaper": "paper-conference",
    "thesis": "thesis",
    "dissertation": "thesis",
    "webpage": "webpage",
    "webPage": "webpage",
    "report": "report",
}


def _to_csl_json(item: dict, ref_id: str) -> dict:
    creators = item.get("creators") or item.get("authors") or []
    authors = []
    for c in creators:
        if isinstance(c, dict):
            authors.append(
                {
                    "family": c.get("lastName") or c.get("name") or "",
                    "given": c.get("firstName") or c.get("given") or "",
                }
            )
        else:
            authors.append({"family": str(c), "given": ""})
    year = _year_str(item)
    csl_item: dict = {
        "id": ref_id,
        "type": _CSL_TYPE_MAP.get(str(item.get("item_type") or item.get("type") or ""), "article-journal"),
        "title": item.get("title", ""),
        "author": authors,
    }
    if year.isdigit():
        csl_item["issued"] = {"date-parts": [[int(year)]]}
    container = item.get("journal") or item.get("container_title") or item.get("publicationTitle")
    if container:
        csl_item["container-title"] = container
    if item.get("doi"):
        csl_item["DOI"] = item["doi"]
    if item.get("publisher"):
        csl_item["publisher"] = item["publisher"]
    return csl_item


def _default_style_path() -> Path:
    import citeproc

    return Path(citeproc.STYLES_PATH) / "harvard-cite-them-right.csl"


def format_citation_csl(item: dict, style_path: Path | str | None = None) -> str:
    """Format kutipan dengan citeproc-py + berkas style CSL.

    Bila style tidak tersedia/gagal, jatuh ke format author-date bawaan.
    """
    try:
        import citeproc.formatter.plain as plain_fmt
        from citeproc import (
            Citation,
            CitationItem,
            CitationStylesBibliography,
            CitationStylesStyle,
        )
        from citeproc.source.json import CiteProcJSON

        style = CitationStylesStyle(str(style_path or _default_style_path()))
        ref_id = str(item.get("key") or "khizana-item")
        bib = CitationStylesBibliography(style, CiteProcJSON([_to_csl_json(item, ref_id)]), plain_fmt)
        bib.register(Citation([CitationItem(ref_id)]))
        entries = bib.bibliography()
        if entries:
            text = "".join(entries[0]).strip()
            if text:
                return text
    except Exception:  # noqa: BLE001 - fallback graceful
        return format_citation(item)
    return format_citation(item)


def format_bibliography_csl(
    items: list[dict], style_path: Path | str | None = None
) -> str:
    """Format daftar pustaka dengan citeproc-py; fallback ke format bawaan."""
    lines = [format_citation_csl(item, style_path=style_path) for item in items]
    return "\n".join(lines)
