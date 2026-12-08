# Khizana — Research Reference Manager, Solr-Like Search Engine & Corpus Workbench

**100% Pure Python**, Python 3.12+, paket via `uv`, distribusi single-binary Nuitka.
Lihat `docs/superpowers/plans/` untuk rencana implementasi per fase.

## Fase 1 — Core, Cross-Platform, Read-Only Guard, zotero.sqlite & Sidecar
`pyproject.toml`, `config.py`, `resources.py`, `core/state.py`, `core/models.py`,
`db/sqlite_repo.py`, `db/sidecar_db.py`, `db/integrity_auditor.py`.

## Fase 2 — Tantivy Search & PDF/Parquet Pipeline
`search/tantivy_schema.py`, `search/pdf_indexer.py`, `search/query_service.py`.

## Fase 3 — Corpus Workbench, Similarity, Excerpts & Snapshots
`db/duckdb_engine.py`, `corpus/concordancer.py`, `corpus/statistics.py`,
`corpus/similarity.py`, `corpus/excerpts.py`, `corpus/snapshot.py`.

## Fase 4 — Dual Cloud Sync, Hooks, Local API & Update Checker
`sync/byoc_rclone.py`, `sync/zotero_api.py`, `sync/sync_orchestrator.py`,
`core/events.py`, `core/hooks.py`, `api/research_api.py`, `core/update_checker.py`.

## Fase 5 — Scripting SDK `khz`, Watched Folder, Connector `:23119`, Citekey & CSL
`scripting/public_sdk.py`, `scripting/script_runner.py`,
`ingest/folder_watcher.py`, `ingest/metadata_resolver.py`,
`ingest/connector_server.py`, `citation/citekey.py`, `citation/csl_formatter.py`.

## Fase 6 — PySide6 Desktop UI
`ui/main_window.py`, `ui/item_table_model.py`, `ui/facet_sidebar.py`,
`ui/pdf_viewer_pane.py`, `ui/corpus_dock.py`, `ui/script_console.py`,
`ui/update_dialog.py`.

## Fase 7 — Single Binary Build & GitHub Actions Tag Release
`scripts/build_binary.py` (Nuitka + bundled `rclone`) dan
`.github/workflows/release.yml`.
