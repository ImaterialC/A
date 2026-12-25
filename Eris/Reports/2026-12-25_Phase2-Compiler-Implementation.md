# Implementation Report — Project Eris Phase 2 (Pack Spec, Compiler & Pack CI)

- **Date:** 2026-12-25
- **Repository:** `ImaterialC/Eris`
- **Branch:** `feat/phase2-compiler` (branched from `main` @ `951a2fd5cc0397b722ef9c4ea86cad0c9c23e6ff`)
- **Head Commit SHA:** `8d0f67197c513ea3a230ab3e1d1ffd3545f0ce75`
- **Approved Plan:** [2026-12-25_Phase2-Compiler-Plan.md (Rev 3)](https://github.com/ImaterialC/A/blob/668eceacaee764ad357559115059e0babc5e15c1/Eris/Plans/2026-12-25_Phase2-Compiler-Plan.md)
- **Status:** Ready for CI testing & PR review (stopped after coding + syntax check per handoff rules)

---

## Changes

33 files changed (`+4,673 / -30` lines); `Archive/` and `Apk/` untouched; zero `TODO` stubs; zero `__pycache__` artifacts tracked.

### 1. Surgical Runtime Contract Hardening (`runtime/`)
- `runtime/src/data/text_settings.h` — Added `PatternKind` (`Exact`, `SingleWildcard`, `MultiWildcard`) to `TextSettings::Entry`.
- `runtime/src/data/text_settings.cpp` — Replaced `WildcardPathMatches()` with non-recursive two-pointer `*`/`**` matching (0+ segments for `**`), classified pattern kinds in `LoadFromJson()`, and updated `GetSetting()` to compose rules in strict specificity order (`global` → `**` → `*` → exact).
- `runtime/src/data/translation_store.cpp` — Added global `"*"` UI fallback in `TranslateUIPath()` (strictly keyed by non-empty `origJp`, never default `""`).
- `runtime/tests/test_translation_store.cpp` — Added assertions for `ui_paths["*"]` fallback (exact precedence + empty `origJp` guard), `**` wildcards (0- and 2-segment matches + exact rule composition without forcing `overflow`), and optional `ERIS_CONTRACT_FIXTURE_DIR` cross-layer Python↔C++ parity test hook.

### 2. Open Translation Pack Specification (`docs/`)
- `docs/specs/translation-pack-format.md` — Canonical Schema v1 specification covering on-device layout, `eris-pack.json` (including embedded vs outer anti-cycle rule), per-file JSON contracts, `UnityFS` font vs data bundle boundary, and Phase 3 Patcher discovery/upgrade/pruning protocol.
- `docs/specs/eris-pack.schema.json` — Draft 2020-12 JSON Schema validating outer `eris-pack.json`.
- `docs/README.md` — Added **Specifications** section indexing both files.

### 3. Clean-Sheet Python Compiler (`compiler/`)
- `compiler/pyproject.toml`, `compiler/README.md` — Python `>=3.10` package `eris-compiler` with `eris-compile` CLI (`UnityPy`, `Pillow`; dev: `pytest`, `jsonschema`).
- `compiler/data/master_queries.json` — Single-source copy of the 1,000 de-obfuscation table queries (verified 1:1 against `runtime/src/il2cpp/master_tables.inl`).
- `compiler/profiles/priconne-retl-en.json` — Official `ImaterialC/PriconneRe-TL` pack profile.
- `compiler/eris_compiler/{__init__,config,unityfs,guards,xunity_parser,story_binary,extractors,packager,validator,contract_fixture,cli}.py`
  - **Zero credit-stripping:** preserves `Caution Splash screen.txt` verbatim (protected via `credit_keys` so it stays in `ui_paths.json["*"]` even if deduplicated against `const_text.json`).
  - Parses `Text/*.txt`, `r:`/`sr:` (with `.NET` named-group normalization and 2-char prefilter index), recursive `*.resizer.txt` and `*.font.txt` (handling escaped `\=` in `(font\=...)`, unescaping `%3D` inside rich-text tags, mapping `.*` → `**`), and `Other/text_id.txt`. Excludes `OLD_MasterDB/` and non-`.txt` files.
  - Emits `trans_name`/`trans_text` timelines + `stories/index.json`, lean single-key compact `story.json` (`uncovered` default | `compact` | `full`), compact `master.json` (+ delta `master_tables.json` only when needed), compact `const_text.json`, compact `ui_paths.json` (`"*"`), and pretty `text_settings.json` (omitting unset `"overflow"`).
- `compiler/eris_compiler/builders/{__init__,master,stories,ui_and_const,assets,textures}.py`
  - Strict `UnityFS` + `UnityPy` `Font` asset audit for `fonts/`; reroutes misplaced `Font/Manual/KururuX/storydata_*.unity3d` to story extraction; deduplicates `lipsyncothers_*` (`non-Legacy` > `Legacy_Global`, `full` > `Partial`).
  - Normalizes `Other/atlases/*.json` (`"mSprites"` → `"sprites"` with explicit `borderLeft/Right/Top/Bottom`), drops `ForAMD/`, `Other/Alpha/` (opt-in), `.psd`/`.rar`, strips `[HASH]` duplicates, and defaults to `skip-ambiguous` collision quarantine.
- `compiler/tests/{test_unityfs_and_assets,test_xunity_ui_and_credits,test_story_and_textures,test_packager_and_validate}.py` — 4 lean pytest files covering all caught defects and tampering detection.

### 4. Automated Pack CI (`.github/workflows/pack-ci.yml`)
- `compiler-unit-and-contract` — Runs `pytest compiler/tests -v`, generates synthetic pack via `python3 -m eris_compiler.contract_fixture`, validates against `eris-pack.schema.json`, builds `runtime/` host `test_translation_store`, and executes it with `ERIS_CONTRACT_FIXTURE_DIR`.
- `build-en-pack` (`workflow_dispatch` / weekly `schedule`) — Shallow-clones `ImaterialC/PriconneRe-TL`, caches `master_jp.db`, runs `eris-compile build --fetch-master-db`, runs strict `validate-pack --verify-font-objects`, and uploads private CI artifacts.

---

## Local Sanity Check Executed
- `py_compile` across all 21 Python files under `compiler/`: **PASS**
- `json.loads` across `eris-pack.schema.json`, `priconne-retl-en.json`, `master_queries.json`: **PASS**
- Verified `master_queries.json["unit_data"]` structure has no `WHERE`/`JOIN` (confirming `contract_fixture._write_mini_master_db` SQL generation is valid): **PASS**

## Test Focus
- `Runtime CI`: `test_translation_store` (`**` zero- and multi-segment matches, `global -> ** -> * -> exact` composition, `ui_paths["*"]` fallback, empty `origJp` guard) + Android NDK r27 build & 16 KB ELF alignment.
- `Pack CI` (`compiler-unit-and-contract`): `pytest` suite + `contract_fixture` → `ERIS_CONTRACT_FIXTURE_DIR` C++ `eris_core` parity run.
- `Pack CI` (`build-en-pack` via `workflow_dispatch`): Live `ImaterialC/PriconneRe-TL` build — inspect `build-report.json` (`included_fonts`, `skipped_fonts`, `rerouted_font_dir_stories`, `quarantined_ambiguous_textures`, `preserved_credit_keys`, `story_dict` count, `font_warnings`).

## Remaining Chores / Verification (Unverified Locally)
- Open PR from `feat/phase2-compiler` → `main` and confirm green `Runtime CI` + `Pack CI`.
- Run `Pack CI` `workflow_dispatch` smoke build against live `ImaterialC/PriconneRe-TL` (first with `skip_textures=true` if desired, then full) and review `build-report.json`.
- Note: C++ compiler and `pytest`/`UnityPy` were **not** run locally (no local C++ toolchain / stop-after-coding policy).
- Nuances flagged for review:
  1. `ui_and_const.py` sets `"global": {"font": "font_base.unity3d"}` from `priconne-retl-en.json` — verify during Phase 4 hardware testing whether `font_base.unity3d` contains Japanese glyphs or if global font assignment behaves as expected with `FontManager::CurrentFontSupportsJapanese()`.
  2. In `test_xunity_ui_and_credits.py`, `validate_placeholder_parity` uses a strict regex; verify against live `PriconneRe-TL` `build-report.json` that no legitimate credit or UI strings are unexpectedly skipped.
  3. `pack-ci.yml` `build-en-pack` caches `master_jp.db` using `github.run_id` + `restore-keys`; consider adding a weekly date key or content hash if you want to reduce cache churn.
  4. `eris-compile` does **not** fetch `consttext` in `build-en-pack` by default (`const_text.json` will be `{}` unless `--dumps-dir` seed or `--fetch-const-text` is passed), while `ui_paths.json["*"]` still serves static UI strings.
  5. Consider adding a root `.gitignore` entry for `**/__pycache__/` and `*.py[cod]` in a follow-up chore PR (not touched here to stay minimal).
