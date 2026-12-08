"""Unit tests untuk khizana.citation.csl_formatter."""

from khizana.citation.csl_formatter import format_bibliography, format_citation


def test_format_author_date_single():
    item = {"creators": [{"lastName": "Smith"}], "year": 2024, "title": "Khizana"}
    assert "Smith" in format_citation(item)
    assert "2024" in format_citation(item)


def test_format_et_al():
    item = {"creators": [{"lastName": "A"}, {"lastName": "B"}, {"lastName": "C"}], "year": 2020}
    result = format_citation(item)
    assert "et al." in result


def test_format_numeric():
    item = {"creators": [{"lastName": "Smith"}], "year": 2024, "title": "T"}
    assert format_citation(item, style="numeric", index=3).startswith("[3]")


def test_format_empty_item_no_crash():
    result = format_citation({})
    assert isinstance(result, str) and result


def test_format_bibliography_lines():
    items = [
        {"creators": [{"lastName": "Smith"}], "year": 2024, "title": "Satu"},
        {"creators": [{"lastName": "Doe"}], "year": 2023, "title": "Dua"},
    ]
    lines = format_bibliography(items).splitlines()
    assert len(lines) == 2


def test_format_citation_csl_bundled_style():
    from khizana.citation.csl_formatter import format_citation_csl

    item = {
        "key": "smith2024",
        "item_type": "journalArticle",
        "creators": [{"lastName": "Smith", "firstName": "John"}],
        "year": 2024,
        "title": "Khizana Study",
        "journal": "Jurnal Contoh",
    }
    result = format_citation_csl(item)
    assert "Smith" in result
    assert "2024" in result
    assert "Khizana Study" in result


def test_format_citation_csl_missing_style_fallback():
    from khizana.citation.csl_formatter import format_citation_csl

    item = {"creators": [{"lastName": "Smith"}], "year": 2024, "title": "Khizana"}
    result = format_citation_csl(item, style_path="/tidak/ada/style.csl")
    assert "Smith" in result  # fallback author-date
