"""Unit tests untuk khizana.corpus.excerpts."""

from khizana.corpus.excerpts import Excerpts


def test_excerpts_extract():
    excerpts = Excerpts()
    text = "Khizana adalah manajer referensi riset. Python adalah bahasa pemrograman."
    results = excerpts.extract("d1", text, ["khizana", "python"])
    assert len(results) == 2
    assert results[0]["doc_id"] == "d1"
    assert results[0]["pattern"] == "khizana"
    assert results[0]["excerpt"] == "Khizana"


def test_excerpts_extract_no_match():
    excerpts = Excerpts()
    results = excerpts.extract("d1", "Teks contoh tanpa match.", ["xyz"])
    assert results == []


def test_excerpts_extract_empty_text():
    excerpts = Excerpts()
    results = excerpts.extract("d1", "", ["khizana"])
    assert results == []


def test_excerpts_extract_empty_patterns():
    excerpts = Excerpts()
    results = excerpts.extract("d1", "Teks contoh.", [])
    assert results == []


def test_excerpts_to_slr_matrix():
    excerpts = Excerpts()
    extracted = excerpts.extract(
        "d1", "Khizana riset Python", ["khizana", "python"]
    )
    matrix = excerpts.to_slr_matrix(extracted)
    assert len(matrix) == 1
    assert matrix[0]["doc_id"] == "d1"
    assert "khizana" in matrix[0]
    assert "python" in matrix[0]
    assert matrix[0]["khizana"] == ["Khizana"]
    assert matrix[0]["python"] == ["Python"]
