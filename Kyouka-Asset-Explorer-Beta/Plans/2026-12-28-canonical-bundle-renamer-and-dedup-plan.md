# Kyouka Implementation Plan (Rev 4 — Final Lean Blueprint) — Canonical Bundle Renamer, MD5-Verified Anti-Double-Download Reuse & Derivative-Prefix UI Clarity (`Wishlist 2026-12-22`)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Coding Only — Stop Strictly Before Tests) → Chores / Tester Agent (Test Authoring, Verification, Sync, Commit, Push, PR & Autonomous Squash-Merge when All Green)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `b675ad007ebdabd4d91d559647261c91936d10e9` (**`v1.0.151`**, `0` open PRs)
- **Supersedes:** Rev 3 (`4ac331c5`, trimmed per owner review to remove WAL/pending-intent crash-recovery state machine, mandatory CLI `--preview-id`, mandatory `--inventory-root`/repair-queue ceremony, redundant double-hashing, and out-of-wishlist `retry_failed` scope expansion)
- **Delivery Sequence (2 Lean Sequential PRs):**
  - **PR A (`v1.0.152` if uninterrupted):** Offline renamer (`src/bundle_renamer.py`), verified `bundles.local_path` update helper (`src/asset_inventory.py`), MD5-verified local reuse (`src/local_bundle_reuse.py` + `src/dataminer.py`), standalone CLI (`src/cli.py`, `priconne_asset_extractor.py`), and crisp `prefix_extracted_filenames` UI wording (`src/ui/download_right_panel.py`).
  - **PR B (`v1.0.153` if uninterrupted):** Opt-in `Options` menu dialog (`src/ui/bundle_renamer_dialog.py`) + `src/gui.py` wiring after PR A merges.
- **Status:** **Rev 4 — Final Lean Blueprint Ready for Direct PR A Execution**

---

## 1. Objective & Hard Boundaries

Graduate `docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md` (`5f1eed06`) cleanly without overengineering:

1. **Part A — Canonical Bundle Renamer (`src/bundle_renamer.py` + CLI in PR A; `Options` dialog in PR B):**
   - Idempotently normalizes stripped legacy `.unity3d` names (`storydata`, `lipsyncothers`) to exact `PrincessRedirector` / CDN canonical names without changing file bytes.
   - Safe Dry-Run Preview by default, strict no-clobber collision safety (never falls back to overwriting POSIX `os.rename`), atomic multi-batch Undo journal (`.kyouka_bundle_rename_journal.json`), and best-effort `AssetInventory` `bundles.local_path` refresh when an existing inventory DB is present.
2. **Part B — MD5-Verified Anti-Double-Download Reuse (`src/local_bundle_reuse.py` + `src/dataminer.py` in PR A):**
   - Under `DownloadMode.SKIP`, when a non-CDB `AssetBundle`'s canonical `item.path` is missing, searches `output_dir` lazily by file size and reuses a local `.unity3d` file **ONLY** when **both** exact declared byte size (`size > 0`) **AND** manifest field-2 `content_md5` match.
   - Materializes at `item.path` via an independent **atomic copy** (never mutates, moves, deletes, or hardlinks the source file).
3. **Part C — Crisp `prefix_extracted_filenames` UI Wording (`src/ui/download_right_panel.py` in PR A):**
   - Clarifies that the checkbox only prefixes extracted derivative files and leaves raw `.unity3d`/`.awb`/`.usm` filenames unchanged.

### Non-Negotiable Guardrails
- **Zero raw byte mutation:** Input SHA-256 == output SHA-256 across renames, reverts, and local reuses; never repacks `.unity3d`.
- **Strict G-07 isolation:** `.cdb` and `.sig` files are never scanned, renamed, reverted, or reused.
- **Path & game-folder safety:** Validate relative paths via `src/path_safety.py` (`validate_output_path_component`, `resolve_output_path`). Skip/reject symlinks and Windows junctions (`is_symlink()` / `is_junction()`), never follow them. Reject roots inside/matching game installations (`UnityPlayer.dll`, `GameAssembly.dll`, `princessconnectredive_data`, `priconner_data`).
- **Lean & decoupled:** `src/bundle_renamer.py` and `src/local_bundle_reuse.py` use stdlib + lightweight project helpers only (zero `tkinter`, `UnityPy`, `PIL`, `pystray`, `requests` imports). Zero raw Japanese characters in all touched/new `src/` and `tests/` files.
- **Explicitly OUT OF SCOPE (Do Not Add):**
  - No WAL `pending`-intent state machine, no `generation` counters, no `recovery-only` mode.
  - No mandatory `--preview-id` flag in CLI and no mandatory `--inventory-root` blocker or `pending_inventory_repairs` journal queue.
  - No `retry_failed` original-version recovery changes (keep `src/retry_planner.py` and `Dataminer.retry_failed()` untouched).
  - Keep `rename_plugin_bundles.bat` untouched.

---

## 2. PR A — Lean Implementation Specification (`v1.0.152`)

### Files Strictly In Scope (PR A — Smart Agent Coding Pass, 7 Files)
1. `[NEW]` `src/bundle_renamer.py`
2. `[NEW]` `src/local_bundle_reuse.py`
3. `[MODIFY]` `src/asset_inventory.py` (one small `update_bundle_local_paths()` helper — never creates or migrates DB)
4. `[MODIFY]` `src/dataminer.py` (lazy `LocalBundleReuseIndex` wiring inside `_run_pipeline` / `_download_item` only)
5. `[MODIFY]` `src/cli.py` (standalone `--normalize-bundle-names` / `--revert-bundle-names` dispatch)
6. `[MODIFY]` `priconne_asset_extractor.py` (headless routing + missing-`requests` JSON fallback for the new flags)
7. `[MODIFY]` `src/ui/download_right_panel.py` (label + tooltip wording only)

### Files Strictly Out of Scope (PR A)
- `src/gui.py`, `src/ui/*` (other than the 2 wording blocks in `src/ui/download_right_panel.py`), `src/retry_planner.py`, `src/raw_cleanup.py`, `src/downloader.py`, `src/bundle_content_index.py`, `src/atlas_utility.py`, `src/cli_json_reports.py`, `src/db_updater.py`, `src/cdb_*`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent**.

---

### 2.1 `[NEW]` `src/bundle_renamer.py`

#### Public API & Frozen Data Model
- Constants:
  - `BUNDLE_RENAME_JOURNAL_FILENAME = ".kyouka_bundle_rename_journal.json"`
  - `BUNDLE_RENAME_SCHEMA_VERSION = 1`
  - `VALID_RENAME_MODES = ("auto", "storydata", "lipsyncothers")`
  - `MAX_RENAME_SCAN_ENTRIES = 100_000`
  - `MAX_JOURNAL_BYTES = 16 * 1024 * 1024`
- Exception: `class BundleRenameCancelled(RuntimeError): ...`
- Frozen dataclasses:
  - `PlannedRename(source_rel: str, destination_rel: str, family: str, status: str, reason: str = "")`
    - `status`: `"rename"` | `"already_canonical"` | `"collision"` | `"skipped_unsafe"`
  - `RenamePlan(root: Path, mode: str, items: tuple[PlannedRename, ...], warnings: tuple[str, ...])`
  - `RevertEntryPlan(source_rel: str, destination_rel: str, family: str, expected_size: int, expected_sha256: str, status: str, reason: str = "")`
    - `status`: `"revert"` | `"missing"` | `"collision"` | `"modified_skip"` | `"skipped_unsafe"`
  - `RevertPlan(root: Path, batch_id: str, journal_path: Path, items: tuple[RevertEntryPlan, ...], warnings: tuple[str, ...])`
  - `RenameExecutionRow(source_rel: str, destination_rel: str, family: str, status: str, size_bytes: int | None = None, sha256: str | None = None, reason: str = "")`
  - `RenameReport(command: str, dry_run: bool, outcome: str, root: Path, mode: str, batch_id: str | None, journal_path: Path | None, counts: dict[str, int], items: tuple[RenameExecutionRow, ...], warnings: tuple[str, ...], error: str | None = None)`
    - `to_json_dict(application_version: str) -> dict[str, Any]`
- Functions:
  - `plan_bundle_renames(root, *, mode="auto", cancel_event=None) -> RenamePlan`
  - `apply_bundle_renames(root, *, mode="auto", plan=None, inventory_root=None, cancel_event=None) -> RenameReport`
  - `plan_bundle_revert(root, *, batch_id=None, cancel_event=None) -> RevertPlan`
  - `revert_bundle_renames(root, *, batch_id=None, inventory_root=None, cancel_event=None) -> RenameReport`

#### Canonicalization & Safety Rules
1. **Root & walk:** Reject empty path, missing/non-dir root, linked root, and roots matching/nested inside game installations (`UnityPlayer.dll`, `GameAssembly.dll`, `princessconnectredive_data`, `priconner_data`). Walk with `os.scandir`, `follow_symlinks=False`, skipping symlinks/junctions and non-`.unity3d` files (including `.cdb`/`.sig`), bounded by `MAX_RENAME_SCAN_ENTRIES`, sorted by relative POSIX path.
   - `mode == "auto"`: scan `<root>/a/storydata` as `"storydata"` and `<root>/a/lipsyncothers` as `"lipsyncothers"` (missing subfolder adds an info warning; linked subfolder raises `ValueError`).
   - Forced `storydata` / `lipsyncothers`: scan `<root>` recursively; in forced mode skip opposite-family already-prefixed files (`lipsyncothers_*` under `storydata`, `storydata_*` under `lipsyncothers`) as `skipped_unsafe` with a clear reason.
2. **Idempotent prefix rules:**
   - `storydata`: `storydata_*` (case-insensitive) → `already_canonical`; else `storydata_<name>`.
   - `lipsyncothers`: `lipsyncothers_*` → `already_canonical`; `lipsync_*` → `lipsyncothers_<name>`; else `lipsyncothers_lipsync_<name>`.
   - Validate target component/length via `src/path_safety.py`; invalid → `skipped_unsafe`.
3. **Collision checks:** Detect both existing sibling destinations (including dangling links, case-folded) AND intra-batch collisions (e.g., `love_1413.unity3d` + `lipsync_love_1413.unity3d` in the same folder → mark both `collision`, touch neither).
4. **Strict no-clobber rename (`rename_no_clobber(src, dst)`):**
   - **Windows (`os.name == "nt"`):** `os.rename(src, dst)` (atomic `FileExistsError` if `dst` exists).
   - **POSIX (`os.name != "nt"`):** `os.link(src, dst)` (kernel-atomic `FileExistsError` if `dst` exists) then `os.unlink(src)` (if `unlink` fails, preserve both and report error rather than deleting a potentially modified `dst`). **Never fall back to plain `os.rename(src, dst)`** if `os.link` is unsupported — raise `OSError` cleanly and keep source intact.
5. **Simple, Durable Multi-Batch Undo Journal (`.kyouka_bundle_rename_journal.json`):**
   - Schema v1: `{"schema_version": 1, "batches": [{"batch_id", "created_at_utc", "mode", "entries": [{"source_rel", "destination_rel", "family", "size_bytes", "sha256"}]}]}`.
   - During `apply_bundle_renames`: compute `(size_bytes, sha256)` of each eligible source, run `rename_no_clobber`, and collect succeeded moves. In `finally:`, if any moves succeeded, acquire `process_file_lock` + `staged_path` (from `src/config.py`), append the new batch, and atomically replace the journal (if an existing journal is corrupt JSON, move it aside to `.corrupt.<ts>.bak` before writing the new journal so freshly completed moves are never lost!).
   - During `revert_bundle_renames`: pick `batch_id` or `batches[-1]`; validate every journal relative path via `resolve_output_path(root, ...)`; process entries in reverse order — skip `missing`, `collision`, `skipped_unsafe`, or `modified_skip` (if size or SHA-256 differs from recorded values); revert clean matches via `rename_no_clobber(dst, src)`. In `finally:`, remove reverted entries from the batch, drop the batch if empty, and delete the journal file if `batches` is empty.
6. **Best-Effort `AssetInventory` Path Sync (`src/asset_inventory.py`):**
   - Add a small helper `update_bundle_local_paths(db_path: Path, moves: Sequence[tuple[Path, Path, int, str]]) -> int` in `src/asset_inventory.py`:
     - Returns `0` immediately if `db_path` is absent (never creates or migrates the DB!).
     - Opens existing `.kyouka_asset_inventory.sqlite3` directly (via `build_sqlite_file_uri(..., mode="rw")`), and inside one transaction updates `UPDATE bundles SET local_path = ? WHERE local_path = ? AND actual_size = ? AND local_sha256 = ?` for each verified `(old_abs, new_abs, size, sha256)` move, leaving all other columns, object rows, and equal-byte copies at different paths untouched.
   - Called best-effort by `apply_bundle_renames` and `revert_bundle_renames` on `(inventory_root or root) / ".kyouka_asset_inventory.sqlite3"` (if locked/error, append a clear warning without failing or rolling back already-completed safe renames). Preview **never** opens or touches the DB.

---

### 2.2 `[NEW]` `src/local_bundle_reuse.py` + `[MODIFY]` `src/dataminer.py`

1. **`LocalBundleReuseIndex` (`src/local_bundle_reuse.py`):**
   - Constants: `MAX_REUSE_SCAN_FILES = 100_000`, `MAX_REUSE_MD5_PROBES_PER_TARGET = 16`.
   - Frozen `LocalReuseHit(source_path: Path, destination_path: Path, size_bytes: int, md5: str)`.
   - **Zero-overhead lazy walk:** Never walks disk until the first `try_reuse_into(...)` call for a missing canonical target.
   - **Fast sibling probe first (zero full walk if found!):** Before scanning `output_dir`, check known legacy stripped siblings in `dest_path.parent` (e.g., `storydata_0000011.unity3d` → `0000011.unity3d`; `lipsyncothers_lipsync_love_1413.unity3d` → `lipsync_love_1413.unity3d`, `love_1413.unity3d`). If a regular non-symlink sibling matches exact `size` and streaming `MD5`, materialize immediately without walking the whole tree!
   - **Fallback lazy size index over `output_dir`:** Built once under an internal `threading.Lock()` using `os.scandir(..., follow_symlinks=False)` capped at `MAX_REUSE_SCAN_FILES`, indexing regular `.unity3d` files (`size > 0`, skipping symlinks/junctions, `.part`, `.tmp`, `.cdb`, `.sig`, game dirs) by `size_bytes -> list[Path]`.
   - **Candidate ranking & bounded MD5 probes:** Exclude `dest_path` itself; prioritize same directory → same filename → other equal-size `.unity3d` files (sorted deterministically); probe at most `MAX_REUSE_MD5_PROBES_PER_TARGET` (`16`) candidates per target, caching `(norm_path, size, mtime_ns) -> md5` in memory (re-verifying during copy).
   - **Single-pass atomic copy materialization:**
     - Create `dest_path.parent`, stage via `staged_path(dest_path)`, stream-copy in 1 MiB chunks while computing **size + MD5** of the copied bytes (no redundant SHA-256 pass!), check `cancel_event`, verify `copied_size == expected_size` and `copied_md5 == expected_md5`, `fsync`, and publish via `rename_no_clobber(staged, dest_path)`.
     - If `dest_path` appeared concurrently (`FileExistsError`), verify whether existing `dest_path` matches `(expected_size, expected_md5)`: if valid, treat as hit cleanly; if mismatched, raise `OSError` (never overwrite!).
     - Source file is **never modified, moved, hardlinked, or deleted**.
2. **Wiring in `src/dataminer.py` (`_run_pipeline`):**
   - Instantiate `reuse_index = LocalBundleReuseIndex(output_dir, cancel_event=effective_cancel_event)` ONLY when `settings.mode == DownloadMode.SKIP`.
   - Inside `_download_item(kind, item)`, BEFORE `item.download(...)`, call `reuse_index.try_reuse_into(Path(item.path), expected_size=item.size, expected_md5=item.content_md5)` ONLY when:
     - `reuse_index is not None and item_mode == DownloadMode.SKIP`
     - `kind == "asset_bundle"` (strictly excludes `cdb`, `sound`, `movie`)
     - `not Path(item.path).exists()`
     - `item.size > 0` and valid 32-hex `content_md5`
   - On `LocalReuseHit`:
     - Log `[REUSE] Reused verified local bundle (<src_rel>) -> <dst_rel> (size + MD5 matched)`.
     - If `sync_recorder is not None`, store `download_meta[id(item)] = (item_mode, None)` under `download_meta_lock`.
     - Return `(kind, item, "skipped", "")` (reconciling `summary.skipped`, zero HTTP activity, `RawCleanup` non-deletion, and `v1.0.148` JSON `download_status="reused_cache"` + `integrity_checks(True, True, True)` automatically!).
   - On miss (`None`), fall through seamlessly to normal CDN `item.download(...)`. Propagate `DownloadCancelledError` cleanly on cancel.

---

### 2.3 Part C — Crisp `prefix_extracted_filenames` Wording (`src/ui/download_right_panel.py`)

Update ONLY the label and tooltip of `quick_prefix_filenames_check` (keep variable names, Flatten auto-suggest, and imports untouched):
- **Label:** `"Prefix extracted files with source name"`
- **Tooltip:** `"Adds <source>__ to extracted files such as PNG, WAV, and MP4 to help avoid name collisions. Raw .unity3d, .awb, and .usm filenames stay unchanged."`

---

### 2.4 Standalone CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`)

Follows `M-08A`'s clean `_run_atlas` dispatch pattern (`src/cli.py`):
- **Flags (argument group `"Canonical bundle name utility"`):**
  - Mutually exclusive: `--normalize-bundle-names DIR` | `--revert-bundle-names DIR`
  - Modifiers: `--bundle-family {auto,storydata,lipsyncothers}` (normalize only), `--batch-id ID` (revert only), `--apply` (execute; default is safe Dry-Run Preview — **no `--preview-id` ceremony!**), and existing `--json`.
- **Validation (exit `2` on stderr):** Reject mixed ops, orphan/repeated flags, empty paths, `--gui`/`--cli`/`--app-version`/downloader switches; dispatch BEFORE `RuntimeSettings.load()` or interactive menu (zero network, zero config writes, zero `tkinter`/`UnityPy`/`PIL` imports).
- **Exit codes:** `0` (`ok`), `1` (`partial` / `error`), `2` (usage error), `130` (`cancelled`).
- **Launcher (`priconne_asset_extractor.py`):** Add `--normalize-bundle-names`, `--revert-bundle-names`, `--bundle-family`, `--batch-id`, `--apply` (incl. `--flag=value`) to `has_headless_op` and missing-`requests` JSON error fallback.

---

## 3. PR B — Lean `Options` Dialog Specification (`v1.0.153`, After PR A Merges)

- **Scope:** `[NEW] src/ui/bundle_renamer_dialog.py` + `[MODIFY] src/gui.py` ONLY.
- **Menu placement:** Insert `"Normalize Existing Bundle Names..."` after the separator following `"Reload Aliases"` (preserving existing `options_menu` indices `0`, `1`, `3`), add to `_busy_locked_options_entries` (G-12), and guard `_open_bundle_renamer_dialog()` when `_busy`.
- **Dialog (`src/ui/bundle_renamer_dialog.py`, strict G-09 isolation):**
  - Root folder picker (defaults to configured `output_dir`) + Mode selector (`Auto`, `Force storydata`, `Force lipsyncothers`).
  - `Preview Renames`, `Apply Renames` (enabled ONLY while current `(root, mode)` matches the latest non-empty in-memory `RenamePlan` held by `src/gui.py`; any edit immediately re-disables `Apply`), `Preview Revert`, `Revert Last Batch` (same preview-before-apply lock).
  - Bounded 5-column `ttk.Treeview` (`Current`, `Target`, `Family`, `Status`, `Notes`) with 200-row batched rendering, filter, and pinned bottom action bar fitting `980x680` @ `tk scaling 2.0`.
  - Runs via `_run_in_background(..., show_log=False, pipeline_mode=False)` with `RunCancellation`, idempotent `dispose()` + `<Destroy>` releasing all traces & timers, `<Escape>` closes without dispatch.

---

## 4. Execution & Autonomous Release Split

- **Stage 1 — Smart Agent (Coding Only — Stop Strictly Before Tests):**
  - **PR A:** Isolated worktree `D:\Kyouka-renamer-a` (`feat/canonical-bundle-renamer-and-reuse` from `origin/main` @ `b675ad00`). Implement Section 2 (7 files only), run ONLY `py -3.12 -m py_compile` on touched/new source files (zero test authoring/execution, zero Ruff/commit/push), and publish handoff report `Kyouka-Asset-Explorer-Beta/Reports/2026-12-28-bundle-renamer-pr-a-implementation-report.md` on `main` of `D:\A` ending with `[HANDOFF: READY FOR TESTING & CHORES]`.
  - **PR B:** After PR A merges, implement Section 3 in `D:\Kyouka-renamer-b`, stop at `py_compile`, and hand off.
- **Stage 2 — Chores / Tester Agent (FULL GREEN AUTONOMY):**
  - Authors lean focused regression tests (`tests/test_bundle_renamer.py`, `tests/test_local_bundle_reuse.py`, and inventory update test in `tests/test_asset_inventory.py` for PR A; `tests/test_bundle_renamer_dialog.py` + import-isolation/menu checks for PR B), runs focused + full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), Ruff (`0` added), G-09 AST (`0`), zero-JP (`0`), `compileall`, CLI / native Tk smoke, syncs next patch version + owning docs (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DOWNLOAD_PIPELINE.md`, `docs/ledger/ARCHITECTURE.md`, `docs/ledger/DELTA_AND_GUI.md`), then **autonomously commits, pushes, opens PR, waits for Windows + Ubuntu + publish CI ALL GREEN, and squash-merges to `main`** (fallback to Lead only if local `gh` is unauthenticated).
