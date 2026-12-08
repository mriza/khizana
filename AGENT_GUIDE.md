# AGENT EXECUTION & TOKEN EFFICIENCY GUIDE — Khizana

Panduan ini wajib diikuti oleh agen AI di Antigravity IDE agar eksekusi cepat, akurat, dan hemat kuota token/kredit.

## 1. Alur Kerja Per Fase
- Kerjakan **satu fase dalam satu giliran** sesuai urutan di `PLAN.md` (Fase 1 -> Fase 7).
- Jangan mengubah file di luar fase aktif kecuali ada *bug* langsung pada dependensi fase sebelumnya.
- Tutup setiap fase dengan menjalankan `pytest` yang relevan, lalu laporkan secara ringkas:
  1. Daftar file yang dibuat/diubah.
  2. Ringkasan hasil `pytest` (jumlah test lulus/gagal).
  3. Catatan atau asumsi penting untuk fase berikutnya.

## 2. Strategi Hemat Token & Konteks
- **Targeted Read Only:** Jangan membaca seluruh *tree* proyek atau file besar secara utuh bila hanya perlu bagian tertentu. Gunakan pencarian simbol/grep atau *line-sliced read* pada rentang baris yang dibutuhkan.
- **Hindari Baca Ulang Tanpa Perubahan:** Jangan membaca ulang file yang baru saja Anda tulis pada giliran yang sama kecuali untuk verifikasi spesifik setelah edit.
- **Minimalist Diff & Concise Output:** Saat menulis penjelasan di chat, hindari mengulang seluruh isi kode yang sudah ditulis ke file. Berikan ringkasan poin-poin penting dan perintah verifikasi saja.
- **Abaikan Direktori Berat:** Jangan pernah membaca atau mengindeks direktori/file di `.agentignore` (seperti `.venv/`, `dist/`, `build/`, `vendor/`, `tantivy_idx/`, `corpus_store/`, `backups/`, `*.sqlite*`, `*.parquet`, `*.zst`).

## 3. Standar Kode & Pengujian
- Gunakan *type hints* modern Python 3.12 (`list[...]`, `dict[...]`, `Path`, `X | None`).
- Setiap modul inti wajib memiliki *unit test* terisolasi di `tests/` menggunakan `tmp_path` milik `pytest` (jangan menyentuh data Zotero asli milik pengguna saat menjalankan test otomatis).
- Jalankan pengujian spesifik fase terlebih dahulu (`uv run pytest tests/test_...py -q`) sebelum menjalankan seluruh suite.
