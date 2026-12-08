# Kontribusi

Terima kasih telah berkontribusi pada Khizana. Berikut panduan singkat.

## Alur kerja

1. Buat issue untuk fitur atau bug yang akan dikerjakan.
2. Buat branch dari `master`: `git checkout -b fitur/nama-fitur`
3. Kerjakan satu fase sesuai `docs/superpowers/plans/`.
4. Tulis tes terlebih dahulu (TDD), lalu implementasi, lalu jalankan `uv run pytest`.
5. Commit setiap task dengan pesan yang jelas, mis. `feat: tambahkan modul X`.
6. Buka pull request ke `master`.

## Standar kode

- Python 3.12+ dengan type hints modern (`list[...]`, `dict[...]`, `Path`, `X | None`).
- Setiap modul inti wajib memiliki unit test terisolasi di `tests/` menggunakan `tmp_path`.
- Jangan menyentuh data `zotero.sqlite` asli milik pengguna saat menjalankan tes otomatis.
- 100% Pure Python; dilarang JS/TS, Node.js, Electron, Tauri, atau embedded browser.

## Lisensi

Dengan berkontribusi, Anda menyetujui bahwa kontribusi Anda dilisensikan di bawah [MIT License](LICENSE).
