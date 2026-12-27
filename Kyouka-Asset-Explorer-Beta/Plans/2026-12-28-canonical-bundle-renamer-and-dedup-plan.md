# Kyouka Implementation Plan (Rev 1 — Detailed Lead Draft for Smart Agent Critique) — Canonical Bundle Renamer, MD5-Verified Anti-Double-Download Reuse & Derivative-Prefix UI Clarity (`Wishlist 2026-12-22`)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer — Critique, Refine & Develop) → Chores / Tester Agent (Test Authoring, Verification, Sync, Commit, Push, PR & Autonomous Squash-Merge when All Green)
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `f423619fe8f9991e23f5ee60c198223f91878c52` (`v1.0.150`, post `M-08B` PR `#206`; recalculate patch from live `origin/main` after Draft PR `#204` CI cleanup merges)
- **Source Wishlist & Reference Files:**
  - Durable Wishlist Spec: `docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md` (`5f1eed06`)
  - Existing Batch Workaround: `rename_plugin_bundles.bat` (`632f3d6d`)
  - Permanent Tracker: Issue `#170` (`#issuecomment-8069859191`, `#issuecomment-8127866259`)
- **Status:** **Rev 1 — Detailed Lead Draft Open for Smart Agent Critique & Refinement** — Smart Agent is invited to audit every seam against live `v1.0.150` source, push back on any flaw or over-engineering, and finalize Rev 2 before coding.

---

## 1. Objective & Product Boundaries

Graduate the owner's `Wishlist 2026-12-22` (`docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md`) from the temporary Windows-only `rename_plugin_bundles.bat` workaround into a cross-platform, cryptographically safe Kyouka capability with three coordinated deliverables:

1. **Part A — Retroactive Canonical Bundle Renamer (Dry-Run Preview + Structured Undo Journal):**
   - Clean-room Python backend (`src/bundle_renamer.py`), headless CLI (`--normalize-bundle-names` / `--revert-bundle-names`), and an opt-in GUI dialog launched from the top `Options` menu (`Normalize Existing Bundle Names (Plugin-Ready)...`).
   - Normalizes legacy stripped `.unity3d` basenames (starting with `storydata` and `lipsyncothers2`) into exact `PrincessRedirector` / CDN canonical names (`storydata_<rest>.unity3d`, `lipsyncothers_lipsync_<rest>.unity3d`) without modifying a single file byte, with mandatory Dry-Run Preview, zero-overwrite collision protection, and structured Undo/Revert support.
2. **Part B — Cryptographically Verified Anti-Double-Download Local Reuse:**
   - When `DownloadMode.SKIP` runs and the canonical destination path (`item.path`) is absent, prevents re-downloading an identical raw `.unity3d` bundle that already exists locally under a legacy stripped name or another subfolder inside `output_dir` (or an optional configured local archive root).
   - **Zero false cache hits:** Reuses a local file **ONLY** when **both** exact declared byte size (`size > 0`) **AND** manifest field-2 `content_md5` match the live manifest target. Never trusts filename alone, never modifies raw bytes, and never silently moves/deletes files outside `output_dir`.
3. **Part C — Clearer UI Wording for `prefix_extracted_filenames`:**
   - Clarifies the label and tooltip of `prefix_extracted_filenames` in `src/ui/download_right_panel.py` (and `src/ui/settings_tab.py` if exposed there) so users immediately distinguish **inner extracted derivative prefixing (`<bundle>__<inner_file>`)** from **raw `.unity3d` canonical CDN naming**.

### Non-Negotiable Safety & Product Guardrails
- **Read-only on raw bytes:** Renaming/reusing never alters raw bundle bytes (input SHA-256 == output SHA-256), never repacks `.unity3d`, never touches `.cdb`/`.cdb.sig` (strict G-07 exclusion — `.cdb` and `.sig` files are never renamed or adopted by the bundle renamer!), and never writes inside game installation directories (`UnityPlayer.dll`, `GameAssembly.dll`, `princessconnectredive_data`, `priconner_data`).
- **Symlink & path containment:** Every scanned/target path passes `src/path_safety.py` checks; symlinks and Windows directory junctions are skipped/rejected, never followed.
- **No silent overwrites:** If the canonical destination already exists (including case-insensitive Windows collisions), report `collision` and skip without touching either file.
- **Strict G-09 & Zero-JP:** Any new GUI dialog (`src/ui/bundle_renamer_dialog.py`) imports zero of `src.gui`, `src.config`, `src.dataminer`, `src.bundle_renamer`, `PIL`, `pystray`, or `UnityPy`. Zero raw Japanese characters in all new/touched `src/` and `tests/` files.
- **Zero regressions on existing contracts:** Keep `v1.0.148` `--list-bundles --json` (read-only), `--manifest ... --json` (`download_status`, `integrity_checks`, `bundle_path`), `v1.0.144` `--update-master-db --json`, `v1.0.149`–`v1.0.150` Atlas Utility, and `rename_plugin_bundles.bat` (retain as legacy script or deprecate gently — do not silently break users calling it).

---

## 2. Detailed Technical Design

### 2.1 Part A — `[NEW]` `src/bundle_renamer.py` (Pure Stdlib Headless Backend)

#### Data Model (Frozen Dataclasses)
- `RenameMode`: `"auto"` | `"storydata"` | `"lipsyncothers"`
- `PlannedRename(source: Path, destination: Path, family: str, status: str, reason: str = "")`
  - `status`: `"rename"` | `"already_canonical"` | `"collision"` | `"skipped_unsafe"`
- `RenamePlan(root: Path, mode: str, items: tuple[PlannedRename, ...], warnings: tuple[str, ...])`
  - Properties / counts: `planned_count`, `already_canonical_count`, `collision_count`, `skipped_unsafe_count`, `to_dict()`.
- `RenameExecutionItem(source: Path, destination: Path, family: str, status: str, size_bytes: int | None = None, sha256: str | None = None, error: str | None = None)`
- `RenameReport(operation: str, root: Path, mode: str, journal_path: Path | None, items: tuple[RenameExecutionItem, ...], counts: dict[str, int], warnings: tuple[str, ...], cancelled: bool = False)`

#### Exact Canonicalization Rules (Parity with `rename_plugin_bundles.bat` & `PrincessRedirector`)
Only regular `.unity3d` files (case-insensitive `.unity3d` suffix; skip `.cdb`, `.sig`, `.png`, `.json`, symlinks/junctions):
1. **Family detection:**
   - `mode == "auto"`: scan `<root>/a/storydata` recursively as `storydata` and `<root>/a/lipsyncothers` recursively as `lipsyncothers` (skip missing subfolder with info note, never error if at least root exists).
   - `mode == "storydata"`: scan `<root>` recursively as `storydata`.
   - `mode == "lipsyncothers"`: scan `<root>` recursively as `lipsyncothers`.
2. **Name transform (strictly idempotent):**
   - `storydata`:
     - If `name.casefold().startswith("storydata_")`: `already_canonical`.
     - Else: `f"storydata_{name}"`.
   - `lipsyncothers`:
     - If `name.casefold().startswith("lipsyncothers_")`: `already_canonical`.
     - Else if `name.casefold().startswith("lipsync_")`: `f"lipsyncothers_{name}"`.
     - Else: `f"lipsyncothers_lipsync_{name}"`.
3. **Bounds & preflight guards:**
   - Reject game installation roots (`UnityPlayer.dll`, `GameAssembly.dll`, `princessconnectredive_data`, `priconner_data`) and linked roots.
   - Cap scanned entries (e.g., `MAX_RENAME_SCAN_ENTRIES = 100_000`) and check `cancel_event: threading.Event | None` cooperatively.
   - Detect both on-disk destination collisions (`dest.exists()`) AND intra-batch target collisions (two legacy files in the same dir normalizing to the same case-folded destination — mark both `collision`, touch neither!).

#### Atomic Execution & Structured Undo Journal
- **Journal location:** `<root>/.kyouka_bundle_rename_journal.json` (`schema_version: 1`).
- **Execution (`apply_bundle_renames(plan, *, cancel_event=None) -> RenameReport`):**
  - Re-validates each `status == "rename"` entry right before rename (`source.is_file()`, not symlink, `not destination.exists()`, case-insensitive check).
  - Computes `(size_bytes, sha256)` of `source` before `os.rename(source, destination)` (never `os.replace` — must fail if destination appeared concurrently! On Windows `os.rename` raises `FileExistsError` if target exists; on POSIX guard with `os.link` + `os.unlink` or `not destination.exists()` precheck — Smart Agent to confirm cleanest cross-platform no-clobber primitive).
  - Appends the batch record (newest batch appended to `batches: [...]` so multiple runs never overwrite earlier undo history!) and writes `.kyouka_bundle_rename_journal.json` atomically (`mkstemp` + `fsync` + `os.replace`) in `finally:` so even partial/cancelled runs record every rename that actually occurred!
- **Exact Revert (`plan_bundle_revert(root)` & `revert_bundle_renames(root, *, batch_id=None, cancel_event=None) -> RenameReport`):**
  - Reads latest batch (or specified `batch_id`) from `.kyouka_bundle_rename_journal.json`.
  - Previews every `destination -> source` reverse rename (verifying `destination` exists, is not a symlink, optional SHA-256 matches recorded `sha256` — if bytes changed since rename, flag as `modified_skip` instead of clobbering, and verify `source` does not already exist).
  - Reverts cleanly in reverse order; removes the reverted batch from the journal (or deletes the journal file when zero batches remain) ONLY if every entry in that batch reverted with 0 errors/conflicts/missing/modified skips; otherwise retains only the un-reverted entries in the journal!
- **Inventory / Content-Index Reconciliation:**
  - Check whether `AssetInventory` (`local_path` column) or `BundleContentIndex` stores local paths under `root`. Since both key primarily on `(truth_version, manifest_name, raw_path)` and verify local SHA-256, verify whether updating stale `local_path` entries (if an inventory DB exists in `root`) is needed or if re-reading canonical paths already resolves seamlessly — Smart Agent to verify against live `src/asset_inventory.py` and `src/bundle_content_index.py`!

---

### 2.2 Part B — MD5-Verified Anti-Double-Download Local Reuse (`src/local_bundle_reuse.py` + `src/dataminer.py`)

#### Problem & Exact Contract
When `DownloadMode.SKIP` runs for a CDN target `item` (with `item.path`, `item.size > 0`, and valid 32-hex manifest field-2 `content_md5`):
1. If `item.path` already exists and passes normal `SKIP` validation → existing path unchanged (zero overhead!).
2. If `item.path` does **NOT** exist yet AND `item` is a non-CDB `AssetBundle` (or general `AbstractManifestFile` with valid `size > 0` and 32-hex `content_md5`; keep `CdbFile` strictly excluded per G-07 unless already handled by `DatabaseUpdater._find_verified_local_cdb()`):
   - Query a bounded, lazy **Local Bundle Reuse Index** built over `output_dir` (and optional read-only extra archive dirs if configured/passed):
     - **Fast index build (zero upfront hashing!):** Walk `output_dir` once per pipeline run (capped at e.g. `100_000` files, skipping symlinks/junctions, `.part` temp files, and `.cdb`/`.sig`), indexing regular files by **`size_bytes -> list[Path]`** (prioritizing legacy-name candidates in the same parent directory first, e.g., `0000011.unity3d` when looking for `storydata_0000011.unity3d`, or `lipsync_love_1413.unity3d` / `love_1413.unity3d` when looking for `lipsyncothers_lipsync_love_1413.unity3d`).
     - **Lazy cryptographic verification:** Only when a missing download target has matching `size_bytes` candidate(s) in the index, compute streaming MD5 on candidate file(s) (caching `(path, size, mtime_ns) -> md5` in memory for the run, capping candidate MD5 probes per target e.g. `<= 16` to avoid degenerate pathological hash storms).
     - **Strict match rule:** Reuse ONLY when `candidate.size == expected_size` **AND** `candidate.md5 == expected_md5.lower()`.
     - **Safe materialization at canonical `item.path`:**
       - Copy (or atomic `mkstemp` + copy + `fsync` + verify MD5 + `os.replace` to `item.path`; optional hardlink optimization on same volume only if safe, or pure copy so editing/deleting one never surprises the other — Smart Agent to evaluate copy vs. hardlink vs. opt-in move within `output_dir`!).
       - **Never delete or move** the source file automatically (especially outside `output_dir`); log clearly `[REUSE] Reused verified local bundle (<src_rel>) -> <dest_rel> (size + MD5 matched)`.
     - **Telemetry & `v1.0.148` JSON parity:**
       - Count cleanly as `reused_cache` (`download_status="reused_cache"`, `integrity_checks(size_checked=True, md5_checked=True, passed=True)`) in `--manifest ... --json` and as skipped/reused in `DatamineSummary` / `PipelineTelemetryState` (zero double-counting in `downloaded` vs `skipped`).
       - Preserve `DownloadMode.REDOWNLOAD` (always fetches fresh from CDN, bypasses local reuse!) and `DownloadMode.SKIP_ANY` (never uses cross-path reuse without MD5 verification!).

---

### 2.3 Part C — Clearer UI Wording for `prefix_extracted_filenames`
- Inspect `src/ui/download_right_panel.py` (and `src/ui/settings_tab.py` if present) for the exact checkbox text and tooltip of `prefix_extracted_filenames`.
- Update the visible wording/tooltip so users unmistakably understand:
  - This toggle prefixes **extracted inner files** (e.g. `<bundle>__<inner>.png`) to avoid filename collisions when flattening extracted output.
  - Raw `.unity3d` bundles always keep their **canonical CDN manifest names** (e.g. `storydata_*.unity3d`, `lipsyncothers_lipsync_*.unity3d`) regardless of this toggle.
- Check `tests/test_gui_localization.py` / `tests/test_download_tab.py` / `tests/test_preset_capabilities_and_ui.py` for any literal label assertions that need matching updates.

### 2.4 CLI & GUI Integration
- **CLI (`src/cli.py` + `priconne_asset_extractor.py`):**
  - `--normalize-bundle-names DIR` (`--bundle-family {auto,storydata,lipsyncothers}`, `--apply` — default is safe **Dry-Run Preview**!, `--json`)
  - `--revert-bundle-names DIR` (`--apply` — default is safe **Dry-Run Preview**!, `--json`)
  - Dispatched before settings load / GUI launch, zero network, zero `kyouka_config.json` writes, zero `UnityPy`/`PIL`/`tkinter` imports.
- **GUI (`src/ui/bundle_renamer_dialog.py` + `src/gui.py`):**
  - Add `Normalize Existing Bundle Names (Plugin-Ready)...` to `Options` menu in `src/gui.py` (busy-locked under G-12 alongside `Edit User Aliases` and `Reload Aliases`, plus defensive `_busy` guard).
  - Modal/transient `Toplevel` dialog (`src/ui/bundle_renamer_dialog.py`, strict G-09 isolation, `dispose()` + `<Destroy>` trace teardown, fits `980x680` @ `tk scaling 2.0`):
    - Target folder picker (defaults to `settings.resolve_output_dir()`), Mode selector (`Auto (a/storydata + a/lipsyncothers)`, `Force storydata`, `Force lipsyncothers`), **`Preview Renames (Dry-Run)`**, **`Apply Renames`** (enabled ONLY after a fresh non-empty Preview for the current path+mode!), and **`Preview / Revert Last Batch`** (when journal exists).
    - Bounded `Treeview` showing `Current Name`, `Canonical Name`, `Folder`, `Status` (`rename` / `already_canonical` / `collision`).
    - Runs both preview and apply/revert via `_run_in_background(..., show_log=False, pipeline_mode=False)` with `RunCancellation`.

---

## 3. Open Questions & Design Seams for Smart Agent Critique

Smart Agent should audit live `v1.0.150` source (`src/dataminer.py`, `src/downloader.py`, `src/files/*`, `src/abc/abstract_manifest_file.py`, `src/asset_inventory.py`, `src/bundle_content_index.py`, `src/ui/download_right_panel.py`, `src/gui.py`, `src/cli.py`) and push back or refine these 5 seams:

1. **Delivery sizing (1 PR vs. 2 PRs):** Recommend whether to ship in **2 clean sequential PRs** — **PR A** (Renamer backend + CLI + MD5-verified Anti-Double-Download Reuse + `prefix_extracted_filenames` UI wording) and **PR B** (`Options` menu Renamer GUI dialog + Tk tests) — mirroring the smooth M-08A / M-08B split, or 1 combined PR if small enough.
2. **Materializing a reused local bundle in Part B:** Within `output_dir`, when an exact `(size, MD5)` match is found at a different path/legacy name, should Kyouka **copy** atomically to the canonical path (preserving the legacy file untouched — safest against external tools expecting the old path), **hardlink** on the same filesystem (zero extra disk space, falls back to copy across volumes), or offer an opt-in move? Give an honest recommendation on Windows + POSIX safety.
3. **No-clobber rename primitive on Windows & POSIX:** Verify the cleanest cross-platform no-clobber rename in `src/bundle_renamer.py` (since `os.rename` overwrites existing destinations on POSIX while raising `FileExistsError` on Windows!). Using `os.link(src, dst)` + `os.unlink(src)` on POSIX (with fallback check) or checking `O_CREAT|O_EXCL` semantics prevents race overwrites cleanly.
4. **Inventory / Content-Index reconciliation after rename:** Inspect `src/asset_inventory.py` and `src/bundle_content_index.py` to determine whether `local_path` needs explicit updating after a rename/revert or if Kyouka already resolves by canonical `raw_path` + `local_sha256`.
5. **Exact `prefix_extracted_filenames` UI locations & test assertions:** Audit every occurrence of `prefix_extracted_filenames` across `src/ui/*`, `src/gui.py`, and `tests/*` so the label/tooltip clarification stays crisp and doesn't break unrelated wording guards.

---

## 4. Verification & Autonomous Release Contract

- **Stage 1 — Smart Agent (Tier 4):**
  - `/plan` pass first: audit this Rev 1 draft against live `v1.0.150` (`f423619f`), critique/refine into Rev 2 in `ImaterialC/A`.
  - Coding pass (after plan confirmation): implement source files ONLY in an isolated worktree, stop strictly at `py -3.12 -m py_compile` (zero test authoring/execution, zero Ruff/commit/push), and publish handoff report to `ImaterialC/A`.
- **Stage 2 — Chores / Tester Agent (Tier 3 — FULL GREEN AUTONOMY):**
  - Authors focused regression tests, runs native Windows smoke checks, Ruff (`0` added findings), G-09 AST (`0` violations), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), recalculates next patch version from live `origin/main` and syncs owning docs, then **autonomously commits, pushes, opens PR, waits for Windows + Ubuntu + publish CI ALL GREEN, and squash-merges to `main`** (falling back to Lead Web AI only if local `gh` is unauthenticated).
