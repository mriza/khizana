# Fase 5 (Scripting SDK `khz`, Watched Folder, Connector `:23119`, Citekey & CSL) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** SDK scripting publik `khz`, script runner, folder watcher, metadata resolver (DOI/Crossref via habanero), Connector server `:23119`, citekey generator, dan CSL formatter.

**Arsitektur:** `citation/citekey.py` menghasilkan citekey deterministik; `citation/csl_formatter.py` memformat kutipan (fallback author-date/numeric, citeproc-py bila style tersedia). `ingest/metadata_resolver.py` menyelesaikan DOI via Crossref (habanero) dengan fetcher yang dapat diinjeksi untuk tes. `ingest/folder_watcher.py` memantau folder via watchdog. `ingest/connector_server.py` adalah FastAPI `:23119` untuk Zotero Connector (diblokir saat READ_ONLY). `scripting/public_sdk.py` adalah fasad `khz`; `scripting/script_runner.py` menjalankannya dengan globals terbatas dan menangkap error.

**Tech Stack:** Python 3.12+, `watchdog`, `fastapi`, `uvicorn`, `habanero`, `citeproc-py`, `pytest`

**Spec:** `PLAN.md` (Fase 5)

## Global Constraints

- 100% Pure Python; type hints Python 3.12
- Connector di port 23119, terpisah dari Research API 23120
- Operasi tulis Connector diblokir saat READ_ONLY
- Tes offline dan terisolasi (`tmp_path`, fetcher injeksi, TestClient)
- Fitur eksternal opsional gagal dengan graceful (tidak crash)

## Review Focus

- DOI kosong/format `doi.org/...` -> dinormalisasi, tidak crash
- Folder watcher hanya memicu untuk ekstensi terdaftar
- Connector `saveItems` saat READ_ONLY -> 403
- Script error -> hasil error terstruktur, runner tidak crash
- Citekey deterministik untuk input yang sama

## Tasks

### Task 1: Citation — citekey & CSL formatter

**Files:** Create `src/khizana/citation/__init__.py`, `src/khizana/citation/citekey.py`, `src/khizana/citation/csl_formatter.py`; Test `tests/test_citekey.py`, `tests/test_csl_formatter.py`
**Produces:** `generate_citekey(creators, year, title) -> str`; `format_citation(item, style="author-date") -> str`

- [ ] Step 1: test gagal -> Step 2: jalankan -> Step 3: implementasi -> Step 4: test lulus -> Step 5: commit `feat: citekey generator and CSL formatter`

### Task 2: Metadata resolver (DOI/Crossref)

**Files:** Create `src/khizana/ingest/__init__.py`, `src/khizana/ingest/metadata_resolver.py`; Test `tests/test_metadata_resolver.py`
**Produces:** `normalize_doi(doi)`, `MetadataResolver.resolve_doi(doi) -> dict`

- [ ] Step 1–5: commit `feat: DOI metadata resolver via Crossref`

### Task 3: Folder watcher

**Files:** Create `src/khizana/ingest/folder_watcher.py`; Test `tests/test_folder_watcher.py`
**Produces:** `PdfFileHandler(callback, extensions)`, `FolderWatcher.start()/stop()`

- [ ] Step 1–5: commit `feat: watched folder ingestion via watchdog`

### Task 4: Connector server :23119

**Files:** Create `src/khizana/ingest/connector_server.py`; Test `tests/test_connector_server.py`
**Produces:** `ConnectorServer` dengan `app`, `POST /connector/saveItems`, `GET /connector/ping`

- [ ] Step 1–5: commit `feat: Zotero Connector server on port 23119`

### Task 5: Scripting SDK `khz` & runner

**Files:** Create `src/khizana/scripting/__init__.py`, `src/khizana/scripting/public_sdk.py`, `src/khizana/scripting/script_runner.py`; Test `tests/test_public_sdk.py`, `tests/test_script_runner.py`
**Produces:** `KhzSdk.ping()/search()/list_items()`; `run_script(path, sdk) -> dict`

- [ ] Step 1–5: commit `feat: khz scripting SDK and script runner`

### Task 6: Suite penuh Fase 5

- [ ] Jalankan `uv run pytest`, update CHANGELOG, commit, push

## Self-Review

Coverage PLAN.md Fase 5 lengkap; setiap modul punya test offline; guard READ_ONLY untuk Connector; urutan eksekusi Native.
