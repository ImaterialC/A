# CODEX PROMPT — PHASE 6: OPT-IN MEDIA, PACKAGING & RELEASE QA (`v1.4`)

**Facts You May Rely On:**
- Media converters are P2 opt-in; raw .usm/.acb/.awb files remain usable when external tools are absent.
- CLI and GUI are separate entrypoints sharing one onedir distribution; GUI console streams may be None.
- PySide6 and native dependency collection must match the versions actually installed and tested in this environment.

**Allowed Files to Create/Modify:** src/kyouka/pipeline/media_ops.py, src/kyouka/cli_entry.py, packaging/kyouka.spec, THIRD_PARTY_NOTICES.md, README.md, docs/ARCHITECTURE.md, docs/DEVELOPER_GLOSSARY.md, pyproject.toml, tests/test_phase6_*.py, and version metadata files only. Do not refactor earlier phases.

**Context:** Load only the v1.4 shared contracts, this prompt, and the previous G8 Public Interface Summary. Do not load the full master plan or Phase 0 baseline.
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Prerequisite:** Phase 5B-2 Exit Report PASS.
**Scope:** P2 opt-in external Media converters (`media_ops.py`: temp-staged original basename + `.acb`/`.awb` pair co-staging, USM `UsmToolkit` demux -> `ffmpeg` mux, Audio `vgmstream` multi-subsong), PyInstaller dual-EXE **onedir** packaging (`packaging/kyouka.spec`), `THIRD_PARTY_NOTICES.md`, English documentation (`README.md`, `docs/ARCHITECTURE.md`, `docs/DEVELOPER_GLOSSARY.md`), scoped English-only & CUT-absence QA tests, non-circular `2.0.0` release bump, and frozen executable smoke test.

---

## 1. Implementation Requirements

### 1.1 `src/kyouka/pipeline/media_ops.py` (P2 Opt-In Media Converters — `C5`)
- Strictly opt-in (unchecked by default in GUI/presets; requires user-configured external tool paths in `config.tools`).
- **Original-Basename Temp Staging (`C5` — MANDATORY):**
  - Raw cache files live at `data/cache/<pool>/<md5_hash>` without original filenames or extensions.
  - Before invoking external media tools, stage (hardlink with copy fallback) the cached file into a temporary staging directory under its **original basename + extension from `logical_path`** (e.g., `bgm_M36.acb` or `movie_1001.usm`) and clean up the temp dir in `finally:`.
  - **`.acb` / `.awb` Pair Co-Staging:** When converting an `.acb` or `.awb` sound asset, look up its sibling partner (same logical stem with the opposite `.awb`/`.acb` extension) in `local_inventory` / cache; if present locally, co-stage both files together in the same temp directory so `vgmstream` resolves external `.awb` streams cleanly.
- **Movies (`.usm` -> `.mp4`):**
  - Requires **TWO-STEP pipeline**: (1) `UsmToolkit` demuxes the staged `.usm` into elementary video/audio streams in a temp staging directory; (2) `ffmpeg` muxes the demuxed streams into `.mp4` (note: `ffmpeg` alone cannot demux Criware `.usm`).
  - If either `usm_toolkit_path` or `ffmpeg_path` is missing/unconfigured, return a clear English `MISSING_TOOL` result naming the exact missing binary and preserve the raw `.usm` file untouched (graceful degradation).
- **Audio (`.acb` / `.awb` -> `.wav`):**
  - Uses external `vgmstream` (`vgmstream-cli`).
  - Handle **multi-subsong** archives explicitly: probe subsong count (`-m` metadata output) and iterate `-s 1 .. N` when `N > 1`, writing deterministic Windows-safe filenames `<stem>__subsong_<nnn>.wav`.
  - Graceful `MISSING_TOOL` degradation when `vgmstream_path` is unconfigured.
- Wire into `PipelineRunner` (`convert` stage for `movie` and `audio` classes) without bundling any third-party media binaries in the repository.

### 1.2 Dual-EXE Onedir Packaging (`packaging/kyouka.spec`) & Notices
1. **LGPL-Compliant Onedir Build (`PyInstaller`):**
   - Build **TWO executables sharing one onedir distribution folder** (`dist/KyoukaAssetExplorer/`):
     - `KyoukaAssetExplorer.exe` (`console=False`, GUI entrypoint `src/kyouka/main.py`).
     - `kyouka-cli.exe` (`console=True`, CLI entrypoint `src/kyouka/main.py` or thin CLI stub, so stdout/stderr/exit codes work cleanly in PowerShell/CMD).
   - Include `--collect-data UnityPy` (and required native decoders such as `lz4`, `etcpak`/`texture2ddecoder` if present) and bundle `config/settings.default.json`, `config/glossary.json`, `config/tree_rules.json`, `config/presets.json`, `docs/audit/resolver-rule-table.md`, and `THIRD_PARTY_NOTICES.md` into the onedir bundle (`_internal/` + top-level `THIRD_PARTY_NOTICES.md`).
   - Verify `core/config.py:get_resource_path()` resolves both `_internal/config/*` AND `_internal/docs/audit/resolver-rule-table.md` when `getattr(sys, "frozen", False)` is `True` even if launched from a different working directory, while `get_runtime_root()` writes mutable state (`data/`, `workspace/`, `config/settings.json`) relative to the executable directory.
2. **`THIRD_PARTY_NOTICES.md`:**
   - Include full license/attribution notices for `PySide6` / Qt 6 (LGPL-3.0 onedir compliance), `UnityPy` (MIT), `Pillow` (HPND/MIT-CMU), `requests` (Apache-2.0), `lz4` (BSD-3-Clause), and optional external tool references (`UsmToolkit`, `FFmpeg`, `vgmstream`).

### 1.3 English Documentation (`G4`)
- **`README.md`:** Complete English user & developer guide (features, Kyouka vs. Misora-Editor boundary, Python 3.12 setup, GUI quickstart, CLI usage, opt-in media tools, onedir build instructions, license/notices).
- **`docs/ARCHITECTURE.md`:** Concise English architectural reference covering the locked `v1.3` design, Phase 0/0b verified empirical facts, SQLite schema, concurrency model, and module boundaries.
- **`docs/DEVELOPER_GLOSSARY.md`:** English reference of Cygames internal codenames and verified ID/path patterns (`a/storydata_<id>.unity3d`, `a/icon_icon_item_<id>.unity3d`, `a/icon_icon_equipment_<id>.unity3d`).

### 1.4 Release QA & Hygiene Tests (`tests/test_phase6_*.py`)
1. `test_phase6_media_ops.py`:
   - Mocked `subprocess.run` tests verifying:
     - Cached hash file is staged under its original basename + extension before invoking `UsmToolkit` / `vgmstream`, and matching `.acb` + `.awb` pairs are co-staged in the same temp dir.
     - `.usm` executes `UsmToolkit` demux followed by `ffmpeg` mux and cleans temp staging.
     - Missing `UsmToolkit` or missing `ffmpeg` degrades gracefully with explicit English error while keeping raw `.usm`.
     - `vgmstream` single-track and multi-subsong (`-s 1`, `-s 2`, `-s 3`) invocation and deterministic output paths.
2. `test_phase6_hygiene_and_scope.py`:
   - **Scoped English-Only & CJK Comment Lint (`G4`, `C5`):** Scan strictly `src/`, `docs/`, `README.md`, and `tests/` (explicitly **excluding** `.github/` and `.gdrive-sync-filter`) for Indonesian UI/comment tokens using **word-boundary regex** `\b(...)` and unintended CJK characters inside code comments/docs (explicitly excluding documented Japanese game examples/glossary values/test fixtures).
   - **CUT-Absence Check (`G3`):** Assert zero occurrences of forbidden CUT features (`reinject_db`, `master_patched`, `*_translation`, `auto_redirect`, `match_existing`, `custom_pattern`) across `src/kyouka/`.
   - **Dynamic Version Parity Check (Non-Circular):** Verify `importlib.metadata.version("kyouka-asset-explorer")` (or `pyproject.toml` dynamic attr check) matches `kyouka.__version__` — do NOT hardcode `"2.0.0"` before the release bump commit.
3. **Non-Circular Release Sequence:**
   - Step A: Run full test suite and verify parity BEFORE version bump.
   - Step B: Bump `src/kyouka/__init__.py` `__version__ = "2.0.0"` in a clean release commit (since `pyproject.toml` uses `dynamic = ["version"]` pointing to `kyouka.__version__`, both stay automatically in sync; refresh editable metadata if needed via `py -3.12 -m pip install --no-deps --no-build-isolation -e .`).
   - Step C: Re-run full test suite (`$env:QT_QPA_PLATFORM='offscreen'; py -3.12 -m pytest -v`) and confirm 100% pass.
4. **Frozen Onedir Bundle Smoke Test (When `PyInstaller` Is Available):**
   - Build `dist/KyoukaAssetExplorer/` via `py -3.12 -m PyInstaller packaging/kyouka.spec --noconfirm`.
   - Execute `dist\KyoukaAssetExplorer\kyouka-cli.exe --version` from a **different working directory** (e.g., `$env:TEMP`) and assert `2.0.0` + exit code `0`, and `kyouka-cli.exe --help` (exit code `0`).
   - Verify `KyoukaAssetExplorer.exe`, `kyouka-cli.exe`, `_internal/config/settings.default.json`, `_internal/docs/audit/resolver-rule-table.md`, and `THIRD_PARTY_NOTICES.md` exist in the onedir output. (If `PyInstaller` is not installed in the local environment, install or report clearly per `G2`.)

---

## 2. Phase 6 Final Exit Gates & Release Report (`G8`)

Run in Windows PowerShell:
- `$env:QT_QPA_PLATFORM='offscreen'; py -3.12 -m pytest -v` (100% pass across all Phases 1–6).
- `py -3.12 -m kyouka --version` (returns `2.0.0`).
- Frozen `dist\KyoukaAssetExplorer\kyouka-cli.exe --version` smoke test (returns `2.0.0`).
- `git status --short` (clean tree; `dist/` and `build/` ignored by `.gitignore`; zero `.db`/sidecars/game assets tracked).
- Output the final standardized `G8` Exit Report confirming all Master Acceptance Checklist items in `01_MASTER_PLAN_KAE_UNIFY_004.md` are satisfied.



## v1.4 Frozen Packaging Locks (Override Any Conflicting Earlier Text)

- PySide6 is installed through the optional gui extra; build dependencies are in build extra. Pin PySide6 to an upper-bounded tested range only after the Phase 5B installed version is captured in the Exit Report.
- Do not bundle config/user_labels.json. It is mutable runtime state and optional.
- Build a dedicated src/kyouka/cli_entry.py for kyouka-cli.exe. It calls multiprocessing.freeze_support() FIRST and dispatches sys.argv[1:] or ['--help']; it never starts the GUI.
- The GUI EXE is console=False; sys.stdout/sys.stderr can be None. Do not install StreamHandler to missing streams. Route GUI logs to file/UI queue.
- Use two EXE targets with exclude_binaries=True and one shared COLLECT for the onedir folder.
- Capture py -3.12 -m pip freeze and py -3.12 -m pip show UnityPy from the build environment. Collect actual installed native-extension packages; do not hardcode speculative ASTC decoders. Frozen smoke imports collected extensions and executes one-item ProcessPool smoke.
- Keep THIRD_PARTY_NOTICES aligned to actual shipped dependencies and licenses.