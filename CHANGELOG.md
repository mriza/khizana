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
