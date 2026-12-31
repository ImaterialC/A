## Response:
gpt-6-t-mini

Saya akan mengaudit dokumen perencanaan dan keenam prompt langsung dari repositori GitHub, lalu memeriksa implementasi `Kyouka-Asset-Explorer` hanya untuk memvalidasi kontrak yang dirujuk. Saya akan mempertahankan keputusan owner yang sudah dikunci dan mengelompokkan temuan sesuai empat tingkat severity yang diminta.

Repositori memuat ZIP yang disebutkan serta folder sumbernya. Karena konektor GitHub tidak mengembalikan berkas biner ZIP sebagai teks, saya sedang membaca seluruh berkas Markdown satu per satu dari folder sumber yang sama; saya juga akan membandingkannya dengan `resolver-rule-table.md` dan struktur kode yang ada agar temuan tidak hanya berdasarkan prompt yang berdiri sendiri.

Sejauh ini kontrak inti `md5_hash = col1` dan `url_hash = col2` konsisten dari baseline hingga downloader; alur D1 juga konsisten sebagai salinan byte mentah dengan nama CDN tetap. Saya sudah menemukan beberapa titik yang perlu diuji lebih ketat—terutama sinkronisasi pembaruan `master.db` dengan FTS indexer, perilaku preset `story`, serta urutan verifikasi versi pada Phase 6. Saya lanjutkan dengan memeriksa prompt GUI/packaging dan file implementasi yang menjadi sumber rujukan.

# Kyouka Asset Explorer v2 - Holistic Technical Audit

**Audit target\:** `KAE-UNIFY-004 v1.1`, dated November 30, 2026.

Saya berhasil menemukan ZIP yang disebutkan di `Kyouka-Reference`, beserta folder sumber Markdown-nya. Audit berikut menggunakan kelima dokumen perencanaan, keenam prompt fase, dan file implementasi yang menjadi rujukan di `Kyouka-Asset-Explorer`\.

(BLOCKER FOUND) **Ada ketidaksesuaian pada sumber kebenaran A1 Resolver yang harus dibereskan sebelum Phase 1.** Ini bukan sekadar masalah dokumentasi: Phase 2 secara eksplisit memerintahkan Codex mengimplementasikan sejumlah aturan resolver yang tidak sesuai dengan status pada tabel aktual.

## BLOCKER

### B-01 - Phase 0 mengklaim 7 aturan VERIFIED, tetapi tabel aktual hanya memiliki 6

**Lokasi bukti\:**

- `02_PHASE0_VERIFIED_BASELINE.md` - §5, *Master DB Schema &amp; A1 Resolver Audit*\.
- `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` - §Verified Phase 0 / 0b Inputs, poin 2; juga Step 4.
- `Kyouka-Asset-Explorer/docs/audit/resolver-rule-table.md` - tabel *Verified Resolver Rule Table*\.

Phase 0 menyatakan terdapat **7 VERIFIED dan 6 DISABLED**, serta memasukkan unit mapping, bond-story lookup, `still`, item/equipment icons, dan Shiori naming sebagai kategori yang telah diverifikasi.

Namun tabel resolver aktual berisi\:

| Status dalam tabel aktual | Aturan |
|--------|--------|
| VERIFIED (6) | STORY-01, STORY-02, STORY-03, EVENT-01, EVENT-02, DATE-01 |
| DISABLED (7) | UNIT-01, UNIT-02, STORY-04, VISUAL-01, SKILL-01, ITEM-01, DIALOGUE-01 |

Lebih penting, beberapa aturan `VERIFIED` hanya membuktikan keberadaan kolom atau keberhasilan query database. Contohnya, `EVENT-01` menyatakan pola CDN belum terpetakan, sementara `EVENT-02` juga tidak memiliki mapping CDN yang tepat. Itu tidak sama dengan aturan DB-to-CDN yang sudah terbukti.

Sebaliknya, `UNIT-01`, `UNIT-02`, `VISUAL-01`, dan `ITEM-01` yang disebut Phase 0 sebagai kategori terverifikasi justru berstatus `DISABLED` dalam tabel.

**Dampak\:** Codex menerima dua instruksi yang bertentangan. Mengikuti Phase 0 berarti mengaktifkan aturan yang tabelnya nyatakan disabled; mengikuti tabel berarti hanya mengimplementasikan enam aturan, bukan tujuh seperti yang diperintahkan Phase 2. Mengaktifkan mapping berdasarkan klaim ringkasan berisiko menghasilkan false-positive CDN links.

**Patch wajib -** jadikan `resolver-rule-table.md` sumber kebenaran tunggal dan ubah hitungan dalam Phase 0 serta Phase 2 berdasarkan hasil audit ulang. Jangan sekadar mengubah angka 6 menjadi 7.

Teks pengganti untuk Phase 2\:

```text
A1 Resolver Source of Truth:
- `docs/audit/resolver-rule-table.md` is the sole authority for resolver
  rule status.
- Implement only rules explicitly marked VERIFIED.
- A VERIFIED database query does not imply a verified CDN filename mapping.
  A rule may produce DB metadata without producing a queueable CDN candidate.
- Never enable a DISABLED rule based on the Phase 0 summary or inference.
- Before implementation, report the actual VERIFIED and DISABLED rule IDs
  and counts read from the table. Stop if this conflicts with this prompt.
```

Keputusan teknis yang perlu dipertahankan: hanya kandidat yang benar-benar ditemukan di manifest aktif yang boleh menjadi queueable.

### B-02 - Phase 1 cleanup can destroy untracked user data

**Lokasi\:**

- `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` - §Step 1, poin 4.
- `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` - §1, G5-G7.
- Target repository - directories `input/`, `output/`, `text/`, `exports/`, dan `manifests/`\.

Phase 1 memerintahkan penghapusan direktori\:

```text
exports/
input/
output/
text/
manifests/
```

Masalahnya, direktori tersebut merupakan lokasi kerja yang berpotensi berisi file lokal yang tidak dilacak Git. Persetujuan T8 adalah persetujuan membersihkan legacy, bukan persetujuan menghapus aset lokal pengguna.

G5 secara eksplisit melindungi `master.db`, tetapi belum memberikan perlindungan setara untuk aset dalam direktori tersebut.

(DATA LOSS RISK)

**Patch wajib -** ganti instruksi cleanup poin 4 dengan\:

```text
4. Execute Owner-Approved Cleanup (T8):

- Remove tracked legacy files using Git operations only.
- Never use recursive filesystem deletion (Remove-Item -Recurse,
  rmdir /s, rm -rf) on exports/, input/, output/, text/, or manifests/.
- Preserve all untracked and ignored files in these directories.
- Remove tracked .gitkeep placeholders only when appropriate.
- Preserve all user-created files and local game assets.
- Remove OLD/, OLD2/, modules/, legacy CLI/batch scripts,
  docs/TUTORIAL_ID.md, docs/TUTORIAL_EN.md, and the tracked
  SQLite sidecars.
- Never touch the root master.db.
- Verify the final tracked-file cleanup with git ls-files.
- Verify untracked and ignored runtime data remains unchanged.
```

Dengan cara ini, T8 tetap terlaksana tanpa mengorbankan aset lokal.

### B-03 - `master.db` atomic swap belum aman terhadap pembaca FTS5 yang sedang berjalan

**Lokasi\:**

- `01_MASTER_PLAN_KAE_UNIFY_004.md` - §2, Database Concurrency.
- `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` - §2.
- `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` - Step 2 dan Step 3.

Desain sudah benar dalam satu aspek: `master.db` dibuka dengan `mode=ro&immutable=1`, kemudian koneksi ditutup sebelum `os.replace()`\.

Namun Phase 2 juga meminta FTS5 indexing berjalan di background.

Belum ada kontrak yang memastikan bahwa semua koneksi pembaca `master.db` sudah ditutup ketika updater melakukan swap.

Skenario kegagalannya\:

1. FTS indexer sedang membaca tabel `master.db`\.
2. Pengguna menjalankan Update Master DB.
3. `master_db.close()` menutup koneksi utama.
4. Koneksi yang dipakai worker FTS masih memegang file.
5. `os.replace()` mencoba mengganti file yang masih terbuka.
6. Windows dapat menolak operasi tersebut dengan `PermissionError`\.

`master_db.close()` saja tidak membuktikan seluruh file handle sudah dilepas.

**Patch wajib -** tambahkan aturan berikut pada Phase 2 Step 2\:

```text
Windows Database Maintenance Lock:

- All MasterDB readers, including background FTS index workers,
  must acquire a shared reader lease.
- Database updates must acquire an exclusive maintenance lock.
- Before replacing master.db:
  1. Prevent new readers from starting.
  2. Cancel or wait for active FTS indexing.
  3. Wait until all reader leases are released.
  4. Close every SQLite connection and cursor referencing master.db.
  5. Archive the existing database without removing the active file.
  6. Execute os.replace(staged_path, target_path).
  7. Reopen MasterDB in immutable read-only mode.
  8. Release the exclusive lock.
  9. Invalidate stale FTS metadata and schedule an index rebuild.

- A failed swap must leave the previous active master.db usable.
- History archive filenames must be collision-safe.
```

Tambahkan `tests/test_phase2_db_update_concurrency.py` untuk menguji bahwa update menunggu atau membatalkan FTS reader sebelum swap, dan bahwa database lama tetap dapat digunakan ketika swap gagal.

---

## CONTRACT MISMATCH

### C-01 - Phase 1 potentially ports forbidden bundle-repacking functionality

**Lokasi\:**

- `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` - §Step 1, poin 2.
- `Kyouka-Asset-Explorer/modules/story_codec.py` - *Optional UnityPy Bundle Integration*\.

Prompt meminta Codex mem-port `modules/story_codec.py` secara keseluruhan. Namun sumber saat ini bukan sekadar codec murni. Ia juga menyediakan\:

- `load_unity_bundle()`
- `extract_bundle()`
- `repack_bundle()`
- Subtitle repacking.
- Operasi `env.file.save()` untuk menulis ulang bundle.

Fungsi `repack_bundle()` secara langsung memasuki wilayah kepemilikan Misora-Editor.

Phase 3 juga sudah mempunyai tempat tersendiri untuk ekstraksi melalui `pipeline/unity_ops.py`\.

**Patch wajib -** ganti instruksi porting menjadi whitelist\:

```text
Port ONLY the pure ADV binary/text codec into
src/kyouka/pipeline/story_codec.py.

Allowed:
- command_name()
- command_id()
- command_category()
- decode_arg()
- encode_arg()
- parse_story()
- escape_arg()
- unescape_arg()
- story_to_text()
- text_to_recs()
- build_story_bytes()

Keep encode_arg() and build_story_bytes() strictly for
synthetic byte-exact characterization tests.

FORBIDDEN:
- load_unity_bundle()
- extract_bundle()
- repack_bundle()
- Subtitle repacking
- UnityPy bundle serialization or saving
- Any function that modifies or writes a .unity3d bundle

All UnityPy extraction belongs exclusively to Phase 3 unity_ops.py.
All bundle editing and repacking belongs exclusively to Misora-Editor.
```

Tambahkan pemeriksaan statis agar `story_codec.py` tidak memperoleh kembali fungsi bundle-repacking.

### C-02 - Phase 2 meminta metadata yang baru didefinisikan pada Phase 4

**Lokasi\:**

- `01_MASTER_PLAN_KAE_UNIFY_004.md` - §4, Right Panel / Raw Metadata.
- `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` - §Step 5, Context &amp; Glossary Engine.
- `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` - §Step 1, poin 4.

Phase 2 meminta Context Drawer menampilkan\:

```text
first_seen_version
last_seen_version
```

Akan tetapi, Phase 4 baru mendefinisikan cara menghitung keduanya melalui hubungan `cdn_entries` dan `cdn_snapshots`\.

Artinya, Phase 2 bergantung pada kontrak yang baru dikerjakan pada Phase 4.

Ini juga berpotensi menyebabkan Codex membuat implementasi kedua yang berbeda atau mencoba mengimpor `delta.engine` terlalu awal. Hal terakhir tersebut tidak cocok dengan dependency direction yang ditetapkan Shared Contracts §4.

**Patch yang saya rekomendasikan\:** kepemilikan query historis diletakkan di `core/state_store.py`, karena data sumbernya memang berasal dari `state.sqlite`\.

Tambahkan kontrak Phase 1\:

```python
def get_entry_observation_range(
    pool: str,
    logical_path: str,
) -> tuple[str | None, str | None]:
    """Return earliest and latest observed CDN TruthVersion."""
```

Implementasinya menggunakan\:

```sql
SELECT
    MIN(s.truth_version),
    MAX(s.truth_version)
FROM cdn_entries AS e
JOIN cdn_snapshots AS s ON s.id = e.snapshot_id
WHERE e.pool = ?
  AND e.logical_path = ?;
```

Phase 2 menggunakan helper tersebut untuk Context Drawer. Phase 4 menggunakan helper yang sama untuk Delta Engine.

Dengan begitu, tidak ada dependency Phase 2 → Phase 4.

### C-03 - Kontrak format SQL Raw DB Export tidak lengkap

**Lokasi\:**

- `01_MASTER_PLAN_KAE_UNIFY_004.md` - §1.2, P1 Read-Only Raw DB Export.
- `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` - §Step 1, poin 1.

Master Plan menyebut ekspor raw tables, search hits, dan DB deltas ke CSV, JSON, atau SQL.

Namun Phase 5 hanya mendefinisikan\:

```python
export_raw_table(table_name, out_dir, fmt)
export_raw_rows(rows, out_path, fmt="csv"|"json")
```

`export_raw_rows()` tidak mendukung SQL.

Sementara Phase 5 juga menyediakan tombol `Export Raw DB Delta (Read-Only)`\.

Ini belum tentu menjadi masalah apabila SQL memang dibatasi untuk ekspor tabel penuh. Tetapi batas tersebut tidak ditetapkan dalam Master Plan.

**Patch yang disarankan\:** tetapkan secara eksplisit bahwa SQL juga didukung untuk subset hasil query dan DB delta, dalam bentuk pernyataan `INSERT` data mentah saja, tanpa prosedur penerapan atau reinjeksi.

```text
export_raw_table:
    fmt = csv | json | sql

export_raw_rows:
    fmt = csv | json | sql

SQL export:
- INSERT statements only.
- No database mutation is performed by Kyouka.
- No translation carry-over.
- No *_translation columns.
- Properly escape SQL identifiers and values.
- Export is a standalone file, never executed by the application.
```

Tambahkan pengujian untuk composite primary key, nilai NULL, string dengan apostrof, dan karakter Jepang.

### C-04 - Urutan pemeriksaan dan bump versi Phase 6 saling bertentangan

**Lokasi\:** `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` - §Step 4, poin 2-3.

Instruksi sekarang\:

1. Test memverifikasi versi `pyproject.toml` dan `__version__` bernilai `2.0.0`\.
2. Setelah seluruh automated tests lolos, baru kedua file diubah menjadi `2.0.0`\.

Namun Phase 1 menginisialisasi versi sebagai `2.0.0-dev`\.

Jika test mensyaratkan `2.0.0`, pengujian sebelum bump pasti gagal. Jika test hanya memeriksa kesamaan kedua versi, maka persyaratan `2.0.0` belum benar-benar dites.

**Patch wajib -** ubah urutannya menjadi dua tahap\:

```text
1. Run all pre-release automated tests, excluding the final
   release-version assertion.

2. If all pre-release tests pass, bump both version declarations
   to exactly 2.0.0.

3. Run the complete test suite again.

4. The final version test must assert:
   pyproject.toml version == src/kyouka/__init__.py __version__
   == "2.0.0"

5. Release only if the second complete test run passes.
```

---

## EDGE-CASE GAP

### E-01 - Downloader cache-hit validation is weaker than the integrity contract

**Lokasi\:** `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` - §Step 1.

Current Dry-Run checks whether an existing cache file has the expected size.

However, the downloader considers a cache hit sufficient to skip HTTP entirely.

A corrupted file can have the correct size but an incorrect MD5.

That violates the content-addressed cache's integrity assumption.

**Patch\:**

```text
Cache Hit Validation:
- Verify both file size and MD5 before treating an existing cache
  entry as valid.
- A same-size file with an incorrect MD5 is a cache miss.
- Never extract or convert an unverified cache file.
- Verify corrupted same-size cache files in test_phase3_downloader.py.
```

### E-02 - Concurrent downloads can collide on the same `.part` file

**Lokasi\:** `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` - §Step 1.

The cache key is `(pool, md5_hash)`, but the manifest identity is `(pool, logical_path)`\.

Different logical paths can reference identical content. If two jobs download that content simultaneously, they can write to the same\:

```text
data/cache/{pool}/{md5_hash}.part
```

This creates a race involving concurrent writes and `os.replace()`\.

The prompt also mentions `requests.Session()` with four download workers without specifying whether sessions are thread-local.

**Patch\:**

```text
- Maintain an in-flight download registry keyed by (pool, md5_hash).
- Identical concurrent cache requests must share one Future.
- Never allow two workers to write the same .part file.
- Use one requests.Session per downloader worker/thread.
- Do not share mutable Session state across download threads.
- Add synthetic tests for duplicate logical paths sharing one MD5.
```

### E-03 - Dry-Run free-space calculation does not define multiple storage volumes

**Lokasi\:** `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` - §Step 1.

The function accepts both `cache_dir` and `workspace_dir`, but defines only one `free_disk_bytes` value.

These directories are independently configurable. They may reside on different Windows drives.

A drive can have sufficient space for extracted output but insufficient space for the actual `.part` download in `data/cache/`\.

**Patch\:**

```text
- Check free space on the filesystem containing cache_dir.
- Check free space on the filesystem containing workspace_dir
  when extraction/conversion is selected.
- Never use workspace free space as a substitute for cache free space.
- Show a warning identifying the affected destination.
```

### E-04 - Phase 1 glossary conversion can preserve an obsolete story path

**Lokasi\:**

- `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` - §Step 1, poin 2.
- Existing `modules/glossary.py` - `storydata` glossary entry.
- `02_PHASE0_VERIFIED_BASELINE.md` - §1.

The existing glossary contains this legacy description\:

```text
a/storydata_storydata_<id>.unity3d
```

The verified live JP CDN path is\:

```text
a/storydata_<id>.unity3d
```

Phase 1 asks Codex to convert glossary entries into JSON but does not explicitly require correction of obsolete technical descriptions.

**Patch\:**

```text
During glossary migration:
- Reconcile all CDN filename examples against Phase 0.
- Replace legacy storydata_storydata_<id>.unity3d examples with
  the verified a/storydata_<id>.unity3d pattern.
- Remove descriptions implying that Kyouka performs repacking
  or translation operations.
- Preserve Japanese only where it is actual reference/game data.
```

### E-05 - Legacy BepInEx duplicate matching needs a stricter boundary

**Lokasi\:**

- `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` - §Step 1, poin 3.
- Existing `modules/bepinex_guard.py` - `BepInExGuard.check()`\.

The existing implementation performs\:

- `storydata_storydata_` prefix normalization.
- Suffix-based fuzzy filename matching.

The Phase 0 baseline has already established the live filename convention, and the project explicitly excludes legacy redirection/renaming strategies.

The read-only guard should not report an unrelated file as an existing duplicate based on a fuzzy suffix.

**Patch\:**

```text
BepInEx Guard:
- Compare case-insensitive exact CDN basenames only.
- Do not normalize legacy prefixes.
- Do not use suffix or substring matching.
- Never generate alternate filenames.
- Preserve the read-only ALREADY IN PATCH / NEW / Inactive statuses.
```

### E-06 - The local root `master.db` needs an explicit migration-free discovery rule

**Lokasi\:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` - §3, `paths.master_db`\.

The default path is\:

```text
data/db/master.db
```

However, the verified local database currently exists at\:

```text
D:\Kyouka-Asset-Explorer\master.db
```

The plan correctly says not to move the user's file silently. But Phase 2 does not explicitly define which file `MasterDB` should open when the default location does not exist.

The Settings dialog is not implemented until Phase 5, so relying only on GUI configuration cannot solve this during Phase 2.

**Patch\:**

```text
Master DB Path Resolution:

1. Use an explicitly configured paths.master_db when provided.
2. Otherwise, prefer data/db/master.db if it exists.
3. If data/db/master.db is absent and the legacy root master.db exists,
   use the legacy file read-only without moving or renaming it.
4. Record the effective path in diagnostics.
5. Never silently copy, move, delete, or overwrite the legacy root DB.
6. Allow explicit path configuration through settings.json before Phase 5.
```

### E-07 - Qt shutdown order is not sufficiently specified

**Lokasi\:** `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` - §Step 2, `main_window.py`\.

The prompt requires cancellation, `QThreadPool.waitForDone()`, state queue flushing, DB closure, and ProcessPool shutdown.

It does not establish a strict lifecycle order.

For example, closing `StateStore` before workers finish could cause a still-running worker to submit another write to a closed queue.

**Patch\:**

```text
MainWindow Shutdown Order:

1. Disable new UI operations and job submissions.
2. Signal cooperative cancellation to active workers.
3. Wait for QThreadPool workers to finish.
4. Shut down ProcessPoolExecutor with wait=True.
5. Wait for all MasterDB readers to release their connections.
6. Flush and close StateStore.
7. Close MasterDB.
8. Complete application shutdown.

No worker may submit writes after StateStore.close().
No SQLite connection may remain open after MasterDB.close().
```

Add a test that attempts shutdown while a download, extraction, FTS operation, and StateStore write are active.

### E-08 - Windows offscreen test commands use POSIX shell syntax

**Lokasi\:**

- `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` - §Exit Gate.
- `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` - §Final Exit Gate.

Both contain\:

```bash
QT_QPA_PLATFORM=offscreen py -3.12 -m unittest discover -s tests -v
```

This environment-variable assignment is not valid as written in Windows CMD or PowerShell.

The workspace explicitly targets Windows 64-bit.

**Patch -** specify PowerShell commands\:

```powershell
$env:QT_QPA_PLATFORM = "offscreen"

py -3.12 -m unittest discover -s tests -v

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
```

Use this replacement in both Phase 5 and Phase 6.

### E-09 - The CLI `story` preset could accidentally reopen the parked 2.23 GB workflow

**Lokasi\:**

- `01_MASTER_PLAN_KAE_UNIFY_004.md` - §1.4, T5.
- `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` - §Step 1, Minimal Headless CLI.

Phase 5 defines\:

```text
--preset <text|textures|story|delta-text>
```

But `story` has no precise selection semantics.

A natural implementation is `asset_class == "story"` across the complete active manifest. That could select all 19,441 story bundles and recreate the parked bulk workflow.

**Patch\:**

```text
- The story preset must NEVER automatically select the entire
  storydata manifest.
- Story downloads require an explicitly bounded user selection.
- Bulk story indexing remains PARKED.
- delta-text may select eligible added/modified text assets,
  subject to Dry-Run and explicit user queue confirmation.
- Add a CLI test proving that the story preset cannot silently
  select all 19,441 story bundles.
```

### E-10 - Pipeline Pause and Cancel do not yet have distinct contracts

**Lokasi\:**

- `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` - §Step 1, A4 cancellation.
- `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` - §Step 3, `queue_dock.py`\.

Phase 3 says cancellation deletes `.part` files, while explicit pause may preserve them for resumption.

Phase 5 only specifies `[Pause/Cancel]`\.

The underlying API does not define separate pause and cancel semantics.

**Patch\:**

```text
Pause:
- Stop issuing new download requests.
- Allow the active stream to reach a safe interruption point.
- Preserve the verified partial byte count and resumable .part file.
- Resume through HTTP Range validation.

Cancel:
- Stop the job.
- Delete incomplete .part files.
- Never promote incomplete data to the MD5 cache.

The UI must distinguish Pause/Resume from Cancel.
```

Add tests for both operations.

### E-11 - FTS5 rebuild cancellation can leave an incomplete index

**Lokasi\:** `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` - §Step 3.

The prompt supports cancellation and batch commits but does not define what happens to partially indexed records.

If indexing is cancelled halfway through, the FTS table can contain incomplete data. A subsequent rebuild must not accidentally duplicate or mix those records.

**Patch\:**

```text
FTS Rebuild Atomicity:

- Build into a separate staging FTS5 table.
- Keep the previous active index usable during rebuilding.
- Update fts_meta only after the complete index is committed.
- On cancellation or failure, discard the staging index.
- Never expose a partially built index as current.
- Promote the completed staging index atomically.
```

Add a test that cancels halfway through indexing, restarts the operation, and verifies there are no duplicate or missing records.

### E-12 - Packaged `--help` may launch the GUI instead of exiting

**Lokasi\:**

- `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` - §Step 1, `main.py`\.
- `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` - §Step 2.

Phase 5 says\:

> If CLI subcommand provided, dispatches cli.py; otherwise launches PySide6 MainWindow.

Phase 6 subsequently tests\:

```text
KyoukaAssetExplorer.exe --help
```

`--help` is an option, not necessarily a subcommand. The dispatch instructions do not guarantee that it reaches `argparse` rather than launching Qt.

This can make the packaging smoke test hang or open an unexpected GUI window.

**Patch\:**

```text
main.py dispatch contract:

- No arguments: launch GUI.
- Any CLI arguments, including --help and --version:
  dispatch to cli.py.
- CLI help/version requests must never construct QApplication.
- CLI execution must never import PySide6.

Test:
- main(["--help"]) exits successfully.
- main(["sync", "--help"]) exits successfully.
- Neither test initializes QApplication.
```

### E-13 - Traceability matrix overstates automated acceptance coverage

**Lokasi\:** `04_CROSS_PHASE_TRACEABILITY_AND_RISK_MATRIX.md` - §1, Requirement-to-Phase-to-Test Traceability.

The matrix is useful, but it does not establish that every acceptance criterion is actually tested.

These gaps remain\:

| Master acceptance criterion | Coverage issue |
|--------|--------|
| \#1 - Zero code editing to browse/search/download | No explicit fresh-install black-box test |
| \#3 - Movies/Audio opt-in | No test proving every default preset keeps them unchecked |
| \#4 - DB→CDN within three clicks | Resolver functionality is tested, but interaction count is not |
| \#6 - MD5 cache preservation | Basic cache behavior is tested, but same-size corruption and concurrent duplicate hashes are not |
| \#11 - Zero translation/repack UI | No explicit forbidden-widget/action audit |
| \#12 - Runtime, packaging, English | Packaging verification is optional; English check is incomplete |

There are two additional coverage concerns\:

- Master Plan §4 promises smooth handling of 100,000+ entries, whereas Phase 1's catalog performance test uses 10,000 synthetic entries.
- Phase 5 does not explicitly test the complete integration of `PipelineRunner` conversion with incremental `fts_extracted_text` updates.

**Patch -** extend the traceability matrix with these acceptance tests\:

```text
Additional Mandatory Acceptance Tests:

Phase 5:
- test_phase5_100k_asset_table.py
- test_phase5_search_interaction_limit.py
- test_phase5_no_forbidden_features.py
- test_phase5_default_media_selection.py
- test_phase5_pipeline_to_extracted_fts.py

Phase 6:
- test_phase6_onedir_packaging.py
- test_phase6_release_version.py
- test_phase6_english_and_hygiene.py

Required assertions:
- DB -> CDN search-to-queue requires no more than 3 user actions.
- Movie and Audio are unchecked in every default preset.
- No translation, CAT, reinject, or repack UI/action exists.
- Local text indexing updates after successful conversion.
- The release executable launches CLI help without opening Qt.
- Any skipped packaging verification is reported as NOT VERIFIED,
  never silently marked PASS.
```

---

## MINOR POLISH

### M-01 - GUI settings do not explicitly map to canonical config keys

**Lokasi\:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` - §3 versus `PHASE_5` §Step 3.

The canonical keys are nested\:

```json
{
  "download": {
    "max_workers": 4
  },
  "paths": {
    "workspace_dir": "workspace",
    "handoff_dir": "workspace/handoff",
    "master_db": "data/db/master.db"
  },
  "pipeline": {
    "keep_raw_originals": true,
    "use_process_pool": true
  }
}
```

Phase 5 calls the GUI setting simply `max_workers`, without defining the mapping.

**Patch\:**

```text
SettingsDialog must preserve the canonical nested config structure.

max_workers         -> download.max_workers
workspace_dir       -> paths.workspace_dir
handoff_dir         -> paths.handoff_dir
master_db           -> paths.master_db
bepinex_dir         -> paths.bepinex_dir
use_process_pool    -> pipeline.use_process_pool
keep_raw_originals  -> pipeline.keep_raw_originals
```

No new top-level configuration keys may be introduced.

### M-02 - Movie and Audio subprocess command construction is underspecified

**Lokasi\:** `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` - §Step 1.

The prompt identifies the executable and output formats but does not prescribe exact command-line arguments for UsmToolkit, ffmpeg, or vgmstream.

This leaves substantial implementation freedom to Codex.

**Patch\:**

```text
Each media tool must have a dedicated command builder.

Requirements:
- Verify the supported CLI syntax for the selected executable.
- Document its exact argument sequence.
- Use argument arrays, never shell command strings.
- Validate input and output paths.
- Validate exit status and output-file existence.
- Reject empty or invalid outputs.
- Never overwrite an existing converted output silently.
- Use a temporary output followed by atomic promotion.
- Disable an unverified or unsupported converter rather than guessing.
```

### M-03 - Onedir packaging does not by itself prove LGPL compliance

**Lokasi\:** `01_MASTER_PLAN_KAE_UNIFY_004.md` - §2; `PHASE_6` - §Step 2.

Onedir is the correct packaging direction for the locked deployment design, but the packaging mode alone does not establish complete LGPL compliance.

**Patch\:**

```text
Packaging Compliance Checklist:

- Dynamically linked Qt/PySide6 libraries.
- Include complete applicable LGPL license texts.
- Include Qt/PySide6 third-party notices and attribution.
- Preserve the ability to replace compatible shared libraries.
- Verify required Qt plugins and runtime libraries are distributed.
- Do not bundle external copyrighted game data or media executables.
- Record the actual PyInstaller version and build configuration.
```

Make successful onedir build verification mandatory before declaring the release acceptance criterion passed.

### M-04 - English-only audit has an incomplete scan boundary

**Lokasi\:** `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` - §Step 4.

The current check\:

- Excludes `docs/audit/`\.
- Excludes `tests/`\.
- Scans for selected Indonesian words rather than establishing English-only compliance across the project.
- Does not explicitly include root-level `README.md` and `THIRD_PARTY_NOTICES.md`\.

**Patch\:**

```text
English-only audit must cover:

- src/kyouka/
- docs/, including docs/audit/
- README.md
- THIRD_PARTY_NOTICES.md
- pyproject.toml
- Tests' comments and docstrings

Exemptions:
- Actual Japanese game data.
- Explicit glossary reference values.
- Synthetic game-data fixtures.

Do not exempt entire documentation directories.
```

### M-05 - Catalog tree rule precedence should be deterministic

**Lokasi\:** `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` - §Step 2 and §Step 4.

The prefix groups include overlapping possibilities such as `storydata`, `still`, `unit`, and `event`\.

The desired virtual tree is deterministic, but the matching precedence and treatment of overlapping rules are not specified.

**Patch\:**

```text
Tree Rules Contract:

- Preserve declared rule order.
- Use the most specific matching prefix.
- A logical_path must belong to exactly one virtual prefix group.
- Unmatched paths belong to "other".
- Never duplicate an entry across groups.
- Identical input and rules must always produce identical output.
```

### M-06 - A2 discovery and DB updater need explicit network timeouts

**Lokasi\:**

- `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` - §Step 4.
- `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` - §Step 2.

Phase 3 specifies a download timeout, but Phase 1 discovery and Phase 2 DB updater do not consistently specify connect/read timeouts.

**Patch\:**

```text
All network requests must have explicit finite connect/read timeouts.

- No indefinite HTTP request.
- Cancellation must be checked between streamed chunks.
- Retry policies must be bounded.
- Every timeout and failure must produce an English diagnostic.
- No network operations during module import.
```

---

## Final cross-phase assessment

(CONSISTENT) The following contracts are fundamentally sound\:

| Area | Assessment |
|--------|--------|
| `md5_hash` \= col1 | Consistent |
| `url_hash` \= col2 | Consistent |
| `size` and three-pool parsing | Consistent |
| `state.sqlite` canonical table names | Consistent |
| WAL + single-writer architecture | Correct design |
| `local_inventory` stage names | Consistent |
| Stop-stage naming | Consistent |
| Content-addressed MD5 cache | Correct design; verification gaps remain |
| D1 RAW `.unity3d` handoff | Consistent |
| Module dependency direction | Mostly consistent |
| `master.db` immutable read-only access | Correct design |
| `os.replace()` close-before-swap | Correct basic procedure; reader synchronization missing |
| ProcessPool `spawn` | Correct architectural choice |
| `freeze_support()` | Correctly placed in Phase 5 entry point |
| PySide6 installation | Explicitly gated before Phase 5 tests |
| Qt signal-only worker bridge | Correct design |
| A7 independent CDN/DB updates | Correctly represented and tested |
| T5 bulk story indexing | Correctly marked PARKED |

The strict English standard, locked stack, and owner decisions should remain unchanged.

---

# Final verdict

(REVISE BEFORE PHASE 1)

The architecture is coherent, and most of the difficult design decisions have already been made correctly. However, I would not authorize execution yet.

The most important problems are not architectural rewrites. They are contradictions, destructive cleanup ambiguity, and concurrency guarantees that are not yet fully expressed in the prompts.

## Exact patch list before execution

I recommend treating these as the mandatory pre-Phase 1 patch set\:

| Priority | Patch | Required action |
|--------|--------|--------|
| P0 | B-01 | Reconcile Phase 0 A1 claims with the actual resolver rule table |
| P0 | B-02 | Protect all untracked/ignored local runtime assets during cleanup |
| P0 | B-03 | Add exclusive MasterDB maintenance locking and reader lifecycle |
| P1 | C-01 | Explicitly restrict story\_codec to pure codec functions |
| P1 | C-02 | Move observation-range query ownership into StateStore |
| P1 | C-03 | Resolve SQL export contract |
| P1 | C-04 | Fix Phase 6 version bump/test ordering |
| P1 | E-01-E-03 | Harden downloader cache integrity and concurrency |
| P1 | E-06-E-08 | Resolve MasterDB path, Qt teardown, and Windows command issues |
| P1 | E-09-E-13 | Clarify story preset, pause/cancel, FTS cancellation, CLI help, and acceptance tests |

The remaining E and M findings should also be incorporated into their corresponding prompts before those phases execute.

**What I would keep unchanged\:**

- Python 3.12, PySide6, UnityPy 1.25.x.
- Six sequential development phases.
- Existing P0/P1/P2 prioritization.
- D1 RAW bundle handoff.
- Independent CDN and DB delta baselines.
- The single-writer SQLite architecture.
- All already-approved owner decisions.

I would not redesign the project or introduce another programming language.

## Audit source references

The reviewed materials are available here\:

1. [github.com](https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts?utm_source=chatgpt.com)
2. [github.com](https://github.com/ImaterialC/Kyouka-Reference/blob/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts/01_MASTER_PLAN_KAE_UNIFY_004.md?utm_source=chatgpt.com)
3. [github.com](https://github.com/ImaterialC/Kyouka-Reference/blob/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts/02_PHASE0_VERIFIED_BASELINE.md?utm_source=chatgpt.com)
4. [github.com](https://github.com/ImaterialC/Kyouka-Reference/blob/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts/03_SHARED_CODEX_RULES_AND_CONTRACTS.md?utm_source=chatgpt.com)
5. [github.com](https://github.com/ImaterialC/Kyouka-Reference/blob/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts/04_CROSS_PHASE_TRACEABILITY_AND_RISK_MATRIX.md?utm_source=chatgpt.com)
6. [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/docs/audit/resolver-rule-table.md?utm_source=chatgpt.com)

**Audit limitation\:** I read the complete Markdown source suite from the repository directory accompanying the ZIP. The GitHub connector could not decode the binary ZIP blob, so I could not independently verify byte-for-byte that its internal contents exactly match that directory.

---

**My recommendation\:** Fix the P0 contradictions and safety issues first, then freeze the six prompts again. After that, Phase 1 should be allowed to execute without reopening the architecture debate.

The project does not need another redesign. It needs its existing decisions translated into unambiguous, executable engineering contracts.



---
Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)