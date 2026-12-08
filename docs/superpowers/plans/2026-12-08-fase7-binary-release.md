# Fase 7 (Single Binary Build & GitHub Actions Tag Release) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build single-file binary via Nuitka (bundled rclone) dan workflow CI/CD tag `v*` dengan rilis versi + rolling `latest` atomik.

**Arsitektur:** `scripts/build_binary.py` menjalankan Nuitka --onefile dengan plugin PySide6, menyertakan paket native (tantivy, duckdb, pyarrow, polars, pymupdf) dan biner rclone dari `vendor/rclone` sebagai data file di `bin/`. `.github/workflows/release.yml`: job test (`uv sync --frozen --extra dev` + pytest), job build matriks 4 target (Linux x86_64, macOS Intel, macOS ARM64, Windows x64) dengan unduhan rclone yang cocok, job release membuat `SHA256SUMS.txt`, rilis versi tag, lalu memindahkan tag `latest` untuk rilis stabil saja.

**Spec:** `PLAN.md` (Fase 7)

## Tasks

### Task 1: Build script & release workflow
Create `scripts/build_binary.py`, `.github/workflows/release.yml`, `AGENT_GUIDE.md`, `.agentignore`. Verifikasi YAML dengan parser dan script dengan `--help`.
Commit: `feat: single binary build script and tag release workflow`

### Task 2: Pembangunan binary lokal (verifikasi sebelum tag)
`uv sync --extra build`, unduh rclone ke `vendor/rclone`, jalankan build_binary, jalankan biner lokal (`--version` + smoke GUI offscreen).
Commit: tidak ada (dist/vendor diabaikan git)

### Task 3: Suite penuh & CHANGELOG
Jalankan `uv run pytest`, update CHANGELOG, commit, push master (tanpa tag).

## Self-Review

Kedua berkas sesuai konten yang disiapkan pengguna; verifikasi lokal wajib sebelum tag `v*` dipush.
