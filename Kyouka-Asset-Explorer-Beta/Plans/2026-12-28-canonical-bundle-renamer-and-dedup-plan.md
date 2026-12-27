# Kyouka Implementation Plan (Rev 2 — Source-Verified Detailed Blueprint) — Canonical Bundle Renamer, MD5-Verified Anti-Double-Download Reuse & Derivative-Prefix UI Clarity (`Wishlist 2026-12-22`)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer — Final Audit & Coding, Stop Strictly Before Tests) → Chores / Tester Agent (Test Authoring, Native Smoke, Static Hygiene, Version/Doc Sync, Commit, Push, PR & Autonomous Squash-Merge when All Green)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `b675ad007ebdabd4d91d559647261c91936d10e9` (**`v1.0.151`**, PR `#204` merged + Riri post-merge teardown verified green; `0` open PRs)
- **Source Wishlist & Audited Commits:**
  - Durable Wishlist Spec: `docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md` (`5f1eed06`)
  - Legacy Batch Workaround: `rename_plugin_bundles.bat` (`632f3d6d`)
  - Live Source Audited: `src/config.py` (`cf4348af`, `939f8ca4`), `src/dataminer.py` (`cf4348af`, `939f8ca4`), `src/downloader.py` (`3514dbb9`, `939f8ca4`), `src/raw_cleanup.py` (`cf4348af`), `src/cli.py` & `priconne_asset_extractor.py` (`939f8ca4`, `37409a04`), `src/ui/download_right_panel.py` (`997610ef`, `64c34b3d`), `src/ui/atlas_tab.py` & `src/gui.py` (`64c34b3d`, `f423619f`), `tests/test_preset_capabilities_and_ui.py` (`997610ef`), `tests/test_wave1_skel_and_flatten.py` (`997610ef`).
- **Delivery Sequence (2 Clean Sequential PRs — Mirrors Proven M-08A / M-08B Split):**
  - **PR A (`v1.0.152` if uninterrupted):** Backend (`src/bundle_renamer.py`, `src/local_bundle_reuse.py`), `Dataminer` MD5-verified reuse wiring (`src/dataminer.py`), headless CLI (`src/cli.py`, `priconne_asset_extractor.py`), and `prefix_extracted_filenames` UI wording clarification (`src/ui/download_right_panel.py`).
  - **PR B (`v1.0.153` if uninterrupted):** Opt-in `Options` menu Renamer dialog (`src/ui/bundle_renamer_dialog.py`) + `src/gui.py` G-12/background wiring + native Windows Tk layout verification.
- **Review status** — The [audit of Rev 2](../Reviews/2026-12-28-bundle-renamer-rev2-audit.md) identified changes needed before coding. The approved inventory scope is reflected below. See the [review brief](./2026-12-28-bundle-renamer-review-brief.md) for outstanding decisions.

---

## 1. Objective & Non-Negotiable Product Guardrails

Graduate `Wishlist 2026-12-22` from the Windows-only `rename_plugin_bundles.bat` workaround into a cross-platform, cryptographically verified Kyouka feature set:

1. **Part A — Retroactive Canonical Bundle Renamer (`src/bundle_renamer.py` + CLI in PR A; `Options` GUI Dialog in PR B):**
   - Idempotently normalizes legacy stripped `.unity3d` basenames (`storydata`, `lipsyncothers2`) to exact `PrincessRedirector` / CDN canonical names (`storydata_<rest>.unity3d`, `lipsyncothers_lipsync_<rest>.unity3d`) without modifying file bytes (SHA-256 unchanged).
   - Enforces Dry-Run Preview by default, cross-platform no-clobber collision safety, and a process-locked atomic multi-batch Undo journal (`.kyouka_bundle_rename_journal.json`) with SHA-256 verification on revert.
2. **Part B — Cryptographically Verified Anti-Double-Download Local Reuse (`src/local_bundle_reuse.py` + `src/dataminer.py` in PR A):**
   - During `DownloadMode.SKIP`, when a non-CDB `AssetBundle`'s canonical `item.path` does not exist yet, checks a lazy size-indexed local scan of `output_dir` (and optional extra read-only archive roots) and reuses a matching local file **ONLY** when **both** exact declared byte size (`size > 0`) **AND** manifest field-2 `content_md5` match.
   - Materializes the verified file at `item.path` via **atomic copy** (never mutating, moving, deleting, or hardlinking the legacy source file).
3. **Part C — Clearer UI Wording for `prefix_extracted_filenames` (`src/ui/download_right_panel.py` in PR A):**
   - Clarifies the checkbox label and tooltip so users unmistakably separate **extracted inner derivative prefixing (`<bundle_stem>__<inner>`)** from **raw `.unity3d` canonical CDN naming**.

### Locked Guardrails
- **Zero raw byte mutation:** Input SHA-256 == output SHA-256 across all renames, reverts, and local reuses; never repacks `.unity3d`.
- **Strict G-07 isolation:** `.cdb` and `.sig` files are never scanned, renamed, reverted, or adopted by either `bundle_renamer` or `local_bundle_reuse`.
- **Path & game-folder safety:** Every relative path is validated via `src/path_safety.py` (`resolve_output_path`, `validate_output_path_component`). Symlinks and Windows junctions (`is_symlink()` / `is_junction()`) are skipped/rejected, never followed. Refuse roots inside or matching game installations (`UnityPlayer.dll`, `GameAssembly.dll`, `princessconnectredive_data`, `priconner_data`, mirroring `src/atlas_utility.py`).
- **Strict G-09 & Zero-JP:** `src/bundle_renamer.py` and `src/local_bundle_reuse.py` are 100% stdlib-only (zero `tkinter`, `UnityPy`, `PIL`, `pystray`, `requests` imports). `src/ui/bundle_renamer_dialog.py` (PR B) imports zero of `gui`, `config`, `dataminer`, `bundle_renamer`, `PIL`, `pystray`, `UnityPy` (including `TYPE_CHECKING`). Zero raw Japanese characters in all new/touched `src/` and `tests/` files.
- **Backward compatibility:** Retain `rename_plugin_bundles.bat` untouched (do not break existing user scripts). Keep `--update-master-db --json` (`v1.0.144`), `--list-bundles --json` & `--manifest ... --json` (`v1.0.148`), and `--atlas-*` (`v1.0.149`–`v1.0.150`) 100% backward-compatible.

---

## 2. PR A — Source-Verified Technical Specification (`v1.0.152`)

### Files Strictly In Scope (PR A — Smart Agent Coding Pass)
1. `[NEW]` `src/bundle_renamer.py`
2. `[NEW]` `src/local_bundle_reuse.py`
3. `[MODIFY]` `src/dataminer.py`
4. `[MODIFY]` `src/cli.py`
5. `[MODIFY]` `priconne_asset_extractor.py`
6. `[MODIFY]` `src/ui/download_right_panel.py` (label + tooltip text only; zero logic/import changes)
7. `[MODIFY]` `src/asset_inventory.py` (verified local path updates for Apply and Revert only)

### Files Strictly Out of Scope (PR A)
- `src/gui.py`, `src/ui/*` (other than the 2 wording blocks in `src/ui/download_right_panel.py`), `src/atlas_utility.py`, `src/cli_json_reports.py`, `src/downloader.py`, `src/raw_cleanup.py`, `src/bundle_content_index.py`, `src/db_updater.py`, `src/cdb_*`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent**.

---

### 2.1 `[NEW]` `src/bundle_renamer.py` — Retroactive Renamer & Multi-Batch Undo Journal

#### Constants & Frozen Data Model
- `BUNDLE_RENAME_JOURNAL_FILENAME = ".kyouka_bundle_rename_journal.json"`
- `BUNDLE_RENAME_JOURNAL_SCHEMA_VERSION = 1`
- `BUNDLE_RENAME_JSON_SCHEMA_VERSION = 1`
- `VALID_RENAME_MODES = ("auto", "storydata", "lipsyncothers")`
- `MAX_RENAME_SCAN_ENTRIES = 100_000`
- `MAX_JOURNAL_BYTES = 16 * 1024 * 1024`
- `class BundleRenameCancelled(RuntimeError): ...`
- Frozen dataclasses:
  - `PlannedRename(source_rel: str, destination_rel: str, family: str, status: str, reason: str = "")`
    - `status`: `"rename"` | `"already_canonical"` | `"collision"` | `"skipped_unsafe"`
  - `RenamePlan(root: Path, mode: str, items: tuple[PlannedRename, ...], warnings: tuple[str, ...])`
    - `counts` property: `{"rename": ..., "already_canonical": ..., "collision": ..., "skipped_unsafe": ...}`
  - `RevertEntryPlan(source_rel: str, destination_rel: str, family: str, expected_size: int, expected_sha256: str, status: str, reason: str = "")`
    - `status`: `"revert"` | `"missing"` | `"collision"` | `"modified_skip"` | `"skipped_unsafe"`
  - `RevertPlan(root: Path, batch_id: str, journal_path: Path, items: tuple[RevertEntryPlan, ...], warnings: tuple[str, ...])`
  - `RenameExecutionRow(source_rel: str, destination_rel: str, family: str, status: str, size_bytes: int | None = None, sha256: str | None = None, reason: str = "")`
  - `RenameReport(command: str, dry_run: bool, outcome: str, root: Path, mode: str, batch_id: str | None, journal_path: Path | None, counts: dict[str, int], items: tuple[RenameExecutionRow, ...], warnings: tuple[str, ...], error: str | None = None)`
    - `to_json_dict(application_version: str) -> dict[str, Any]`

#### Canonicalization Rules (Exact Parity with `rename_plugin_bundles.bat` & `PrincessRedirector`)
Only regular, non-symlink `.unity3d` files (case-insensitive `.unity3d` suffix); skip `.cdb`, `.sig`, `.png`, `.json`, `.tmp`, `.part`, `.lock`, and hidden journal/index files:
1. **Root & safety validation:**
   - Reject empty path, non-existent/non-dir root, linked root (`_is_link(root)`), and any root matching or nested inside a game installation directory (`UnityPlayer.dll`, `GameAssembly.dll`, `princessconnectredive_data`, `priconner_data`).
2. **Scoped deterministic walk (`os.scandir`, `follow_symlinks=False`, sorted by relative POSIX path):**
   - `mode == "auto"`: scan `<root>/a/storydata` as `"storydata"` and `<root>/a/lipsyncothers` as `"lipsyncothers"`. If a subfolder is missing, append an informational warning (never crash if `<root>` is valid); if a subfolder is a symlink/junction, reject with `ValueError`.
   - `mode == "storydata"`: scan `<root>` recursively as `"storydata"`.
   - `mode == "lipsyncothers"`: scan `<root>` recursively as `"lipsyncothers"`.
   - Enforce `MAX_RENAME_SCAN_ENTRIES` and check `cancel_event` cooperatively.
3. **Strict idempotent filename mapping:**
   - `storydata`:
     - `name.casefold().startswith("storydata_")` → `status="already_canonical"`.
     - Else → `new_name = f"storydata_{name}"`.
   - `lipsyncothers`:
     - `name.casefold().startswith("lipsyncothers_")` → `status="already_canonical"`.
     - Else if `name.casefold().startswith("lipsync_")` → `new_name = f"lipsyncothers_{name}"`.
     - Else → `new_name = f"lipsyncothers_lipsync_{name}"`.
   - Validate `new_name` via `validate_output_path_component(new_name)` and `resolve_output_path(root, dest_rel)` (checking Windows 260-char path ceiling / length safety); if invalid → `status="skipped_unsafe"`.
4. **Collision detection (both on-disk AND intra-batch):**
   - Pre-index every existing sibling filename in each directory by `name.casefold()`.
   - If `new_name.casefold()` already exists in that directory → `status="collision"`.
   - If two distinct planned sources in the same directory map to the same `new_name.casefold()` (e.g., `love_1413.unity3d` and `lipsync_love_1413.unity3d` both mapping to `lipsyncothers_lipsync_love_1413.unity3d`!) → mark **BOTH** as `status="collision"` (`reason="Intra-batch destination collision"`) and touch neither!

#### Cross-Platform No-Clobber Rename Primitive (`_rename_no_clobber(src: Path, dst: Path)`)
- **Why not `os.replace` or bare POSIX `os.rename`?** On POSIX, `os.rename(src, dst)` silently overwrites an existing `dst`!
- **Verified cross-platform implementation:**
  - Verify `src.is_file()` and not `_is_link(src)`, verify `not dst.exists()` and not `_is_link(dst)` (and case-insensitive sibling absent on Windows).
  - On **Windows (`os.name == "nt"`):** call `os.rename(src, dst)` (raises `FileExistsError` atomically at OS level if `dst` appeared concurrently).
  - On **POSIX (`os.name != "nt"`):** call `os.link(src, dst)` (kernel-atomic `EEXIST` / `FileExistsError` if `dst` exists!) then `os.unlink(src)` (if `unlink` fails, best-effort `dst.unlink(missing_ok=True)` and re-raise). Only if `os.link` raises `OSError` with `errno in (errno.EPERM, errno.EXDEV, errno.ENOTSUP, errno.EOPNOTSUPP)` (e.g., FAT/exFAT mount), fall back to `if dst.exists(): raise FileExistsError(...)` + `os.rename(src, dst)`.

#### Process-Locked Atomic Multi-Batch Undo Journal
- **Journal path:** `<root>/.kyouka_bundle_rename_journal.json`, serialized via `process_file_lock(journal_path.with_name(f".{journal_path.name}.lock"))` and `staged_path(journal_path)` (reusing the exact proven primitives from `src/config.py` @ `cf4348af`!).
- **Schema (`schema_version: 1`):**
  ```json
  {
    "schema_version": 1,
    "batches": [
      {
        "batch_id": "20261228T050000Z_a1b2c3d4",
        "created_at_utc": "2026-12-28T05:00:00Z",
        "mode": "auto",
        "entries": [
          {
            "source_rel": "a/storydata/assetbundle/0000011.unity3d",
            "destination_rel": "a/storydata/assetbundle/storydata_0000011.unity3d",
            "family": "storydata",
            "size_bytes": 3096,
            "sha256": "..."
          }
        ]
      }
    ]
  }
  ```
- **Apply execution (`apply_bundle_renames(root, *, mode="auto", plan=None, cancel_event=None) -> RenameReport`):**
  - Streams `(size_bytes, sha256)` of each `status == "rename"` file **outside** the journal lock, executes `_rename_no_clobber(src, dst)`, and appends succeeded entries into `applied_entries`.
  - In `finally:`, if `applied_entries` is non-empty, acquires `process_file_lock` + `staged_path`, loads existing valid journal (if corrupt JSON, backs up `.corrupt.<ts>.bak` and starts fresh rather than losing newly performed renames!), appends the new batch, and atomically replaces the journal. Even on `BundleRenameCancelled` or mid-batch `OSError`, every rename that actually occurred is durably recorded for undo!
- **Revert execution (`plan_bundle_revert(root, *, batch_id=None, cancel_event=None) -> RevertPlan` & `revert_bundle_renames(root, *, batch_id=None, cancel_event=None) -> RenameReport`):**
  - Selects the requested `batch_id` or the latest batch (`batches[-1]`).
  - Validates every `source_rel` and `destination_rel` strictly through `resolve_output_path(root, ...)` (rejecting any tampered/traversal journal paths!).
  - Checks each entry in reverse order:
    - Destination missing → `missing`.
    - Destination symlink or unsafe path → `skipped_unsafe`.
    - `source` already exists → `collision`.
    - Size or SHA-256 differs from recorded `expected_size` / `expected_sha256` → `modified_skip` (refuses to revert a file whose bytes changed since rename!).
    - Clean match → `_rename_no_clobber(dst, src)` → `reverted`.
  - Remove a reverted entry only after any required inventory repair succeeds. Keep unresolved entries and pending repairs. Remove empty batches and delete the journal only when no work remains.
- **Inventory reconciliation in PR A**
  - Apply and Revert update only `bundles.local_path` in `AssetInventory` for proven moves. Preserve manifest identity, object metadata and the raw path in `BundleContentIndex`. A matching SHA-256 alone cannot identify which copy moved.
  - Use an existing inventory tied to the selected output tree. Skip this step if no database exists. Match the prior absolute path, measured size and SHA-256 before updating. Leave unrelated rows unchanged. Preview must never create, migrate or write an inventory.
  - If a move succeeds but its inventory update fails, report partial completion. Preserve the move and pending repair in the journal until reconciled, including for the last reversed entry. Retry the path update without repeating the move.
  - Chores should extend `tests/test_asset_inventory.py` with search after Apply and Revert, a second copy with identical bytes, an absent or locked database and recovery after a failed update. Verify existing metadata and unrelated paths remain intact.

---

### 2.2 `[NEW]` `src/local_bundle_reuse.py` + `[MODIFY]` `src/dataminer.py` — MD5-Verified Anti-Double-Download Reuse

#### Architecture & Zero-Overhead Steady State
- **Pure stdlib module `src/local_bundle_reuse.py`:**
  - `MAX_REUSE_SCAN_FILES = 100_000`
  - `MAX_REUSE_MD5_PROBES_PER_TARGET = 16`
  - `LocalBundleReuseIndex`:
    - Constructed with `(output_dir: Path, extra_roots: Sequence[Path] = (), cancel_event: threading.Event | None = None)`.
    - **Lazy initialization under an internal `threading.Lock()`:** Directory walk happens ONLY on the first `find_and_materialize(...)` call (and ONLY when at least one non-CDB `AssetBundle` target is missing at its canonical `item.path` under `DownloadMode.SKIP`!). If all canonical files already exist, **0 filesystem walk** occurs!
    - **Size-first indexing (zero upfront MD5 hashing):** Walks `output_dir` (then read-only `extra_roots`) using `os.scandir(..., follow_symlinks=False)` capped at `MAX_REUSE_SCAN_FILES`, skipping symlinks/junctions, `.part`, `.tmp`, `.lock`, `.cdb`, `.sig`, and files with `size <= 0`. Stores `by_size: dict[int, list[Path]]` (with non-`.unity3d` excluded when looking for AssetBundles).
    - **Candidate prioritization:** When looking up `(dest_path, expected_size, expected_md5)`:
      1. Validate `expected_size > 0` and valid 32-hex lowercase `expected_md5` (if either is missing/invalid, return `None` immediately — **never** reuse without both size + MD5!).
      2. Fetch `by_size.get(expected_size, ())`, filtering out `dest_path` itself (case-insensitive normalized compare) and any path that is a symlink/junction.
      3. Rank candidates deterministically:
         - Priority 0: same parent directory as `dest_path` with a known legacy stripped stem (e.g., `dest.name == "storydata_0000011.unity3d"` → `0000011.unity3d`; `dest.name == "lipsyncothers_lipsync_love_1413.unity3d"` → `lipsync_love_1413.unity3d` or `love_1413.unity3d`).
         - Priority 1: same parent directory as `dest_path`.
         - Priority 2: same filename elsewhere under `output_dir` / `extra_roots`.
         - Priority 3: remaining same-size `.unity3d` files under `output_dir` / `extra_roots`.
      4. Probe at most `MAX_REUSE_MD5_PROBES_PER_TARGET` (`16`) candidates, caching `(norm_path, size, mtime_ns) -> md5_hex` in memory under lock (checking `cancel_event` between chunks/probes).
      5. On first exact `(size, md5)` match:
         - Materialize via **atomic copy**: create unique sibling via `staged_path(dest_path)` (inside `dest_path.parent`, creating parent dirs first), stream-copy in 1 MiB chunks while computing MD5 of the copied bytes, verify `copied_bytes == expected_size` and `copied_md5 == expected_md5` (protecting against concurrent modification of the source during copy!), `fsync`, and promote to `dest_path` via `_rename_no_clobber` (if `dest_path` already appeared concurrently with valid bytes, clean up temp and return cleanly!).
         - Source file is **never modified, moved, hardlinked, or deleted** (safe for external tools and preserves `st_nlink == 1` for `RawCleanup`!).
         - Return `LocalReuseHit(source_path: Path, destination_path: Path, size_bytes: int, md5: str)`.

#### Exact Wiring in `src/dataminer.py` (`_run_pipeline` @ `939f8ca4`)
- Inside `_run_pipeline()`, instantiate `reuse_index = LocalBundleReuseIndex(output_dir, cancel_event=effective_cancel_event)` ONLY when `settings.mode == DownloadMode.SKIP` (else `None`).
- Inside `_download_item(kind, item)`:
  - **Strict guard:** Before calling `item.download(...)`, run local reuse ONLY when:
    - `reuse_index is not None`
    - `item_mode == DownloadMode.SKIP`
    - `kind == "asset_bundle"` (explicitly excludes `cdb`, `sound`, `movie` where manifest MD5 is absent or G-07 applies!)
    - `not Path(item.path).exists()`
    - `item.size > 0` and valid 32-hex `getattr(item, "content_md5", "")`
  - If `reuse_index.try_reuse_into(Path(item.path), expected_size=item.size, expected_md5=item.content_md5)` returns a `LocalReuseHit`:
    - Log concisely via `_emit_log(callbacks, "info", f"[REUSE] Reused verified local bundle ({src_rel}) -> {dst_rel} (size + MD5 matched)")`.
    - Record `download_meta[id(item)] = (item_mode, None)` if `sync_recorder is not None`.
    - **Return `(kind, item, "skipped", "")`!**
  - **Why returning `"skipped"` is exact across all 4 subsystems (verified against `939f8ca4` & `cf4348af`):**
    1. `DatamineSummary.skipped += 1`, `downloaded` unchanged (zero false network downloads).
    2. `TransferTelemetryMailbox.active_http_count` stays `0` (Connection Signal stays idle).
    3. `RawCleanup` only marks `status == "downloaded"` for removal, so reused files are never unexpectedly unlinked.
    4. `v1.0.148` `--manifest ... --json`: `_download_integrity_outcome("skipped", DownloadMode.SKIP, expected_size, content_md5, None, pool_token)` automatically produces `download_status="reused_cache"`, `integrity_checks=IntegrityCheckReport(size_checked=True, md5_checked=True, passed=True)`, and `bundle_path=<rel_posix>` — **zero schema change needed**!
  - If `DownloadMode.REDOWNLOAD` or `DownloadMode.SKIP_ANY` → `reuse_index` is `None` → completely bypassed!

---

### 2.3 Part C — Exact `prefix_extracted_filenames` UI Clarification (`src/ui/download_right_panel.py`)

Verified directly in `997610ef` (`src/ui/download_right_panel.py:956-981`):
- **Current label:** `"Prefix extracted filenames with bundle/folder name"`
- **Updated label:** `"Prefix extracted inner files with bundle name (derivatives only)"`
- **Updated tooltip:**
  ```text
  Applies ONLY to extracted derivative files (.png, .webp, .json, .txt, .skel, .wav, .mp4),
  prepending <bundle_stem>__ to avoid filename collisions when flattening or organizing outputs.
  Does NOT rename raw .unity3d, .awb, or .usm files, which always keep their canonical CDN manifest names
  (for example storydata_*.unity3d and lipsyncothers_lipsync_*.unity3d).
  ```
- Preserves widget/variable names (`quick_prefix_filenames_var`, `quick_prefix_filenames_check`), auto-suggest on Flatten toggle, and zero new imports.

---

### 2.4 Headless CLI & Launcher Integration (`src/cli.py`, `priconne_asset_extractor.py`)

Follows the exact `M-08A` standalone dispatch pattern (`src/cli.py::_run_atlas` @ `37409a04`):
- **New argument group (`Canonical bundle name utility`):**
  - Mutually exclusive actions:
    - `--normalize-bundle-names DIR` — preview (default) or `--apply` legacy `.unity3d` renames to canonical plugin-ready names.
    - `--revert-bundle-names DIR` — preview (default) or `--apply` exact undo from `.kyouka_bundle_rename_journal.json`.
  - Options:
    - `--bundle-family {auto,storydata,lipsyncothers}` (default `"auto"`; valid ONLY with `--normalize-bundle-names`).
    - `--batch-id ID` (valid ONLY with `--revert-bundle-names`).
    - `--apply` (action=`"store_true"`; executes renames/reverts; omitted = safe read-only Dry-Run Preview).
    - Reuses `--json` (update `--json` help text cleanly).
- **Strict validation (exit `2` on stderr):**
  - Reject mixing with any other operation (`--atlas-*`, `--update-master-db`, `--list-bundles`, `--manifest`, `--gui`, `--cli`, `--retry-failed`, `--explain`, `--validate-sample`, `--inspect-cdb`, `--export-*`, `--resolve-alias`, `--app-version`, downloader switches) or repeated/orphan flags (`--bundle-family`, `--batch-id`, `--apply`).
  - Dispatch BEFORE `RuntimeSettings.load()` or interactive prompt (zero network, zero `kyouka_config.json` writes, zero `UnityPy`/`PIL`/`tkinter` imports).
- **Exit codes & JSON purity:**
  - `0` (`ok` — dry-run preview or clean apply/revert), `1` (`partial` / `error`), `2` (argparse error), `130` (`cancelled`).
  - Single UTF-8 JSON line on `stdout` when `--json` is passed; human diagnostics on `stderr`.
- **Launcher (`priconne_asset_extractor.py`):**
  - Add `--normalize-bundle-names`, `--revert-bundle-names`, `--bundle-family`, `--batch-id`, `--apply` to `has_headless_op` (handling `--flag=value` syntax) and add clean JSON error fallback in `_ensure_requests()` when `--json` is present.

---

## 3. PR B — Source-Verified Technical Specification (`v1.0.153`, After PR A Merges)

### Files Strictly In Scope (PR B — Smart Agent Coding Pass)
1. `[NEW]` `src/ui/bundle_renamer_dialog.py`
2. `[MODIFY]` `src/gui.py`

### 3.1 `Options` Menu Placement (Zero Index Breakage!)
Verified in `src/gui.py` (`64c34b3d`) and `tests/test_preset_capabilities_and_ui.py:1103-1105`:
- Existing `options_menu` indices `0`, `1`, `3` are asserted directly by tests (`Edit User Aliases`, `Open Alias Folder...`, `Reload Aliases`).
- Place `"Normalize Existing Bundle Names (Plugin-Ready)..."` **after** `Reload Aliases` (after a separator, before `Open Output Folder...` and `Exit Kyouka`) so indices `0`, `1`, `3` remain 100% untouched!
- Add `"Normalize Existing Bundle Names (Plugin-Ready)..."` to `_busy_locked_options_entries` in `src/gui.py` (G-12 busy lock) plus `if getattr(self, "_busy", False): return` guard in `_open_bundle_renamer_dialog()`.

### 3.2 `[NEW]` `src/ui/bundle_renamer_dialog.py` (`BundleRenamerDialog`)
- Strict G-09 isolation (only stdlib, `tkinter`/`ttk`, `.palette`, `.scroll_helper`; zero `gui`, `config`, `dataminer`, `bundle_renamer`, `PIL`, `pystray`, `UnityPy`, or `TYPE_CHECKING`).
- Frozen request snapshots: `BundleRenameDialogRequest(root_dir: str, mode: str, apply: bool)` and `BundleRevertDialogRequest(root_dir: str, apply: bool)`.
- **Safety UX:**
  - Root directory entry (defaulting to `output_dir`) + `[Browse...]`, Mode combobox (`Auto (a/storydata + a/lipsyncothers)`, `Force storydata`, `Force lipsyncothers`).
  - **`Preview Renames (Dry-Run)`** runs dry-run scan; **`Apply Renames`** starts `disabled` and enables ONLY when the latest preview succeeded with `rename > 0` for the exact current `(root_dir, mode)` — editing the path or changing the mode immediately invalidates the preview and re-disables `Apply`!
  - **`Preview Revert`** / **`Revert Last Batch`** follows the exact same Preview-before-Apply lock so users always see which files will revert before mutating disk!
  - Bounded 5-column `ttk.Treeview` (`Current`, `Target`, `Family`, `Status`, `Notes`) with 200-row batched rendering (`after(1, ...)`), status filter, and pinned bottom action bar fitting cleanly within `980x680` @ `tk scaling 2.0`.
  - Complete idempotent `dispose()` + `<Destroy>` releasing all `_trace_bindings` (`master=self.win`), pending `after` IDs, and `<Escape>` close (no-op dispatch).
- **`src/gui.py` wiring:** Dispatches preview/apply/revert lazily via `_run_in_background(..., show_log=False, pipeline_mode=False)` with `RunCancellation`, catching `BundleRenameCancelled` cleanly without error popups and logging concise summaries.

---

## 4. Verification & Autonomous Release Contract (Both PRs)

- **Stage 1 — Smart Agent (Tier 4, Coding Pass Only — Stop Strictly Before Tests):**
  - **PR A:** Create isolated worktree `D:\Kyouka-renamer-a` on branch `feat/canonical-bundle-renamer-and-reuse` from `origin/main` @ `b675ad00` (`v1.0.151`). Implement Section 2 cleanly, run ONLY `py -3.12 -m py_compile` on touched/new source files (zero test authoring/execution, zero Ruff/commit/push), and publish handoff report `Kyouka-Asset-Explorer-Beta/Reports/2026-12-28-bundle-renamer-pr-a-implementation-report.md` on `main` of `D:\A` ending with `[HANDOFF: READY FOR TESTING & CHORES]`.
  - **PR B (after PR A merges):** Create isolated worktree `D:\Kyouka-renamer-b` from merged `origin/main`, implement Section 3 (`src/ui/bundle_renamer_dialog.py` + `src/gui.py`), stop after `py_compile`, and hand off to Chores.
- **Stage 2 — Chores / Tester Agent (Tier 3 — FULL GREEN AUTONOMY):**
  - **PR A:** Author focused zero-network, zero-JP tests (`tests/test_bundle_renamer.py`, `tests/test_local_bundle_reuse.py`), run focused suites + `test_cli_bundle_json` + `test_pipelined_dataminer` + `test_wave1_skel_and_flatten` + `test_preset_capabilities_and_ui` + `test_gui_localization`, CLI smoke (dry-run + apply + revert + JSON + import isolation), Ruff (`0` added), G-09 AST (`0`), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), sync version/owning docs (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DOWNLOAD_PIPELINE.md`, `docs/ledger/ARCHITECTURE.md`), then **autonomously commit, push, open PR, wait for Windows + Ubuntu + publish CI ALL GREEN, and squash-merge to `main`** (fallback to Lead only if `gh` lacks auth).
  - **PR B:** Author `tests/test_bundle_renamer_dialog.py`, update `tests/test_completion_popup_and_tray.py` subprocess import isolation, run native Windows Tk smoke at `980x680` @ `tk scaling 2.0`, verify all gates, sync version/docs, and **autonomously commit, push, open PR, wait for CI ALL GREEN, and squash-merge to `main`**.
