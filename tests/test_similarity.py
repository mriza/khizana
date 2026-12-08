"""Unit tests untuk khizana.corpus.similarity."""

from khizana.corpus.similarity import Similarity


def test_cosine_similarity_empty():
    sim = Similarity()
    assert sim.cosine_similarity([]) == []


def test_cosine_similarity_single_doc():
    sim = Similarity()
    result = sim.cosine_similarity(["Ini adalah satu dokumen saja."])
    assert result == [[1.0]]


def test_cosine_similarity_identical_docs():
    sim = Similarity()
    docs = ["Khizana adalah manajer referensi riset.", "Khizana adalah manajer referensi riset."]
    result = sim.cosine_similarity(docs)
    assert len(result) == 2
    assert len(result[0]) == 2
    assert abs(result[0][1] - 1.0) < 1e-6
    assert abs(result[1][0] - 1.0) < 1e-6


def test_cosine_similarity_different_docs():
    sim = Similarity()
    docs = ["Khizana adalah manajer referensi riset.", "Python adalah bahasa pemrograman yang populer."]
    result = sim.cosine_similarity(docs)
    assert len(result) == 2
    assert len(result[0]) == 2
    # Similarity between different docs should be low (0 or near 0)
    assert result[0][1] < 0.5
    assert result[1][0] < 0.5
    # Self-similarity should be 1.0
    assert abs(result[0][0] - 1.0) < 1e-6
    assert abs(result[1][1] - 1.0) < 1e-6


def test_tfidf_matrix():
    sim = Similarity()
    docs = ["Khizana riset", "Python pemrograman"]
    matrix, _vectorizer = sim.tfidf_matrix(docs)
    assert matrix.shape[0] == 2
    assert matrix.shape[1] > 0
