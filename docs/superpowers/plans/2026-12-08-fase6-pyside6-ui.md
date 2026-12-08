# Fase 6 (PySide6 Desktop UI) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Desktop UI PySide6 Khizana: jendela utama, tabel item, sidebar facet, panel PDF, dock korpus, konsol skrip, dialog update, dan entry point `khizana.main:run`.

**Arsitektur:** `ui/item_table_model.py` adalah `QAbstractTableModel` untuk daftar item. `ui/main_window.py` merakit tabel, sidebar facet, panel PDF, dock korpus, dan konsol skrip; label mode menampilkan READ_ONLY/READ_WRITE dari `AppState`. Komponen lain widget mandiri yang dapat diuji headless (`QT_QPA_PLATFORM=offscreen`) dengan fixture `qapp` di `tests/conftest.py`.

**Tech Stack:** Python 3.12+, `PySide6>=6.7.0`, `PyMuPDF` (render thubnail PDF), `pytest`

**Spec:** `PLAN.md` (Fase 6)

## Global Constraints

- 100% Pure Python (PySide6); tidak ada JS/TS/browser
- Semua widget harus bisa dibuat headless dengan platform offscreen
- Mode READ_ONLY harus terlihat jelas di UI (label/badge mode)
- Tidak menyentuh `zotero.sqlite` asli saat test; gunakan data tiruan/tmp_path
- Entry point `khizana = khizana.main:run` (pyproject) harus tersedia

## Review Focus

- Konstruksi MainWindow headless tidak crash
- Model tabel menampilkan baris/kolom yang benar setelah refresh
- Label mode berubah mengikuti AppState (READ_ONLY terlihat)
- Panel PDF untuk berkas hilang tidak crash
- Konsol skrip menampilkan output dan error dengan jelas

## Tasks

### Task 1: Item table model + fixture qapp
Create `ui/__init__.py`, `ui/item_table_model.py`, `tests/conftest.py`; Test `tests/test_item_table_model.py`. Commit: `feat: item table model for desktop UI`

### Task 2: Facet sidebar & PDF viewer pane
Create `ui/facet_sidebar.py`, `ui/pdf_viewer_pane.py`; Test `tests/test_facet_sidebar.py`, `tests/test_pdf_viewer_pane.py`. Commit: `feat: facet sidebar and PDF viewer pane`

### Task 3: Corpus dock & script console
Create `ui/corpus_dock.py`, `ui/script_console.py`; Test `tests/test_corpus_dock.py`, `tests/test_script_console.py`. Commit: `feat: corpus dock and script console widgets`

### Task 4: Update dialog & main window
Create `ui/update_dialog.py`, `ui/main_window.py`, `main.py`; Test `tests/test_update_dialog.py`, `tests/test_main_window.py`. Commit: `feat: main window and update dialog`

### Task 5: Suite penuh Fase 6
Jalankan `uv run pytest`, update CHANGELOG, commit, push.

## Self-Review

Seluruh modul Fase 6 di PLAN.md tercover + `main.py` (entry point pyproject). Test headless offscreen.
