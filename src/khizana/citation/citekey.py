"""Generator citekey deterministik gaya authorYEARword."""

import re


def _surname(creators: list[dict]) -> str:
    if not creators:
        return "anon"
    first = creators[0] or {}
    name = first.get("lastName") or first.get("name") or first.get("last_name") or ""
    cleaned = re.sub(r"[^a-zA-Z]", "", str(name)).lower()
    return cleaned or "anon"


def _year_str(year) -> str:
    digits = re.sub(r"\D", "", str(year or ""))
    return digits[:4] if digits else "nd"


def _title_word(title: str) -> str:
    stop = {"the", "a", "an", "of", "on", "in", "for", "and", "to"}
    words = re.findall(r"[a-zA-Z]+", title or "")
    for word in words:
        lowered = word.lower()
        if lowered not in stop and len(lowered) >= 3:
            return lowered
    return "work"


def generate_citekey(creators: list[dict], year, title: str) -> str:
    """Hasilkan citekey, mis. `smith2024khizana`. Deterministik untuk input sama."""
    return f"{_surname(creators)}{_year_str(year)}{_title_word(title)}"
