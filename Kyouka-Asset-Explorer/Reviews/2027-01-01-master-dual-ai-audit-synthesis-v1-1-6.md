# Kyouka Asset Explorer `v1.1.6` — Master Dual-AI Cross-Audit Synthesis & Adjudication

- **Repository & Pinned Baseline:** `ImaterialC/Kyouka-Asset-Explorer` · `main` @ `81fcce33c4fa2f508e6f746d76a61c97ddfa2016` (`v1.1.6`, released `2026-12-31T23:08:06Z`) · `ai-slices` @ `9340f301269420edd3a54616e153ae11a5e432a0`
- **Audit Corpus Recapitulated:** **22 / 22 reports (100%) — 627,138 bytes** across **11 blind-parallel scopes (S01–S11)** by GPT Web (`322.3 KB`) and Qwen (`304.8 KB`), both operating without `UnityPy` and without a live Windows Tk display.
- **Stage Ledgers (Lossless Detail):**
  - Stage 1 (S01–S03): `2027-01-01-recap-stage1-s01-s03.md` (`758ccf0d`)
  - Stage 2 (S04–S06): `2027-01-01-recap-stage2-s04-s06.md` (`3e960cfb`)
  - Stage 3 (S07–S09): `2027-01-01-recap-stage3-s07-s09.md` (`a110d1e4`)
  - Stage 4 (S10–S11): `2027-01-01-recap-stage4-s10-s11.md` (this commit)

---

## 1. Executive Verdict

**Zero real Critical bugs exist in Kyouka `v1.1.6`.** The two alarming high-severity claims in Qwen S05 (`CRITICAL` in `cysp2skel.py` and `HIGH` in `atlas_utility.py`) were **adjudicated directly against pinned source (`81fcce33`) and rejected as false positives** (details in §2).

**What is genuinely strong in `v1.1.6` (verified across both auditors):**
- **Windows portable EXE (`Kyouka.exe` + `KyoukaData`) & `release.py` Discord/GitHub publishing state machine** (draft-before-publish, SHA-256 verification, SSRF-hardened webhook allowlist, `sending` anti-duplicate recovery, zero workflow script injection).
- **SQL Console read-only stack (`M-01`)** (blocks INSERT/UPDATE/DELETE/ATTACH/VACUUM INTO/unsafe PRAGMA/load_extension/multi-statement), **G-09 direct UI import isolation**, **Zero-JP source hygiene**, **5 animated `Done_*.webp` assets & `CompletionDialog` teardown (`M-05`)**, **`LocalBundleReuseIndex` copy-time MD5 re-hash**, **`RawCleanup` parent-owned fail-closed deletion**, and **CLI JSON `stdout` purity**.

**Where real risks concentrate (the true top issues of `v1.1.6`):**
1. **CI & Regression Blindness (S11):** `tests/run_tier.py` has a `lstrip("./")` bug + `.txt` rule that silently runs **0 tests on `requirements.txt`** and downgrades `quality.yml`/Unity parsers, compounded by `v1.1.4` pruning ~35–40 core headless data-safety/parser suites and a version gate reddening `main` on docs pushes.
2. **Next-Patch Breakage & Data-Correctness Bugs (S01–S06):** `10072000` CDB single-copy whole-inventory SHA-256 pin will break on the next patch; Delta stale-plan completion can erase newer pending CDN generations; sound/movie retry drops `awb/`/`usm/` subdirectories; Unit JSONL omits `chara_id_2..N` & has composite-PK/BLOB identity collisions; Metadata numeric exact-ID search is starved by substring `LIKE`; `ParserLab` bypasses G-07 before `UnityPy.load()`; USM multitrack reads 16-bit offset instead of 1 byte; AWB multi-WAV install has no rollback; `config.py` `isdigit()`/`lstrip("+-")` can reset all settings on one bad field; `preset_store.py` silently erases entries >100 or non-whitelist CDN unions on save/delete.
3. **Runtime / CLI / GUI Polish Bugs (S07–S10):** Python 3.10 startup crash (`from datetime import UTC` in `bundle_renamer.py:13` while launchers advertise 3.10); Quick Download confirm dialog prints literal `\n` (`src/gui.py:8082-8088`); GUI event-queue completion can be overwritten by >80 queued progress events; `_set_busy()` sweeps unrelated `Toplevel`s and lacks re-entry guard; `scroll_helper` + Quick Guide leak Tcl `bind_class` commands; Atlas CLI cancel exits `1` instead of `130`; CP932 interactive CLI crash on TTY; missing-`requests` launcher mistakes modifier flags for commands.
4. **Structural Maintainability Debt (Overengineering Theme):** Monolithic `src/gui.py` (448 KB / 9,827L, 107–160 alias facade + ~300 `getattr`/`hasattr`), `src/dataminer.py` (198 KB), 376 KB search stack, triplicated Unity inspection across 3 files, 3-way duplicated safety/staging helpers, and 4–6 incompatible target-identity tuples.

---

## 2. Lead Source-Level Adjudication of Disputed / High-Profile Claims

| Claim | Auditor | Source Adjudication (`main@81fcce33`) | Final Disposition |
| :--- | :--- | :--- | :--- |
| **`cysp2skel.py` drops 12-byte header & anim table, corrupting all `.skel`** | Qwen S05 (`CRITICAL`) | Verified against `src/cysp2skel.py` (`31008209` / `8d8bbfcb`). In Priconne's `.cysp` wrapper format, bytes `0..((count+1)*32 - 1)` ARE the Cygames CYSP wrapper header + animation table that MUST be stripped to expose the raw Spine `.skel` binary stream; `CHARA_BASE` payload carries the Spine skeleton header and total anim count is patched at `_current_animation_count_index`. Covered by `tests/test_cysp2skel.py` + GPT's 32-check sandbox. | **REJECTED (False Positive)** |
| **`atlas_utility.py` `_spine_region` misreads `offsets:` as `(L,B,R,T)` padding** | Qwen S05 (`HIGH`) | Verified against `src/atlas_utility.py:253-261` (`0ab21fde`). Under official Spine 4.0+ compact `.atlas` spec, `offsets:` IS `offsetX, offsetY, origWidth, origHeight` (bottom-left origin), matching `AtlasRegion.canvas` (`x, h - bottom - self.height, w, h`) identically. | **REJECTED (False Positive)** |
| **`src/bundle_renamer.py:13` `from datetime import UTC` breaks Python 3.10** | Qwen S09 (`R1 High`) | Verified verbatim in `src/bundle_renamer.py:13` (`73a9214d`), eagerly imported via `src/__init__.py -> dataminer -> local_bundle_reuse -> bundle_renamer`, while `run_gui.bat` & `run_gui.sh` still list Python 3.10. | **CONFIRMED REAL (P1 trivial 1-line fix: `timezone.utc`)** |
| **`src/bundle_renamer.py::_canonical` leaves `STORYDATA_123.unity3d` uppercase** | Qwen S05 (`Med`) | Verified verbatim in `src/bundle_renamer.py:202-208` and explicitly locked as intentional case-preserving behavior in `tests/test_bundle_renamer.py:64` (`LIPSYNCOTHERS_LIPSYNC_LOVE_22.UNITY3D` → `already_canonical`). | **BY-DESIGN (Low/Note only; keep unless lowercase enforcement is wanted)** |
| **`src/typetree_provider.py` re-hashes provider on every cache hit** | Qwen S04 (`H-2 High`) | Verified in `src/typetree_provider.py:578-586, 681, 1064` (`31008209`). Deliberately introduced by `v1.0.146` A-11 to defeat same-size/same-mtime TOCTOU. However, re-hashing 100–256 MB DummyDll folders *per bundle* instead of once per run is a real perf cliff. | **CONFIRMED TRADE-OFF (P2 perf optimization: hoist provider verification once per run, keep A-11)** |
| **`src/coneshell_v3.py` RSA lacks pinned publisher SPKI key** | Qwen S01 (`1.15 Med`) | Already adjudicated as **by-design** in the `v1.0.142` dual-AI audit (Kyouka intentionally ships zero proprietary Cygames keys/certs). | **BY-DESIGN (keep status wording honest)** |
| **`src/gui.py:8082-8088` Quick Download confirm prints literal `\n`** | Qwen S08 (`F-01 Low`) | Double-escaped `\\n` inside f-string proven by AST parse + eval in sandbox. | **CONFIRMED REAL (P1 trivial 1-line UX fix)** |
| **Quick Find `query_var` trace leak** | GPT S02 (`S02-08`) vs Qwen S02 (`TK Info`) | `query_var` is created with `master=win`, so window destroy tears it down; explicit `trace_remove` in `_close_aux_window` is still cleaner hygiene. | **LOW HYGIENE** |

---

## 3. Master Prioritized Remediation Roadmap (Post-`v1.1.6`)

### Wave 1 — P0: CI Integrity, Test Safety Net & Patch-Breakage Prevention
1. **Fix `tests/run_tier.py` classifier (`S11-01` / `B2` / `B3` / `B4` — Dual-Confirmed High):**
   - Replace `lstrip("./")` with literal `./` prefix stripping so `.github/workflows/quality.yml` hits `_TIER2_EXACT`.
   - Map `requirements.txt` and all Unity/DB parser modules (`asset_bundle.py`, `typetree_provider.py`, `monobehaviour_extractors.py`, `parser_lab.py`, `unity_text*.py`) to **Tier 2**.
   - Detect/run orphan `tests/test_*.py` modules automatically instead of silently ignoring new test files.
2. **Restore lean core headless test suites pruned in `v1.1.4` (`S11-02` / `B1` — Dual-Confirmed High):**
   - Right-size from 16 to ~25–30 fast headless suites (restore core safety/data-correctness tests for `db_updater`, `delta_update`, `cdb_master_adapter`, `cdb_full_extract`, `download_reliability`, `dataminer_planners`/`handoff`, `asset_inventory`, `unity_text_export`, `atlas_utility`, `unit_jsonl_export`, `metadata_catalog`) while keeping brittle GUI widget-mock suites deleted.
3. **Decouple docs/non-release pushes from the `windows-exe` version gate (`S11` `B5`/`B6` — Dual-Confirmed High):**
   - Allow docs-only merges on `main` to pass `Validate` without failing `release.py::revision()` or cutting noisy EXE+Discord releases.
4. **Replace `10072000` whole-inventory SHA-256 single-copy sentinel (`S01 F-01` / `1.1` — Dual-Confirmed High/Med):**
   - Classify single-copy vs twin layout from matched-copy cardinality (and apply to custom specs + adapter contract hash); fix `_LOCAL_MAPPING_FAILURES` (`unexpected_copy_count`, `mapping_review_required`), `SAVEPOINT` catching `sqlite3.Error`, and required-owner priority on physical collision (`S01 F-09` / `1.4`).

### Wave 2 — P1: Core Data-Correctness, Safety & Crash Fixes
5. **Delta generation-aware completion & partial-manifest safety (`S03-01` Dual-Confirmed High + Qwen `S03-01`):**
   - Key `resolve_delta_targets()` and `resolve_master_translation_records()` on content-generation fingerprint `(hash, size, truth_version)` instead of path/row-key alone; carry forward pending targets unseen in a partial manifest pass; move `list(records)` before SQLite open (`S03-04`); track empty baseline explicitly (`S03-05`).
6. **Pipeline & Retry correctness (`S03-02`, `S03-03`, Qwen `S03-02/04/05`):**
   - Fix `retry_planner.build_retry_target()` to preserve canonical `awb/` and `usm/` local subdirectories (`S03-02`).
   - Enforce duplicate-destination output-path guard on *all* `_run_pipeline()` calls, not just exact-target queues (`S03-03`).
   - Fix `config.py` `isdigit()`/`lstrip("+-")` per-field `try/except` so one bad value never resets all settings (`Qwen S03-02`), plus NUL-path rejection (`S03-07`) and locked legacy-state migration (`S03-06`).
   - Add bounded timeout + `cancel_event` to `process_file_lock` (`Qwen S03-04`) and classify truncated close-delimited transfers as retryable (`Qwen S03-05`).
7. **Master DB Browser (`M-01`) & Unit JSONL (`M-02`) data completeness & identity (`S02`):**
   - Unify `chara_story_status` across `M-01` & `M-02` to follow all `chara_id_N` columns and `unit_id >= 100_000` (`GPT S02-06` / `Qwen H-01` Dual-Confirmed).
   - Canonical typed composite-PK `record_key` + fetch BLOB PKs / `rowid` for identity (`GPT S02-03/04`).
   - Fix POSIX no-clobber fallback race in shared staging helper (`GPT S02-01/02` / `Qwen L-05` Dual-Confirmed).
   - Decouple per-page `"Hide 0/empty"` from full CSV export (`Qwen M-02`), exempt numeric values from CSV apostrophe prefix (`Qwen M-01`), bind `"Follow Value"` directly without filter-DSL round-trip (`Qwen M-03`), add default `ORDER BY` PK/`rowid` (`Qwen M-04`), and add wall-clock deadline to SQL progress handler (`GPT S02-07`).
8. **Unity / Parser / Media / Renamer correctness (`S04` + `S05`):**
   - Add shared G-07 preflight before `UnityPy.load()` in `parser_lab.py` (`S04-01` / `M-1` Dual-Confirmed).
   - Route `BundleFile._extract_text()` Story parsing through strict bounded parser rejecting negative lengths (`S04-03` / `L-1` Dual-Confirmed) and pass `payload` in `BundleFile.is_storydata()` (`Qwen M-7`).
   - Fix `src/files/usm_audio.py:45-48` payload offset to 1-byte `header[9]` (`GPT S05-01`), make AWB multi-WAV install transactional with rollback (`GPT S05-02`), and make `bundle_renamer` journal write-ahead or roll back on save failure (`GPT S05-03`).
   - Fix Python 3.10 crash (`src/bundle_renamer.py:13` → `timezone.utc`) (`Qwen S09 R1`).
   - Add `PRAGMA query_only=ON` to `src/mdb.py` and lock/remove raw `.c` cursor (`S01 F-02` / `1.9` Dual-Confirmed); lock `cdb_master_adapter` DB+provenance promotion under `_master_db_update_lock` (`Qwen 1.3`); drop `immutable=1` on external user-supplied `decoded_sqlite` (`Qwen 1.7`); add multi-pass fan-in cap & spillable duplicate-PK groups in `cdb_full_extract.py` (`S01 F-03/04`).

### Wave 3 — P1/P2: Search, CLI Contracts, GUI Lifecycle & Release Hygiene
9. **Search & Presets (`S06`):**
   - Separate exact numeric ID probes from substring `LIKE` probes in `metadata_catalog._query_table_for_term()` (`GPT S06-01`).
   - Exclude `.cdb`/`.sig` in `metadata_asset_links.iter_manifest_asset_matches()` (`GPT S06-02`); cap/index `find_cdn_asset_queries()` (`GPT S06-04`).
   - Stop `preset_store.py` from silently deleting >100 overflow or non-whitelist entries on save/delete (`GPT S06-03` / `Qwen S06-01` Dual-Confirmed); unify `cdn` vs `cdn_path_filter` (`Qwen S06-04`), reserve built-in labels (`Qwen S06-03`), fix `src/glossary.py:217` Indonesian text, and fix `new_character` Who×What movie matching (`Qwen S06-06`).
10. **CLI Contracts (`S07`):**
    - Return exit code `130` for Atlas cancellation (`GPT F-03` / `Qwen M1` Dual-Confirmed).
    - Fix CP932 console UTF-8 reconfiguration on Windows TTY (`GPT F-02` / `Qwen L4` Dual-Confirmed).
    - Parse argv once before `requests` preflight so modifier-only flags exit `2` and `--help`/`--app-version` work (`GPT F-01/06`); disable `allow_abbrev` globally (`GPT F-05`); add `--no-config`/`--config PATH` (`GPT F-04` / `Qwen M6`); route `--update-master-db` JSON errors through `sanitize_cli_error_message()` (`Qwen M2`); fix `--gui` & human-mode silent flag drops (`Qwen M3/M4`).
11. **GUI & UI Lifecycle (`S08`–`S10`):**
    - Fix Quick Download double-escaped `\\n` (`src/gui.py:8082-8088`, `Qwen S08 F-01`).
    - Tag stage/progress/done/error queue events with `run_token` so completion cannot be overwritten by >80 queued events (`GPT S08 R-01` + `Qwen F-08`); separate log retention from progress drop (`GPT R-02`).
    - Fix `_set_busy()` re-entry guard (`Qwen F-03`), stop root-wide `Toplevel` sweep (`GPT R-04` / `Qwen F-02`), wrap `_on_close` dispose chain (`Qwen F-07`), fix `_start_automatic_probe` slot-contention retry (`Qwen F-04`), clear `_pending_completion_data` in `_show_completion_dialog` (`Qwen S09 R2`), and fix `WeakKeyDictionary` tooltip closure retention (`GPT S08 R-03` + `GPT S10-02`).
    - Delete Tcl `bind_class` command tokens in `scroll_helper.py` and reuse it in `quick_guide_dialog.py` (`GPT S10-01` — Dual-Confirmed leak/duplication).
    - Debounce `DeltaReviewDialog` & inventory-filter searches (`GPT S09-02`, `GPT S08 R-05`); fix Explorer breadcrumb tail truncation (`Qwen S09 R3`); reset Metadata recovery text (`GPT S10-03`); invalidate renamer preview across app-busy runs (`GPT S10-04`).
12. **Launchers, Release & Docs (`S11`):**
    - Add `cryptography>=42.0.0` (and optional `pystray` note) to `run_gui.bat`/`run_cli.bat`/`run_gui.sh` (`S11-05` / `B9`, `S09 R8`); handle Discord `429` `Retry-After` (`S11-07` / `B7`); harden `backup-to-gdrive.yml` (`permissions: contents: read`, pinned rclone, `cancel-in-progress: false`, `S11-04`/`B12`/`B13`); refresh `IMPLEMENTATION_STATUS.md`, `ROADMAP.md`, `QUALITY_AND_REUSE.md`, `LEDGER.md`, and remove duplicate `README.md:96` (`S11-03` / `D1–D6`).

### Wave 4 — P3: Structural Simplification (Addressing Overengineering Themes)
1. **Eliminate the 3 worst duplication engines:**
   - One shared Unity object-inspection visitor (replaces 3 diverging copies in `asset_bundle.py`, `unity_text_export.py`, `parser_lab.py`).
   - One shared path-safety + atomic no-clobber staging helper (replaces 3 copies in `db_browser.py`, `master_db_translation.py`, `translation_export.py`).
   - One canonical immutable `TargetSpec` + typed `WorkerTask`/`WorkerResult` (replaces 4–6 identity tuples and positional 8-tuple worker sentinels in `dataminer.py`/`delta_update.py`/`retry_planner.py`).
2. **Make `src/__init__.py` & `src/ui/__init__.py` lazy** (restores true package-level G-09 isolation) and gradually retire the **107–160 alias-facade** in `src/gui.py` behind headless `LifecycleController`/`VersionController`/`WindowRegistry`/`PreviewState` coordinators.
3. **Deprecate `rename_plugin_bundles.bat`** (or replace with thin CLI wrapper) and consolidate `PRESETS` out of `src/cli.py`.
4. **Hoist `TypeTreeProvider` verification once per run** (keeping A-11 integrity while eliminating per-bundle 256 MB re-hashing) and batch `BundleContentIndex.save()` during bulk scans.
