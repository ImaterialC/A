# Implementation Plan: Option B CLI-First Redesign — Recursive `RedirectedResources/` & Zero-Friction UX

- **Date:** 2026-12-22
- **Target Repo / Baseline:** `ImaterialC/Misora-Editor` `main@3922b784082ec11037dc8e9fa183c5d8ee0b0d66`
- **Reference Translation Repo:** `ImaterialC/PriconneRe-TL` `master@3c2ead543d4f030c90f4576936877cbac101e1cd`
- **Reference Redirector Spec:** `PrincessRedirector 2.0.0` (`FolderPriorityOrder = ., Manual, Global, *, Auto`)
- **Reference Ergonomic CLI:** `ImaterialC/Leave-it-to-Mimi` `main@62b33dc5135a29876789a653679554215f7bcf72`
- **Canonical Plan Path (`ImaterialC/A`):** `Misora/Plans/2026-12-22_OPTION_B_CLI_Subfolder_And_UX_Plan.md`
- **Status:** `PROPOSED — AWAITING USER FEEDBACK & APPROVAL`

---

## Goal Description

Redesign and fix Option B CLI-first (`story.bat` and `core/story_workflow.py`) so it works cleanly out of the box against the updated `PrincessRedirector 2.0.0` recursive `RedirectedResources/` layout and delivers zero-friction usability comparable to Mimi before revisiting any GUI polish.

### Verified Failure Modes in Current `main@3922b784`

Direct inspection of `D:\Misora-Editor`, `C:\[Gacha]\PriconneRe-TL@3c2ead54`, and `D:\CDN` confirms four root defects:

1. **Hard crash on missing `!!Index.md` & flat-only scanning:**
   - `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\RedirectedResources\` now contains **0** top-level files, **0** `!!Index.md`, **2,492** files under `Legacy_Global/` (`2,367` seven-digit `storydata_<ID>.unity3d` + `125` `storydata_movie_*.unity3d`), and **4** files under `Manual/KururuX/` (`1419001`–`1419004`).
   - Current `scan()` and `_eligible_reason()` call `_read(resources / "!!Index.md")` (immediate `FileNotFoundError`), parse flat paths from `.gitignore` `##CR ignore` (`_global_ids()`), and only inspect top-level `resources.iterdir()` (finding `0` installed stories).
2. **Unsafe flat install target under `PrincessRedirector 2.0.0`:**
   - Current `_install_episode()` writes directly to `RedirectedResources/storydata_<ID>.unity3d` (flat root `.`), which holds **Rank 0 (highest priority)** in `PrincessRedirector 2.0.0` (`., Manual, Global, *, Auto`). Installing automated translations at `.` would silently override `Manual/` and `Global/`!
3. **High-friction CLI invocation:**
   - `main()` never reads `misora_config.json` (which is already `.gitignore`d and already contains `bepinex_project_folder`, `project_folder`, `recent_files`, and `"story_workflow"`). Running `story.bat` with no args exits `2` (`--cdn-root` and `--translation-root` required), has no default `work_dir`, lacks `chcp 65001` / `PYTHONUTF8=1`, and dumps 9,541 raw TSV lines on plain `scan`.
4. **Duplicated CLI vs. programmatic orchestration:**
   - `core/story_workflow.py` maintains two parallel execution paths (`_run_episodes`/`_send`/`_install` for CLI vs. `send_stories`/`install_stories` for GUI/API), doubling maintenance surface and risking drift.

---

## User Review Required

> [!IMPORTANT]
> **1. Misora Install Subfolder: `Auto/Misora/` (Recommended)**
> Installing rebuilt bundles to `RedirectedResources/Auto/Misora/storydata_<ID>.unity3d` (configurable via `output_subdir`, default `"Auto/Misora"`) guarantees that `PrincessRedirector 2.0.0` places Misora output in **Rank 4 (`Auto`)** — strictly below `.`, `Manual/**`, `Global/**`, and `*` (including `Legacy_Global/`). It also mirrors `Manual/KururuX/` (`<Tier>/<AuthorOrTool>/`) and makes origin self-describing without `!!Index.md`.
>
> *Alternative:* `Auto/` (flat inside `Auto`, simpler path, but loses tool attribution if another automated pipeline ever writes into `Auto/`). **Do not use** top-level `Misora/` (Rank 3 `*`, which could tie with custom folders) or flat `.` (Rank 0, beats `Manual/`).

> [!WARNING]
> **2. `Legacy_Global/` Precedence Note in `PriconneRe-TL` / `PrincessRedirector.cfg`**
> Under `PrincessRedirector 2.0.0`'s default `FolderPriorityOrder = ., Manual, Global, *, Auto`, the top-level folder `Legacy_Global/` matches **`*` (Rank 3)**, not `Global` (Rank 2).
> - Relative to `Manual/` (Rank 1) and `Auto/Misora/` (Rank 4), `Legacy_Global/` already behaves safely (`Manual > Legacy_Global > Auto/Misora`).
> - However, if another unlisted folder (e.g., `Archive/` or `Draft/`) is ever added, `"Archive" < "Legacy_Global"` alphabetically would let it beat `Legacy_Global/`.
> - **In Misora:** We will classify both `Global/` and `Legacy_Global/` as origin `Global` and honor `PrincessRedirector`'s exact ranking for winner/duplicate reporting.
> - **Optional follow-up outside Misora:** Consider either renaming `Legacy_Global/` -> `Global/` in `PriconneRe-TL` or adding `Legacy_Global` to `FolderPriorityOrder` in `PrincessRedirector.cfg`.

> [!IMPORTANT]
> **3. Config Precedence Change & Single Local Store (`misora_config.json`)**
> - **Unified precedence:** `CLI flags > MISORA_* env vars > misora_config.json["story_workflow"] > safe structural auto-discovery > safe defaults`.
> - Note: Previously `resolve_workflow_paths()` put `saved` ahead of `env` (for the GUI). Flipping to `env > saved` matches Mimi (`config.py`) and standard CLI expectations, lets temporary env overrides work, and keeps tests hermetic (combined with `--no-config` / `--config <path>`).
> - **Breaking removal:** `!!Index.md`, `.gitignore` `##CR ignore`, and the `"Translated / Not installed"` status are removed completely. Presence of a non-empty `storydata_<ID>.unity3d` anywhere in active `RedirectedResources/**` is the sole truth for `Installed`.

> [!IMPORTANT]
> **4. GUI Handling (`Tools -> Story Translation...`) — Keep with Minimal Sync (Recommended)**
> Rather than deleting or hiding `ui/dialogs/story_workflow.py` (1,474 lines already audited in PR #61), keep it functional with a ~25-line compatibility sync (remove stale `"Translated / Not installed"` filter/counter, add `"Auto"`/`"Custom"` origins, inherit auto-discovered paths + default `work_dir` automatically from `resolve_workflow_paths`, and fix the minor PR #61 readonly-combobox nit). Defer all further GUI polish until CLI has proven itself on real episodes.

---

## Open Questions

> [!NOTE]
> Please confirm or override these four design calls before implementation starts:
> 1. **Install subfolder:** Confirm `Auto/Misora` as the default `output_subdir` (vs. flat `Auto`).
> 2. **No-arg `story.bat` behavior:** On an interactive console (double-click / TTY), should `story.bat` launch a lightweight numbered menu (Send / Verify & Install / Browse & Filter / Config, ~100 lines, no SQLite/HTML bloat), while non-interactive/piped `story.bat` runs compact `scan` summary? Or do you prefer `story.bat` with no args to always just run compact `scan` and exit?
> 3. **Plain `story.bat scan` output:** Confirm making `scan` print the compact summary + actionable lists (`Ready to verify`, `Queued`, `Broken`, `Duplicates`) by default, with `--all` / `--status <...>` / `--limit <N>` to print TSV rows (instead of dumping 9,541 lines to stdout by default).
> 4. **GUI handling:** Confirm **Option A (Keep with ~25-line compatibility sync, defer GUI polish)** vs. **Option B (Hide `Tools -> Story Translation...` menu item temporarily)** vs. **Option C (Remove GUI dialog entirely for now)**.

---

## Architecture & Design Overview

### 1. Recursive `RedirectedResources/` Discovery & Winner Resolution

```mermaid
flowchart LR
    RR["RedirectedResources/"] --> Walk["os.walk (followlinks=False)"]
    Walk --> Filter["Skip dot-dirs, _disabled, _backup,\nnon-storydata_7digit.unity3d, 0-byte files"]
    Filter --> Rank["Rank by Redirector priority:\n0:'.', 1:'Manual', 2:'Global', 3:'*', 4:'Auto'\ntie-break: depth, rel_path.casefold()"]
    Rank --> Winner["Winner -> Installed [Origin]\n(Global / Manual / Misora / Auto / Custom)"]
    Rank --> Shadow["Remaining copies -> duplicate warning\nin Story.detail"]
```

#### Exact Scanner & Classification Contract
- **Scope:** Recursively scan `translation_root / "src/BepInEx/Translation/en/RedirectedResources"` (`followlinks=False`; reject/skip symlinks & reparse points cleanly via `is_reparse_or_symlink`).
- **Hygiene parity with `PrincessRedirector 2.0.0` (`RedirectedResourceIndex`):**
  - Skip any directory segment starting with `.` (e.g., `.git`, `.cache`).
  - Skip ignored folder names (case-insensitive): `_disabled`, `_backup`.
  - Match only regular files whose filename matches `^storydata_([0-9]{7})\.unity3d$` (naturally skips `storydata_movie_*`, `lipsyncothers_*`, `.md`, `.json`, `.txt`, `.tmp`).
  - **0-byte files:** Do **not** count as `Installed` (matches `PrincessRedirector`, which skips 0-byte files with a warning). Record them in a separate `zero_byte_warnings` set so `scan` flags them explicitly in `detail` (e.g., `Warning: 0-byte bundle at Auto/Misora/storydata_7023000.unity3d`) and `_eligible_reason` still refuses to silently overwrite/collide with them.
- **Origin classification from relative folder segments** (case-insensitive):
  - Top-level segment in `{"global", "legacy_global"}` -> `origin = "Global"`
  - Top-level segment == `"manual"` -> `origin = "Manual"`
  - Relative folder equals normalized `output_subdir` (default `Auto/Misora`) or is inside it -> `origin = "Misora"`
  - Top-level segment == `"auto"` (other than `output_subdir`) -> `origin = "Auto"`
  - Root `.` or any other custom folder (`*`) -> `origin = "Custom"`
- **Deterministic winner & duplicate handling:**
  - Rank tuple mirrors `PrincessRedirector 2.0.0`: `(priority_rank, directory_depth, rel_posix.casefold())` where `priority_rank` maps `.` -> `0`, `Manual` -> `1`, `Global` -> `2`, `*` (including `Legacy_Global`) -> `3`, `Auto` -> `4`.
  - First-wins entry defines the row's `origin` and `installed_rel` (e.g. `Manual/KururuX/storydata_1419001.unity3d`).
  - If an episode has >1 non-empty file under `RedirectedResources/`, populate `Story.duplicates` and surface it in `detail` (e.g., `Manual/KururuX (duplicates: Auto/Misora)`).
- **Eligibility & Install Safety:**
  - Before `send` and again immediately before `rebuild_bundles` during `install`: re-scan `RedirectedResources/` (~40–80 ms on 2,496 files).
  - If `<ID>` already exists **anywhere** under active `RedirectedResources/**` (even if 0-byte or in another subfolder), skip with exact path & origin (e.g., `Skipped: Installed [Global] (Legacy_Global/storydata_0000011.unity3d)`). Never silently install a duplicate into `Auto/Misora/`.
  - Destination path: `resolve_contained_path(resources, f"{output_subdir}/storydata_{sid}.unity3d")` with `overwrite=False`. Option A's `rebuild_bundles` already calls `ensure_safe_directory(dest_path.parent)`, so `Auto/Misora/` is created safely on first install without modifying `core/story_batch/`.

---

### 2. Zero-Friction Path Resolution & Safe Auto-Discovery

```mermaid
flowchart TD
    A["1. CLI flags"] --> B["2. MISORA_* env vars"]
    B --> C["3. misora_config.json\n['story_workflow']"]
    C --> D["4. Safe structural auto-discovery\n(disabled by --no-config)"]
    D --> E["5. Safe defaults\nwork_dir = <repo>/story_work\noutput_subdir = Auto/Misora"]
```

#### Public-Repo Privacy Guarantee
- Zero personal drive letters, usernames, folder names (`[Gacha]`, `PriconneRe-TL`), or private repo slugs (`ImaterialC/Mimi`) anywhere in committed code, tests, or `.bat` files.
- **How auto-discovery finds real local paths generically:**
  1. **`translation_root`:**
     - Check `misora_config.json["bepinex_project_folder"]`, then `misora_config.json["project_folder"]` -> accept if `<candidate>/src/BepInEx/Translation/en/RedirectedResources` is a directory.
     - Fallback: inspect direct children of `<misora_repo_root>.parent` (depth 1 only) for a directory containing `src/BepInEx/Translation/en/RedirectedResources` -> accept **only if exactly 1 unique directory matches** (never guess when ambiguous).
  2. **`cdn_root`:**
     - Inspect ancestor directories of paths recorded in `misora_config.json` (`saved_opened_files`, `recent_files`, `last_opened_dir`) -> accept the first directory containing both `manifests/` and `a/storydata/assetbundle/`.
     - Fallback: inspect direct children of `<misora_repo_root>.parent` (depth 1 only) for a directory containing both `manifests/` and `a/storydata/assetbundle/` -> accept **only if exactly 1 unique directory matches**.
  3. **`work_dir`:**
     - Default to `<misora_repo_root>/story_work` (added to `.gitignore`). Still validated by `_validate_work_roots()` so it can never overlap `cdn_root` or `translation_root`.
  4. **`output_subdir`:**
     - Default to `"Auto/Misora"`. Validated via `validate_safe_relative_path` (no traversal, no drive letters, no leading `.`, not `_disabled`/`_backup`).
  5. **`web_repo_dir` & `web_repo`:**
     - **Never auto-guessed** (prevents accidentally committing/pushing prompts to an unrelated git checkout). Set once via `story.bat config --web-repo-dir <path>` or `MISORA_STORY_WEB_DIR`.
     - Once `web_repo_dir` is set, `web_repo` (`owner/repo`) is already auto-inferred from `git remote get-url origin` (`_infer_web_repo`).

#### Local Config File Policy
- **Canonical store:** `<misora_repo_root>/misora_config.json` -> `"story_workflow"` dict (already in `.gitignore` and shared with `misora.py` / `StoryWorkflowDialog`).
- **Atomic writes:** `save_workflow_config(config_path, updates)` reads existing JSON (if present), updates only `"story_workflow"` (preserving theme, fonts, MTL, MeCab, glossary, recent files, etc.), and writes atomically via `write_bytes_atomic`. Never writes during `scan`/`send`/`install` — only on explicit `story.bat config` / interactive setup.
- **Test & CI isolation:** Support `--config <path>`, `MISORA_STORY_CONFIG`, and `--no-config` (disables both reading `misora_config.json` and filesystem auto-discovery so tests/CI are 100% deterministic even on a configured developer PC).

---

### 3. CLI UX & Lightweight Interactive Launcher

#### Subcommands
| Command | Purpose |
| :--- | :--- |
| `story.bat` (interactive TTY, no args) | Opens lightweight numbered menu: shows resolved paths + compact counts, then `1. Send`, `2. Verify & Install`, `3. Filter/List stories`, `4. Configure paths`, `0. Exit`. |
| `story.bat` (non-TTY, no args) / `story.bat scan` | Prints manifest, resolved roots, summary counts, and actionable items (`Ready to verify`, `Queued`, `Broken workpack`, duplicates/0-byte warnings). |
| `story.bat scan --all` / `--status ...` / `--origin ...` / `--search ...` / `--limit N` | Prints filtered TSV rows (`ID`, `Status`, `Origin`, `CDN`, `Path / Parts / Issue`). `--summary` kept as backward-compatible flag. |
| `story.bat config` | Doctor-style table showing each key, resolved value, source (`cli`/`env`/`saved`/`auto`/`default`/`unset`), and path validation status. |
| `story.bat config --cdn-root ... --translation-root ... --work-dir ... --web-repo-dir ... --output-subdir ...` | Validates and atomically persists non-empty overrides into `misora_config.json["story_workflow"]`. Also supports `--save-detected` and `--clear`. |
| `story.bat send <ID...> --via {local,zip,web} [--zip-out ...]` | Unchanged core 3-route dispatch; now uses recursive eligibility check and auto-resolved paths/work_dir. |
| `story.bat install <ID...> [--via local\|web \| --zip <path>] [review flags]` | Unchanged core 3-route verify + rebuild; writes directly to `RedirectedResources/<output_subdir>/storydata_<ID>.unity3d` without touching any index file. |

---

## Proposed Changes

### Component 1: Core Workflow Engine (`core/story_workflow.py`)

#### [MODIFY] `core/story_workflow.py`
1. **Path & Config Model:**
   - Extend `STORY_WORKFLOW_ENV_VARS` with `"output_subdir": "MISORA_STORY_OUTPUT_SUBDIR"`.
   - Extend `WorkflowPaths` with `output_subdir: str = "Auto/Misora"`.
   - Add `DEFAULT_OUTPUT_SUBDIR = "Auto/Misora"`, `DEFAULT_WORK_DIR_NAME = "story_work"`, `DEFAULT_CONFIG_FILENAME = "misora_config.json"`, and `IGNORED_RESOURCE_DIRS = frozenset({"_disabled", "_backup"})`.
   - Add `validate_output_subdir(raw: str) -> str` (rejects empty, `.`, `..`, absolute/rooted paths, dot-prefixed segments, or `_disabled`/`_backup`).
   - Add `load_misora_config(config_path: Path) -> dict[str, Any]` (tolerant read; returns `{}` if missing, raises clear `ValueError` on corrupt JSON).
   - Add `save_workflow_config(config_path: Path, updates: Mapping[str, str | None], *, clear: bool = False) -> dict[str, str]` (atomic read-modify-write preserving all non-`story_workflow` keys).
   - Add `discover_workflow_paths(repo_root: Path, raw_config: Mapping[str, Any]) -> dict[str, str]` implementing the safe structural discovery rules above (zero hardcoded personal paths).
   - Update `resolve_workflow_paths(saved=None, env=None, *, cli=None, raw_config=None, repo_root=None, allow_auto=True)` with unified precedence `cli > env > saved > auto > default` and exact source labels (`"cli"`, `"env"`, `"saved"`, `"auto"`, `"default"`, `"unset"`).
2. **Recursive `RedirectedResources/` Scanner (Replace `!!Index.md` & `.gitignore`):**
   - **Delete** `_GLOBAL`, `_INDEX`, `_global_ids()`, `_completed()`, `_record_install()`, and all `!!Index.md` / `##CR ignore` references.
   - Add `@dataclass(frozen=True) class InstalledBundle`: `story_id: str`, `origin: str`, `rel_path: str`, `abs_path: Path`, `priority_rank: int`, `depth: int`, `duplicates: tuple[str, ...] = ()`.
   - Add `_scan_redirected_resources(resources: Path, *, output_subdir: str = DEFAULT_OUTPUT_SUBDIR) -> tuple[dict[str, InstalledBundle], dict[str, tuple[str, ...]]]` returning `(installed_by_id, zero_byte_by_id)`:
     - Validates `resources` exists and is a directory (no reparse escape).
     - Walks with `os.walk(..., followlinks=False)`, pruning dot-dirs, `IGNORED_RESOURCE_DIRS`, and symlink/reparse directories in-place.
     - Matches `^storydata_([0-9]{7})\.unity3d$`, skips non-regular/reparse files, separates 0-byte files into `zero_byte_by_id`, ranks non-empty files by `(priority_rank, depth, rel_posix.casefold())`, picks winner and records shadowed duplicate relative paths.
   - Update `Story` dataclass (additive/clean): keep `story_id`, `status`, `origin`, `source_available`, `detail`, and optionally add `installed_path: str = ""` (defaulted so positional callers remain compatible).
   - Update `scan(cdn_root, translation_root, *, manifest=None, work_dir=None, output_subdir=DEFAULT_OUTPUT_SUBDIR) -> Inventory`:
     - Uses `_scan_redirected_resources(resources, output_subdir=output_subdir)`.
     - Removes `"Translated / Not installed"` state.
     - Populates `detail` with `installed.rel_path` (plus `(duplicates: ...)` if shadowed copies exist) for installed rows, or 0-byte warning if a 0-byte file sits at that ID.
     - Keeps `scan` 100% read-only and offline (zero git calls, zero UnityPy imports).
3. **Subfolder Eligibility, Install & Unified 3-Route Orchestration:**
   - Update `_eligible_reason(source, resources, *, installed_map, zero_byte_map, target) -> str | None`:
     - Checks `installed_map.get(sid)` -> `Skipped: Installed [{entry.origin}] ({entry.rel_path})`.
     - Checks `zero_byte_map.get(sid)` -> raises `ValueError(f"Zero-byte bundle present at {', '.join(...)}; remove or replace it before proceeding")`.
     - Checks `target.exists()` and `source.is_file()`.
   - Update `_install_episode()` to write to `resources / output_subdir / f"storydata_{sid}.unity3d"` via `rebuild_bundles(..., overwrite=False)` and return `EpisodeOutcome(..., status="installed", message=f"Installed [Misora] {rel_target}", target_path=target)` — **no index write**.
   - **Consolidate CLI onto `send_stories()` and `install_stories()`:**
     - Refactor `main()` to delegate `send` and `install` directly to `send_stories()` and `install_stories()`, formatting `BatchOutcome` cleanly to stdout/stderr (preserving exact exit codes: `0` on clean/skipped, `1` on errors/review_required/broken workpacks, `2` on CLI usage errors).
     - Remove redundant `_run_episodes()` / `_send()` / `_install()` duplication so CLI and GUI share one execution path.
4. **CLI Commands & Interactive Launcher:**
   - Add `config` subcommand (`--show`, `--save-detected`, `--clear`, plus path flags to save).
   - Add `scan` filter flags: `--all`, `--status`, `--origin`, `--search`, `--limit`, plus backward-compatible `--summary`.
   - Add `--config <path>` and `--no-config` global options.
   - Add `_run_launcher(config_path: Path, ...)` invoked only when `argv` is empty and `sys.stdin.isatty() and sys.stdout.isatty()`, providing a crisp 4-option interactive loop (Send / Verify & Install / List & Filter / Configure Paths) backed by the exact same `scan`, `send_stories`, `install_stories`, and `save_workflow_config` functions.

---

### Component 2: Windows Launcher & Repo Hygiene (`story.bat`, `.gitignore`)

#### [MODIFY] `story.bat`
- Add UTF-8 console hygiene matching `mimi.bat`:
  ```bat
  @echo off
  setlocal
  chcp 65001 >nul 2>&1
  set "PYTHONUTF8=1"
  pushd "%~dp0" || exit /b 1
  py -3.12 -B -m core.story_workflow %*
  set "result=%errorlevel%"
  popd
  exit /b %result%
  ```
- Keep `story.bat` completely free of personal paths or private repo slugs.

#### [MODIFY] `.gitignore`
- Add `story_work/` under `# Local Misora runtime state & user configuration` so the default workpack folder is always untracked.

---

### Component 3: Minimal GUI Compatibility Sync (`ui/dialogs/story_workflow.py`)

*(Applies under recommended **Option A**; skipped or replaced if user chooses Option B/C.)*

#### [MODIFY] `ui/dialogs/story_workflow.py`
- Remove obsolete `"Translated / Not installed"` from `_STATUS_FILTER_OPTIONS` and `_update_summary_label()`.
- Update `_ORIGIN_FILTER_OPTIONS` to `("All", "Global", "Manual", "Misora", "Auto", "Custom", "-")`.
- Pass `repo_root` / `raw_config` (or read via `resolve_workflow_paths`) so the dialog inherits auto-discovered `cdn_root`/`translation_root` and default `work_dir` (`story_work`) instead of forcing a blank form on open, and update `_update_env_note()` to display `[auto]` / `[default]` sources clearly.
- Fix the minor PR #61 audit nit in `_set_busy(False)`: restore `ttk.Combobox` widgets (`cb_send`, `cb_inst`) to `state="readonly"` instead of `state="normal"`.
- Keep all other GUI layout, review modal, threading, and teardown logic untouched.

---

### Component 4: Tests & Documentation (`tests/`, `docs/`)

#### [MODIFY] `tests/test_story_workflow_headless_contract.py`
- Update fixture setup from flat `!!Index.md` + `.gitignore` `##CR ignore` to recursive `RedirectedResources/` (`Legacy_Global/`, `Manual/KururuX/`, `Auto/Misora/`, custom folders, `_disabled/`, `_backup/`, dot-dirs, 0-byte files).
- Add contract tests covering:
  1. Recursive detection across `Legacy_Global/`, `Global/`, `Manual/**`, `Auto/Misora/`, `Auto/<other>/`, custom `*`, and flat root `.`, excluding `storydata_movie_*`, `_disabled/`, `_backup/`, `.git/`, and 0-byte files.
  2. `PrincessRedirector 2.0.0` priority precedence & duplicate shadowing warnings (e.g., `Manual` beats `Legacy_Global` beats `Auto/Misora`; flat `.` beats `Manual`; shallow beats deep).
  3. Install writes directly to `RedirectedResources/Auto/Misora/storydata_<ID>.unity3d` without creating or reading `!!Index.md` or `.gitignore`, and repeat install / pre-existing file in any active subfolder skips cleanly.
  4. Config & auto-discovery precedence (`CLI > env > saved > auto > default`), `--no-config` hermeticity, `save_workflow_config` preserving unrelated `misora_config.json` keys, and zero auto-guessing of `web_repo_dir` or ambiguous sibling directories.
  5. Compact `scan` default output vs. `--all` / `--status` / `--origin` / `--limit` filters.
  6. Existing 3-route (`local`, `zip`, `web`) guardrails, unchanged-dialogue gate, soft-flag review digest gate, zero-Tk/lazy-UnityPy check, and stricter zero-personal-paths check.

#### [MODIFY] `docs/architecture/ARCHITECTURE.md` & `docs/architecture/MISORA_SYMBOL_INDEX.md`
- Update the concise Option B ownership row in `docs/architecture/ARCHITECTURE.md` to reflect recursive `RedirectedResources/` scanning, `Auto/Misora/` install target, and `misora_config.json` / auto-discovery CLI UX (done during chores/finalization).
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` via `py -3.12 tools/generate_symbol_index.py` and verify with `--check`.

---

## Verification Plan

### Automated Tests
1. Targeted Option B headless contract suite:
   ```powershell
   py -3.12 -m unittest tests.test_story_workflow_headless_contract -v
   ```
2. Existing Option A story batch contract suite (verify zero regressions to `core/story_batch/`):
   ```powershell
   py -3.12 -m unittest tests.test_story_batch_headless_contract -v
   ```
3. Symbol index & syntax checks:
   ```powershell
   py -3.12 tools/generate_symbol_index.py --check
   ```
4. Full Misora headless test suite (during chores/finalization) + fresh-process zero-Tk / lazy-UnityPy import check.

### Real-Data & End-to-End Verification (Read-Only on Real Repos + Scratch Targets)
1. **Zero-flag real-PC discovery & read-only scan:**
   - Run `story.bat config` and `story.bat scan` in `D:\Misora-Editor` with **no flags and no env vars**.
   - Verify it resolves `D:\CDN`, `C:\[Gacha]\PriconneRe-TL`, `D:\Misora-Editor\story_work`, and `Auto/Misora`; reports `2,367` `Installed [Global]` (`Legacy_Global`), `4` `Installed [Manual]` (`Manual/KururuX`), `7,163` `Untranslated` (including `7023000`); and leaves `D:\CDN` and `C:\[Gacha]\PriconneRe-TL` 100% untouched (`git status` clean).
2. **Real episode `7023000.unity3d` 3-route E2E in scratch directories:**
   - Replicate a mini `RedirectedResources/` (`Legacy_Global/` + `Manual/KururuX/`, no `!!Index.md`, no `.gitignore`) in a temp folder and test `7023000` across all three routes:
     - **Local:** `send 7023000 --via local` -> write valid translated response -> `install 7023000` -> verify `Auto/Misora/storydata_7023000.unity3d` exists and reopens cleanly via `StoryDocument`, no `!!Index.md` exists, repeat `install 7023000` skips as `Installed [Misora]`, and deleting workpack still shows `Installed [Misora]` on `scan`.
     - **ZIP:** `send 7023000 --via zip` -> package response ZIP -> `install 7023000 --zip <res.zip>` -> verify `Auto/Misora/storydata_7023000.unity3d` created.
     - **Web:** `send 7023000 --via web` against a local bare git repo -> commit worker response under `Misora/7023000/responses/` -> `install 7023000 --via web` -> verify `Auto/Misora/storydata_7023000.unity3d` created.
   - **Collision protection:** Verify pre-existing file in `Legacy_Global/` or `Manual/KururuX/` blocks `send`/`install`, and a `Manual/` file added beside `Auto/Misora/` causes `scan` to show `Manual` winning + duplicate warning.
3. **Interactive launcher smoke check:**
   - Verify `story.bat` interactive menu opens cleanly on Windows PowerShell/CMD with UTF-8 output, runs config/filter/send/install actions cleanly, and exits `0`.
