# Leave-it-to-Mimi — Glossary v4 Chores & Test Verification Report

**Date:** 2026-12-23  
**Repo:** `ImaterialC/Leave-it-to-Mimi` (uncommitted working tree on `main @ 2c82602`)  
**Profile:** `v4-safe-external-1` (native multi-file `manifest.json` + 9 domains, zero v3 monolith shims)

---

## Summary

- Fixed remaining synthetic fixture issues in `tests/test_glossary_v4_core.py` and `tests/conftest.py` (native v4 glossary directory).
- Restored 3 already-passing tests from `tests/archive/v2v3_legacy/` (`test_skill_constant_folding.py`, `test_xuat_codec_and_forms.py`, `test_m_skill_01_slice1b.py`).
- Ported 3 core suites to native v4 (`test_reset.py`, `test_runner_pipeline.py`, `test_worker_protocol_v2.py`).
- **Real bug caught & fixed:** `src/mimi/xuat/seeder.py:204` referenced undefined `is_v3` instead of `is_v4` (would have raised `NameError` during corpus seeding in `run_full_pipeline`).
- Verified full active suite and real `PriconneRe-TL` Glossary v4 + `master_cdb_derived.db` resolution.

---

## Verification Evidence

### 1. Active pytest suite
Command: `py -3.12 -m pytest -q --tb=short --ignore=tests/archive`  
Result: **63 passed, 0 failed (`4.71s`)**

Active test files (7):
- `tests/test_glossary_v4_core.py`
- `tests/test_m_skill_01_slice1b.py`
- `tests/test_reset.py`
- `tests/test_runner_pipeline.py`
- `tests/test_skill_constant_folding.py`
- `tests/test_worker_protocol_v2.py`
- `tests/test_xuat_codec_and_forms.py`

### 2. Real Glossary v4 validation
- Source: `c:\[Gacha]\PriconneRe-TL\docs\glossary`
- `validate_tree`: **0 errors, 0 warnings**
- `tree_sha256`: `fb229410cb1abf4204fc140ec8a8bd5037cc03d1a5e7269388d736f63238e143`

### 3. Real `master_cdb_derived.db` resolution
- Source: `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`
- SHA-256: `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562` (matches reference replay)
- `units`: **465** | `comment_sources`: **470** | `unresolved_sources`: **0** | `unresolved_dialogue`: **0**

---

## Changes Made in This Pass

| File | Change |
|---|---|
| `src/mimi/xuat/seeder.py` | Fixed `if is_v3:` → `if is_v4:` (line 204 `NameError`). |
| `tests/conftest.py` | Replaced legacy `glossary.json` v2 fixture in `create_synthetic_priconne_tl` with a valid native v4 glossary tree (`manifest.json` + 9 domain files, 10 locked honorific slots, `TL_NOTE_LEAK` guardrail). |
| `tests/test_glossary_v4_core.py` | Fixed `TL_NOTE_LEAK` raw string escaping, exact 10 honorific slots, valid `"voice"` dict, and 6 primary + 6 secondary `unit_comments` rows (`103601` → `103631`). |
| `tests/test_reset.py` | Updated synthetic glossary fixture to `manifest.json` and asserted `is_dir()` + `manifest.json` `is_file()`. |
| `tests/test_runner_pipeline.py` | Added required `binding_sha256` to synthetic WebAI response JSON. |
| `tests/test_worker_protocol_v2.py` | Updated profile check (`v4-safe-external-1`), multi-unit cohesive window packing expectations, and v4 `speakers` / hoisted `spk` wire assertions. |

---

## Remaining Work / Next Steps

- Remaining legacy test files still reside in `tests/archive/v2v3_legacy/` (23 files referencing removed v2/v3 modules `glossary_sync`, `glossary_v3`, `GLOSSARY_PROFILE_V2`/`V3`). Keep archived or selectively port any needed scenarios to v4.
- Commit and push the working tree changes in `ImaterialC/Leave-it-to-Mimi` when owner is ready.
- Proceed to Phase 4 bounded live-AI pilot against a clean `PriconneRe-TL` worktree (`undo` verified independently).
