# Changelog

Semua perubahan tercatat di berkas ini.

Format didasari pada [Keep a Changelog](https://keepachangelog.com/id/1.1.0/),
dan proyek ini mengikuti [Semantic Versioning](https://semver.org/lang/id/).

## [Unreleased]

### Ditambahkan

- Fondasi proyek: `pyproject.toml`, `config.py`, `resources.py`
- `core/state.py`: mode `READ_ONLY`/`READ_WRITE`, pemantauan proses Zotero via `psutil` (interval 2 detik), flag snapshot per sesi
- `core/models.py`: model Pydantic `Item`, `Collection`, `ItemType` sesuai skema `zotero.sqlite`
- `db/sqlite_repo.py`: akses read-only ke `zotero.sqlite` via URI `mode=ro&nolock=1`
- `db/sidecar_db.py`: SQLite sidecar Khizana (key-value) di direktori data aplikasi
- `db/integrity_auditor.py`: auditor konsistensi antara `zotero.sqlite` dan sidecar
- Suite pengujian Fase 1 (27 test) di `tests/`
- `PLAN.md` sebagai design doc utama (7 fase implementasi)
- `.agentignore` dan `AGENT_GUIDE.md` untuk efisiensi agen AI
- `scripts/build_binary.py` (Nuitka single-file + bundled `rclone`)
- `.github/workflows/release.yml` (CI/CD tag `v*` + rolling release `latest`)
- Fase 2: Tantivy full-text search (`tantivy_schema.py`, `pdf_indexer.py` via PyMuPDF, `query_service.py`)
- Fase 3: Corpus Workbench (`duckdb_engine.py`, `concordancer.py` KWIC, `statistics.py`, `similarity.py` TF-IDF cosine, `excerpts.py` SLR matrix, `snapshot.py` Parquet)
- Fase 4: Event bus & hook dispatcher (`events.py`, `hooks.py`), GitHub update checker (`update_checker.py`, cache TTL + verifikasi SHA-256), Zotero Cloud API v3 delta sync (`zotero_api.py`), BYOC rclone sync (`byoc_rclone.py`, zstandard + `sync.lock`), sync orchestrator (`sync_orchestrator.py`), Local Research API (`research_api.py`, FastAPI :23120 + SSE stream)
- Fase 5: Citekey generator & CSL formatter (`citation/citekey.py`, `citation/csl_formatter.py`), DOI metadata resolver Crossref via habanero (`ingest/metadata_resolver.py`), folder watcher via watchdog (`ingest/folder_watcher.py`), Connector server `:23119` (`ingest/connector_server.py`, diblokir saat READ_ONLY), scripting SDK `khz` & script runner (`scripting/public_sdk.py`, `scripting/script_runner.py`)
- Fase 6: Desktop UI PySide6 (`ui/main_window.py` dengan label mode READ_ONLY/READ_WRITE, `ui/item_table_model.py`, `ui/facet_sidebar.py`, `ui/pdf_viewer_pane.py` render halaman pertama via PyMuPDF, `ui/corpus_dock.py` KWIC, `ui/script_console.py`, `ui/update_dialog.py`) dan entry point `khizana.main:run`
- Fase 7: `scripts/build_binary.py` (Nuitka single-file + bundled `rclone`) dan `.github/workflows/release.yml` (tag `v*`, build 4 target OS/arch, `SHA256SUMS.txt`, rilis versi + rolling `latest` atomik)

### Diperbaiki

- `write_item()` terimplementasi dengan snapshot backup sebelum transaksi tulis pertama sesi (sebelumnya placeholder)
- Migrasi `fitz` -> `pymupdf` (peringatan deprecation hilang)
- Endpoint SSE `/events` tidak lagi memblokir thread (polling + unsubscribe saat disconnect) dan teruji otomatis
- Formatter CSL kini memakai citeproc-py penuh (style bawaan atau berkas style pengganti) dengan fallback author-date
- Connector `saveItems` kini menyimpan item via repo bila dikonfigurasi
- PDF viewer dengan paginasi (sebelumnya/selanjutnya), MainWindow autoload repo + filter pencarian, flag CLI `--version`
- Pemulihan import tidak terpakai di seluruh `src/` dan `tests/` (ruff bersih)
- UI dirombak menyerupai Zotero: panel Koleksi (tree) + Tags yang memfilter, kolom tabel Judul/Pembuat/Tanggal/Tipe/Tags yang dapat diurutkan, panel Info item terpilih (DOI, abstrak, lampiran PDF), dan data enriched dari `zotero.sqlite` (creators, tags, collections, attachments, date/DOI/abstract)
