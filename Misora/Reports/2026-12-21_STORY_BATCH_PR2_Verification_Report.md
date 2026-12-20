# STORY-BATCH-01 (Option A Phase A3 / PR 2) — Verification Report

- **Date:** 2026-12-21 (WIB)
- **Source Repo:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`)
- **Branch:** `feature/story-batch-cli` (branched cleanly off `origin/main@0a292a381dd3cd0120455cd12f5a7ea859775dd7`; left uncommitted per local `.agents/rules/misora-reference-delivery.md` — NO commit/push in `D:\Misora-Editor`, NO PR opened, NO merge)
- **Approved Plans:**
  - `Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md` (`cade3bda`, Revision 4)
  - `Misora/Plans/2026-12-21_STORY_BATCH_PR2_Implementation_Plan.md` (`9f8f4be`)
- **Core Report:** `Misora/Reports/2026-12-21_STORY_BATCH_PR2_Core_Implementation_Report.md` (`c5ea65b`)
- **Internal Code Version:** `__version__ = "1.4.15.38"` (UNTOUCHED)
- **Export Count Pin:** `core/glossary_plugin/__init__.py` untouched (`85` exports)
- **`PROJECT_STATE.md` Size:** `10,259` bytes (`<= 15,360` bytes: PASS; untouched)
- **Overall Status:** **PASS — READY FOR COMMIT / PR / REVIEW**

## Real-Program Verification Output (`py -3.12 -B -W error::SyntaxWarning`)

1. **Fresh-process zero-Tk / zero-UnityPy / zero-`misora` import & `--help` guard:**
   - `python -B -m core.story_batch --help` → exit `0`, lists `{extract,export,verify,rebuild}`.
   - Import probe → `FORBIDDEN: []`, `EXPORTS: 38` (none of `tkinter`, `_tkinter`, `UnityPy`, `misora`, `ui` loaded).
2. **Real-Program UnityPy E2E Merge Gate (Disposable scratch copies only; `7023000.unity3d` & `glossary.json` untouched):**
   - `UnityPy` version: **`1.25.0`** (emitted expected `UnityVersionFallbackWarning` defaulting to `2021.3.20f1`).
   - Original bundle SHA-256: `2b601d303dc5cf6909259d6987fa9fa07bb9301d7de0b4c2d6fda4e36dbfe0f2` (verified unchanged before & after).
   - Original glossary SHA-256: `0c2777a8efa51f9c2efeb115023217e0c1f1f50fec6d6028b70d47505e8864e3` (verified unchanged before & after).
   - `PASS 1`: `extract` (`boxes=33`, `multiseg=30`, `path_id='-839459561337789838'`, canonical string signed-64, zero `Record.uid`).
   - `PASS 2`: `export --max-boxes 20` (`parts=20+13`, `meta=3` in Part 1, pinned `glossary_snapshot.0c2777a8efa5.json`, zero `Record.uid`).
   - `PASS 3`: `verify` passed via pinned snapshot despite mutated disposable live glossary (`dlg_changed=18`, `meta_changed=2`); single outer backtick fence accepted.
   - `PASS 3b`: explicit drifted `--glossary` rejected (exit `2`).
   - `PASS 4`: `rebuild` + independent UnityPy reopen (`non_target=3` object hashes intact, `DEF-01` fixed-point `raw_script == B == reopened.to_binary()` OK, `xu003_clean=True`, `reopen_verified=True`, source untouched).
   - `PASS 5`: create-if-absent rejected pre-existing destination (exit `2`); `--overwrite` succeeded (exit `0`).
   - `PASS 6`: `--locked-boxes` + `--no-metadata` export (`excluded_locked=2`, `meta=0`, `dialogue=31`).
   - `PASS 7`: red-team suite PASS — `XU003` leak rejected (exit `2`), multi-fence smuggling rejected (exit `2`), blank Box 0 metadata rejected (exit `2`), dropped Box 0 metadata token rejected (exit `2`), dialogue `TOKEN_DROP` produced typed `soft_flag` + `review_sha256` gate (unaccepted exit `2`, stale digest exit `2`, matching `--accept-soft-flag-codes` + `--review-sha256` exit `0`).
   - `PASS 8`: tampered `binding_sha256` rejected (exit `2`).
   - Result: **`ALL_E2E_PASS`** (23 s).

## Contract Test Suite, CI Pins & Documentation Updated

- **New pure-stdlib Hosted CI suite:** `tests/test_story_batch_headless_contract.py` (6 tests; zero `UnityPy`, zero `.unity3d` fixtures; fake in-memory UnityPy env over real `StoryDocument.to_binary()` / `from_binary()`):
  - Fresh-process zero-Tk / zero-UnityPy import & `--help`.
  - Outer-fence hardening (single clean backtick fence with literal `~~~` accepted; mismatched/multi-fence rejected), metadata-only gating, out-of-order/duplicate/inline/indented metadata rejected.
  - Raw `..` traversal rejected before CWD join.
  - Multi-`TextAsset` fail-closed + `--asset-name` selector + duplicate `m_Name` rejection + signed 64-bit string `path_id`.
  - Full pipeline: pinned snapshot surviving live edits, Box 0 metadata `TOKEN_DROP` hard-reject, dialogue `TOKEN_DROP` typed `soft_flag` + `review_sha256` gate, create-if-absent vs. `--overwrite`, and metadata-only bundle round-trip.
  - Sparse `--locked-boxes` + `--require-all-locked-rows` + Box 0/bool/extra-row rejection.
- **5 CI suite-count pins (`38 -> 39`, `__version__ = "1.4.15.38"` unchanged):**
  1. `.github/workflows/ci-headless.yml` (added `tests.test_story_batch_headless_contract`)
  2. `tests/test_pa04_headless_contract.py` (`38 -> 39`)
  3. `tests/test_pa05b_headless_contract.py` (`38 -> 39`)
  4. `tests/test_mecab_ruby_headless_contract.py` (`38 -> 39` + literal `"len(registered), 39"`)
  5. `tests/test_glossary_v3_headless_contract.py` (`38 -> 39`, added `tests.test_story_batch_headless_contract`)
- **Documentation & Index:**
  - `docs/project/DECISIONS.md`: minted `DEC-29` (Headless Story Batch CLI & Local Workpack Persistence) and cleaned stray blank lines around `DEC-27`/`DEC-28`.
  - `docs/specs/TECHNICAL_SPEC.md`: added `STORY-BATCH-01` contract bullet under Canonical Glossary v3.
  - `docs/architecture/ARCHITECTURE.md`: added `core/story_batch/` ownership row and updated `core/story_glossary.py` row.
  - `docs/architecture/MISORA_SYMBOL_INDEX.md`: regenerated via `tools/generate_symbol_index.py`.

## Postchecks

- **BOM-safe in-memory `compile()` (`py -3.12 -B -W error::SyntaxWarning`):** `COMPILE_OK: 10` files.
- **Full 39-suite headless CI matrix (`.github/workflows/ci-headless.yml`):**
  - `CI_SUITES: 39`
  - `Ran 417 tests in 16.974s`
  - **`OK (skipped=1)`** (0 failures, 0 errors)
- **Symbol Index Check (`py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check`):**
  - `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`
- **Bytecode Hygiene:** `STORY_BATCH_PYC: []` (zero `.pyc` created for `core/story_batch/` or `tests/test_story_batch_headless_contract.py`).

## Untouched Boundaries

- `misora.py`, `ui/`, `core/bundle_io.py`, `core/story_glossary.py`, `core/glossary_plugin/__init__.py` (`85` exports), `__init__.py` (`1.4.15.38`), and `PROJECT_STATE.md` (`10,259` bytes) were not modified.

## Next Step

- Owner/Lead reviews the uncommitted diff on `feature/story-batch-cli` in `D:\Misora-Editor`, commits/pushes the branch, and opens PR 2 against `main`.
