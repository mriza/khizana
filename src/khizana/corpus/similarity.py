"""Similarity antar dokumen untuk corpus workbench."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class Similarity:
    """Menghitung similarity antar dokumen menggunakan TF-IDF + cosine similarity."""

    def tfidf_matrix(self, docs: list[str]):
        """Bangun matriks TF-IDF dari daftar dokumen."""
        vectorizer = TfidfVectorizer()
        return vectorizer.fit_transform(docs), vectorizer

    def cosine_similarity(self, docs: list[str]) -> list[list[float]]:
        """Hitung cosine similarity antara semua pasang dokumen.

        Returns:
            Matriks similarity (n x n) di mana nilai [i][j] adalah
            similarity antara dokumen i dan j.
        """
        if not docs:
            return []
        if len(docs) == 1:
            return [[1.0]]
        matrix, _ = self.tfidf_matrix(docs)
        sim = cosine_similarity(matrix)
        return sim.tolist()
