# Khizana

**Research Reference Manager, Solr-Like Search Engine & Corpus Workbench** — 100% Pure Python, distribusi single-file binary via Nuitka.

> 🚧 Dalam pengembangan aktif (pre-release). Lihat `docs/superpowers/plans/` untuk rencana implementasi per fase.

## Apa itu Khizana?

Khizana adalah manajer referensi riset buatan Indonesia yang sepenuhnya ditulis dalam Python. Tujuannya adalah mengganti kebutuhan atas server eksternal atau setup manual yang rumit — cukup satu biner standalone, langsung siap pakai di Linux, macOS, dan Windows.

## Fitur inti (Fase 1–7)

- **Kompatibel `zotero.sqlite`** — buka pustaka Zotero existing tanpa mengubah skema aslinya.
- **Strict Read-Only Guard** — saat Zotero berjalan, `zotero.sqlite` dibuka read-only (`mode=ro&nolock=1`) untuk mencegah korupsi data.
- **Sidecar Khizana** — fitur tambahan (Smart Collections, dst.) disimpan di SQLite terpisah, tidak menyentuh `zotero.sqlite`.
- **Pencarian Tantivy** — indeks teks lengkap untuk judul, abstrak, dan anotasi PDF.
- **Corpus Workbench** — KWIC/concordancer, statistik, similarity, dan snapshot corpus via DuckDB + Parquet.
- **Dual Cloud Sync** — Zotero Cloud API v3 + BYOC melalui `rclone` (bundled) ke Google Drive, MEGA, Dropbox, Box, Nextcloud, S3, dan lainnya.
- **Local Research API** — HTTP API di `127.0.0.1:23120` dengan SSE stream dan hook dispatcher (`on_item_added`, `on_pdf_indexed`, `on_mode_changed`).
- **GitHub Release Update Checker** — cek versi terbaru dari rilis GitHub, verifikasi SHA-256.

## Persyaratan

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/) (disarankan)

## Instalasi dari source

```bash
git clone git@github.com:mriza/khizana.git
cd khizana
uv sync --extra dev
uv run khizana
```

## Build single binary (Nuitka)

```bash
uv sync --extra build
uv run python scripts/build_binary.py \
  --output-name khizana-linux-x86_64 \
  --rclone-dir vendor/rclone
```

## Lisensi

[MIT License](LICENSE) — FOSS ringan, bebas digunakan, dimodifikasi, dan didistribusikan.

## Kontribusi

Lihat [`CONTRIBUTING.md`](CONTRIBUTING.md) dan [`docs/superpowers/plans/`](docs/superpowers/plans/) untuk rencana implementasi per fase.

## Repositori

- GitHub: https://github.com/mriza/khizana
- Git remote: `git@github.com:mriza/khizana.git`

## Deskripsi singkat (untuk GitHub)

100% Pure Python Research Reference Manager, Solr-Like Search Engine & Corpus Workbench. Single-file binary via Nuitka. Kompatibel `zotero.sqlite`, read-only guard, dual cloud sync (Zotero API + rclone BYOC), dan Local Research API.
