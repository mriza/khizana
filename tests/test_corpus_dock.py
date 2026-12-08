"""Unit tests untuk khizana.ui.corpus_dock."""

from khizana.ui.corpus_dock import CorpusDock


def test_kwic_found(qapp):
    dock = CorpusDock()
    dock.set_corpus_text("Khizana adalah manajer referensi riset.")
    dock._keyword_input.setText("Khizana")
    results = dock.run_kwic()
    assert len(results) == 1
    assert "Khizana" in dock.output_text()


def test_kwic_empty_keyword(qapp):
    dock = CorpusDock()
    dock.set_corpus_text("Teks contoh.")
    dock._keyword_input.setText("")
    results = dock.run_kwic()
    assert results == []
    assert "Tidak ditemukan" in dock.output_text()


def test_kwic_not_found(qapp):
    dock = CorpusDock()
    dock.set_corpus_text("Teks tanpa kata kunci.")
    dock._keyword_input.setText("xyz")
    assert dock.run_kwic() == []
