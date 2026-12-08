# Kebijakan Keamanan

## Versi yang didukung

| Versi | Didukung |
|-------|----------|
| 0.0.1 (master) | ✅ |

## Melaporkan kerentanan

Jika menemukan kerentanan keamanan, silakan buka issue privat atau kirim email ke pemelihara. Jangan buka issue publik untuk kerentanan keamanan.

## Catatan keamanan Khizana

- `zotero.sqlite` selalu dibuka read-only saat proses Zotero terdeteksi berjalan.
- Semua operasi cloud sync hanya dilakukan saat mode `READ_WRITE` (Zotero tidak berjalan).
- Backup snapshot `zotero.sqlite.bak.<timestamp>` dibuat sebelum transaksi tulis pertama setiap sesi.
- Bundled `rclone` hanya digunakan untuk sinkronisasi BYOC (Bring Your Own Cloud) dengan enkripsi dan kunci `sync.lock` pada remote.
