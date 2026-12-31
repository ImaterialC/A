# CODEX EXECUTION PROMPT — PHASE 6: OPT-IN P2 MEDIA, ONEDIR PACKAGING, ENGLISH DOCS & FINAL QA

**Master Spec:** `01_MASTER_PLAN_KAE_UNIFY_004.md`  
**Verified Baseline:** `02_PHASE0_VERIFIED_BASELINE.md`  
**Shared Contracts:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (ALL rules G1–G8 apply)  
**Target Workspace:** `D:\Kyouka-Asset-Explorer` (`py -3.12`, Windows 64-bit)

---

## Phase 6 Boundary (Strict — G1)
- Prerequisite: Phases 1–5 tests green.
- Execute **Phase 6 ONLY**: optional P2 Movie/Audio external converters with graceful degradation, LGPL-compliant PySide6 **onedir** Windows build script, final English documentation (`README.md`, `docs/ARCHITECTURE.md`, `docs/DEVELOPER_GLOSSARY.md`), automated English-only & repo hygiene audit, and final 12-item Master Acceptance Checklist verification.
- Never bundle copyrighted game data, `master.db`, or external media `.exe` binaries (`UsmToolkit.exe`, `ffmpeg.exe`, `vgmstream-cli.exe`).

---

## Phase 6 Tasks

### Step 1 — Opt-In P2 External Media Converters (`src/kyouka/pipeline/media_ops.py`) (Commit 1)
1. Implement safe external binary wrappers (strictly `subprocess.run(..., shell=False, capture_output=True, text=True, timeout=...)`):
   - **Movies (`.usm` -> `.mp4`):** Invokes user-configured `usmtoolkit_exe` (or `ffmpeg_exe` if configured) writing into `workspace/converted/movies/`.
   - **Audio (`.acb`/`.awb` -> `.wav`):** Invokes user-configured `vgmstream_exe` writing into `workspace/converted/sound/<stem>/`.
2. **Graceful Degradation:**
   - Provide `check_media_tools(config)` returning availability status & clear English diagnostic message per tool.
   - If a binary is missing or unconfigured, disable ONLY that converter in `PipelineRunner` and UI (never break `Download Only` for `.usm`/`.acb`/`.awb`, and never crash).
   - Ensure Movies and Audio remain **unchecked by default** in every default preset and Delta quick-action, with explicit size warnings in Dry-Run.
3. Wire `media_ops` cleanly into `pipeline/runner.py` dict dispatch and `ui/settings_dialog.py` diagnostics indicator.

### Step 2 — LGPL-Compliant PySide6 Onedir Windows Packaging (`scripts/build_windows_onedir.py`) (Commit 2)
1. Create `scripts/build_windows_onedir.py` (using PyInstaller `--onedir` — **NEVER `--onefile`**, to maintain PySide6 LGPL compliance and fast Windows startup):
   - Includes `config/*.default.json`, `config/glossary.json`, `config/tree_rules.json`, `config/user_labels.json`, `LICENSE`, and `THIRD_PARTY_NOTICES.md` (explicit LGPL notice for PySide6/Qt + MIT attribution to `lskyset/priconne-asset-extractor`).
   - Excludes `data/`, `workspace/`, `tests/`, `docs/audit/`, `*.db`, and external media `.exe` binaries.
   - Confirms `src/kyouka/main.py` calls `multiprocessing.freeze_support()` before any worker pool or Qt app initialization.
2. Create `THIRD_PARTY_NOTICES.md` at repository root.
3. If `pyinstaller` is installed locally, run a dry-run/build verification of the onedir output (into gitignored `dist/`) and verify `dist/KyoukaAssetExplorer/KyoukaAssetExplorer.exe --help` exits 0; if `pyinstaller` is not installed, document clearly in the report without failing silently.

### Step 3 — Final English Documentation (`README.md`, `docs/`) (Commit 3)
1. **`README.md` (English Only):**
   - Clear project identity: Datamine, Asset Discovery & Context Explorer for *Princess Connect! Re:Dive* (JP).
   - Explicit boundary section: **Kyouka v2** (datamine/context/delta/raw handoff) vs **Misora-Editor** (story `.unity3d` translation & repacking).
   - Quickstart on Python 3.12 (`>=3.11,<3.15`), `pip install -e .`, launching GUI (`launch_kyouka.bat`) and minimal CLI (`kyouka sync`, `kyouka delta report`, `kyouka fetch`).
   - Legal notice (no copyrighted game assets or `master.db` distributed) and upstream attribution (`lskyset/priconne-asset-extractor`).
2. **`docs/ARCHITECTURE.md` (English Only):**
   - Document verified Phase 0/0b facts: JP CDN 2-hash rule (`col2` URL key, `col1` MD5 checksum across all 3 pools), `a/storydata_<id>.unity3d`, Unity 6 `UnityPy 1.25.x` (`6000.0.58f2`), `roboninon.win` HEAD/version protocol, `state.sqlite` WAL + single-writer schema, `master.db` `mode=ro&immutable=1` close-before-swap lifecycle, `D1` Misora RAW `.unity3d` handoff contract, and Parking Lot log (including `O2` downstream `master.db` patching workflow gap, `T5` 2.23 GB bulk story index preset, and C# rewrite trigger).
3. **`docs/DEVELOPER_GLOSSARY.md` (English Only):**
   - Synchronize with `config/glossary.json` and note verified A1 resolver rules vs disabled rules (referencing `docs/audit/resolver-rule-table.md`).
4. Confirm zero non-English documentation files remain on `main`.

### Step 4 — Automated QA, English-Only Audit & Final Acceptance Verification (Commit 4)
1. `tests/test_phase6_media_ops.py`: Mocked subprocess tests verifying Movie/Audio command construction (no `shell=True`), graceful disable & clear English message when binaries are missing, and `Download Only` remaining functional without external tools.
2. `tests/test_phase6_english_and_hygiene.py`:
   - Automated check scanning `src/kyouka/` comments, docstrings, UI strings, and `docs/` (excluding `tests/`, `config/glossary.json` JP reference terms, and `docs/audit/`) to flag accidental Indonesian UI/comment leftovers (`saya`, `anda`, `silakan`, `terjemahan`, `unduh`, `folder lama`, etc.).
   - Verifies `pyproject.toml` version matches `src/kyouka/__init__.py` `__version__` (`2.0.0`).
   - Verifies `.gitignore` contains mandatory game-asset and SQLite sidecar blocks (`*.db`, `*.db-shm`, `*.db-wal`, `*-wal`, `*-shm`, `*.unity3d`, `*.usm`, `*.acb`, `*.awb`, `data/`, `workspace/`).
3. Bump `src/kyouka/__init__.py` `__version__` and `pyproject.toml` version to `"2.0.0"` ONLY if all automated suites pass 100%.

---

## Final Exit Gate & Release Report (G8)
Run and report exact outputs of:
1. `py -3.12 -m compileall -q src tests` (exit 0).
2. `QT_QPA_PLATFORM=offscreen py -3.12 -m unittest discover -s tests -v` (100% PASS across Phases 1–6).
3. `git ls-files` audit confirming ZERO `.db`, `-wal`, `-shm`, `.unity3d`, `.usm`, `.acb`, `.awb`, `OLD/`, `OLD2/`, `data/`, or `workspace/` files tracked.
4. Explicit PASS/FAIL checklist against all **12 Master Acceptance Criteria** in `01_MASTER_PLAN_KAE_UNIFY_004.md` §6.

Deliver the final English Phase 6 Release Report.
