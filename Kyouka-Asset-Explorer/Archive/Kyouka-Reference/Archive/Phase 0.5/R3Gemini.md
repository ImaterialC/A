**Created:** 11/30/2026 20:40:08  
**Updated:** 11/30/2026 20:40:08  
**Exported:** 11/30/2026 20:48:05  

## Gemini:

Namun, dari verifikasi menyeluruh terhadap seluruh 15 file di `v1.4` dan kondisi live repo `ImaterialC/Kyouka-Asset-Explorer`, **v1.4 belum aman dieksekusi langsung**. Penyebab utamanya adalah pola penyuntingan GPT yang **menempelkan blok *"v1.4 Override"* di bawah teks v1.3 lama tanpa membersihkan kontradiksi di atasnya**, ditambah beberapa celah kontrak lintas-fase yang akan memicu **G2 Stop**, kegagalan tes, atau pemborosan token berulang saat Codex mengeksekusi.

Berikut bedah kritis berdasarkan tingkat keparahan beserta perbaikan persis yang perlu dikunci sebelum mulai Phase 1A.

---

## 1. Blocker Eksekusi (Akan Menghentikan Codex atau Merusak Integrasi)

### 1.1 Preflight Git: SHA `legacy-v1-archive` Tidak Ada di History `main` GitHub & PR #1 Sudah Merged
Hasil inspeksi langsung pada repo `ImaterialC/Kyouka-Asset-Explorer`:
* **PR #1 sudah berstatus `MERGED`** (`19a30be830a5a9d926762c2a7fca0183ad4edbe1`), sedangkan `00_README.md`, `02_PHASE0`, dan `05_REVIEW_RECONCILIATION.md` masih menyebutnya `OPEN`. Preflight langkah 1 cukup `git pull`.
* **Tag remote GitHub masih kosong (`[]`)**, dan commit `daf8ac17358c4e64d82e699be1a115a04a8c7ac7` **tidak ada dalam 6 commit `main` di GitHub** (`a3f47e95` s.d. `19a30be8`). Jika di mesin lokal `D:\Kyouka-Asset-Explorer` tag tersebut hilang/berbeda setelah `git pull`, **Phase 1A Commit 1 akan langsung STOP di G2**.
* **Perbaikan:** Verifikasi lokal dengan `git rev-parse legacy-v1-archive^{commit}`. Jika memang menunjuk commit lokal lama dan masih eksis, push via `git push origin legacy-v1-archive`. Jika tidak ada, buat tag baru pada commit `19a30be830a5a9d926762c2a7fca0183ad4edbe1` (sebelum cleanup), push ke `origin`, lalu samakan SHA-nya di `03_` §1 `G5` dan `PHASE_1A`.

### 1.2 Kontradiksi Fatal Urutan `StateStore.close()` (Rawan Deadlock / `WinError 32`)
Di dalam `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` sendiri terdapat dua urutan shutdown yang saling bertabrakan:
* **`03_` §2, §7.12, dan `PHASE_1B`:** `_closing = True` → tutup read handles → writer thread drain, checkpoint WAL, lalu tutup writer connection.
* **`03_` §7.6:** `_closing = True` → **stop/join writer** → tutup read handles → **baru checkpoint WAL** (mustahil dijalankan oleh writer karena thread-nya sudah mati, padahal §7.12 melarang menutup/memakai writer connection dari thread asing!).

**Perbaikan wajib (kunci satu urutan tunggal):**
1. Set `_closing = True` (tolak write baru dengan `StoreClosedError`).
2. Pastikan seluruh worker sudah quiescent, lalu tutup semua tracked read handles di bawah registry lock (reader yang masih terbuka akan menggagalkan `TRUNCATE` checkpoint di Windows).
3. Kirim sentinel `CHECKPOINT_AND_CLOSE` ke writer queue → writer thread mengeksekusi sisa antrean, menjalankan `PRAGMA wal_checkpoint(TRUNCATE)`, menutup koneksi writer di thread-nya sendiri, lalu keluar.
4. Owner thread memanggil `writer_thread.join()`.

### 1.3 Overlay v1.4 Lupa Memperbarui JSON Schema di `03_` §3
* **`cdn.truth_version_override` hilang dari `config/settings.default.json` (`03_` §3.1):** `PHASE_1B` dan `03_` §7.14–7.15 mewajibkan `version_finder.py` membaca `cdn.truth_version_override`, tetapi key ini tidak ada di skema default §3.1. Akibatnya Phase 1A membuat default config yang kurang, dan Phase 1B harus menebak tipe nilainya (`""` vs `null` vs `int`).
  * **Perbaikan:** Tambahkan `"truth_version_override": null` di blok `"cdn"` pada `03_` §3.1.
* **`a/storydata_still_` & `a/storydata_spine_still_` hilang dari `config/tree_rules.json` (`03_` §3.3):** `03_` §7.13 mewajibkan dua prefix ini masuk grup texture sebelum `a/storydata_`, tetapi JSON di §3.3 belum mencantumkannya.
  * **Perbaikan:** Masukkan langsung kedua rule tersebut ke `prefix_rules` di `03_` §3.3 agar Phase 1A langsung menulis file final.

### 1.4 Celah `Allowed Files` yang Menghalangi Codex di Phase 1A dan Phase 6
| Fase | Masalah di `Allowed Files` | Efek saat Eksekusi | Perbaikan |
| :--- | :--- | :--- | :--- |
| **Phase 1A** | Meminta membuat `src/kyouka/context/glossary.py` di Phase 1A, padahal `core/config.py:get_resource_path()` baru dibuat di Phase 1B. Subpackage `__init__.py` (`core`, `cdn`, `db`, `context`, `delta`, `pipeline`, `ui`) juga tidak masuk daftar `Allowed Files`. | `glossary.py` tidak akan memakai `get_resource_path()`, lalu **gagal di frozen PyInstaller Phase 6** (dan tidak masuk `Allowed Files` Phase 1B/2 untuk diperbaiki!). | Pindahkan `src/kyouka/context/glossary.py` ke **Phase 1B** (atau Phase 2), sementara Phase 1A cukup mengekstrak `config/glossary.json`. Cantumkan `src/kyouka/*/__init__.py` di `Allowed Files` Phase 1A. |
| **Phase 1A** | Commit 1 memerintahkan `pip install -e ".[dev]"` (butuh akses PyPI untuk `ruff`/build backend), sedangkan Exit Gate-nya memerintahkan `pip install --no-deps -e .`, dan `requires-python` tertulis `>=3.12,<3.13` (beda dengan `>=3.11,<3.15` di Master Plan). | Potensi gagal install di environment offline/semi-offline dan mismatch metadata versi Python. | Kunci `requires-python = ">=3.11,<3.15"` (atau seragamkan semua dokumen ke `>=3.12,<3.13`) dan gunakan `py -3.12 -m pip install --no-deps --no-build-isolation -e .` di Commit 1 & Exit Gate (install `pytest`/`ruff` terpisah jika belum ada). |
| **Phase 6** | §1.1 mewajibkan integrasi `media_ops.py` ke `PipelineRunner`, dan v1.4 lock mewajibkan logging GUI aman terhadap `sys.stdout/stderr = None` (`console=False`). Namun `src/kyouka/pipeline/runner.py`, `src/kyouka/main.py`, dan `src/kyouka/ui/main_window.py` **tidak ada di `Allowed Files` Phase 6**. | Codex terbentur aturan `Allowed Files` dan terpaksa melanggar atau berhenti. | Tambahkan `src/kyouka/pipeline/runner.py` (hook `movie`/`audio` convert saja) ke `Allowed Files` Phase 6, dan pindahkan kontrak *"safe logging when `sys.stdout`/`sys.stderr` is `None`"* ke **Phase 5B-1** (`main_window.py`). |

---

## 2. Celah Kontrak Teknis Berdampak Tinggi (Potensi Bug & Revisi)

### 2.1 Phase 1B: `EXPLAIN QUERY PLAN` untuk `path_prefix` Akan Gagal Tanpa Index Tambahan
Di `03_` §2, indeks pada `cdn_entries` adalah:
* `PRIMARY KEY (snapshot_id, pool, logical_path)`
* `idx_cdn_entries_snap_manifest (snapshot_id, manifest_name)`
* `idx_cdn_entries_snap_class (snapshot_id, asset_class)`
* `idx_cdn_entries_pool_path (pool, logical_path)`

Jika `SelectionSpec` memfilter `snapshot_id = ? AND logical_path >= ? AND logical_path < ?` **tanpa filter `pool`** (misal klik folder prefix `a/storydata_` tanpa mengunci pool), SQLite **tidak bisa memakai range index pada `logical_path`** dari Primary Key karena kolom tengah `pool` tidak dibatasi—hasilnya full-snapshot scan 300k baris dan tes `EXPLAIN QUERY PLAN` di Phase 1B bisa gagal.
* **Perbaikan:** Tambahkan 1 baris DDL di `03_` §2:
  `​`​`sql
  CREATE INDEX IF NOT EXISTS idx_cdn_entries_snap_path ON cdn_entries(snapshot_id, logical_path);
  `​`​`
* Sekalian kunci tipe koleksi di `SelectionSpec` (karena `frozen=True`): wajib `tuple[str, ...]` / `frozenset[tuple[str, str]]`, **bukan `list`/`set`**.

### 2.2 Phase 1B: Ketidakcocokan `asset_class` antara `tree_rules.json` dan Classifier (`03_` §7.3)
`config/tree_rules.json` mengelompokkan `bg2_assetmanifest` dan `still2_assetmanifest` ke `textures_ui`, tetapi `03_` §7.3 hanya mengklasifikasikan `icon2`/`unit2` dan `a/storydata_still_*`/`a/storydata_spine_still_*` sebagai `texture` (sisanya `other`). Akibatnya preset `delta-textures` (`asset_classes: ["texture"]`) akan melewatkan seluruh background (`a/bg_*`) dan CG dari `still2_assetmanifest`.
* **Perbaikan:** Selaraskan aturan `asset_class = "texture"` di `03_` §7.3 agar mencakup `icon2_assetmanifest`, `bg2_assetmanifest`, `still2_assetmanifest`, path `a/storydata_still_*` & `a/storydata_spine_still_*`, serta path gambar terverifikasi di `unit2_assetmanifest` (misal `a/unit_chara_name_*`).

### 2.3 Phase 2: Tiga Lubang Kontrak di `resolver.py` (`RULE_BINDINGS`)
Kontrak `03_` §7.11 sudah sangat bagus memisahkan SQL eksekusi dari tabel evidence Markdown, tetapi masih menyisakan 3 celah nyata:
1. **Belum ada `TABLE_TO_RULES` dispatch map dari hasil FTS5:** `fts_db_text` menyimpan `(table_name, pk_value)` dengan `entity_type=''` dan `entity_id=''`. Jika user mencari nama karakter `"ペコリーヌ"` dan FTS mengenai tabel `unit_profile` (`pk_value="[100101]"`), belum dikunci bahwa hit `unit_profile` juga harus memicu `UNIT-01` dan `UNIT-02` (dan mem-parse elemen pertama JSON array `pk_value` menjadi parameter `?`).
2. **`build_reverse_index()` butuh query bulk-scan (`scan_sql`), bukan hanya `WHERE id = ?`:** §7.11 hanya menyediakan query single-ID (`lookup_sql`). Jika `build_reverse_index()` memanggil `lookup_sql` per ID, akan terjadi N+1 query (puluhan ribu round-trip SQLite). Setiap entry di `RULE_BINDINGS` sebaiknya punya pasangan `lookup_sql` (untuk `DB -> CDN` search) dan `scan_sql` (tanpa `WHERE`, untuk membangun reverse index dalam satu pass).
3. **Kolom teks label kosong di SQL §7.11:** Query `STORY-01/02/03`, `EVENT-02`, dan `ITEM-01` di §7.11 hanya mengambil kolom ID (`story_id`, `event_id`, `item_id`, `equipment_id`). Tanpa membaca kolom judul/nama secara defensif (cek eksistensi kolom seperti `title`, `sub_title`, `item_name`, `equipment_name`, `unit_name` via `PRAGMA table_info`, fallback ke `Rule ID + ID`), kolom **"Resolved Context"** di tabel GUI hanya akan berisi angka mentah.

### 2.4 Phase 5A: Jebakan Klasik `argparse` pada `--acknowledge` & Index `local_inventory.output_path`
* **`--acknowledge {all,cdn,db}`:** Jika Codex menulis `default="all"` alih-alih `nargs="?", const="all", default=None, choices=["all", "cdn", "db"]`, setiap pemanggilan `kyouka delta report` tanpa flag akan tanpa sengaja meng-acknowledge baseline! Tuliskan pola `nargs="?", const="all", default=None` secara eksplisit di `PHASE_5A`.
* **`reindex_workspace()` lookup:** Tambahkan indeks `CREATE INDEX IF NOT EXISTS idx_local_inv_output_path ON local_inventory(output_path);` di `03_` §2 (atau spesifikasikan load 1x dict `{output_path: row}` dari `local_inventory` sebelum loop scan disk) agar reindex tidak melakukan full table scan berulang.

### 2.5 Phase 5B-1: Jebakan UX `closeEvent()` Defer & Dependency Injection untuk Test
* **Auto-close setelah defer:** `PHASE_5B_1` #7 sudah benar melarang menutup `StateStore`/`MasterDB` saat `waitForDone(5000)` mengembalikan `False` dan memanggil `event.ignore()`. Namun belum ada kontrak **penutupan otomatis setelah worker selesai**: set flag `_pending_close = True`, dan di slot `worker_finished` periksa `if self._pending_close and not self._active_workers: self._finalize_close()`. Tanpa ini, UI yang sudah di-disable akan menggantung sampai user menekan tombol close kedua kalinya.
* **Dependency Injection di `MainWindow.__init__`:** Pastikan `MainWindow` menerima `config`, `store`, `master_db`, dll. sebagai parameter opsional agar test offscreen (`pytest`) tidak pernah menyentuh folder `data/` milik workspace produksi.

### 2.6 Phase 6: Kejelasan Fallback `.acb` Tanpa `.awb` Lokal
Di `soundmanifest`, `.acb` dan `.awb` adalah dua entri terpisah. Kunci secara eksplisit di `PHASE_6` §1.1: jika user mengonversi `.acb` sementara partner `.awb`-nya **belum ada di `local_inventory`/cache**, jangan crash generik—coba konversi (karena beberapa `.acb` punya audio embedded), dan bila `vgmstream` gagal, kembalikan status jelas bahwa file partner `.awb` belum terunduh di cache lokal.

---

## 3. Efisiensi Token & Eliminasi Konflik Intra-Dokumen (Dampak Paling Besar untuk Codex)

Secara struktur, pemborosan token dan risiko revisi terbesar di `v1.4` berasal dari **gaya "tempel patch di bagian bawah"** (v1.3 lama tetap dibiarkan di atas, lalu ditimpa `## v1.4 Locks` di bawah):

| File di `v1.4` | Ukuran | Masalah Redundansi / Kontradiksi Internal |
| :--- | :--- | :--- |
| `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` | **34.2 KB** (~9.000 token) | Dibaca ulang di **9 sesi Codex (~81.000 token total)**. Judul masih `(v1.3)`. Bagian §7 (~16 KB) mengulang & menimpa §2, §3, §5; §7.14 dan §7.15 menduplikasi aturan `truth_version_override`; penomoran loncat dari `§7.9` langsung ke `§7.11` (`§7.10` hilang). |
| `01_MASTER_PLAN_KAE_UNIFY_004.md` | 29.6 KB | Judul masih `(v1.3)`. §3.1 masih memakai urutan `closeEvent` v1.3 yang dibantah di bawah; §3.2 #5 masih mengizinkan pseudo-TruthVersion yang dilarang di overlay bawah; §4 masih mencantumkan `config/user_labels.json` dan belum memuat `core/selection.py`, `delta/jobs.py`, `cli_entry.py`. |
| `PHASE_1B_CATALOG_CORE.md` | 9.8 KB | Judul sub-bagian masih `Commit 4` (warisan sebelum split 1A/1B). Aturan tes `First Seen / Last Content Change` **terduplikasi 2x berturut-turut** di bagian bawah. |
| `PHASE_2_CONTEXT_DB.md` | 15.8 KB | §1.3 masih bilang `LIKE` atas kolom tabel DB, §1.4 masih bilang reverse index tunggal—keduanya baru dibantah 200 baris kemudian di blok v1.4 bawah. |
| `PHASE_4_DELTA.md` | 9.0 KB | §1.1 masih menghitung `mass_change_warning` dari semua `modified_count`, baru dibantah di bawah jadi `content_count` only. |
| `PHASE_5A_CLI_UTILS.md` | 7.2 KB | §1.2 masih mendefinisikan `--acknowledge` sebagai boolean flag, baru dibantah di bawah jadi `{all,cdn,db}`. |
| `PHASE_6_MEDIA_PACKAGING_QA.md` | 10.3 KB | §1.2 masih menyebut `kyouka-cli.exe` pakai `main.py` dan menyebut `etcpak`/`texture2ddecoder`, baru dibantah di bawah pakai `cli_entry.py` dan evidence-only `pip freeze`. |

**Mengapa ini berbahaya bagi eksekusi AI coding?** Model coding sangat rentan terhadap *primacy bias* (mengimplementasikan spesifikasi pertama yang dibaca di §1, lalu melupakan override di §7 atau di baris terakhir) dan Anda membayar ~40–50% token input ekstra di setiap sesi hanya untuk teks v1.3 yang sudah tidak berlaku.

---

## 4. Blueprint Penyempurnaan Menjadi v1.5 (Siap Eksekusi Sekali Jalan)

Sebelum mengeksekusi Codex, cukup lakukan konsolidasi ringan menjadi **v1.5** (tanpa mengubah arsitektur yang sudah disepakati):

1. **Konsolidasi `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (Target: dari 34 KB → ~16–18 KB):**
   * Lipat seluruh `§7.1–§7.17` langsung ke dalam `§1–§6` (hapus teks v1.3 yang tertimpa, hapus seluruh blok §7 terpisah).
   * Perbaiki DDL §2 (tambah `idx_cdn_entries_snap_path` dan `idx_local_inv_output_path`), perbaiki urutan 4 langkah `StateStore.close()`, lengkapi `settings.default.json` (`truth_version_override: null`), lengkapi `tree_rules.json` (`a/storydata_still_`, `a/storydata_spine_still_`), dan masukkan `core/selection.py`, `delta/jobs.py`, serta `cli_entry.py` ke tabel batas dependensi §4.
   * **Penghematan langsung:** ~40.000 token lintas 9 sesi Codex + nol kontradiksi internal.
2. **Lipat Blok Override di Semua 9 Prompt (`prompts/PHASE_*.md`):**
   * Hapus teks v1.3 yang bertentangan di tubuh prompt sehingga tiap prompt punya **satu sumber kebenaran tunggal** dari atas ke bawah.
   * Tambahkan 5 pengunci mikro:
     * **Phase 1A:** Perbaiki SHA tag archive (setelah cek lokal), seragamkan `requires-python` & `pip install --no-deps --no-build-isolation -e .`, pindahkan `context/glossary.py` ke Phase 1B, tambah `src/kyouka/*/__init__.py` ke `Allowed Files`.
     * **Phase 1B:** Kunci `SelectionSpec` pakai `tuple`/`frozenset`, selaraskan `asset_class="texture"` (`bg2`/`still2`), hapus paragraf duplikat di bawah.
     * **Phase 2:** Tambah `TABLE_TO_RULES` map + pasangan `lookup_sql`/`scan_sql` di `RULE_BINDINGS` + pembacaan kolom label opsional untuk `ResolvedContext`.
     * **Phase 5A:** Kunci `argparse` `--acknowledge` (`nargs="?", const="all", default=None, choices=["all", "cdn", "db"]`).
     * **Phase 5B-1 & 6:** Tambah `_pending_close` auto-close + DI di `MainWindow` + safe `None` stream logging di 5B-1; masukkan `runner.py` ke `Allowed Files` Phase 6 + pesan fallback `.awb` absen.
