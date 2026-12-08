# Petunjuk Agen AI — Khizana

Berkas ini adalah instruksi untuk agen AI yang bekerja pada repositori Khizana.

## Prinsip utama

1. **100% Pure Python:** Dilarang JS/TS, Node.js, Electron, Tauri, atau embedded browser.
2. **Reuse Existing Libraries:** Pakai library yang sudah ada (`PySide6`, `tantivy`, `duckdb`, `pyarrow`, `polars`, `PyMuPDF`, `citeproc-py`, `nltk`, `scikit-learn`, `watchdog`, `fastapi`, `uvicorn`, `httpx`, `habanero`, `rclone-python`, `zstandard`, `psutil`, `keyring`, `platformdirs`, `packaging`, `pydantic`). Jangan menulis ulang parser/mesin kompleks yang sudah tersedia.
3. **Zero Manual User Setup:** Semua kebutuhan runtime lokal ditangani otomatis oleh Khizana. Fitur opsional harus *gracefully optional*.
4. **Path & Process Hygiene:** Gunakan `pathlib.Path`, `platformdirs`, dan `get_resource_path()` (`resources.py`) untuk mode source maupun frozen binary (`__compiled__` / `sys.frozen` / `sys._MEIPASS`).
5. **Kompatibilitas `zotero.sqlite`:** Jangan mengubah skema tabel bawaan. Fitur tambahan disimpan di sidecar terpisah.
6. **Strict Read-Only Guard:** Cek proses Zotero setiap 2 detik. Jika Zotero berjalan -> READ_ONLY, buka `zotero.sqlite` via `file:...?mode=ro&nolock=1`, kunci seluruh operasi tulis. Jika tidak berjalan -> READ_WRITE, buat snapshot backup sebelum transaksi tulis pertama sesi.

## Struktur direktori

```
khizana/
├── pyproject.toml
├── PLAN.md
├── AGENT_GUIDE.md
├── .agentignore
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── AGENTS.md
├── docs/superpowers/plans/   <- rencana implementasi per fase
├── scripts/build_binary.py
├── .github/workflows/release.yml
├── tests/                    <- unit test dengan tmp_path (pytest)
└── src/khizana/
    ├── __init__.py
    ├── config.py
    ├── resources.py
    ├── core/                 <- state.py, models.py
    ├── db/                   <- sqlite_repo.py, sidecar_db.py, integrity_auditor.py
    ├── search/               <- tantivy_schema.py, pdf_indexer.py, query_service.py (Fase 2)
    ├── corpus/               <- Fase 3
    ├── sync/                 <- Fase 4
    ├── ingest/               <- Fase 5
    ├── citation/             <- Fase 5
    ├── scripting/            <- Fase 5
    ├── api/                  <- Fase 4
    └── ui/                   <- Fase 6
```

## Alur eksekusi

- Kerjakan **satu fase dalam satu giliran** sesuai urutan di `PLAN.md`.
- Tutup setiap fase dengan menjalankan `uv run pytest`, lalu laporkan ringkas.
- Jangan membaca seluruh tree proyek atau file besar secara utuh. Gunakan targeted read / line-sliced.
- Abaikan direktori di `.agentignore` (`.venv/`, `dist/`, `build/`, `tantivy_idx/`, `corpus_store/`, `backups/`, `*.sqlite*`, `*.parquet`, `*.zst`).

## Perintah penting

```bash
uv sync --extra dev          # instal dependensi + dev
uv run pytest -q             # jalankan semua tes
uv run pytest tests/test_<nama>.py -v  # tes spesifik
```

## Repositori GitHub

- Remote: `git@github.com:mriza/khizana.git`
- GitHub CLI sudah tersedia di laptop pengembang.
