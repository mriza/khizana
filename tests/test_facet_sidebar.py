"""Unit tests untuk khizana.ui.facet_sidebar."""

from khizana.ui.facet_sidebar import FacetSidebar


def test_set_facets(qapp):
    sidebar = FacetSidebar()
    sidebar.set_facets({"book": 3, "journalArticle": 5})
    assert sidebar.count() == 2
    names = sidebar.facet_names()
    assert any("book (3)" in n for n in names)
    assert any("journalArticle (5)" in n for n in names)


def test_set_facets_empty(qapp):
    sidebar = FacetSidebar()
    sidebar.set_facets({})
    assert sidebar.count() == 1
    assert "tidak ada facet" in sidebar.facet_names()[0].lower()


def test_facet_selected_signal(qapp):
    sidebar = FacetSidebar()
    sidebar.set_facets({"book": 2})
    received: list[str] = []
    sidebar.facet_selected.connect(received.append)
    sidebar._list.item(0).setSelected(True)
    sidebar._on_clicked(sidebar._list.item(0))
    assert received == ["book"]


def test_all_label_item(qapp):
    sidebar = FacetSidebar(title="Tags")
    sidebar.set_facets({"a": 2, "b": 3}, all_label="Semua Tag")
    assert sidebar.count() == 3
    assert sidebar.facet_names()[0].startswith("Semua Tag (5)")


def test_clear_and_set_current_row(qapp):
    sidebar = FacetSidebar()
    sidebar.set_facets({"a": 1})
    sidebar.set_current_row(0)
    assert sidebar._list.currentRow() == 0
    sidebar.clear_selection()
    assert sidebar._list.currentRow() == -1
