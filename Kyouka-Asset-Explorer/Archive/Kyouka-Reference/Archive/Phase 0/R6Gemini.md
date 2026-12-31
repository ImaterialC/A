**Created:** 11/30/2026 4:46:54  
**Updated:** 11/30/2026 11:14:05  
**Exported:** 11/30/2026 11:19:56  

## Gemini:

Dari sisi chat ini saya tidak memiliki akses ke terminal lokal, interpreter Python, maupun direktori `D:\`, sehingga eksekusi langsung Phase 0 harus dijalankan oleh **Antigravity** di mesin Anda.

Di bawah ini adalah **Final Antigravity Base Prompt — Phase 0 ONLY (`KAE-PHASE0-FINAL-v2`)** yang sudah diperbarui penuh dengan seluruh koreksi terakhir (`C1`, `C2`, `V1`, `D1`, `O1`, `O2` serta hasil verifikasi langsung `ImaterialC/Misora-Editor`). Anda bisa langsung salin-tempel blok ini ke Antigravity:

`​`​`markdown
# ANTIGRAVITY BASE PROMPT — KYOUKA ASSET EXPLORER v2 (PHASE 0 ONLY — FINAL v2)

**Spec Baseline:** `KAE-UNIFY-004` (Scope Lock) + `KAE-PHASE0-REV2` (Audit-Port-Harden) + R5 Addendum (`C1`, `C2`, `V1`, `D1`, `O1`, `O2`)
**Mode:** Phase 0 ONLY — Read-Only Audit, Live Probes, Smoke Tests, and Safety Archival.

## Hard Guardrails (Binding)
1. **Phase 0 ONLY:** Do NOT scaffold v2 production code, do NOT start Phase 1, and do NOT delete `OLD/`, `OLD2/`, or any tracked legacy files in this phase.
2. **Stop-and-Report (G2):** If ANY probe, smoke test, or schema check fails, STOP and report the exact evidence to the owner. Do NOT improvise workarounds, guess SQL, or switch language stacks.
3. **Audit-Port-Harden Mindset:** Do NOT copy `NewDataMiner` code blindly. Document exact defects to fix during porting (missing HTTP Range resume, non-atomic `unlink()+rename()`, missing `immutable=1`, loose substring `CONFIRMED_MAPPING`).
4. **Handoff & Scope Boundaries (`C1`, `C2`):**
   - Kyouka v2 is strictly a **datamine & context explorer** (NO translation/CAT/repack UI, NO `reinject-db`).
   - The Kyouka -> Misora handoff unit is the **RAW `.unity3d` bundle ONLY** (never extracted text).
   - Kyouka MUST NOT implement `asset_registry.py` / BepInEx `RedirectedResources` renaming or redirection strategies (`auto_redirect`, `preserve_original`, `match_existing`, `custom_pattern`).
5. **English-Only Standard (G4):** All reports, audit docs, test files, comments, and logs MUST be strictly in English. Japanese is allowed only in real game data/test fixtures.
6. **Legal & Git Hygiene (G7):** NEVER commit real `master.db`, `.unity3d`, `.usm`, `.acb`, `.awb`, or `-wal`/`-shm` files. Keep all live smoke-test downloads local and gitignored.

---

## Locked Technical Stack (No C# or Tkinter Bake-Off)
- **Python:** `>=3.11, <3.15` (target **Python 3.12 64-bit**; Python 3.15 is unsupported due to `lz4` wheel issues).
- **Core Libraries:** `PySide6` (Qt 6, LGPL — onedir packaging), `UnityPy==1.25.x` (`FALLBACK_UNITY_VERSION = "6000.0.58f2"`), `requests`, `Pillow`, `sqlite3`.
- **Single Runtime:** No C# spike (status `PARKED`), no Tkinter benchmark gate, no hybrid runtime, no async `httpx` core.

## Workspaces to Audit
1. `D:\Kyouka-Asset-Explorer` (`ImaterialC/Kyouka-Asset-Explorer`) — Target repo
2. `D:\priconne-asset-extractor` (`ImaterialC/priconne-asset-extractor`) — Upstream PAE fork (Unity 6 + 2-hash manifest reference)
3. `ImaterialC/PriconneAssetExtractor` (local clone if present, else inspect via GitHub) — Specifically `NewDataMiner/` and `manifest/`
4. `D:\Misora-Editor` (`ImaterialC/Misora-Editor`, `v1.4.15.2`) — Downstream companion tool (input contract cross-check only)

---

## Mandatory Phase 0 Tasks (Execute All 9 — T1 to T9)

### T1 — Prior-Art Audit & Overlap Matrix (3 Repositories)
Inspect all modules across `Kyouka-Asset-Explorer` (root script, `modules/`, `OLD/`, `OLD2/`), `priconne-asset-extractor/src/`, and `PriconneAssetExtractor/NewDataMiner/`.
- Produce `docs/audit/overlap-matrix.md` with columns: `Capability`, `Repo / File`, `Duplicate Of`, `Known Defects to Harden`, `Decision (KEEP | PORT & HARDEN | REFERENCE | ARCHIVE)`.
- Explicitly confirm defects in `NewDataMiner/{downloader,db_updater,resource_cross_ref,manifest_manager,database,extractor}.py`.

### T2 — Live Manifest Capture & Story Path-Template Resolution
1. Discover live JP `TruthVersion` following Amendment A2:
   - Step 1: Single request to `https://redive.estertion.win/last_version_jp.json`.
   - Step 2: Verify manifest URLs respond at that `TruthVersion` across all 3 pools (`AssetBundles`, `Sound`, `Movie`).
   - Step 3: Only if both fail, test bounded low-concurrency probing (do NOT run PAE's 30-parallel loop).
2. Capture live manifest rows from `manifest_assetmanifest`, `storydata2_assetmanifest`, `icon2_assetmanifest`, `soundmanifest`, and `movie2manifest`.
3. **Resolve the Story Path Conflict:** Prove from live `storydata2_assetmanifest` whether story paths use `a/storydata_<id>.unity3d`, `a/storydata_storydata_<id>.unity3d`, or both. Document exact live rows and build a synthetic parser fixture + passing unit test (synthetic data only).

### T3 — Live Probe of `https://roboninon.win/db/download`
1. Review `NewDataMiner/db_updater.py` first.
2. Run a live HTTP `HEAD` request (plus a small ranged `GET` `Range: bytes=0-63` only if `HEAD` lacks headers or to inspect magic bytes) against `https://roboninon.win/db/download`.
3. Document: HTTP status, redirects, `Content-Disposition` (verify 8-digit version extraction), `Content-Length`, `ETag`, `Last-Modified`, `Content-Encoding`, and whether magic bytes are raw `SQLite format 3\x00` or compressed.

### T4 — Unity 6 `UnityPy 1.25.x` Smoke Test & 2-Hash Integrity Verification (CRITICAL)
1. **2-Hash Column Verification Across All 3 Pools:**
   - Live manifest rows have format `path, col1(32-hex), col2(16-hex), group, size`.
   - Download ONE small live file from each pool (`AssetBundles`, `Sound`, `Movie`) using `col2` in the pool URL (`dl/pool/<Pool>/<col2[:2]>/<col2>`).
   - Compute `MD5(downloaded_bytes)` and compare against BOTH `col1` (32-hex) and `col2` (16-hex); also check `len(downloaded_bytes) == int(size)`.
   - State definitively per pool: which column builds the CDN URL, and which column (if any) validates file integrity.
2. **Unity 6 Live Extraction Smoke Tests** (`UnityPy==1.25.x`, `FALLBACK_UNITY_VERSION = "6000.0.58f2"`, keep samples local/gitignored):
   - One live `storydata` bundle -> extract `TextAsset`, decode with Kyouka's `modules/story_codec.py`, verify **byte-exact round-trip** (`build_story_bytes(text_to_recs(text), orig) == raw`).
   - One live `movie_subtitle` bundle -> extract `MonoBehaviour` `recordList` (`startTime`, `endTime`, `text`).
   - One live `Texture2D` / `Sprite` bundle -> export lossless `.png` via `Pillow`, verify valid dimensions and non-blank image.
3. Add a synthetic characterization test for `story_codec.py` (no copyrighted dialogue committed).

### T5 — Text-Subset Size Measurement
From the captured live manifests (`storydata2_assetmanifest` + all `movie_subtitle` entries across manifests):
- Report exact file count and total size in MB.
- Provide a clear recommendation on whether the P1 **"Build Local Story/Subtitle Text Index"** preset is cheap enough to ship in P1.

### T6 — Resolver Schema Verification Gate (Amendment A1)
1. Open local `master.db` strictly with `file:<path>?mode=ro&immutable=1` and confirm ZERO `-wal`/`-shm` sidecars are created.
2. Audit `NewDataMiner/database.py` and `NewDataMiner/resource_cross_ref.py` alongside `Kyouka/modules/db_explorer.py`.
3. Verify against the real `master.db` and real live manifests every candidate 1-hop and 2-hop rule:
   - Units (`unit_data`, `unit_profile`, `unit_enemy_data`) -> unit assets & 2-hop bond stories (`story_detail` / `story_data`)
   - Stories (`story_detail`, `event_story_detail`, `shiori_event_story_detail`, `tower_story_detail`) -> `storydata` bundles
   - Events (`hatsune_description`, `hatsune_schedule`, `shiori_event_list`) -> event stories & `hatsune_`/`shiori_` bundles
   - Visuals/Skills/Items (`still`, `skill_data`, `item_data`, `equipment_data`, `room_item`) -> `still`/`icon_skill_`/item bundles
   - Dialogues (`unit_comments`, `room_unit_comments`) -> `vo_cmn_`/`vo_room_` sound bundles
   - Availability/schedule date columns (verify if real date columns exist; do NOT guess).
4. Produce a **Verified Resolver Rule Table** (`Rule ID`, `Tables & Columns`, `Exact Join SQL`, `Derived CDN Pattern`, `Status: VERIFIED | DISABLED`, `Provenance`, `Sanitized Live Manifest Hit`). Unverified rules MUST be marked `DISABLED`.

### T7 — Environment, FTS5 Trigram & Windows Worker Checks
1. Record Python version (`>=3.11,<3.15`), 64-bit check, `sqlite3.sqlite_version`, `lz4` wheel availability, and installed versions of `PySide6`, `UnityPy`, `requests`, `Pillow`.
2. Verify SQLite **FTS5 `trigram` tokenizer** (`sqlite3 >= 3.34`) via an in-memory test with Japanese strings (`ペコリーヌ`, `キョウカ`).
3. Run a minimal Windows `ProcessPoolExecutor` (`spawn` + `freeze_support`) sanity test to verify crash-isolated extraction works cleanly on this machine.

### T8 — Safety Archive & Repo Hygiene Inspection (Non-Destructive)
1. Record current branch, `git status`, and `HEAD` SHA of `D:\Kyouka-Asset-Explorer`.
2. Create annotated git tag `legacy-v1-archive` on current `HEAD`.
3. Create external backup zip `D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip` outside the repo and verify integrity (`zipfile.testzip() is None`).
4. Inspect tracked `master.db-shm` (32 KB) and `master.db-wal` (0 B) and confirm whether either contains real SQLite DB pages (escalate immediately if any real DB pages exist).
5. Do NOT delete `OLD/`, `OLD2/`, or run `git rm` yet — list the exact cleanup commands and hardened `.gitignore` additions for owner approval in the Exit Report.

### T9 — Misora-Editor Handoff Contract Verification (`V1`, `D1`, `O1`, `O2`)
1. Cross-check `D:\Misora-Editor` (`core/bundle_io.py` and folder-open validation) to confirm no local filename/path constraint was introduced beyond `ImaterialC/Misora-Editor` `v1.4.15.2` (which opens raw `.unity3d` bundles from any path).
2. Document default contract **`D1`**:
   - Handoff unit: **RAW `.unity3d` bundle ONLY** (`C2`).
   - Destination: Configurable handoff directory (default `workspace/handoff/`).
   - Naming: Preserve exact CDN filename as verified in T2 (zero renaming, zero redirection, zero restructuring — `C1`).
3. Include final 2-item owner confirmation in the Exit Report:
   - **O1:** Confirm `D1` as the locked Kyouka -> Misora handoff contract.
   - **O2:** Confirm downstream ownership for `master.db` text translation/patching (or confirm logging it in the Parking Lot as a workflow gap while `reinject-db` stays CUT from Kyouka v2).

---

## Required Phase 0 Exit Report
Stop after T9 and present ONE structured English report containing:
1. **Pass/Fail Executive Matrix** (T1–T9).
2. **T1:** Summary/link of `docs/audit/overlap-matrix.md` and `NewDataMiner` hardening list.
3. **T2:** Live `TruthVersion`, verified story path template(s), and fixture test output.
4. **T3:** `roboninon.win` probe table (headers, version regex, magic bytes).
5. **T4:** 2-Hash verification matrix across all 3 pools (`col1` vs `col2` vs `MD5` vs `size`) + Unity 6 smoke test results.
6. **T5:** Exact `storydata` + `movie_subtitle` count and total MB.
7. **T6:** Verified Resolver Rule Table (A1) with exact SQL and live manifest hits.
8. **T7:** Environment versions, FTS5 trigram test, `lz4` check, and Windows `ProcessPoolExecutor` check.
9. **T8:** Archive proof (`legacy-v1-archive` SHA + verified external zip path), `-wal`/`-shm` inspection result, and exact pending cleanup commands awaiting owner sign-off.
10. **T9:** Verified `D1` Misora Handoff Contract + `O1`/`O2` owner sign-off checklist.
11. **Blockers / Deviations:** Explicitly list any failure or anomaly (zero silent workarounds).
`​`​`

Begitu Antigravity selesai dan mengeluarkan **Phase 0 Exit Report**, tempelkan hasilnya ke sini (atau unggah ke `Kyouka-Reference`) untuk kita audit bareng dan langsung menyusun **Base Prompt Phase 1** berdasarkan fakta terverifikasi tersebut.

## User:

ok dari Final Antigravity Base Prompt 0 ini bisakah buat versi Codex chat gpt?

karena saya kehabisan kuota dan memakai free, rekomendasi run dengan model apa yang harus dipakai?

## Gemini:

### Rekomendasi Model & Strategi Run (Khusus Free / Hemat Kuota)

1. **Wajib Jalankan di Codex Lokal (Codex CLI / Ekstensi IDE), Bukan Codex Web/Cloud:**
   Phase 0 membutuhkan akses langsung ke disk lokal (`D:\Kyouka-Asset-Explorer`, `D:\priconne-asset-extractor`, `D:\Misora-Editor`) **dan** akses internet langsung (`roboninon.win`, `redive.estertion.win`, Akamai CDN). Pastikan mode **Local + Network Access** aktif sebelum menjalankan prompt.

2. **Model yang Sebaiknya Dipakai untuk Phase 0:**
   * **Pilih varian `mini` / `fast` dengan *reasoning effort* `low` atau `medium`** (model paling ringan yang tersedia di daftar Codex/ChatGPT free Anda).
   * **Alasannya:** Seluruh keputusan arsitektur sulit sudah selesai kita kunci di `KAE-UNIFY-004`. Tugas Phase 0 murni **eksekusi mekanis** (menjalankan probe HTTP, mencocokkan hash MD5, memeriksa kolom SQLite `PRAGMA`, menguji `UnityPy`, dan membuat tag/zip backup). Memakai model flagship/reasoning tinggi di Phase 0 hanya akan membakar kuota tanpa manfaat berarti — simpan model berat untuk Phase 1–4 saat menulis kode inti dan UI PySide6.

3. **Optimasi Hemat Kuota yang Saya Tanamkan ke Prompt Codex di Bawah:**
   * **Batch Probe dalam 1 Skrip Python:** Codex diinstruksikan menulis dan menjalankan **satu skrip diagnostik lokal sementara** (`_phase0_probe.py`) untuk membereskan T2, T3, T4, T5, T6, dan T7 sekaligus dalam 1 eksekusi, alih-alih puluhan *tool call* terpisah.
   * **Blokir Pembacaan File Raksasa:** Codex secara eksplisit **dilarang membaca seluruh `D:\Misora-Editor\misora.py` (~1 MB)**, file manifest mentah, atau seluruh `OLD2/priconne_tool.py` ke dalam konteks agar kuota token tidak langsung habis di 2 turn pertama.

---

### Codex Prompt — Phase 0 ONLY (`KAE-PHASE0-CODEX`)

Salin-tempel blok di bawah ini ke Codex lokal Anda:

`​`​`markdown
# CODEX TASK — KYOUKA ASSET EXPLORER v2 (PHASE 0 ONLY)

Spec baseline: `KAE-UNIFY-004` + `KAE-PHASE0-REV2` + R5 Addendum (`C1`, `C2`, `V1`, `D1`, `O1`, `O2`).
Target OS/Runtime: Windows, `py -3.12` (64-bit; supported range `>=3.11, <3.15`; reject Python 3.15).

## Hard Rules (Read First — Do Not Violate)
1. **Phase 0 ONLY:** Audit, live probes, smoke tests, and non-destructive archival only. Do NOT scaffold v2 app code, do NOT start Phase 1, and do NOT delete `OLD/`, `OLD2/`, or run `git rm`.
2. **Stop-and-Report (G2):** If ANY live probe, smoke test, or schema check fails, STOP and report the exact failure output. Do NOT improvise workarounds, guess SQL, or propose C#/Tkinter.
3. **Token & Quota Discipline (Important):**
   - Batch T2, T3, T4, T5, T6, and T7 into ONE temporary local Python script (`_phase0_probe.py`) run once via `py -3.12`, outputting a clean JSON/Markdown summary. Delete `_phase0_probe.py` and temporary live download samples after capturing results (never commit them).
   - **NEVER read `D:\Misora-Editor\misora.py` (~1 MB) in full**, and never dump full manifest files or large legacy scripts (`OLD2/priconne_tool.py`) into context. Inspect only targeted symbols/headers or summarize via Python.
4. **Locked Scope & Handoff (`C1`, `C2`):**
   - Kyouka v2 is datamine & context discovery ONLY (no translation/CAT/repack UI, no `reinject-db`).
   - Kyouka -> Misora handoff is RAW `.unity3d` bundle ONLY (zero renaming/redirection logic from `asset_registry.py`).
   - Locked stack: Python 3.12 + `PySide6` (LGPL onedir) + `UnityPy==1.25.x` (`FALLBACK_UNITY_VERSION = "6000.0.58f2"`) + `requests` + `Pillow` + `sqlite3`.
5. **English-Only (G4) & Git Hygiene (G7):** All outputs, comments, tests, and audit docs strictly in English. NEVER commit `master.db`, `.unity3d`, `.usm`, `.acb`, `.awb`, or `-wal`/`-shm` files.

## Local Workspaces
- Target repo: `D:\Kyouka-Asset-Explorer`
- Upstream PAE fork: `D:\priconne-asset-extractor`
- Prior art (`NewDataMiner`): check `D:\PriconneAssetExtractor` (or sibling folder); if not cloned locally, note it and inspect key `NewDataMiner` files via read-only GitHub raw fetch or mark local check skipped.
- Downstream companion: `D:\Misora-Editor` (read ONLY `core/bundle_io.py` and targeted grep for folder-open validation).

---

## Execute Tasks T1–T9

### T1 — Prior-Art Audit & Overlap Matrix
- Scan file lists and top-level classes/functions across `D:\Kyouka-Asset-Explorer` (root, `modules/`, `OLD/`, `OLD2/`), `D:\priconne-asset-extractor\src\`, and `PriconneAssetExtractor\NewDataMiner\`.
- Write `D:\Kyouka-Asset-Explorer\docs\audit\overlap-matrix.md` with columns:
  `Capability | Repo / File | Duplicate Of | Known Defects to Harden | Decision (KEEP | PORT & HARDEN | REFERENCE | ARCHIVE)`
- Explicitly confirm hardening defects in `NewDataMiner`: missing HTTP Range resume (`downloader.py`), non-atomic `unlink()+rename()` & missing `immutable=1` (`db_updater.py`), loose substring `CONFIRMED_MAPPING` (`resource_cross_ref.py`).

### T2 — Live Manifest Capture & Story Path-Template Resolution
- Discover live JP `TruthVersion` via single GET to `https://redive.estertion.win/last_version_jp.json` (A2). Verify manifest URLs across all 3 pools (`AssetBundles`, `Sound`, `Movie`). Only if that fails, test low-concurrency bounded probing (do NOT run a 30-parallel loop).
- Inspect sample rows from live `manifest_assetmanifest`, `storydata2_assetmanifest`, `icon2_assetmanifest`, `soundmanifest`, and `movie2manifest`.
- Resolve the conflict between `a/storydata_<id>.unity3d` and `a/storydata_storydata_<id>.unity3d` using live `storydata2_assetmanifest` rows.
- Create a small synthetic manifest parser fixture unit test (no real game data committed) and confirm it passes.

### T3 — Live Probe of `https://roboninon.win/db/download`
- Run HTTP `HEAD` against `https://roboninon.win/db/download` (and `GET` with `Range: bytes=0-63` to verify magic bytes).
- Record: status, redirects, `Content-Disposition`, extracted 8-digit version, `Content-Length`, `ETag`, `Last-Modified`, `Content-Encoding`, and whether magic bytes equal `SQLite format 3\x00` or compressed header.

### T4 — 2-Hash Integrity Verification (CRITICAL) & Unity 6 Smoke Test
1. **2-Hash Check Across All 3 Pools (`AssetBundles`, `Sound`, `Movie`):**
   - Live rows look like `path, col1(32-hex), col2(16-hex), group, size`.
   - Download ONE small live file per pool using `col2` in `dl/pool/<Pool>/<col2[:2]>/<col2>`.
   - Compare `MD5(downloaded_bytes)` against BOTH `col1` (32-hex) and `col2` (16-hex), and verify `len(downloaded_bytes) == int(size)`.
   - Report definitively per pool which column is the CDN URL key and which column validates integrity.
2. **UnityPy 1.25.x Smoke Test** (`FALLBACK_UNITY_VERSION = "6000.0.58f2"`, keep samples temp/local):
   - 1 live `storydata` bundle -> extract `TextAsset`, decode with `modules/story_codec.py`, verify byte-exact round-trip (`build_story_bytes(text_to_recs(text), orig) == raw`).
   - 1 live `movie_subtitle` bundle -> extract `MonoBehaviour` `recordList` (`startTime`, `endTime`, `text`).
   - 1 live `Texture2D`/`Sprite` bundle -> export lossless `.png` via `Pillow`, verify non-zero dimensions and valid PNG.
3. Add a synthetic characterization test for `story_codec.py` (no copyrighted dialogue committed) and confirm it passes.

### T5 — Text-Subset Size Measurement
- From the live manifests, compute exact file count and total MB for all `storydata2_assetmanifest` + `movie_subtitle` entries. State whether a P1 "Build Local Text Index" preset is cheap enough.

### T6 — Resolver Schema Verification Gate (Amendment A1)
- Open local `master.db` strictly via `file:<path>?mode=ro&immutable=1` and verify ZERO `-wal`/`-shm` sidecars are created.
- Verify real tables, columns, and 1-hop / 2-hop join SQL against the actual `master.db` and live manifests for:
  - Units (`unit_data`, `unit_profile`, `unit_enemy_data`) -> unit assets & 2-hop bond stories (`story_detail` / `story_data`)
  - Stories (`story_detail`, `event_story_detail`, `shiori_event_story_detail`, `tower_story_detail`) -> `storydata` bundles
  - Events (`hatsune_description`, `hatsune_schedule`, `shiori_event_list`) -> event stories & `hatsune_`/`shiori_` bundles
  - Visuals/Skills/Items (`still`, `skill_data`, `item_data`, `equipment_data`, `room_item`) -> `still`/`icon_skill_`/item bundles
  - Dialogues (`unit_comments`, `room_unit_comments`) -> `vo_cmn_`/`vo_room_` sound bundles
  - Verifiable schedule/availability date columns (mark `DISABLED` if absent; never guess).
- Output a **Verified Resolver Rule Table**: `Rule ID | Tables & Columns | Exact Join SQL | CDN Pattern | Status (VERIFIED | DISABLED) | Provenance | Live Manifest Hit`.

### T7 — Environment, FTS5 Trigram & Windows Worker Checks
- Record Python version, 64-bit check, `sqlite3.sqlite_version`, `lz4` wheel availability, and installed versions of `PySide6`, `UnityPy`, `requests`, `Pillow`.
- Test in-memory SQLite FTS5 `trigram` tokenizer with Japanese text (`ペコリーヌ`, `キョウカ`).
- Run a minimal Windows `ProcessPoolExecutor` (`spawn` + `freeze_support`) sanity test.

### T8 — Safety Archive & Repo Hygiene (Non-Destructive)
- In `D:\Kyouka-Asset-Explorer`, record current branch, `git status`, and `HEAD` SHA.
- Create annotated git tag `legacy-v1-archive` on current `HEAD` (skip creation only if tag already exists at same SHA, and report it).
- Create external zip `D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip` and verify `zipfile.testzip() is None`.
- Inspect tracked `master.db-shm` (32 KB) and `master.db-wal` (0 B) and report whether either contains real SQLite DB pages.
- Do NOT delete files or run `git rm` — list exact pending cleanup commands + `.gitignore` additions for owner sign-off.

### T9 — Misora-Editor Handoff Cross-Check (`V1`, `D1`, `O1`, `O2`)
- Check ONLY `D:\Misora-Editor\core\bundle_io.py` and targeted grep on folder-open validation to confirm no hidden filename/folder constraint beyond `v1.4.15.2`.
- Confirm default contract `D1`: RAW `.unity3d` only, configurable `workspace/handoff/`, preserve exact CDN filename from T2, zero renaming/redirection.
- Include `O1` (confirm `D1`) and `O2` (confirm downstream owner of `master.db` patching or log as `PARKED` workflow gap) in the exit report.

---

## Required Final Output (Single Concise English Report)
Stop after T9 and output ONE structured report containing:
1. Pass/Fail table for T1–T9.
2. T1: `docs/audit/overlap-matrix.md` path + top `NewDataMiner` defects to harden.
3. T2: Live `TruthVersion`, verified story path template(s), synthetic fixture test result.
4. T3: `roboninon.win` probe table (headers, version, magic bytes).
5. T4: 3-pool 2-hash verification matrix (`col1` vs `col2` vs `MD5` vs `size`) + Unity 6 smoke tests + `story_codec` test result.
6. T5: Exact `storydata` + `movie_subtitle` count and total MB.
7. T6: Verified Resolver Rule Table (A1).
8. T7: Environment versions, FTS5 trigram test, `lz4`, and `ProcessPoolExecutor` results.
9. T8: `legacy-v1-archive` SHA, verified external zip path, `-wal`/`-shm` inspection, and pending cleanup commands.
10. T9: Verified `D1` contract + `O1`/`O2` owner sign-off items.
11. Blockers / Anomalies (if any).
`​`​`

### Tips Jika Kuota Free Tetap Terpotong di Tengah Jalan
Jika sesi Codex free Anda terbatas jumlah *turn*-nya, Anda bisa memecah prompt di atas menjadi 2 kali jalan tanpa merusak alur:
* **Run 1:** Jalankan **T2–T7 saja** (minta Codex membuat dan mengeksekusi `_phase0_probe.py` lalu mencetak hasil JSON-nya).
* **Run 2:** Jalankan **T1, T8, T9** dan gabungkan dengan hasil Run 1 menjadi Exit Report final.

Setelah laporan Phase 0 selesai, tempelkan hasilnya ke sini agar kita kunci fakta verifikasinya dan buat prompt **Phase 1** yang sama-sama hemat kuota untuk Codex.

Powered by Gemini Exporter (https://www.ai-chat-exporter.com)
