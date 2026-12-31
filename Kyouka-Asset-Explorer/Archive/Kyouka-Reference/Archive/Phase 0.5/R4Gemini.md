**Created:** 12/1/2026 5:12:04  
**Updated:** 12/1/2026 5:12:49  
**Exported:** 12/1/2026 5:17:33  

## Gemini:

## 1. Celah Kritis (Wajib Diperbaiki Sebelum Phase 1A)

### 1.1. Fakta Tag `legacy-v1-archive` di v1.5 Sudah Usang (Pemicu G2 Stop di Phase 1A)
* **Di v1.5 (`00_README.md` §2.3 & `ANNEX_PHASE_1A.md`):** tertulis *"The KAE remote tag list was empty at audit time"* dan menginstruksikan membuat tag di baseline `19a30be830a5a9d926762c2a7fca0183ad4edbe1`.
* **Fakta aktual di remote `Kyouka-Asset-Explorer`:** tag `legacy-v1-archive` **sudah ada** (annotated tag `daf8ac17...`, pesan `"Archive legacy Kyouka v1 baseline"`), menunjuk ke commit **`089f8aa98ccb5508b2c64497b1aff16950dee289`** (commit `"gdrive"`, tepat sebelum `docs/audit/*` dan `tests/*` ditambahkan). Tree commit tersebut sudah berisi lengkap `OLD/`, `OLD2/`, `modules/story_codec.py`, dan `Kyouka-Asset-Explorer.py`.
* **Risiko:** Codex di Phase 1A bisa menghentikan sesi karena SHA tag tidak cocok dengan `19a30be8...`, atau lebih buruk lagi mencoba memindahkan tag (melanggar G5).
* **Perbaikan:** Ubah `00_README.md` dan `ANNEX_PHASE_1A.md` agar secara eksplisit menyatakan `legacy-v1-archive` sudah ada di remote pada `089f8aa98ccb5508b2c64497b1aff16950dee289`—cukup verifikasi keberadaannya & kelengkapan tree-nya, lalu **pertahankan tanpa dipindah**.

### 1.2. Kontradiksi Load Context di Phase 1A (`ANNEX_PHASE_1B` & `presets.json`)
* **Masalah:** `PHASE_1A` melarang memuat `ANNEX_PHASE_1B.md`, tetapi `ANNEX_PHASE_1A.md` menyuruh membuat `settings.default.json`, `tree_rules.json`, dan `presets.json` *"with the schema in ANNEX_PHASE_1B"*. Selain itu, `presets.json` **tidak punya contoh skema JSON** baik di 1A maupun 1B, dan tidak masuk *allowed files* Phase 1B.
* **Risiko:** Eksekutor Phase 1A bakal menebak skema JSON (lalu ditulis ulang di Phase 1B—buang token) atau berhenti dengan G2.
* **Perbaikan:** Pindahkan pembuatan `config/settings.default.json`, `config/tree_rules.json`, dan `config/presets.json` ke **Phase 1B** (tambahkan `config/presets.json` ke *allowed files* 1B dan tulis contoh JSON kanoniknya di `ANNEX_PHASE_1B.md`). Phase 1A cukup membuat `config/glossary.json` (plus sertakan contoh struktur minimal `glossary.json` di `ANNEX_PHASE_1A.md`).

### 1.3. `StateStore` Terkunci di Phase 1B Tanpa API Write Generik & Kolom `detail/reason` Hilang
* **Masalah 1 (Lock-out lintas fase):** Tidak satu pun fase setelah 1B (`2A`, `2B`, `3A`, `4`, `5A`) diizinkan mengedit `src/kyouka/core/state_store.py`, tetapi `ANNEX_PHASE_1B.md` tidak mendefinisikan API transaksi generik pada `StateStore`. Jika 1B hanya membuat method untuk `cdn_snapshots`/`cdn_entries`, maka 2A (`db_versions`), 2B (`fts_db_text`, `fts_meta`), 4 (`acknowledged_at`), dan 5A (`local_inventory`, `fts_extracted_text`) langsung **terkunci oleh aturan allowed-files**.
* **Masalah 2 (Kolom skema kurang):** `ANNEX_PHASE_3A.md` mewajibkan menyimpan terminal 403/404/410 sebagai stage `unavailable` beserta **`reason`**, tetapi DDL `local_inventory` di `ANNEX_PHASE_1B.md` hanya punya `(pool, logical_path, md5_hash, url_hash, stage, cache_path, output_path, updated_at)`—**tidak ada kolom `reason`/`detail`**, padahal DDL dilarang diubah setelah 1B.
* **Perbaikan di `ANNEX_PHASE_1B.md`:**
  1. Tambahkan kolom `detail TEXT` (untuk alasan `unavailable` atau ringkasan status stage) pada `local_inventory`.
  2. Kunci API generik pada `StateStore`: `store.read()` (context manager koneksi read-only tertracking per thread) dan `store.write(fn: Callable[[sqlite3.Connection], T]) -> T` (mengantrekan callable transaksional ke writer thread tunggal, commit/rollback otomatis).

### 1.4. Bug Skema FTS5: Kolom Metadata Tidak `UNINDEXED` & Kolom Tak Terpakai
* **Masalah:** Di `ANNEX_PHASE_1B.md`:
  * `fts_db_text FTS5(table_name, pk_value, column_name, entity_type, entity_id, content)`
  * `fts_extracted_text FTS5(logical_path, md5_hash, source_kind, output_path, content)`
* Tanpa kata kunci `UNINDEXED` pada kolom metadata, SQLite FTS5 trigram akan mengindeks nama tabel, JSON PK, hash MD5, dan path folder! Akibatnya:
  1. Pencarian teks bisa nyasar mencocokkan nama tabel/hash/path (*false positives*) kecuali semua query selalu memberi prefix `content : ...`.
  2. Ukuran `state.sqlite` membengkak 3–5× dan waktu *rebuild* melambat drastis.
  3. Kolom `entity_type` dan `entity_id` ada di DDL 1B, tetapi tidak pernah disebutkan cara pengisiannya di `ANNEX_PHASE_2B.md`.
* **Perbaikan:** Ubah DDL menjadi `UNINDEXED` untuk semua kolom selain `content`, dan hapus `entity_type`/`entity_id` jika memang digantikan oleh `TABLE_TO_RULES` (atau definisikan secara eksplisit bahwa keduanya diisi `NULL`/opsional di Phase 2B).

### 1.5. Tiga Bug Kontrak Resolver di `ANNEX_PHASE_2B.md`
Dibandingkan langsung dengan isi aktual `docs/audit/resolver-rule-table.md` di repo KAE:
1. **`story_detail → UNIT-02` salah dispatch:** Di `ANNEX_PHASE_2B.md`, hit FTS dari `story_detail` (PK `story_id`) di-dispatch ke `STORY-01` **dan** `UNIT-02`. Padahal `UNIT-02` `lookup_sql` memakai `WHERE u.unit_id=?`. Memasukkan `story_id` ke `unit_id=?` akan menghasilkan 0 baris atau karakter yang salah. Hapus `UNIT-02` dari dispatch FTS `story_detail` (`STORY-01` sudah menangani `story_detail` → `a/storydata_<story_id>.unity3d`).
2. **Pemisahan pola `ITEM-01` (multi-tabel) vs `VISUAL-01` (multi-output):** Di `resolver-rule-table.md`, `ITEM-01` memakai `;` untuk memisahkan dua pola dari **dua tabel berbeda** (`<item_id>` vs `<equipment_id>`), sedangkan `VISUAL-01` memakai `" and "` untuk dua pola dari **satu tabel yang sama** (`<still_id>`). Jika parser menerapkan semua pola `ITEM-01` ke setiap binding, baris `item_data` akan memicu warning missing column `equipment_id` terus-menerus. Kunci aturannya: tiap binding hanya menginstansiasi pola yang seluruh placeholder kolomnya tersedia pada binding tersebut, dan validator startup memastikan setiap pola pada rule `VERIFIED` diklaim minimal satu binding.
3. **Kontradiksi kolom label pada `lookup_sql` / `scan_sql`:** `ANNEX_PHASE_2B.md` meminta pemilihan label dari allowlist (`title`, `sub_title`, `item_name`, `equipment_name`, dll.) setelah cek `PRAGMA table_info`, tetapi query statis yang dikunci di bawahnya (`SELECT item_id FROM item_data`, `SELECT story_id, story_group_id FROM story_detail`) **tidak memilih satu pun kolom label**. Jelaskan bahwa daftar kolom di Annex adalah kolom wajib minimum, dan saat inisialisasi resolver kolom label allowlist yang terverifikasi lewat `PRAGMA table_info` ditambahkan (di-quote via `quote_ident`) ke klausa `SELECT`.

### 1.6. `AppServices` di Phase 5A Kurang Lengkap untuk Phase 5B-1 & 5B-2
* **Masalah:** `ANNEX_PHASE_5A.md` hanya menetapkan 7 method publik (`sync_cdn`, `update_db`, `run_jobs`, `index_converted`, `reindex_extracted`, `export_db`, `close`). Sementara itu, Phase 5B-1 dan 5B-2 **dilarang mengedit `src/kyouka/services.py`** dan **dilarang menyentuh modul bawah langsung** (Core Rule #3).
* **Method yang belum ada tapi wajib dipakai 5B-1/5B-2:**
  * Status ringkas toolbar (active snapshot, active MasterDB, unacknowledged delta count).
  * Tree summary, Smart Views counts, Raw CDN Path nodes, dan paginasi `AssetTable` (`SelectionSpec` → halaman + total + local stage + BepInEx badge + preview context).
  * `preflight_jobs(selection_spec, stop_at)` dan `build_jobs(selection_spec, ...)`.
  * Tiga scope pencarian (`search_catalog`, `search_db_to_cdn` + status/rebuild FTS, `search_extracted`).
  * Context drawer detail (observation bounds, reverse contexts, glossary, metadata Unity lokal).
  * Delta CDN/DB query, delta job builder, acknowledgement by exact IDs, dan daftar tabel/kolom MasterDB untuk dialog Export Raw DB.
  * Load/save settings.
* **Plus:** Kontrak entrypoint GUI dari `main.py` (Phase 5A) ke `ui/main_window.py` (Phase 5B-1) belum dikunci namanya. Tetapkan persis, misalnya `kyouka.ui.main_window:launch_gui(services=None) -> int`, agar `main.py` di Phase 5A langsung cocok tanpa perlu diedit ulang di 5B-1.
* **Perbaikan:** Daftarkan daftar method facade `AppServices` secara lengkap di `ANNEX_PHASE_5A.md` (atau izinkan penambahan method *read-only facade* terbatas pada `services.py` di 5B-1/5B-2—namun mengunci di 5A lebih bersih).

### 1.7. Istilah Yatim "T5" & Hilangnya Flag Opt-In Media di CLI
* **Masalah:** `ANNEX_PHASE_1B.md` dan `ANNEX_PHASE_5A.md` merujuk **"T5 acknowledgement"** dan **"T5 >500 MB guard"**, tetapi **kode "T5" tidak pernah didefinisikan di file mana pun di v1.5** (sisa artefak draf v1.3/v1.4). Selain itu, daftar argumen CLI `fetch` di `ANNEX_PHASE_5A.md` **tidak menyertakan flag untuk opt-in Movie/Sound** (`--include-movies`, `--include-sound`), padahal dinyatakan Movie/Sound hanya bisa diproses lewat opt-in eksplisit.
* **Perbaikan:** Ganti semua istilah `T5` dengan definisi konkretnya:
  * **Bulk Guard (>500 MB new download):** CLI menolak kecuali `--allow-bulk` (dan `--yes` pada mode non-interaktif); GUI menampilkan dialog konfirmasi preflight.
  * **Media Opt-In:** Tambahkan flag `--include-movies` dan `--include-sound` ke spesifikasi `kyouka fetch` di `ANNEX_PHASE_5A.md`.

---

## 2. Celah Teknis & Edge Case (Pencegah Bug Runtime & Flaky Test)

| Area / Fase | Celah di v1.5 | Solusi Ringkas |
|---|---|---|
| **1A — `story_codec.py`** | `docs/audit/overlap-matrix.md` mencatat cacat Phase 0: *"build_story_bytes original-record argument mismatch"*, tapi `ANNEX_PHASE_1A.md` tidak menyebutkannya. | Wajibkan Phase 1A memeriksa parameter `original_recs` pada `modules/story_codec.py` dan menambah characterization test untuk argumen unmodified/modified/mismatched sebelum cleanup. |
| **1A — `launch_kyouka.bat` & `pytest`** | `launch_kyouka.bat` masuk *allowed files* tanpa spesifikasi isi; `-m "not slow"` dipakai sejak 1A tanpa registrasi marker `slow` di `pyproject.toml`. | Tetapkan isi `launch_kyouka.bat` (`py -3.12 -m kyouka %*`) dan wajibkan `[tool.pytest.ini_options]` (`markers = ["slow: ..."]`, `testpaths = ["tests"]`) di `pyproject.toml` pada 1A. |
| **1B — `tree_group` di SQL** | `SelectionSpec` dan preset `delta-textures` memfilter berdasarkan `tree_groups`, tapi `cdn_entries` tidak punya kolom `tree_group` (hanya `manifest_name` & `asset_class`). Memaksa SQL `OR` berlapis atau scan Python pada 300k baris. | Tambah kolom `tree_group TEXT NOT NULL` (dan opsional `tree_subfolder TEXT`) pada `cdn_entries` + indeks `idx_cdn_entries_snap_group(snapshot_id, tree_group)`. Dimensi `tree_group` dan `asset_class` tetap terpisah total. |
| **1B — Semantik Filter & Dedupe** | *"Supplied base filters intersect"* ambigu untuk field majemuk; tie-breaker dedupe antar-submanifest non-`all2` belum dikunci. | Kunci aturan: **OR di dalam satu field** (mis. `pools`), **AND antar-field**; jaga edge case prefix kosong/`0x10FFFF` pada range biner; tie-breaker dedupe pakai `priority` terendah di `tree_rules.json` lalu urutan leksikal `manifest_name`. |
| **2A — Format `roboninon.win`** | Updater hanya memeriksa header SQLite; jika endpoint suatu saat mengembalikan payload terkompresi (`.gz`/`.br`/`.zip`), pesan error bisa membingungkan. | Tambahkan deteksi magic bytes eksplisit di validator staging (bedakan file korup vs payload terkompresi yang belum didekompresi). |
| **2B — `conn.interrupt()`** | Jika query `<3 char` LIKE memakai koneksi *thread-local* yang sama dengan pembaca lain, `conn.interrupt()` bisa membatalkan query yang salah. | Wajibkan query pencarian FTS/LIKE yang *cancellable* membuka koneksi read-only singkat tersendiri khusus untuk operasi tersebut. |
| **3A/3B — Batas Runner & `unavailable`** | Belum tegas apakah `PipelineRunner` men-download di dalam `ProcessPoolExecutor` atau di parent; belum tegas apakah batch run otomatis men-skip entri `unavailable`. | Kunci 2 tahap di `ANNEX_PHASE_3B.md`: **Download di parent/ThreadPool** (menjaga `requests.Session` & in-flight dedupe), **Extract/Convert di ProcessPool**. Batch run wajib skip `stage='unavailable'` untuk `(pool, logical_path, md5_hash)` yang sama kecuali flag manual retry aktif. |
| **5B-1 — PySide6 GC Crash** | `ANNEX_PHASE_5B1.md` menyimpan referensi kuat `QRunnable` di Python, tetapi default Qt `autoDelete=True` dapat menghapus objek C++ saat Python masih memegangnya (error `Internal C++ object already deleted` di Windows). | Wajibkan `worker.setAutoDelete(False)` dan hapus referensi dari `_active_workers` hanya di slot sinyal `finished` pada GUI thread. |
| **2B / 6 — Path Resolver di Frozen EXE** | `ANNEX_PHASE_6.md` mem-bundle `docs/audit/resolver-rule-table.md`, tapi `ANNEX_PHASE_2B.md` tidak mewajibkan `resolver.py` membukanya lewat `get_resource_path(...)`. | Wajibkan `resolver.py` mengakses file evidence lewat `get_resource_path("docs/audit/resolver-rule-table.md")` sejak Phase 2B agar tidak pecah di PyInstaller Phase 6. |

---

## 3. Optimasi Token & Alur Eksekusi Multi-Sesi

Ada tiga titik pemborosan token tersembunyi pada alur 11 sesi v1.5:

1. **Lubang Konteks di Fase Integrasi ("Previous G8 Only"):**
   `PHASE_5A` hanya memuat G8 dari **Phase 4**, padahal Phase 5A harus mengorkestrasi modul dari **Phase 1B, 2A, 2B, 3A, 3B, dan 4**. Tanpa ringkasan signature fase-fase sebelumnya, Codex di Phase 5A terpaksa membaca belasan file sumber satu per satu via tool call (boros token & rawan salah signature).
   * **Solusi:** Tambahkan satu artefak ringan `docs/build/INTERFACE_LEDGER.md` (maksimal ~100–120 baris, hanya daftar signature publik per modul yang di-append setiap akhir fase). Fase linear (`1B`–`4`) cukup baca G8 sebelumnya; fase integrasi (`5A`, `5B-1`, `5B-2`, `6`) membaca `INTERFACE_LEDGER.md`.
2. **Duplikasi 3× di `ANNEX_PHASE_2B.md`:**
   File `ANNEX_PHASE_2B.md` berukuran 7,6 KB karena menjelaskan daftar query `UNIT-01` sampai `ITEM-01` sebanyak tiga kali (prosa, blok `lookup_sql`, dan blok `scan_sql`). Konsolidasikan menjadi **satu tabel kontrak ringkas** (Rule ID | Source Tables | PK Index | Base SQL | Optional Label Candidates | Output Patterns). Hemat ~40% token konteks Phase 2B sekaligus menghilangkan kontradiksi internal.
3. **Skala Pengujian `test_architecture_boundaries.py`:**
   Dibuat di Phase 1B, tetapi harus mengawal seluruh fase sampai 6. Pastikan `ANNEX_PHASE_1B.md` mewajibkan test AST tersebut memindai seluruh `src/kyouka/**/*.py` secara dinamis berdasarkan aturan lapisan paket (bukan daftar file statis), sehingga otomatis melindungi fase `2A`–`6` tanpa perlu diedit ulang.

---
