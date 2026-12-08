"""Resolver metadata DOI via Crossref (habanero), fetcher dapat diinjeksi."""

import re
from collections.abc import Callable


def normalize_doi(doi: str) -> str:
    """Normalisasi DOI: buang prefix url dan spasi."""
    cleaned = (doi or "").strip()
    cleaned = re.sub(r"^https?://(dx\.)?doi\.org/", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^doi:\s*", "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def _default_fetcher(doi: str):
    from habanero import Crossref

    return Crossref().works(ids=doi, format="json")


def _extract_year(message: dict) -> str:
    for key in ("published", "published-print", "published-online", "issued", "created"):
        value = message.get(key)
        if isinstance(value, dict):
            parts = value.get("date-parts") or []
            if parts and parts[0]:
                return str(parts[0][0])
    return ""


def normalize_work(message: dict, doi: str) -> dict:
    titles = message.get("title") or []
    authors = []
    for author in message.get("author") or []:
        family = author.get("family", "")
        given = author.get("given", "")
        name = f"{family}, {given}".strip(", ") if family or given else author.get("name", "")
        authors.append({"lastName": family, "firstName": given, "name": name})
    return {
        "doi": doi,
        "title": titles[0] if titles else "",
        "creators": authors,
        "year": _extract_year(message),
        "type": message.get("type", ""),
        "publisher": message.get("publisher", ""),
        "container_title": (message.get("container-title") or [""])[0],
    }


class MetadataResolver:
    """Selesaikan DOI menjadi metadata terstruktur. Gagal -> dict error, bukan crash."""

    def __init__(self, fetcher: Callable[[str], object] | None = None) -> None:
        self._fetcher = fetcher or _default_fetcher

    def resolve_doi(self, doi: str) -> dict:
        normalized = normalize_doi(doi)
        if not normalized:
            return {"doi": "", "error": "empty_doi"}
        try:
            result = self._fetcher(normalized)
        except Exception as exc:  # noqa: BLE001
            return {"doi": normalized, "error": str(exc)}
        message = result
        # habanero mengembalikan WorksContainer/dict dengan struktur berbeda-beda
        if isinstance(result, dict):
            message = result.get("message", result)
            items = result.get("items") or result.get("message", {}).get("items")
            if isinstance(items, list) and items:
                message = items[0].get("message", items[0])
        elif hasattr(result, "message"):
            message = result.message  # type: ignore[attr-defined]
        if not isinstance(message, dict):
            return {"doi": normalized, "error": "unexpected_response"}
        return normalize_work(message, normalized)
