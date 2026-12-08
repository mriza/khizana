# Fase 4 (Dual Cloud Sync, Hooks, Local API & Update Checker) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Membangun Dua Cloud Sync (Zotero API v3 + BYOC rclone), Event Hooks, Local Research API, dan Update Checker untuk Khizana.

**Arsitektur:** `core/events.py` dan `core/hooks.py` menyediakan sistem event dengan hook dispatcher (`on_item_added`, `on_pdf_indexed`, `on_mode_changed`). `sync/zotero_api.py` klien Zotero Cloud API v3 via `httpx` dengan delta sync. `sync/byoc_rclone.py` sinkronisasi via bundled rclone (rclone-python) ke cloud penyimpanan pengguna. `sync/sync_orchestrator.py` mengoentorkan semua operasi sinkronisasi dengan guard READ_ONLY. `api/research_api.py` Local HTTP API (FastAPI) di port 23120 dengan SSE stream. `core/update_checker.py` cek rilis GitHub dengan cache TTL + verifikasi SHA-256.

**Tech Stack:** Python 3.12+, `httpx>=0.27.0`, `fastapi>=0.115.0`, `uvicorn>=0.30.0`, `rclone-python>=0.1.24`, `zstandard>=0.23.0`, `keyring>=25.0.0`, `packaging>=24.1`, `pydantic>=2.9.0`, `pytest`

**Spec:** `PLAN.md` (Fase 4)

## Global Constraints

- 100% Pure Python; dilarang JS/TS, Node.js, Electron, Tauri, embedded browser
- Python 3.12+ type hints (`list[...]`, `dict[...]`, `Path`, `X | None`)
- Sinkronisasi cloud HANYA saat mode READ_WRITE (Zotero tidak berjalan)
- Local API di port 23120 (terpisah dari Connector :23119)
- Bundled rclone berada di `bin/rclone` (diakses via `get_resource_path()`)
- Update checker verifikasi SHA-256 aset biner
- Setiap modul inti wajib memiliki unit test terisolasi di `tests/` menggunakan `tmp_path`
- Tidak menyentuh data `zotero.sqlite` asli milik pengguna saat tes otomatis

## Review Focus

- Mode READ_ONLY -> seluruh operasi tulis sync ditolak, API sync mengembalikan error
- Zotero API v3 -> delta sync via `If-Modified-Since-Version`, tidak mengunduh ulang semua
- BYOC rclone -> backup `zotero.sqlite.zst` + SHA-256 + `sync.lock` remote
- Local API -> respons JSON, SSE stream untuk event real-time
- Update checker -> bandingkan versi via `packaging.version`, verifikasi SHA-256
- Jaringan tidak tersedia -> update checker tidak crash, kembali ke cache

## File Structure

- Create: `src/khizana/core/events.py`
- Create: `src/khizana/core/hooks.py`
- Create: `src/khizana/core/update_checker.py`
- Create: `src/khizana/sync/__init__.py`
- Create: `src/khizana/sync/zotero_api.py`
- Create: `src/khizana/sync/byoc_rclone.py`
- Create: `src/khizana/sync/sync_orchestrator.py`
- Create: `src/khizana/api/__init__.py`
- Create: `src/khizana/api/research_api.py`
- Test: `tests/test_events.py`
- Test: `tests/test_hooks.py`
- Test: `tests/test_update_checker.py`
- Test: `tests/test_zotero_api.py`
- Test: `tests/test_byoc_rclone.py`
- Test: `tests/test_sync_orchestrator.py`
- Test: `tests/test_research_api.py`

## Tasks

### Task 1: Events & Hooks system

**Files:**
- Create: `src/khizana/core/events.py`
- Create: `src/khizana/core/hooks.py`
- Test: `tests/test_events.py`
- Test: `tests/test_hooks.py`

**Interfaces:**
- Consumes: `khizana.core.state.AppState`
- Produces: `class EventBus` (publish/subscribe), `class HookDispatcher` (register hook callbacks, emit `on_item_added`, `on_pdf_indexed`, `on_mode_changed`)

- [ ] **Step 1: Write the failing test**

```python
def test_event_bus_publish_subscribe():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_events.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `EventBus` and `HookDispatcher`**

`EventBus` dengan `subscribe(event, callback)` dan `publish(event, data)`. `HookDispatcher` meluruskan event ke callback terdaftar.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_events.py tests/test_hooks.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/core/events.py src/khizana/core/hooks.py tests/test_events.py tests/test_hooks.py
git commit -m "feat: Event bus and hook dispatcher system"
```

### Task 2: Update checker

**Files:**
- Create: `src/khizana/core/update_checker.py`
- Test: `tests/test_update_checker.py`

**Interfaces:**
- Consumes: `khizana.config.APP_NAME`, `khizana.config.APP_VERSION`
- Produces: `class UpdateChecker` dengan `check_for_update() -> dict`, `has_update() -> bool`, `latest_version() -> str | None`

- [ ] **Step 1: Write the failing test**

```python
def test_update_checker_parses_version():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_update_checker.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `UpdateChecker`**

GET `https://api.github.com/repos/mriza/khizana/releases/latest`, cache TTL lokal, bandingkan versi via `packaging.version`, verifikasi SHA-256.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_update_checker.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/core/update_checker.py tests/test_update_checker.py
git commit -m "feat: GitHub release update checker"
```

### Task 3: Zotero Cloud API v3 client

**Files:**
- Create: `src/khizana/sync/__init__.py`
- Create: `src/khizana/sync/zotero_api.py`
- Test: `tests/test_zotero_api.py`

**Interfaces:**
- Consumes: `khizana.core.state.AppState`, `khizana.core.hooks.HookDispatcher`
- Produces: `class ZoteroApiClient` dengan `sync_metadata() -> dict`, `delta_sync(since_version: str) -> dict`

- [ ] **Step 1: Write the failing test**

```python
def test_zotero_api_client_read_only_blocks():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_zotero_api.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `ZoteroApiClient`**

Klien HTTP via `httpx` ke `https://api.zotero.org`, header `If-Modified-Since-Version` untuk delta sync, kunci tulis saat READ_ONLY.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_zotero_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/sync/__init__.py src/khizana/sync/zotero_api.py tests/test_zotero_api.py
git commit -m "feat: Zotero Cloud API v3 client with delta sync"
```

### Task 4: BYOC rclone sync

**Files:**
- Create: `src/khizana/sync/byoc_rclone.py`
- Test: `tests/test_byoc_rclone.py`

**Interfaces:**
- Consumes: `khizana.core.state.AppState`, `khizana.resources.get_resource_path`
- Produces: `class ByocRcloneSync` dengan `backup_sqlite(remote: str) -> bool`, `restore_sqlite(remote: str) -> bool`, `sync_lock(remote: str) -> bool`

- [ ] **Step 1: Write the failing test**

```python
def test_byoc_rclone_read_only_blocks():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_byoc_rclone.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `ByocRcloneSync`**

Pakai `rclone-python` wrapper dengan biner rclone yang bundled. Kompresi `zstandard`, SHA-256 checksum, file `sync.lock` pada remote.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_byoc_rclone.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/sync/byoc_rclone.py tests/test_byoc_rclone.py
git commit -m "feat: BYOC rclone sync with zstandard compression"
```

### Task 5: Sync orchestrator

**Files:**
- Create: `src/khizana/sync/sync_orchestrator.py`
- Test: `tests/test_sync_orchestrator.py`

**Interfaces:**
- Consumes: `khizana.sync.zotero_api.ZoteroApiClient`, `khizana.sync.byoc_rclone.ByocRcloneSync`, `khizana.core.state.AppState`, `khizana.core.hooks.HookDispatcher`
- Produces: `class SyncOrchestrator` dengan `full_sync() -> dict`, `is_syncing() -> bool`

- [ ] **Step 1: Write the failing test**

```python
def test_sync_orchestrator_read_only_blocks():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_sync_orchestrator.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `SyncOrchestrator`**

Ongoing orchestrasi Zotero API + BYOC rclone, hanya saat READ_WRITE, emit event via HookDispatcher.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_sync_orchestrator.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/sync/sync_orchestrator.py tests/test_sync_orchestrator.py
git commit -m "feat: Sync orchestrator for dual cloud sync"
```

### Task 6: Local Research API (FastAPI)

**Files:**
- Create: `src/khizana/api/__init__.py`
- Create: `src/khizana/api/research_api.py`
- Test: `tests/test_research_api.py`

**Interfaces:**
- Consumes: `khizana.core.state.AppState`, `khizana.core.hooks.HookDispatcher`, `khizana.search.query_service.QueryService`
- Produces: `class ResearchApi` dengan `app` (FastAPI), `start(host, port)`, `stop()`

- [ ] **Step 1: Write the failing test**

```python
def test_research_api_app_creation():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_research_api.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `ResearchApi`**

FastAPI app dengan endpoint: `GET /health`, `GET /search?q=...`, `GET /events` (SSE stream), port 23120.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_research_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/api/__init__.py src/khizana/api/research_api.py tests/test_research_api.py
git commit -m "feat: Local Research API with FastAPI and SSE"
```

### Task 7: Jalankan seluruh suite Fase 4 & verifikasi

**Files:**
- Test: `tests/`

**Interfaces:**
- Consumes: semua modul Fase 4
- Produces: laporan `pytest` lengkap

- [ ] **Step 1: Run full test suite**

Run: `uv run pytest -v`
Expected: semua test PASS

- [ ] **Step 2: Commit**

```bash
git add .
git commit -m "test: run full Fase 4 suite and verify all pass"
```

## Self-Review

1. **Spec coverage:** Setiap requirement Fase 4 di PLAN.md (events, hooks, update_checker, zotero_api, byoc_rclone, sync_orchestrator, research_api) memiliki task dan test.
2. **Step scan:** Setiap step satu tindakan checkable. Tidak ada "TBD".
3. **Type consistency:** Type hints Python 3.12 konsisten. `AppState`, `HookDispatcher`, `ZoteroApiClient`, `ByocRcloneSync`, `SyncOrchestrator`, `ResearchApi`, `UpdateChecker` menggunakan tipe yang konsisten.
4. **Review Focus:** Enam kondisi risiko teruji (READ_ONLY blokir sync, delta sync, zstd+SHA256+sync.lock, SSE stream, version comparison, jaringan tidak tersedia).
5. **Proportion:** Proporsional dengan spec Fase 4.

Plan siap dieksekusi. Saya merekomendasikan **Native** execution karena tugas Fase 4 saling bergantung antarmuka (AppState dipakai semua modul sync, HookDispatcher dipakai orchestrator, dll.).

**Plan complete and saved to `docs/superpowers/plans/2026-12-08-fase4-dual-cloud-sync-hooks-api.md`. Proceed with Native execution?**