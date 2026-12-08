"""Structured excerpts untuk SLR (Systematic Literature Review) matrix."""

import re


class Excerpts:
    """Ekstrak cuplikan teks yang cocok dengan pola dan susun dalam matriks SLR."""

    def extract(
        self,
        doc_id: str,
        text: str,
        patterns: list[str],
    ) -> list[dict]:
        """Ekstrak cuplikan teks yang cocok dengan pola regex.

        Args:
            doc_id: Identifikasi dokumen.
            text: Teks sumber.
            patterns: Daftar pola regex yang dicari.

        Returns:
            Daftar dict dengan kunci: doc_id, pattern, excerpt, position.
        """
        results: list[dict] = []
        if not text or not patterns:
            return results
        for pattern in patterns:
            try:
                regex = re.compile(pattern, re.IGNORECASE)
            except re.error:
                continue
            for match in regex.finditer(text):
                results.append(
                    {
                        "doc_id": doc_id,
                        "pattern": pattern,
                        "excerpt": match.group(),
                        "position": match.start(),
                    }
                )
        return results

    def to_slr_matrix(
        self, excerpts: list[dict]
    ) -> list[dict]:
        """Susun excerpts dalam format matriks SLR.

        Setiap baris merepresentasikan satu dokumen dengan kolom
        untuk setiap pola yang ditemukan.

        Returns:
            Daftar dict dengan kunci: doc_id, dan satu kunci per pola
            yang berisi daftar excerpts.
        """
        matrix: dict[str, dict] = {}
        for excerpt in excerpts:
            doc_id = excerpt["doc_id"]
            pattern = excerpt["pattern"]
            if doc_id not in matrix:
                matrix[doc_id] = {"doc_id": doc_id}
            if pattern not in matrix[doc_id]:
                matrix[doc_id][pattern] = []
            matrix[doc_id][pattern].append(excerpt["excerpt"])
        return list(matrix.values())
