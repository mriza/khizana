"""Konfigurasi aplikasi Khizana: konstanta path, pengaturan, dan default mode."""

from pathlib import Path

from platformdirs import user_data_dir

APP_NAME = "khizana"
APP_VERSION = "0.0.1"

# Direktori data aplikasi (menyesuaikan platform via platformdirs)
DATA_DIR = Path(user_data_dir(APP_NAME, appauthor=False))

# Nama proses Zotero yang dipantau untuk read-only guard
ZOTERO_PROCESS_NAMES = {"zotero", "zotero-bin", "Zotero", "zotero.exe"}

# Interval pemantauan proses Zotero (detik)
ZOTERO_MONITOR_INTERVAL_SECONDS = 2

# Default mode aplikasi (READ_ONLY atau READ_WRITE)
DEFAULT_MODE = "READ_WRITE"

# Port Local Research API (terpisah dari Connector :23119)
LOCAL_API_PORT = 23120

# Port Connector untuk Zotero Connector
CONNECTOR_PORT = 23119

# Nama file sidecar Khizana
SIDECAR_DB_NAME = "khizana_sidecar.sqlite"

# Prefix file snapshot backup zotero.sqlite
SNAPSHOT_PREFIX = "zotero.sqlite.bak."

# Kompresi backup BYOC
BACKUP_COMPRESSION_EXT = ".zst"

# Kunci sinkronisasi remote BYOC
SYNC_LOCK_NAME = "sync.lock"
