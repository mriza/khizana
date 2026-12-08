"""Unit tests untuk khizana.citation.citekey."""

from khizana.citation.citekey import generate_citekey


def test_citekey_basic():
    key = generate_citekey([{"lastName": "Smith"}], 2024, "Khizana dan Riset")
    assert key == "smith2024khizana"


def test_citekey_deterministic():
    args = ([{"lastName": "Wijaya"}], "2020", "Studi Tentang Python")
    assert generate_citekey(*args) == generate_citekey(*args)


def test_citekey_no_creator():
    assert generate_citekey([], None, "The Great Work").startswith("anonndgreat")


def test_citekey_skips_stopwords():
    key = generate_citekey([{"name": "Doe, John"}], 1999, "On the Nature of Things")
    assert key.startswith("doejohn1999nature") or key.startswith("doe1999nature")
