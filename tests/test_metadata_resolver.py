"""Unit tests untuk khizana.ingest.metadata_resolver."""

from khizana.ingest.metadata_resolver import MetadataResolver, normalize_doi


def test_normalize_doi_prefixes():
    assert normalize_doi("https://doi.org/10.1000/xyz") == "10.1000/xyz"
    assert normalize_doi("doi:10.1000/xyz") == "10.1000/xyz"
    assert normalize_doi(" 10.1000/xyz ") == "10.1000/xyz"


def test_resolve_doi_with_fake_fetcher():
    def fetcher(doi: str):
        assert doi == "10.1000/xyz"
        return {
            "message": {
                "title": ["Judul Jurnal"],
                "author": [{"family": "Smith", "given": "John"}],
                "published": {"date-parts": [[2024, 1, 1]]},
                "type": "journal-article",
                "publisher": "Test Publisher",
                "container-title": ["Jurnal Contoh"],
            }
        }

    resolver = MetadataResolver(fetcher=fetcher)
    result = resolver.resolve_doi("https://doi.org/10.1000/xyz")
    assert result["title"] == "Judul Jurnal"
    assert result["creators"][0]["lastName"] == "Smith"
    assert result["year"] == "2024"
    assert result["container_title"] == "Jurnal Contoh"


def test_resolve_empty_doi():
    resolver = MetadataResolver(fetcher=lambda doi: {})
    assert resolver.resolve_doi("")["error"] == "empty_doi"


def test_resolve_failure_no_crash():
    def boom(doi):
        raise ConnectionError("offline")

    resolver = MetadataResolver(fetcher=boom)
    result = resolver.resolve_doi("10.1000/xyz")
    assert result["doi"] == "10.1000/xyz"
    assert "error" in result
