# R3 — Audit Putaran Ketiga: Kyouka v2 Master Plan & Phase Prompts v1.3
**Auditor:** Claude · **Tanggal:** 2026-11-30
**Sumber yang dibaca langsung:** 00_–04_, 7 prompt fase, `Kyouka-Asset-Explorer/docs/audit/resolver-rule-table.md`
(branch default), `priconne-asset-extractor/src` (listing), `R2Qwen.md`.
**Tidak dibuka kembali:** stack, CUT list, O1=D1, O2/T5 PARKED, T8, English-only.
Satu-satunya pengecualian adalah cacat teknis yang memblokir (R3-B1, R3-B2). Semua teks patch ditulis dalam
Bahasa Inggris agar patuh G4.

---

## 0. Penilaian atas R2 (Qwen), dicek ke file asli

| R2 | Putusan | Catatan |
|---|---|---|
| B1 SQL = sampel | **VALID, tapi lebih parah dari yang ditulis R2** | Lihat R3-B1. Solusi saya berbeda dari alternatif JSON R2. |
| B2 grammar pattern | **VALID, disederhanakan** | Cukup normalisasi sel (R3-B1). Tidak perlu parser ekspresi. |
| C1 FTS tidak di-DELETE | VALID | Terima patch verbatim. Phase 2 §1.3.2 hanya set status dan hapus `db_sha256`. |
| C2 target LIKE + quoting MATCH | VALID | Terima. Tambahan di R3-H1. |
| C3 md5 terpotong | VALID | Terima. |
| C4 mass-change hitung url_only | VALID | Terima. |
| C5+C6 pruning vs handoff, `workspace/raw` tanpa penulis | VALID | Terima. Pilih opsi "hapus `raw` dari layout" (01_ §3.4 dan 03_). Cache adalah satu-satunya penyimpan raw. |
| C7 user_labels dibundel | **VALID, solusi lebih sederhana** | Lihat R3-M1. |
| C8 `--filter` | VALID | Terima. |
| C9 ATTACH URI + baseline NULL | VALID, **kurang satu hal** | Lihat R3-H4 (lease). |
| C10 asset_class | VALID | Tambahan: kelas `text` dan `subtitle` tidak punya produsen sama sekali (0 baris live). |
| C11 upsert local_inventory | VALID | Terima. |
| M1 test boundary + CUT | VALID | Murah dan bernilai tinggi. Terima. |
| M2 longest-prefix | Sebagian | Contoh R2 keliru: `a/icon_icon_unit_` dan `a/icon_unit_` tidak saling prefix. Celah nyata: `manifest_groups` vs `prefix_rules` tidak punya urutan prioritas (R3-M2). |
| M3 native decoder | **Sebagian ditolak** | Sumber yang dikutip R2 adalah repo mod-manager yang tidak terkait, bukan metadata UnityPy. Klaim "ASTC" juga spekulatif: target kita AssetBundles/**Windows** (DXT/BC). Pakai `pip show`/`pip freeze` lokal (R3-M3). |
| M4 lint G4 | VALID | Terima. |
| M5 lazy UnityPy | VALID | Terima (severity rendah). |
| M6 roboninon tanpa token | VALID | Terima. |
| M7 .skel/Spine hilang | **VALID, terverifikasi** | `cysp2skel.py` dan `story_deserializer.py` ada di PAE `src/`. Park dengan sign-off owner. |
| M8 dedup PR + pin PySide6 | VALID | Di branch default, `resolver-rule-table.md` masih memuat dua tabel bukti yang hampir identik, jadi PR pre-flight belum ter-merge. Parser aman. Pin PySide6: lihat R3-M4. |
| M9 disiplin token | VALID, **kurang akar masalah** | Lihat R3-H2. |

---

## 1. BLOCKER (patch docs sebelum Phase 2; B2 sebelum Phase 1B)

### R3-B1 — Resolver: SQL dan pattern di tabel tidak bisa dieksekusi apa adanya
**Lokasi:** resolver-rule-table.md ↔ 03_ A1 ("zero guessed SQL") ↔ PHASE_2 §1.4.1.
**Fakta dari tabel aktual** (lebih lengkap dari R2-B1):
- (a) Filter literal: UNIT-01/02, EVENT-02, VISUAL-01 (`WHERE ...=100101`).
- (b) `LIMIT 1` tanpa WHERE: STORY-01/02/03.
- (c) **Multi-statement dalam satu sel**: ITEM-01 (dan DIALOGUE-01). `sqlite3.execute()` menolak dengan "You can only execute one statement at a time".
- (d) **Prosa, bukan SQL**: DATE-01 ("Single-table SELECTs from each listed table").
- Kolom pattern berisi backtick, `//100`, dua pattern per sel (` and ` dan `;`), prosa (`hatsune_<event_id>` unresolved), dan wildcard `*` (DIALOGUE-01).

Tanpa kontrak, Codex akan berimprovisasi (melanggar G2) atau menjalankan sampel mentah (hanya jalan untuk satu ID).

**Rekomendasi saya (beda dari alternatif JSON R2):** jangan buat JSON turunan. Itu tetap menyuruh Codex menafsirkan SQL sampel dan menduplikasi status. Pisahkan tanggung jawab:
- Tabel MD tetap sumber kebenaran untuk Rule ID, Status, dan CDN Pattern (dinamis, tanpa hitungan hardcode).
- Resolver punya `RULE_BINDINGS` kecil, keyed by `rule_id`, berisi SQL terparameter yang ditulis di prompt (di bawah).
- Tes parity: pattern MD ternormalisasi harus sama dengan pattern binding. Rule `VERIFIED` tanpa binding atau dengan pattern berbeda dipaksa `enabled=False` dan memunculkan warning terstruktur, bukan crash. Binding tanpa baris MD diabaikan.

```text
A1 clarification (03_ §5, PHASE_2 §1.4.1):
"Exact Join SQL" is VERIFICATION EVIDENCE, never executed verbatim. Executable SQL lives in
resolver.RULE_BINDINGS (below). Status and CDN Pattern still come from the first 7-column table.
Cell normalization (the only grammar): strip backticks; split on ';' and ' and '; trim.
A pattern is concrete iff, after replacing <col> / <col//N> placeholders, it matches
[a-z0-9_/.]+ and ends with ".unity3d". Anything else (prose, '*', spaces) is NOT concrete.
Placeholder <col//N> = Python int floor division by literal N. No other expressions.
Never interpolate user text into SQL; bind only via '?'.

RULE_BINDINGS (optional trailing clause: " WHERE <key> = ?"):
UNIT-01   SELECT u.unit_id,u.prefab_id,u.prefab_id_battle,p.unit_name,p.voice_id
          FROM unit_data u LEFT JOIN unit_profile p ON p.unit_id=u.unit_id
          path: a/unit_chara_name_<unit_id//100>.unity3d   hit-tables: unit_data, unit_profile (key unit_id)
UNIT-02   SELECT u.unit_id,s.story_id,s.story_group_id
          FROM unit_data u JOIN story_detail s ON s.story_group_id=(u.unit_id/100)
          path: a/storydata_<story_id>.unity3d             hit-tables: unit_data (key unit_id)
STORY-01  SELECT story_id,story_group_id FROM story_detail         path: a/storydata_<story_id>.unity3d
STORY-02  SELECT story_id,story_group_id FROM event_story_detail   path: a/storydata_<story_id>.unity3d
STORY-03  SELECT story_id,story_group_id FROM tower_story_detail   path: a/storydata_<story_id>.unity3d
EVENT-02  SELECT event_id,start_time,end_time FROM shiori_event_list
          path: a/event_shiori_teaser_<event_id>.unity3d
VISUAL-01 SELECT still_id,story_id,story_group_id FROM still
          paths: a/storydata_still_<still_id>.unity3d ; a/storydata_spine_still_<still_id>.unity3d
ITEM-01   two bindings, one statement each:
          SELECT item_id FROM item_data           -> a/icon_icon_item_<item_id>.unity3d
          SELECT equipment_id FROM equipment_data -> a/icon_icon_equipment_<equipment_id>.unity3d
DATE-01   context_only: for an already-resolved (table, pk) fetch ONLY that table's
          start_time/end_time (or shop_start/shop_end). No cross-table joins.
          Show raw stored strings; do NOT convert timezone or infer release dates.
DISABLED rules (STORY-04, EVENT-01, SKILL-01, DIALOGUE-01): no binding is required.
Mandatory tests use the REAL rows: UNIT-01 (//100), VISUAL-01 (two paths), ITEM-01 (two statements),
EVENT-01 (prose never becomes a candidate), plus a "VERIFIED with no binding -> disabled + warning" case.
```

### R3-B2 — Pemilik "selection → job" tidak ada (dirujuk di 3 fase, ditulis di nol fase)
**Lokasi:** PHASE_4 tes ("queueable job builder"), PHASE_5A `fetch --preset/--filter`, PHASE_5B "SQL-backed selection specs".
**Masalah:** `JobSpec` hanya disebut namanya (field tidak didefinisikan). Tidak ada fungsi yang mengubah preset, filter, atau delta menjadi daftar job. Phase 4 hanya punya tes untuknya. Akibatnya Codex menulisnya tiga kali (CLI, tabel, delta) dengan semantik berbeda, atau menebak kontrak Phase 3 runner.
```text
Add to 03_ §2 (frozen contract) and PHASE_1 Commit 4:
core/models.py: JobSpec(pool, logical_path, md5_hash, url_hash, size, asset_class,
                        stop_at, keep_raw, handoff)   # frozen dataclass, picklable primitives only
core/selection.py (StateStore only, no cdn/db imports):
  SelectionSpec(snapshot_id, manifest_names|None, path_prefix|None, glob|None, asset_classes|None,
                include:set, exclude:set)
  iter_entries(store, spec) -> Iterator[ManifestEntry]   # SQL-backed, paginated, never list() 100k rows
  build_jobs(entries, stop_at_by_class, keep_raw, handoff) -> Iterator[JobSpec]
PHASE_4: delta/jobs.py iter_delta_entries(baseline_id, target_id, kinds={"ADDED","MODIFIED:content"})
  yields ManifestEntry; REMOVED and url_only/size_only are never yielded.
PHASE_5A CLI presets and PHASE_5B asset_table MUST call these; neither re-implements selection.
```

---

## 2. HIGH

### R3-H1 — `fts_db_text`: kolom entity/pk tidak punya aturan pengisian
**Lokasi:** 03_ §2 DDL (`pk_value`, `entity_type`, `entity_id`) ↔ PHASE_2 §1.3.
**Masalah:** Tidak ada yang menjelaskan cara mengisinya untuk tabel tanpa PK, WITHOUT ROWID, atau PK komposit. Tidak ada juga aturan dari hit ke rule resolver.
```text
fts_db_text row = (table_name, pk_value, column_name, '', '', content).
pk_value = JSON array of PK column values in PK order; for tables with no PK use ["rowid", <rowid>].
entity_type/entity_id are left EMPTY at index time (the index stays DB-agnostic).
At query time, resolver maps a hit (table_name, pk) to rules via RULE_BINDINGS.hit-tables;
a hit in an unlisted table is DB-only (hidden unless "Include DB-only").
Adopt R2-C1 (DELETE FROM fts_db_text first; status != ready => status object, never partial hits)
and R2-C2 (quoted FTS5 phrase; LIKE only on fts_db_text.content).
Additionally: the <3-char LIKE is a full scan of fts_db_text (trigram has no index for it) => run on the
worker, add LIMIT, make it cancellable via conn.interrupt().
```

### R3-H2 — Token: README dan prompt saling bertentangan, dan dua fase terlalu besar
- README §4 menyuruh Codex hanya memuat 03_ + prompt fase + Interface Summary. Tetapi setiap prompt memiliki header "Baseline: 01_ + 02_ + 03_". Codex akan menurut prompt dan memuat ≈54 KB (≈15k token) di tiap sesi, kali 7. Prompt juga merujuk `T3`/`T4`/`B4` yang hanya terdefinisi di 02_.
- **PHASE_1** menggabungkan 3 commit git/cleanup (murah) dengan Commit 4 (8 modul + 6 kelompok tes). **PHASE_5B** menggabungkan 8 modul GUI dan satu tes smoke. Keduanya adalah titik paling mungkin kehabisan konteks, dan GUI paling boros iterasi.
```text
1) Remove "01_ + 02_" from every prompt header. Paste the facts a phase needs (<=10 lines, e.g. T3 for
   PHASE_2, T4/B4 for PHASE_3) into that prompt as "Facts you may rely on". Prompts become self-contained.
2) Split PHASE_1 -> 1A (Commits 1-3: archive gate, scaffold, story_codec/glossary, cleanup) and
   1B (Commit 4: core, StateStore, selection, version_finder, manifest/tree/catalog). Each ends with a G8 report.
3) Split PHASE_5B -> 5B-1 (PySide6 gate, workers, main_window shell + closeEvent, tree_panel,
   asset_table + dry-run dialog, queue_dock) and 5B-2 (context_drawer, delta_view, settings_dialog,
   extracted_fts UI hook). Each gets its own offscreen smoke tests.
4) Mark heavy tests @pytest.mark.slow (300k-row scale, os._exit crash test, frozen smoke).
   During iteration run: ruff check && pytest -m "not slow" -q --tb=short | tail -n 15.
   Run the full suite only at the exit gate. (Adopts R2-M9 allowlist/ruff/tail-15.)
5) PHASE_1 test_phase1_scale: drop the "<100 ms" wall-clock assertion (flaky on Windows => rerun loops).
   Assert EXPLAIN QUERY PLAN uses the indexes, with a generous ceiling (e.g. <1 s).
```

### R3-H3 — Reverse index many-to-one dan "active snapshot" tidak didefinisikan
**Lokasi:** PHASE_2 §1.4.3 (`(pool, logical_path) -> ResolvedContext`).
**Masalah:** UNIT-01 memetakan banyak `unit_id` ke satu path (`unit_id//100`). VISUAL-01 memberi dua path per `still_id`. Nilai tunggal akan saling menimpa secara diam-diam. Anti-404 juga memakai "active snapshot" tanpa definisi.
```text
build_reverse_index() -> dict[(pool, logical_path), list[ResolvedContext]]  (cap 20 per key + total count).
Table cell shows the first context + "(+N)". "Active snapshot" = latest committed cdn_snapshots row.
Rebuild on DB swap or new snapshot, on a worker thread (never the GUI thread).
```

### R3-H4 — `db_delta` mengabaikan lease; ATTACH URI
**Lokasi:** PHASE_4 §1.2.1 ↔ 03_ A6.
**Masalah:** Selain R2-C9 (butuh `connect(":memory:", uri=True)`), delta meng-ATTACH DB aktif tanpa lewat `MasterDB.reader()`. Itu persis jalur WinError 32 saat swap. Selain itu, hashing SHA-256 52 MB saat startup (Phase 2 §1.1.3) berjalan tiap peluncuran dan tidak disebut di A4.
```text
Add MasterDB.lease() -> context manager yielding the active Path while holding the reader count.
db_delta attaches curr ONLY inside lease(); prev is an archived copy (no lease needed).
Adopt R2-C9 (uri=True; archive_path NULL => "no DB baseline available", not an exception).
Startup SHA-256: run off the GUI thread and cache by (path, size, mtime_ns) in fts_meta.
```

### R3-H5 — Ketahanan downloader/pipeline (3 celah kecil, biaya patch rendah)
- **Aset terdaftar tapi 403.** Tabel resolver sendiri mencatat payload STORY-01 yang 403. Phase 3 hanya memperlakukannya sebagai gagal terminal, tanpa ingatan, sehingga job bulk dan retry berulang selalu memunculkan noise. Patch: `local_inventory.stage='unavailable'` (kolom `stage` adalah TEXT, jadi tanpa perubahan DDL). Tampilkan badge "Listed, not downloadable" dan jangan hitung sebagai kegagalan pipeline.
- **`.part` ≥ `entry.size`.** Hanya kasus "lebih kecil" yang ditangani. Patch: `.part` dengan ukuran ≥ `size` tapi belum terverifikasi dihapus lalu diulang dari byte 0. Disk penuh (`ENOSPC`) menjadi gagal terminal dengan pesan jelas.
- **Native decoder hang (bukan crash)** memblokir batch selamanya dan Cancel tidak berfungsi. Patch: `pipeline.task_timeout_seconds` (default 300). Saat timeout, shutdown pool lalu masuk jalur replay satu-per-satu yang sama dengan `BrokenProcessPool`. Item yang timeout di replay ditandai `FAILED(timeout)`.

### R3-H6 — Dead-end saat estertion diblokir; "fallback identity" kontradiktif
**Lokasi:** 01_ §3.2 butir 5 ↔ PHASE_1 `version_finder`.
**Masalah:** Butir 5 menyebut identitas fallback "UTC timestamp + manifest_set_hash" bila `TruthVersion` tidak ada. Tetapi semua URL manifest membutuhkan `{TruthVersion}` dan `cdn_snapshots.truth_version` adalah NOT NULL, jadi fallback itu tidak pernah bisa dipakai. Pada run pertama (belum ada `TruthVersion` tersimpan) dengan estertion 403, probe HEAD tidak punya seed.
```text
Delete 01_ §3.2 step 5. Add cdn.truth_version_override (settings) and `kyouka sync --truth-version N`
(also a Settings field in 5B-2). If discovery fails with no cached seed and no override:
fail with a clear English error naming the override. Never invent a snapshot identity.
```

---

## 3. MEDIUM / LOW (satu paragraf masing-masing)

- **R3-M1 user_labels (pengganti R2-C7).** Tidak ada UI/CLI yang menulis `user_labels.json`, jadi `USER_OVERRIDE` praktis tanpa produsen. File itu juga di-track git (akan membuat tree kotor saat diedit) dan dibundel di Phase 6 padahal tidak ada di daftar `get_resource_path`. Patch paling sederhana: jangan sertakan di repo maupun bundle. Resolusi opsional di `get_runtime_root()/config/user_labels.json` (tidak ada berarti `{}`), tambahkan `/config/user_labels.json` ke `.gitignore`, dan dokumentasikan format manualnya. Editor UI tetap di luar scope.
- **R3-M2 prioritas tree.** Nyatakan: `prefix_rules` (longest-prefix) mengalahkan `manifest_groups`, lalu `fallback_group`. Deterministik untuk input yang sama. Perlakuan `all2_assetmanifest` (catch-all) harus eksplisit supaya path-nya jatuh ke aturan prefix.
- **R3-M3 dependensi native (pengganti R2-M3).** Baseline Phase 0 hanya mencatat 4 paket. Tambahkan output penuh `py -3.12 -m pip freeze` dan `pip show UnityPy` (kolom Requires) ke 02_. Spec PyInstaller memakai `--collect-all` untuk paket yang punya ekstensi native di daftar itu. Smoke frozen cukup meng-import setiap modul native yang terdaftar. Tidak perlu men-synthesize tekstur ETC2/ASTC (mahal untuk Codex, dan target kita DXT/BC).
- **R3-M4 pyproject.** `PySide6>=6.7` sebagai dependency wajib bertentangan dengan gerbang "install di 5B". Pindahkan ke `[project.optional-dependencies] gui`, dan juga `dev` (pytest, ruff) dan `build` (pyinstaller). Pin PySide6 dengan batas atas minor setelah versi yang lolos di 5B-1 tercatat di Exit Report. Jangan hardcode batas atas sekarang tanpa memeriksa rilis terbaru.
- **R3-M5 label "Last Observed".** Sync no-op (`manifest_set_hash` sama) tidak membuat snapshot, sehingga "Last Observed" tidak maju walau aset masih ada di TruthVersion baru. Simpan `cdn_last_verified_truth_version` di `fts_meta`, atau ubah label menjadi "Last Changed In".
- **R3-M6 STORY-02/03 "VERIFIED".** Buktinya "path shape only" dan STORY-01 payload 403. Biarkan status (Phase 0b terkunci) karena Anti-404 (`DB_REFERENCE_ONLY`) sudah melindungi. Pastikan UI menampilkan `IN_MANIFEST` vs `DB_REFERENCE_ONLY`, jangan memakai kata "verified" untuk sebuah baris.
- **R3-M7 pertumbuhan snapshot.** Pruning di-PARK, tetapi tiap snapshot menyalin seluruh `cdn_entries` plus 3 indeks. Catat estimasi di Parking Lot dan tampilkan ukuran `state.sqlite` di Settings (tanpa fitur pruning).
- **Pelengkap:** Terima R2-M1/M4/M5/M6/M7 dan R2-M8 (dedup tabel bukti) tanpa perubahan.

---

## 4. Urutan patch dan verdict

1. **Sebelum 1A:** R3-M4 (pyproject extras), R3-M1, R3-H2 butir 1–4.
2. **Sebelum 1B:** R3-B2 (JobSpec + `core/selection.py`), R3-H6, R3-M2, R2-C10, R2-C11, R2-M1.
3. **Sebelum Phase 2:** R3-B1, R3-H1, R3-H3, R2-C1/C2/M6, R3-M3 (baseline freeze).
4. **Sebelum Phase 3:** R3-H5, R2-C5/C6, R2-C3, R2-M5.
5. **Sebelum Phase 4:** R3-H4, R2-C4, R2-C9, delta/jobs.py (bagian dari R3-B2).
6. **Sebelum 5A:** R2-C8. **Sebelum 5B-x:** pin PySide6 (R3-M4). **Sebelum Phase 6:** R2-M4, R3-M3.
7. **Owner sign-off:** R2-M7 (PARK Spine `.skel`/`cysp`).

**Verdict: REVISE (hanya teks dokumen, tanpa redesign).**
- Phase 1A boleh jalan setelah butir 1.
- Phase 1B menunggu R3-B2.
- Phase 2 menunggu R3-B1 dan R3-H1.

Dengan R3-B1 dan R3-B2 ditutup, dua sumber terbesar improvisasi dan pemborosan token Codex (SQL resolver dan builder job) hilang.

**Dipertahankan (sudah benar):** single-writer SQLite + WAL, reader-lease dengan `immutable=1`, cache MD5 content-addressed + in-flight dedupe, ProcessPool spawn + replay `BrokenProcessPool`, handoff RAW D1, delta CDN/DB independen (A7), pemisahan 5A/5B, dan seluruh keputusan owner yang terkunci.