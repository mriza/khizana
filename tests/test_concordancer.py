"""Unit tests untuk khizana.corpus.concordancer."""

from khizana.corpus.concordancer import Concordancer


def test_concordancer_kwic_found():
    concordancer = Concordancer()
    text = "Khizana adalah manajer referensi riset buatan Indonesia."
    results = concordancer.kwic(text, "Khizana", context=10)
    assert len(results) == 1
    assert results[0]["keyword"] == "Khizana"
    assert results[0]["position"] == 0


def test_concordancer_kwic_case_insensitive():
    concordancer = Concordancer()
    text = "khizana dan KHIZANA dan Khizana"
    results = concordancer.kwic(text, "khizana", context=5)
    assert len(results) == 3


def test_concordancer_kwic_not_found():
    concordancer = Concordancer()
    text = "Ini adalah teks contoh tanpa kata kunci."
    results = concordancer.kwic(text, "xyz", context=10)
    assert results == []


def test_concordancer_kwic_empty_text():
    concordancer = Concordancer()
    results = concordancer.kwic("", "khizana", context=10)
    assert results == []


def test_concordancer_kwic_empty_keyword():
    concordancer = Concordancer()
    results = concordancer.kwic("Ini teks contoh.", "", context=10)
    assert results == []
