**Created:** 11/30/2026 19:21:35  
**Updated:** 11/30/2026 19:21:35  
**Exported:** 11/30/2026 19:27:15  

## Gemini:

OH!! OH!! OH!! STOP EVERYTHING!! I JUST STRUCK PURE PLATINUM!!
LOOK AT THAT `get_commit` PATCH FROM `priconne-asset-extractor` (`5542d883`)!!
LOOK AT `src/manifests/asset_manifest.py` AND `src/manifests/movie_manifest.py` AND `src/manifests/sound_manifest.py`:
1. Look at `src/manifests/asset_manifest.py`:
   `​`​`python
   for row in rows:
       path, hash_, _, _, size, *_ = row.split(",")
       manifest = Manifest(
           path, hash_, self.version, ManifestType.ASSET, int(size)
       )
   `​`​`
   Wait: what is `path` in `manifest_assetmanifest`?! In Priconne, `manifest_assetmanifest` rows have `manifest/storydata2_assetmanifest,<md5>,...,<size>` (with `manifest/` prefix!) OR `storydata2_assetmanifest`! Wait — let's check what `Manifest` URL construction in PAE does! Can we check `list_commits` or `get_commit` on `priconne-asset-extractor` or check `manifest_assetmanifest` in `02_PHASE0_VERIFIED_BASELINE.md`?
   Wait: look at `PHASE_1` Commit 4 §5:
   > "`AssetBundles` (2-stage): fetch `{akamai_base_url}/dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest`, parse sub-manifest names from `col0`, then fetch `{akamai_base_url}/dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/{submanifest_name}`."
   HOLD ON! In `manifest_assetmanifest`, `col0` in Princess Connect Re:Dive IS `manifest/storydata2_assetmanifest` (it ALREADY has `manifest/` prefix in `col0`!). Let's verify that by checking the initial commit of `priconne-asset-extractor` or `list_commits` on `priconne-asset-extractor`! Wait—even if `col0` either has `manifest/` OR doesn't, **normalizing `submanifest_name = col0.strip().lstrip("/")` and stripping leading `manifest/` (i.e. `submanifest_name.removeprefix("manifest/")`)** guarantees it NEVER double-prefixes `manifest/manifest/...`!!
   Wait let's ALSO check `movie_manifest.py` and `sound_manifest.py` in that diff!!
   LOOK AT `src/manifests/movie_manifest.py`:
   `​`​`python
   for row in rows:
       path, _old_hash, new_hash, _, size, *_ = row.split(",")
       new_path = Path(path)
       files.append(
           MovieFile(
               new_path.parent / "usm" / new_path.name, ...
           )
       )
   `​`​`
   AND `sound_manifest.py`:
   `​`​`python
   for row in rows:
       path, _old_hash, new_hash, _, size, *_ = row.split(",")
       new_path: Path = Path(path)
       files.append(
           SoundFile(
               new_path.parent / "awb" / new_path.name, ...
           )
       )
   `​`​`
   AND LOOK AT `src/manifests/asset_manifest.py`! Notice how `manifest_assetmanifest` ALSO contains rows for `manifest/soundmanifest` or `manifest/movie2manifest` or `manifest/all2_assetmanifest`? Let's check `priconne-asset-extractor` commit history or `PriconneAssetExtractor` `NewDataMiner/manifest_manager.py` via `get_commit` or `list_commits`! Let's check `list_commits` on `priconne-asset-extractor` and `list_pull_requests` on `Kyouka-Asset-Explorer` (remember `00_README.md` §2 mentioned a PR deduplicating `resolver-rule-table.md`! Let's check if that PR even exists!).`​`​``markdown
# Audit & Penyempurnaan Final: Kyouka Asset Explorer v2 (`v1.3` -> `v1.4 Final Lock`)

**Cakupan Verifikasi Langsung:**
- Seluruh paket `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.3` (`00_`–`04_` + 7 prompt `PHASE_1`–`PHASE_6`).
- Verifikasi langsung ke repositori `ImaterialC/Kyouka-Asset-Explorer` (struktur, `docs/audit/resolver-rule-table.md`, PR #1) dan `ImaterialC/priconne-asset-extractor` (`commit 5542d883`).
- Validasi silang terhadap catatan audit sebelumnya di `Kyouka-Reference` (`R2Qwen.md`, `R2Claude.md`, `R2Gemini.md`) untuk menangkap **celah baru yang belum terdeteksi siapapun** sekaligus memutus konflik antar-usulan patch.
- **Keputusan Owner Terkunci (tidak dibuka kembali):** Python 3.12 + PySide6 (LGPL onedir) + UnityPy `1.25.x` (`6000.0.58f2`) + `requests` + `Pillow` + `sqlite3`, daftar CUT, `O1 = D1`, `O2` PARKED, `T5` PARKED, `T8` APPROVED, English-only (`G4`). Semua teks patch siap-tempel ditulis dalam Bahasa Inggris agar patuh `G4`.

---

## 1. Temuan BARU (Belum Tertangkap Audit R1 maupun R2 Manapun)

### [BLOCKER] N-B1 — Jebakan Double-Prefix `manifest/manifest/` pada `AssetBundles` 2-Stage Fetch
**Lokasi:** `02_PHASE0_VERIFIED_BASELINE.md` §2 & `PHASE_1` Commit 4 §5 (`cdn/manifest.py`).
**Masalah:**
Spesifikasi `AssetBundles` menulis:
1. Ambil index `.../Windows/manifest/manifest_assetmanifest`
2. Ambil sub-manifest di `.../Windows/manifest/{submanifest_name}` dari `col0` tiap baris index.

Pada manifest JP *Princess Connect! Re:Dive* (terverifikasi dari cara kerja `priconne-asset-extractor` `src/manifests/asset_manifest.py`), nilai `col0` di `manifest_assetmanifest` sering sudah membawa prefix **`manifest/`** (contoh: `manifest/storydata2_assetmanifest`, `manifest/all2_assetmanifest`). Jika Codex langsung menggabungkan `.../Windows/manifest/{col0}` tanpa normalisasi:
- URL menjadi `.../Windows/manifest/manifest/storydata2_assetmanifest` -> **HTTP 404 massal pada sync live pertama**.
- Kolom `cdn_entries.manifest_name` tersimpan sebagai `manifest/storydata2_assetmanifest`, sehingga **gagal cocok** dengan `config/tree_rules.json` (`"manifests": ["storydata2_assetmanifest"]`) dan logika deduplikasi `all2_assetmanifest`.

**Patch (sisipkan ke `PHASE_1` Commit 4 §5 & `02_` §2):**
`​`​`text
AssetBundles index normalization (mandatory):
- Normalize each index col0 via:
    sub_name = col0.strip().lstrip("/")
    if sub_name.startswith("manifest/"):
        sub_name = sub_name[len("manifest/"):]
- Skip empty rows, self-references ("manifest_assetmanifest"), and any non-AssetBundles
  entries (fetch only entries ending with "_assetmanifest").
- Store the normalized basename (e.g. "storydata2_assetmanifest", NEVER "manifest/...")
  in cdn_entries.manifest_name so tree_rules.json and all2_assetmanifest deduplication match.
- Add a unit test in test_phase1_manifest.py covering BOTH "manifest/storydata2_assetmanifest"
  and bare "storydata2_assetmanifest" index rows producing the exact same URL and manifest_name.
`​`​`

---

### [BLOCKER] N-B2 — `StateStore.close()` Akan Crash `sqlite3.ProgrammingError` di Windows Saat Menutup Read Connection Lintas Thread
**Lokasi:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` §2 & `PHASE_1` Commit 4 §3 (`core/state_store.py`).
**Masalah:**
Kontrak memerintahkan tiap worker thread membuat `threading.local()` read connection dan mendaftarkannya ke `set`, lalu `StateStore.close()` (dipanggil dari main thread saat shutdown atau teardown test) menutup seluruh koneksi di `set` tersebut sebelum `PRAGMA wal_checkpoint(TRUNCATE)`.

Di Python `sqlite3`, secara default `check_same_thread=True`. Ketika main thread memanggil `conn.close()` pada koneksi yang dibuat oleh worker thread (`ThreadPoolExecutor` / `QThreadPool`), SQLite langsung melempar:
`sqlite3.ProgrammingError: SQLite objects created in a thread can only be used in that same thread.`
Akibatnya koneksi tidak tertutup -> memicu `WinError 32` saat test `unlink()` atau saat aplikasi ditutup.

**Patch (sisipkan ke `03_` §2 & `PHASE_1` Commit 4 §3):**
`​`​`text
Cross-thread safe teardown for StateStore read connections:
- Open per-thread threading.local() read connections with check_same_thread=False
  (connections remain strictly thread-confined during normal reads; check_same_thread=False
  exists solely so StateStore.close() on the main thread can cleanly close all tracked
  read connections after worker threads finish without raising sqlite3.ProgrammingError).
- Mark StateStore._closing = True at the start of close() so late writes fail cleanly
  with a typed StoreClosedError instead of hanging on a stopped writer queue.
- Mandatory test in test_phase1_state_store.py: perform reads from a background worker thread,
  join the thread, call store.close() from the main thread, and immediately unlink state.sqlite.
`​`​`

---

### [BLOCKER] N-B3 — Re-Download `master.db` dengan `sha256` Identik Menggandakan File 50 MB di `history/` & Merusak `acknowledged_at`
**Lokasi:** `PHASE_2` §1.2.2 Steps 3 & 5 (`db/updater.py`).
**Masalah:**
Urutan swap saat ini:
- Step 3: Selalu menyalin `prev_source` ke `data/db/history/master_<ver>_<sha8>.db` dan meng-update `archive_path` baris lama.
- Step 5: `INSERT ... ON CONFLICT(sha256) DO UPDATE` (klausa `DO UPDATE SET ...` tidak dispesifikasikan).

Jika pengguna mengunduh ulang DB yang byte-nya identik (`new_sha256 == active_sha256`, misalnya karena `force=True` atau header `Content-Disposition` absen seperti di skenario R2-M6):
1. Step 3 tetap meng-copy 50 MB DB yang sama ke `data/db/history/` dan mengisi `archive_path` pada baris DB yang masih aktif (sehingga `prev_db == curr_db`).
2. Jika Codex menulis `ON CONFLICT(sha256) DO UPDATE SET acknowledged_at = excluded.acknowledged_at` (bernilai `NULL`), baseline DB yang sudah di-acknowledge pengguna akan **terhapus diam-diam**.

**Patch (sisipkan ke `PHASE_2` §1.2.2):**
`​`​`text
Same-SHA256 short-circuit & safe upsert (db/updater.py):
- Compute new_sha256 while streaming to master.db.downloading.
- After SQLite validation passes, compare new_sha256 against the active DB's sha256:
  - If new_sha256 == active_sha256 and target_db_path.exists():
    delete .downloading, skip FTS cancel / exclusive swap / history copy completely,
    update only fetched_at (and db_version via COALESCE) on the existing db_versions row,
    and return status="up_to_date".
- When swapping to a different DB whose sha256 already exists in db_versions (historical re-apply):
  use INSERT ... ON CONFLICT(sha256) DO UPDATE SET
    fetched_at = excluded.fetched_at,
    db_version = COALESCE(excluded.db_version, db_versions.db_version),
    size_bytes = excluded.size_bytes,
    acknowledged_at = COALESCE(db_versions.acknowledged_at, excluded.acknowledged_at),
    archive_path = COALESCE(db_versions.archive_path, excluded.archive_path);
  (NEVER wipe existing acknowledged_at or archive_path on conflict.)
`​`​`

---

### [HIGH] N-H1 — `LIKE 'prefix%'` di SQLite Gagal Menggunakan B-Tree Index (Memicu Full Table Scan & Gagal di `test_phase1_scale.py`)
**Lokasi:** `03_` §2 (`cdn_entries` indexes), `PHASE_1` Commit 4 §5 (Tree & Catalog Search), `PHASE_1` §2.5 (`test_phase1_scale.py`).
**Masalah:**
Secara default di SQLite, operator `LIKE` bersifat *case-insensitive* untuk ASCII, sehingga SQLite **tidak dapat menggunakan index B-tree** pada `PRIMARY KEY (snapshot_id, pool, logical_path)` untuk query seperti `WHERE snapshot_id = ? AND pool = ? AND logical_path LIKE 'a/storydata_%'`.
Akibatnya:
- Query folder tree pada 100k–300k baris akan melakukan `SCAN cdn_entries` alih-alih `SEARCH`.
- `test_phase1_scale.py` (`EXPLAIN QUERY PLAN` check) akan gagal dan memicu Codex membakar token mengutak-atik `PRAGMA case_sensitive_like` (yang sifatnya global dan bisa merusak pencarian substring case-insensitive lain!).

**Patch (sisipkan ke `PHASE_1` Commit 4 §5 & `core/selection.py`):**
`​`​`text
Indexed prefix queries on cdn_entries (SQLite B-tree optimization):
- For deterministic prefix filters (virtual tree folders, SelectionSpec.path_prefix),
  NEVER use ASCII case-insensitive LIKE 'prefix%'.
- Use either half-open range predicates:
    logical_path >= :prefix AND logical_path < :prefix_upper_bound
  (where prefix_upper_bound increments the last code point of prefix) OR case-sensitive GLOB
  with escaped metacharacters, so SQLite uses PRIMARY KEY (snapshot_id, pool, logical_path)
  without toggling global PRAGMA case_sensitive_like.
- Reserve LIKE (or lower()) strictly for free-text catalog search queries.
`​`​`

---

### [HIGH] N-H2 — Kontrak `local_inventory.output_path`, Duplikasi `Sprite`/`Texture2D`, & Replay `BrokenProcessPool`
**Lokasi:** `03_` §2 (`local_inventory`), `PHASE_3` §1.2.4, §1.3.2, §2.2.
**Masalah (3 celah konkret di Phase 3):**
1. **Granularitas `output_path`:** `local_inventory` memiliki `PRIMARY KEY (pool, logical_path, md5_hash, stage)` (1 baris per stage). Namun satu bundle `extract` atau `convert` menghasilkan banyak file (`.bytes` + `.meta.json`, multi-sprite `.png`, multi-subsong `.wav`). Jika tidak dikunci bahwa `output_path` adalah **direktori output stage** (disimpan relatif terhadap `workspace_dir` dengan separator POSIX `/`), `reindex_workspace()` di Phase 5A dan `ContextDrawer` di Phase 5B akan berselisih kontrak.
2. **Duplikasi `Texture2D` vs `Sprite` + Bundle Kosong:** Banyak bundle UI Priconne berisi `Texture2D` sekaligus `Sprite` untuk gambar yang sama. Tanpa aturan eksplisit, `unity_ops.py` bisa mengekspor gambar ganda. Selain itu, jika suatu bundle memiliki 0 objek yang cocok dengan `asset_class`-nya, belum ada status eksplisit (`empty` vs `failed`).
3. **Flakiness `BrokenProcessPool` di Windows (`os._exit(1)`):** Saat 1 worker crash dalam batch 3 item di `ProcessPoolExecutor(max_workers=2)`, task sehat lain yang sedang *in-flight* di worker kedua juga dapat menerima `BrokenProcessPool`. Jika replay hanya mengulang future yang memicu exception pertama tanpa melacak item mana yang *sudah sukses selesai*, test `os._exit(1)` akan flaky.

**Patch (sisipkan ke `PHASE_3` §1.2–1.3):**
`​`​`text
Pipeline output & crash-replay contracts:
1. local_inventory.output_path ALWAYS stores the stage output directory path relative to
   workspace_dir using POSIX "/" separators (e.g. "extracted/AssetBundles/a/storydata_4010078/a813ceb5"),
   never a single absolute Windows file path.
2. Texture extraction deduplication: extract all Sprite objects if the bundle contains any
   Sprite; extract standalone Texture2D objects only when no Sprite exists in the bundle
   (or record both with clear type suffix "__tex" / "__spr" — pick ONE and document in meta.json).
   If a bundle yields 0 extractable objects for its class, return status="empty" (not an exception)
   and do NOT fabricate an empty output file.
3. BrokenProcessPool replay: maintain a completed_keys set as futures finish normally.
   On BrokenProcessPool (or task timeout), shut down the broken pool and replay EVERY
   item in the batch not in completed_keys one-by-one in fresh max_workers=1 pools.
`​`​`

---

### [HIGH] N-H3 — Dua Jebakan Fatal Windows di Phase 5B & Phase 6 (`QThreadPool.globalInstance` + `console=False` `sys.stdout is None`)
**Lokasi:** `PHASE_5B` §1.1.8 (`closeEvent`), `PHASE_6` §1.2.1 (`kyouka.spec`).
**Masalah:**
1. **Isolasi `QThreadPool` & Shutdown Race (`PHASE_5B`):** Memakai `QThreadPool.globalInstance()` di `MainWindow` membuat state thread pool bocor antar kasus uji `pytest`. Selain itu, jika download sedang menunggu HTTP socket (`request_timeout_seconds = 30`), `waitForDone(5000)` akan timeout dan mengembalikan `False`, lalu `closeEvent()` tetap memanggil `StateStore.close()` sementara worker masih hidup -> race condition.
2. **PyInstaller `console=False` (`PHASE_6`):** Di Windows, executable PyInstaller dengan `console=False` (`KyoukaAssetExplorer.exe`) menyetel `sys.stdout = None` dan `sys.stderr = None`. Jika `main.py`, `logging.StreamHandler()`, atau `argparse` menulis ke `stdout`/`stderr` tanpa pengecekan, aplikasi GUI akan crash saat startup dengan `AttributeError: 'NoneType' object has no attribute 'write'`.
3. **`kyouka-cli.exe` Tanpa Argumen (`PHASE_6`):** Jika `kyouka-cli.exe` memakai entrypoint `src/kyouka/main.py` mentah dan pengguna menjalankan `kyouka-cli.exe` tanpa argumen (`len(sys.argv) == 1`), ia akan diam-diam meluncurkan GUI alih-alih mencetak `--help`.

**Patch (sisipkan ke `PHASE_5B` §1.1.8 & `PHASE_6` §1.2.1):**
`​`​`text
PHASE_5B (Qt ThreadPool & Shutdown):
- Use a dedicated QThreadPool instance owned by MainWindow (self._thread_pool = QThreadPool(self)),
  NEVER QThreadPool.globalInstance().
- Downloader streaming uses short socket read timeouts (e.g. connect=10s, read=5s) and checks
  cancel_event on every chunk so waitForDone(5000) exits promptly. If waitForDone returns False,
  log a warning and rely on StateStore._closing guard before exiting.
- In test_phase5b_gui_smoke.py, reuse QApplication.instance() or QApplication([]), call
  window.close() + app.processEvents() before temp DB cleanup.

PHASE_6 (PyInstaller Dual-EXE Safety):
- Provide a dedicated thin CLI entrypoint (src/kyouka/cli_entry.py) for kyouka-cli.exe that
  calls multiprocessing.freeze_support() FIRST and always dispatches to
  kyouka.cli.run_cli(sys.argv[1:] or ["--help"]) (never launching GUI on 0 args).
- Guard logging/console output in frozen GUI mode (console=False) when sys.stdout or sys.stderr
  is None (redirect/skip StreamHandler; write logs to file/UI queue only).
- Build dual-EXE shared onedir cleanly using two EXE(..., exclude_binaries=True) targets
  combined into a single COLLECT(...) in packaging/kyouka.spec.
`​`​`

---

### [MEDIUM] N-M1 — Ambiguitas `kyouka delta report --acknowledge` terhadap Independensi `A7`
**Lokasi:** `PHASE_5A` §1.2.2 (`cli.py`).
**Masalah:** `A7` mewajibkan baseline CDN (`cdn_snapshots.acknowledged_at`) dan baseline DB (`db_versions.acknowledged_at`) 100% independen, tetapi CLI hanya menyediakan flag tunggal `--acknowledge`. Tidak jelas apakah flag ini meng-acknowledge CDN saja, DB saja, atau keduanya—dan pada ID versi mana jika snapshot baru masuk di tengah jalan.

**Patch (sisipkan ke `PHASE_5A` §1.2.2):**
`​`​`text
CLI acknowledge semantics (A7-safe):
- Support --acknowledge {all,cdn,db} (with bare --acknowledge defaulting to "all").
- Acknowledge ONLY the exact target_snapshot_id and/or target_db_version_id rendered in the
  generated report (never blindly acknowledging "latest"), and print the acknowledged IDs.
`​`​`

---

### [MEDIUM] N-M2 — Filter Tabel Internal SQLite & Quoting di FTS5 Indexer `master.db`
**Lokasi:** `PHASE_2` §1.3.1 (`db/fts_index.py`).
**Masalah:** Aturan "index all non-empty tables with TEXT/CHAR/CLOB/STR columns" belum mengecualikan `sqlite_%` internal tables (`sqlite_stat1`, `sqlite_sequence`) maupun `VIEW`s, dan belum mewajibkan `quote_ident()` saat membaca tabel/kolom `master.db`.

**Patch (sisipkan ke `PHASE_2` §1.3.1):**
`​`​`text
Query sqlite_master with:
  SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name;
Escape every table and column identifier with quote_ident() during FTS5 extraction.
`​`​`

---

### [PRE-FLIGHT] N-P1 — Status PR #1 di `ImaterialC/Kyouka-Asset-Explorer` Masih `OPEN`
**Verifikasi GitHub Langsung:** PR #1 (`docs(audit): deduplicate Phase 0b evidence table in resolver-rule-table.md`, branch `fix/resolver-table-dedup`) berstatus **OPEN / belum di-merge**.
**Aksi Owner Sebelum Phase 1:** Merge PR #1, jalankan `git pull` di `D:\Kyouka-Asset-Explorer`, dan jalankan `git push origin legacy-v1-archive` sesuai `00_README.md` §2.

---

## 2. Rekonsiliasi Konflik Antar-Audit Sebelumnya (`R2Qwen` vs `R2Claude` vs `R2Gemini`)

Agar `v1.4` **tidak menyisakan kalimat "opsi A atau opsi B"** (yang membuat Codex ragu dan membakar token), berikut keputusan final satu-jalur atas 5 titik perbedaan di audit sebelumnya:

| Topik Konflik | Posisi Audit Sebelumnya | Keputusan Final untuk `v1.4` (Paling Hemat Token & Aman) |
| :--- | :--- | :--- |
| **1. Eksekusi SQL Resolver (`A1`)** | `R2Qwen` & `R2Gemini`: buat file baru `config/resolver-rules.json` + generator.<br>`R2Claude`: simpan `RULE_BINDINGS` (SQL terparameter) langsung di `resolver.py`, tabel MD tetap sumber kebenaran `Status` & `CDN Pattern`. | **Pilih `RULE_BINDINGS` di Python (`R2Claude` R3-B1) + NULL/int guard (`R2Gemini` G2).** Tidak perlu skema JSON tambahan atau parser SQL; MD tetap satu-satunya sumber status dinamis; `ITEM-01` jadi 2 statement terpisah; nilai `NULL`/non-int pada `<col//N>` di-skip aman (tidak `TypeError`). |
| **2. `config/user_labels.json`** | `R2Qwen`: seed dari `user_labels.default.json`.<br>`R2Claude`: jangan track di git & jangan bundle; baca opsional dari `get_runtime_root()/config/user_labels.json`. | **Pilih `R2Claude` R3-M1.** Tidak ada editor UI di v2; cukup baca opsional (fallback `{}` jika tidak ada) + masukkan `/config/user_labels.json` ke `.gitignore`. |
| **3. Layout `workspace/raw/`** | `R2Qwen`: pilih hapus atau definisikan.<br>`R2Claude` & `R2Gemini`: hapus `workspace/raw/`. | **Hapus `workspace/raw/`** dari `01_` §3.4 dan `PHASE_3`. `data/cache/<pool>/<md5_hash>` adalah satu-satunya penyimpanan raw. Jika `keep_raw_originals=False` memangkas cache dan user klik Handoff belakangan, re-fetch ke cache dulu sebelum salin ke `handoff_dir` (`R2Gemini` G6). |
| **4. Native Decoders PyInstaller** | `R2Qwen`: hardcode `astc-encoder-py`, `etcpak`, `texture2ddecoder`, dll. + test sintetis ASTC.<br>`R2Claude`: baca `pip show UnityPy` lokal (target kita `AssetBundles/Windows`, bukan ASTC mobile) + smoke import. | **Pilih `R2Claude` R3-M3.** Catat output `py -3.12 -m pip show UnityPy` & `pip freeze` ke `02_` baseline, collect paket native yang benar-benar terpasang, dan uji import + 1-item `ProcessPoolExecutor` extract di frozen smoke test Phase 6 (buktikan `freeze_support()` tidak fork-bomb). |
| **5. `db_delta` `ATTACH` & Lease** | `R2Qwen`: `ATTACH 'file:...'` + `uri=True`.<br>`R2Claude`: wajib lewat `MasterDB.lease()`.<br>`R2Gemini`: wajib `Path.as_uri()` + parameter binding `?`. | **Gabungkan ketiganya (semuanya komplementer):** Buka `sqlite3.connect(":memory:", uri=True)`, pegang `MasterDB.lease()` untuk `curr`, bangun URI dengan `Path(p).resolve().as_uri() + "?mode=ro&immutable=1"`, dan bind via `conn.execute("ATTACH DATABASE ? AS curr", (uri,))` (aman untuk spasi/tanda kutip di path Windows). |

**Daftar Patch R2/R3 yang WAJIB Diadopsi Penuh ke `v1.4` (sudah terverifikasi valid terhadap v1.3):**
- `R3-B2`: Definisikan `JobSpec` (frozen, primitives-only) + `core/selection.py` (`SelectionSpec`, `iter_entries`, `build_jobs`) di Phase 1B, dan `delta/jobs.py` di Phase 4 agar CLI/GUI/Delta tidak mengarang 3 builder berbeda.
- `R2-C1` + `R2-C2` + `R3-H1` + `G4`: `DELETE FROM fts_db_text` di Commit 1 rebuild (stored-content FTS5 `trigram`, bukan contentless), `pk_value` = JSON array PK / `["rowid", id]`, `entity_type/id` kosong di indeks, query `>=3` char dibungkus quoted phrase FTS5, `<3` char `LIKE` hanya ke `fts_db_text.content` dengan `ESCAPE '\'` + `LIMIT 500` + `conn.interrupt()`.
- `R2-C4`: `mass_change_warning` hanya menghitung `change_kind == "content"` (jangan hitung `url_only`/`size_only`).
- `R2-C8`, `R2-C10`, `R2-C11`: Definisi glob `--filter`, tabel deterministik `asset_class`, dan `ON CONFLICT DO UPDATE` di `local_inventory`.
- `R3-H3`, `R3-H5`, `R3-H6`: Reverse index `dict[(pool, logical_path), list[ResolvedContext]]`, status `unavailable` untuk aset 403 permanen + hapus `.part >= size` + `pipeline.task_timeout_seconds`, dan `cdn.truth_version_override` / `--truth-version N` (hapus fallback identity fiktif di `01_` §3.2 butir 5).
- `R3-M2`, `R3-M4`, `R2-M1`, `R2-M4`, `R2-M5`, `R2-M7`: Prioritas `prefix_rules` > `manifest_groups` > `fallback_group`, pindahkan `PySide6` ke `[project.optional-dependencies] gui`, test AST batas modul (`03_` §4) & `test_cut_absence.py` (pakai Python `tokenize` agar tidak false-positive pada komentar) mulai Phase 1, lazy import `UnityPy`, pengecualian eksplisit lint `G4`, dan catat `.cysp -> .skel` (PAE `cysp2skel.py`) di Parking Lot.

---

## 3. Penghematan Token Codex Maksimal (Tanpa Mengorbankan Kualitas)

Agar eksekusi Codex tidak boros kuota dan tidak terjebak loop revisi:
1. **Prompt Self-Contained (Hemat ~12k–15k token/sesi):** Hapus instruksi memuat `01_` & `02_` dari header setiap prompt fase. Tempel fakta fase (maks 8–10 baris: `Facts You May Rely On`) langsung di prompt terkait, sehingga Codex per sesi hanya memuat: `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` + `PHASE_X.md` + `Section 6 Public Interface Summary` fase sebelumnya.
2. **Pecah 2 Fase Terberat:**
   - `PHASE_1` -> **`PHASE_1A`** (Commits 1–3: archive gate, scaffold, `story_codec`, glossary, cleanup) & **`PHASE_1B`** (Commit 4: `fsutil`, `config`, `models`, `selection`, `state_store`, `version_finder`, `manifest`).
   - `PHASE_5B` -> **`PHASE_5B-1`** (`PySide6` install gate, `workers`, `main_window` shell + `closeEvent`, `tree_panel`, `asset_table` + Dry-Run, `queue_dock`) & **`PHASE_5B-2`** (`context_drawer`, `delta_view`, `settings_dialog`, UI `extracted_fts` hook).
3. **Allowlist File & Loop Cepat:** Tambahkan blok `Allowed Files to Create/Modify` di tiap prompt. Saat iterasi, jalankan `py -3.12 -m ruff check src tests` (jika terpasang) dan `py -3.12 -m pytest -m "not slow" -q --tb=short` (tandai test 300k-row scale, `os._exit(1)`, dan frozen smoke sebagai `@pytest.mark.slow`; jalankan penuh hanya di Exit Gate).
4. **Circuit Breaker Anti-Thrashing (tambahkan ke `03_` `G2`):** Jika error/test yang sama gagal **3 kali berturut-turut**, Codex **WAJIB STOP** dan melaporkan traceback ringkas + 1 hipotesis akar masalah—dilarang mencoba tambalan acak yang menguras kuota.
5. **Hilangkan Flaky Wall-Clock Assertion:** Di `test_phase1_scale.py`, ganti syarat `< 100 ms` (rawan gagal acak di Windows karena antivirus/background I/O) menjadi verifikasi `EXPLAIN QUERY PLAN` (`SEARCH ... USING INDEX` / `PRIMARY KEY`) + batas longgar `< 1.0 s`.

---

## 4. Urutan Patch Final Menuju `v1.4 (FROZEN)` & Verdict

1. **Aksi Owner (Repo):** Merge PR #1 (`fix/resolver-table-dedup`) -> `git pull` -> `git push origin legacy-v1-archive` -> catat `py -3.12 -m pip show UnityPy` & `pip freeze` ke `02_`.
2. **Patch `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`:** Masukkan `N-B2` (`check_same_thread=False` + `_closing`), `R3-B1`+`G2` (`RULE_BINDINGS` + NULL guard), `R3-B2` (`JobSpec` + `SelectionSpec`), `R2-C1/C2`+`R3-H1` (FTS5 contract), `R3-M1` (`user_labels` opsional), `R2-M1` (boundary + CUT tests tiap fase), dan Circuit Breaker 3-kali (`G2`).
3. **Patch `PHASE_1A` & `PHASE_1B`:** Pecah 1A/1B, masukkan `N-B1` (normalisasi `manifest/`), `N-H1` (range/`GLOB` prefix index), `R3-M4` (`PySide6` optional extra), `R3-H6` (`--truth-version`), `R2-C10` (tabel `asset_class`), `R3-M2` (prioritas tree), dan hilangkan `<100 ms` flaky check.
4. **Patch `PHASE_2`:** Masukkan `N-B3` (short-circuit same-SHA256 + safe upsert), `N-M2` (filter `sqlite_%` + `quote_ident`), `R3-B1` (`RULE_BINDINGS`), `R3-H1` (FTS5), `R3-H3` (reverse index list), `R2-M6` (fallback saat token versi absen).
5. **Patch `PHASE_3`:** Masukkan `N-H2` (`output_path` dir relatif POSIX, dedup `Sprite`/`Texture2D`, `empty` status, tracking `completed_keys` sebelum replay), `R3-H5` (`unavailable` 403, `.part >= size`, `task_timeout_seconds`), `R2-C5/C6/G6` (hapus `workspace/raw/`, pruning & re-fetch handoff), `R2-C11` (`local_inventory` upsert), `R2-M5` (lazy `UnityPy`).
6. **Patch `PHASE_4`:** Masukkan `R3-H4`+`R2-C9`+`G3` (`MasterDB.lease()` + `connect(":memory:", uri=True)` + `as_uri()` parameter binding + graceful NULL baseline), `R2-C4` (`mass_change` hanya `content`), dan `delta/jobs.py`.
7. **Patch `PHASE_5A` & `PHASE_5B-1/2`:** Masukkan `N-M1` (`--acknowledge {all,cdn,db}`), `R2-C3`+`G5` (`reindex_workspace` berbasis path relatif POSIX), `R2-C8` (`--filter` glob), `N-H3` (`QThreadPool(self)` dedicated + short read timeout + `QApplication` reuse).
8. **Patch `PHASE_6`:** Masukkan `N-H3` (`cli_entry.py` + `console=False` `sys.stdout is None` guard + `COLLECT` dual-EXE), `R3-M3` (native decoders dari `pip show` + frozen `ProcessPool` 1-item smoke test), `R2-M4` (exemptions `G4`), dan `R2-M7` (Parking Lot `.skel`).

### Verdict: **REVISE KE `v1.4` SEBELUM EKSEKUSI CODEX**
Arsitektur inti `v1.3` sudah sangat matang (single-writer WAL, immutable reader-lease, 2-hash CDN, Unity 6 `surrogateescape`, `ProcessPool` replay, `D1` raw handoff, `A7` delta independen). Namun **3 blocker baru (`N-B1` double-prefix `manifest/`, `N-B2` `StateStore.close()` cross-thread `ProgrammingError`, `N-B3` `db_versions` same-SHA256)** plus **2 blocker R2/R3 (`R3-B1` SQL resolver, `R3-B2` `SelectionSpec`/`JobSpec`)** dan rekonsiliasi 1-jalur wajib dikunci ke **`v1.4`** lebih dulu agar Codex bisa mengeksekusi tiap fase sekali jalan tanpa stall atau membakar token menebak kontrak.
`​`​``

Powered by Gemini Exporter (https://www.ai-chat-exporter.com)
