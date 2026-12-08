"""Concordancer KWIC (Keyword-in-Context) untuk corpus workbench."""

import re


class Concordancer:
    """Menghasilkan tampilan KWIC dari teks korpus."""

    def kwic(
        self,
        text: str,
        keyword: str,
        context: int = 50,
    ) -> list[dict]:
        """Cari semua kemunculan kata kunci dan kembalikan konteks di sekitarnya.

        Args:
            text: Teks sumber.
            keyword: Kata kunci yang dicari (case-insensitive).
            context: Jumlah karakter di kiri dan kanan kata kunci.

        Returns:
            Daftar dict dengan kunci: keyword, left, right, position.
        """
        if not text or not keyword:
            return []

        results: list[dict] = []
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        for match in pattern.finditer(text):
            start = match.start()
            end = match.end()
            left_start = max(0, start - context)
            right_end = min(len(text), end + context)
            results.append(
                {
                    "keyword": match.group(),
                    "left": text[left_start:start],
                    "right": text[end:right_end],
                    "position": start,
                }
            )
        return results
