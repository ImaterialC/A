# CODEX PROMPT — PHASE 1A: ARCHIVE, SCAFFOLD, CODEC & SAFE CLEANUP (v1.4)

**Workspace:** D:\Kyouka-Asset-Explorer | **Runtime:** py -3.12, Windows 64-bit
**Prerequisite:** Owner has merged KAE PR #1 and verified local archive tag + ZIP.
**Facts You May Rely On:**
- Existing KAE repository still contains the v1 legacy tree and tracked database sidecars.
- The local archive tag is expected to resolve to daf8ac17358c4e64d82e699be1a115a04a8c7ac7; ZIP must be verified locally.
- Phase 1A does not implement StateStore, CDN, DB, downloader, pipeline, GUI, or runtime selection.
- PySide6 must remain an optional GUI dependency, not a base install requirement.

**Allowed Files to Create/Modify:** .gitignore, pyproject.toml, README.md, launch_kyouka.bat, src/kyouka/__init__.py, src/kyouka/__main__.py, src/kyouka/main.py, src/kyouka/pipeline/story_codec.py, src/kyouka/context/glossary.py, config/settings.default.json, config/glossary.json, config/tree_rules.json, config/presets.json, tests/test_story_codec_characterization.py, plus exact tracked legacy paths listed in Commit 3. Do not widen scope.

**Hard Stop:** Do not begin Phase 1B or implement CDN catalog / StateStore.

---

## 1. Required Ordered Commits (Every Commit Must Stay Green)

### Commit 1 — Archive Gate, Anchored `.gitignore`, `pyproject.toml` & Package Skeleton
1. **Archive Gate (`G5` — Mandatory Pre-Check):**
   - Verify `git rev-parse legacy-v1-archive^{commit}` equals `daf8ac17358c4e64d82e699be1a115a04a8c7ac7`.
   - Verify `D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip` exists, `zipfile.ZipFile(...).testzip() is None`, and its namelist contains `OLD/` and `modules/story_codec.py`.
   - If ANY check fails, STOP immediately and report (`G2`).
2. **Anchored `.gitignore` (`G7`):**
   - Add anchored runtime/output ignores: `/data/`, `/workspace/`, `/tools/`, `/dist/`, `/build/`, `/config/settings.json`, `/config/user_labels.json`, plus `*.db`, `*.db-shm`, `*.db-wal`, `*-wal`, `*-shm`, `*.sqlite*`, `*.unity3d`, `*.usm`, `*.acb`, `*.awb`, `__pycache__/`, `.pytest_cache/`, `*.egg-info/`.
3. **`pyproject.toml`, Editable Install & Entrypoints:**
   - Configure pyproject.toml with a setuptools build backend (setuptools>=68), [project] name = "kyouka-asset-explorer", dynamic = ["version"], requires-python = ">=3.12,<3.13", base dependencies UnityPy>=1.25.0,<1.26.0 / requests>=2.31 / Pillow>=10.0, [tool.setuptools] package-dir = {"" = "src"}, [tool.setuptools.packages.find] where = ["src"], [tool.setuptools.dynamic] version = {attr = "kyouka.__version__"}, and pytest pythonpath = ["src"].
   - Define [project.optional-dependencies]: gui = ["PySide6>=6.7"], dev = ["pytest", "ruff"], build = ["PyInstaller"]. PySide6 is not a base dependency and is not installed before Phase 5B.
   - Add `[project.scripts] kyouka = "kyouka.main:main"`.
   - Create `src/kyouka/__init__.py` (`__version__ = "2.0.0-dev"`), `src/kyouka/__main__.py` (calls `raise SystemExit(main())`), `src/kyouka/main.py` (minimal stub supporting `--version` / `--help` with zero `PySide6` import), `launch_kyouka.bat` (`py -3.12 -m kyouka %*`), and empty `__init__.py` files for subpackages (`core`, `cdn`, `db`, `context`, `delta`, `pipeline`, `ui`).
   - Create `config/settings.default.json`, `config/tree_rules.json` (with verified `a/icon_icon_item_` and `a/icon_icon_equipment_` prefixes plus other evidence-backed rules), and `config/presets.json` matching the v1.4 shared contracts. Do NOT create or track config/user_labels.json.
   - Install package in editable mode right after creating `pyproject.toml`: `py -3.12 -m pip install -e ".[dev]"` so `py -3.12 -m kyouka --version` works immediately.

### Commit 2 — Pure `story_codec.py` Port, `config/glossary.json` & Migrated Tests
1. **Pure `story_codec.py` Whitelist (`src/kyouka/pipeline/story_codec.py`):**
   - Port ONLY the pure byte-level ADV codec functions from legacy `modules/story_codec.py` (bit-invert/Base64 arg decode/encode, `parse_story`, `decode_arg`, `encode_arg`, `escape_arg`, `unescape_arg`, `story_to_text`, `text_to_recs`, `build_story_bytes`, command table constants, `StoryCodecError`).
   - **STRICT EXCLUSION:** Strip `_require_unitypy()`, `_get_script_field()`, `load_unity_bundle()`, `extract_bundle()`, `repack_bundle()`, `env.file.save()`, and ALL `UnityPy` imports. Assert `story_codec.py` imports stdlib only.
2. **Glossary Extraction (`config/glossary.json` & `src/kyouka/context/glossary.py`):**
   - Extract Cygames developer codename definitions and ID patterns from legacy `modules/glossary.py` into `config/glossary.json` (English-only descriptions).
   - Fix any obsolete `a/storydata_storydata_<id>.unity3d` example to the verified live pattern **`a/storydata_<id>.unity3d`**.
3. **Migrate Characterization Tests:**
   - Update `tests/test_story_codec_characterization.py` to import from `kyouka.pipeline.story_codec`, add an AST/import test asserting `UnityPy` is NOT imported by `story_codec.py`, and confirm `py -3.12 -m pytest` passes before Commit 3.

### Commit 3 — Safe Tracked-Only Legacy Cleanup (`G5`)
1. **Untracked User-Data Protection Guard (MANDATORY):**
   - Run `git status --ignored --short`.
   - NEVER run `rm -rf` on `exports/`, `input/`, `output/`, `text/`, `manifests/`, or any untracked user folder. If untracked user files exist inside paths scheduled for removal, STOP and report (`G2`).
   - Verify local `master.db-wal` is `0` bytes before touching local sidecars; NEVER delete or move local `master.db`.
2. **Tracked-Only Cleanup:**
   - Use `git rm` ONLY on tracked legacy files: `OLD/`, `OLD2/`, legacy `modules/`, legacy root scripts/batch files (`Kyouka-Asset-Explorer.py`, `Kyouka-Asset-Explorer.bat`, `requirements.txt`), legacy docs (`docs/TUTORIAL_ID.md`, `docs/TUTORIAL_EN.md`), legacy placeholder tracked files (`exports/.gitkeep`, `input/.gitkeep`, `output/.gitkeep`, `text/.gitkeep`, `manifests/README.md`), and `git rm --cached master.db-shm master.db-wal` (no git history rewrite).
   - Retain `.github/`, `CONTRIBUTING.md`, `.gdrive-sync-filter`, `LICENSE`, `docs/audit/*`, and `tests/test_manifest_parser_fixture.py` (or merge its fixture case into `tests/test_phase1_manifest.py` cleanly in Commit 4).
   - Replace v1 `README.md` with a concise English v2-WIP stub.
   - Verify `py -3.12 -m pytest` remains green after cleanup.



## Phase 1A Exit Gates
- Run archive gate before cleanup; if any local check fails, stop without deleting anything.
- Run py -3.12 -m pip install --no-deps -e .
- Run py -3.12 -m pytest -m "not slow" -q --tb=short and verify py -3.12 -m kyouka --help / --version do not import PySide6.
- Verify no user data or master.db was deleted or modified; only tracked legacy paths were removed.
- Output G8 report and Public Interface Summary. Stop before Phase 1B.