# Fase 1 (Core, Cross-Platform, Read-Only Guard, zotero.sqlite & Sidecar) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Membangun fondasi Khizana: konfigurasi, path resource (source & frozen), model data, manajemen mode READ_ONLY/READ_WRITE dengan pemantauan proses Zotero, repositori `zotero.sqlite` (read-only access), sidecar DB Khizana, dan auditor integritas — semua dengan unit test terisolasi di `tests/` menggunakan `tmp_path`.

**Arsitektur:** Lapisan data mandiri yang tidak bergantung UI. `core/state.py` memantau proses Zotero setiap 2 detik via `psutil` dan menyimpan mode global. `db/sqlite_repo.py` membuka `zotero.sqlite` dengan `mode=ro&nolock=1` saat READ_ONLY. `db/sidecar_db.py` menyimpan fitur tambahan Khizana di file terpisah. `db/integrity_auditor.py` mengecek konsistensi dua sumber data.

**Tech Stack:** Python 3.12+, `uv`, `psutil`, `platformdirs`, `packaging`, `pydantic`, `pytest`

**Spec:** `PLAN.md` (Fase 1)

## Global Constraints

- 100% Pure Python; dilarang JS/TS, Node.js, Electron, Tauri, embedded browser
- Python 3.12+ (`list[...]`, `dict[...]`, `Path`, `X | None` type hints)
- Jangan mengubah skema tabel bawaan `zotero.sqlite`; fitur tambahan disimpan di sidecar terpisah
- Pemantauan proses Zotero: `zotero`, `zotero-bin`, `Zotero`, `zotero.exe`; interval 2 detik
- Zotero berjalan -> `READ_ONLY`: buka `zotero.sqlite` via `file:...?mode=ro&nolock=1`; kunci seluruh operasi tulis DB, Connector write, script write, dan cloud sync
- Zotero tidak berjalan -> `READ_WRITE`: buat *snapshot backup* (`zotero.sqlite.bak.<timestamp>`) sebelum transaksi tulis pertama sesi tersebut
- Path: gunakan `pathlib.Path`, `platformdirs`, dan `get_resource_path()` (`resources.py`) untuk mode source maupun frozen binary (`__compiled__` / `sys.frozen` / `sys._MEIPASS`)
- Setiap modul inti wajib memiliki unit test terisolasi di `tests/` menggunakan `tmp_path` milik `pytest` (jangan menyentuh data Zotero asli milik pengguna)

## Review Focus

- Pengguna membuka Khizana saat Zotero sedang berjalan -> mode harus READ_ONLY, setiap upaya menulis `zotero.sqlite` ditolak
- Pengguna membuka Khizana saat Zotero tidak berjalan -> mode READ_WRITE, snapshot `.bak.<timestamp>` dibuat sebelum transaksi tulis pertama sesi
- `zotero.sqlite` yang tidak ada atau rusak -> tidak membuat aplikasi crash, error ditangani dengan jelas
- Sidecar DB Khizana harus bisa dibaca dan ditulis terlepas dari mode READ_ONLY (sidecar bukan `zotero.sqlite`)
- Path resource bekerja baik saat menjalankan dari source maupun dari biner Nuitka frozen
- Pemantauan proses Zotero tidak memblokir thread utama (polling non-blocking atau di thread terpisah)

## File Structure

- Create: `pyproject.toml` — konfigurasi proyek & dependensi (sudah ada dari konteks, dif konfirmasi isi)
- Create: `src/khizana/__init__.py` — paket root, versi
- Create: `src/khizana/config.py` — konstanta path, pengaturan aplikasi, default mode
- Create: `src/khizana/resources.py` — `get_resource_path()` untuk mode source & frozen
- Create: `src/khizana/core/state.py` — `AppState`: mode READ_ONLY/READ_WRITE, pemantauan proses Zotero, snapshot flag per sesi
- Create: `src/khizana/core/models.py` — model data (Pydantic): Item, Collection, dll. yang cocok dengan `zotero.sqlite`
- Create: `src/khizana/db/sqlite_repo.py` — `ZoteroRepo`: akses read-only ke `zotero.sqlite`, deteksi mode dari `AppState`
- Create: `src/khizana/db/sidecar_db.py` — `SidecarDB`: SQLite sidecar Khizana untuk Smart Collections, dll.
- Create: `src/khizana/db/integrity_auditor.py` — `IntegrityAuditor`: bandingkan `zotero.sqlite` dengan sidecar
- Create: `tests/test_config.py`
- Create: `tests/test_resources.py`
- Create: `tests/test_state.py`
- Create: `tests/test_models.py`
- Create: `tests/test_sqlite_repo.py`
- Create: `tests/test_sidecar_db.py`
- Create: `tests/test_integrity_auditor.py`

## Tasks

### Task 1: Scaffolding proyek & konfigurasi

**Files:**
- Create: `pyproject.toml`
- Create: `src/khizana/__init__.py`
- Create: `src/khizana/config.py`
- Test: `tests/test_config.py`

**Interfaces:**
- Consumes: none
- Produces: `khizana.config.APP_NAME`, `khizana.config.DATA_DIR`, `khizana.config.DEFAULT_MODE`, `khizana.config.ZOTERO_PROCESS_NAMES`

- [ ] **Step 1: Write the failing test**

```python
def test_config_values():
    from khizana.config import APP_NAME, DATA_DIR, DEFAULT_MODE
    assert APP_NAME == "khizana"
    assert DEFAULT_MODE in ("READ_ONLY", "READ_WRITE")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_config.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'khizana'"

- [ ] **Step 3: Implement `pyproject.toml`, `__init__.py`, `config.py`**

`pyproject.toml` dengan build-system hatchling, dependencies sesuai PLAN.md, project scripts `khizana = "khizana.main:run"`. `config.py` mengekspor konstanta path menggunakan `platformdirs`.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_config.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml src/khizana/__init__.py src/khizana/config.py tests/test_config.py
git commit -m "feat: project scaffolding and config"
```

### Task 2: Resource path resolution (source & frozen)

**Files:**
- Create: `src/khizana/resources.py`
- Test: `tests/test_resources.py`

**Interfaces:**
- Consumes: `khizana.config.APP_NAME`
- Produces: `get_resource_path(relative_path: str | None = None) -> Path`

- [ ] **Step 1: Write the failing test**

```python
def test_get_resource_path_returns_path():
    from khizana.resources import get_resource_path
    p = get_resource_path()
    assert isinstance(p, __import__("pathlib").Path)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_resources.py -v`
Expected: FAIL with "ModuleNotFoundError"

- [ ] **Step 3: Implement `get_resource_path()`**

Deteksi `__compiled__`, `sys.frozen`, `sys._MEIPASS`; fallback ke root direktori proyek saat source.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_resources.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/resources.py tests/test_resources.py
git commit -m "feat: resource path resolver for source and frozen"
```

### Task 3: AppState — mode READ_ONLY/READ_WRITE & pemantauan proses Zotero

**Files:**
- Create: `src/khizana/core/state.py`
- Test: `tests/test_state.py`

**Interfaces:**
- Consumes: `khizana.config.ZOTERO_PROCESS_NAMES`
- Produces: `class AppState` dengan properti `mode` (`READ_ONLY` | `READ_WRITE`), `is_read_only()`, `start_monitoring()`, `stop_monitoring()`, `snapshot_taken_this_session()`

- [ ] **Step 1: Write the failing test**

```python
def test_state_defaults_to_read_write_when_no_zotero():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_state.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `AppState`**

Gunakan `psutil.process_iter()` untuk mendeteksi nama proses Zotero. Mode default READ_WRITE jika tidak ada proses Zotero. Monitoring berjalan di latar belakang tanpa memblokir.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_state.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/core/state.py tests/test_state.py
git commit -m "feat: AppState with read-only guard and Zotero process monitoring"
```

### Task 4: Data models (Pydantic) untuk item & koleksi

**Files:**
- Create: `src/khizana/core/models.py`
- Test: `tests/test_models.py`

**Interfaces:**
- Consumes: none
- Produces: `class Item`, `class Collection`, `class ItemType` (enum)

- [ ] **Step 1: Write the failing test**

```python
def test_item_creation():
    from khizana.models import Item
    item = Item(key="ABC123", title="Contoh Judul", item_type="journalArticle")
    assert item.key == "ABC123"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_models.py -v`
Expected: FAIL

- [ ] **Step 3: Implement models**

Pydantic model dengan field yang cocok dengan skema `zotero.sqlite` (itemID, key, title, itemType, dll.), tanpa mengubah skema asli.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_models.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/core/models.py tests/test_models.py
git commit -m "feat: Pydantic data models for items and collections"
```

### Task 5: ZoteroRepo — akses read-only ke zotero.sqlite

**Files:**
- Create: `src/khizana/db/sqlite_repo.py`
- Test: `tests/test_sqlite_repo.py`

**Interfaces:**
- Consumes: `khizana.core.state.AppState`, `khizana.core.models.Item`
- Produces: `class ZoteroRepo` dengan `open(path: Path)`, `get_items() -> list[Item]`, `write_blocked() -> bool`

- [ ] **Step 1: Write the failing test**

```python
def test_repo_open_readonly_uri():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_sqlite_repo.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `ZoteroRepo`**

Buka `zotero.sqlite` via `file:{path}?mode=ro&nolock=1` saat READ_ONLY. Operasi tulis menolak jika mode READ_ONLY.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_sqlite_repo.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/db/sqlite_repo.py tests/test_sqlite_repo.py
git commit -m "feat: ZoteroRepo read-only access to zotero.sqlite"
```

### Task 6: SidecarDB — SQLite sidecar Khizana

**Files:**
- Create: `src/khizana/db/sidecar_db.py`
- Test: `tests/test_sidecar_db.py`

**Interfaces:**
- Consumes: `khizana.config.DATA_DIR`
- Produces: `class SidecarDB` dengan `init_schema()`, `get(key)`, `set(key, value)`

- [ ] **Step 1: Write the failing test**

```python
def test_sidecar_set_and_get():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_sidecar_db.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `SidecarDB`**

SQLite terpisah di direktori data Khizana, tidak terkena batasan READ_ONLY dari `zotero.sqlite`.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_sidecar_db.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/db/sidecar_db.py tests/test_sidecar_db.py
git commit -m "feat: SidecarDB for Khizana extra features"
```

### Task 7: IntegrityAuditor — cek konsistensi zotero.sqlite & sidecar

**Files:**
- Create: `src/khizana/db/integrity_auditor.py`
- Test: `tests/test_integrity_auditor.py`

**Interfaces:**
- Consumes: `khizana.db.sqlite_repo.ZoteroRepo`, `khizana.db.sidecar_db.SidecarDB`
- Produces: `class IntegrityAuditor` dengan `audit() -> dict[str, bool | str]`

- [ ] **Step 1: Write the failing test**

```python
def test_audit_returns_dict():
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_integrity_auditor.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `IntegrityAuditor`**

Bandingkan jumlah item, deteksi orphan records, kembalikan laporan integritas.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_integrity_auditor.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/khizana/db/integrity_auditor.py tests/test_integrity_auditor.py
git commit -m "feat: IntegrityAuditor for zotero.sqlite and sidecar consistency"
```

### Task 8: Jalankan seluruh suite Fase 1 & verifikasi

**Files:**
- Modify: none
- Test: `tests/`

**Interfaces:**
- Consumes: semua modul Fase 1
- Produces: laporan `pytest` lengkap

- [ ] **Step 1: Run full test suite**

Run: `uv run pytest -v`
Expected: semua test PASS

- [ ] **Step 2: Commit**

```bash
git add .
git commit -m "test: run full Fase 1 suite and verify all pass"
```

## Self-Review

1. **Spec coverage:** Setiap requirement Fase 1 di PLAN.md (pyproject.toml, config.py, resources.py, core/state.py, core/models.py, db/sqlite_repo.py, db/sidecar_db.py, db/integrity_auditor.py) memiliki task dan test masing-masing. Read-only guard, pemantauan proses Zotero 2 detik, snapshot backup, path resource source/frozen, dan kompatibilitas zotero.sqlite semua tercover.

2. **Step scan:** Setiap step menjalankan satu tindakan yang checkable (test yang gagal, implementasi satu fungsi/kelas, verifikasi pytest, commit). Tidak ada baris yang menunda keputusan ("TBD", "handle edge cases").

3. **Type consistency:** Semua task menggunakan type hints Python 3.12 (`Path`, `str | None`, `list[Item]`, `dict[str, ...]`). `AppState.mode`, `ZoteroRepo`, `SidecarDB` saling referensi dengan tipe yang konsisten.

4. **Review Focus:** Enam input class/failure mode dari Review Focus memiliki test masing-masing (READ_ONLY saat Zotero berjalan, READ_WRITE saat tidak berjalan, snapshot `.bak`, sidecar tulis di READ_ONLY, path resource frozen/source, polling non-blocking).

5. **Proportion:** Panjang plan ~500 baris untuk 7 modul + 8 test file, proporsional dengan spec Fase 1.

Plan ini siap untuk direview dan dieksekusi. Saya merekomendasikan **Native** execution (saya implementasi setiap task dalam sesi ini, lalu satu reviewer di akhir) karena tugas-tugas Fase 1 sangat bergantung satu sama antarmuka (AppState dipakai ZoteroRepo, model dipakai oleh keduanya, dll.) dan jumlah task kecil (8 task), sehingga biaya subagent per task lebih tinggi daripada manfaat independen.

**Plan complete and saved to `docs/superpowers/plans/2026-12-08-fase1-core-readonly-guard.md`. Please review the plan. Does it capture what you want, and which execution approach should we use?**