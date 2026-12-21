# MIMI Skill Constant Folding & `SKILL_NUMBER_CAPTURE` Revert — Verification Report

- **Target Repo**: `ImaterialC/Leave-it-to-Mimi` (baseline `main` @ `f0c7418e1806cd8dfc20fe040d4e3d6fef973558`)
- **Handoff Report**: [2026-12-21_MIMI_Skill_Constant_Folding_Coding_Handoff.md](https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_Skill_Constant_Folding_Coding_Handoff.md)
- **Overall Result**: **PASS** (with pre-existing `verify-pilot` `SAMPLES[1]` note documented below)

## Test & Chore Changes
- Updated `SKILL_NUMBER_CAPTURE` assertions back to `r"(\d+)"` (and asserting `"12.5"` does not match):
  - `tests/test_phase6_regressions.py` (lines 134–136)
  - `tests/test_production_improvements.py` (lines 412–415)
- Added `tests/test_skill_constant_folding.py` (5 unit tests):
  - `test_infer_verified_constant_value_types_and_exclusions` (types `10`, `16`, `38`, `72`, `96` including non-empty `level_up_disp_raw`; exclusions for `30.1` non-integer, scaling nonzero, `<= 0`, types `90`, `1`, `102`)
  - `test_rewrite_skill_en_placeholders` (literal substitution + sequential renumbering + validation errors)
  - `test_group_ready_popups_splits_units_with_different_constants_and_preserves_metadata` (unit split + distinct `cast_time`/`duration` + folded `jp_popup` + `(\d+)` regex)
  - `test_overlap_guard_unfolds_only_conflicting_slot` (`1137012`/`1137212` pattern keeps `600` folded while unfolding conflicting TP slot)
  - `test_sync_skill_state_deterministic_verified_upgrade_and_stale_fallback` (automatic sync via missing `constant_folding_version`, 1-to-1 `VERIFIED` upgrade with no zombie `removed=True` entry, split-group `STALE`+`prior_en` fallback)

## Verification Results

### 1. Unit Tests (`pytest`)
- Full suite: `355 passed`, 3 new-test fixture errors (missing `SkillDbProvenance` kwargs in `_make_inv`) fixed immediately.
- Re-run of updated/new test files (`tests/test_skill_constant_folding.py`, `tests/test_phase6_regressions.py`, `tests/test_production_improvements.py`): **`21 passed in 3.97s`** (effective total: **358/358 passed**).

### 2. Real-DB `sync_skill_state(cfg, force=False)`
- **Before sync**: `fold_ver=None`, `1,345` groups, `39` `VERIFIED`, `1,306` `PENDING`, `0` `STALE`, `0` `HELD`.
- **After sync (`force=False`, auto-triggered)**: `changed=True`, `constant_folding_version=1`, `1,372` active groups (`1,293` single-unit, `79` multi-unit shared), `1,333` `PENDING`, `0` `STALE`, `0` `HELD`.
- **Existing `VERIFIED` continuity**: **`39 / 39`** preserved (`23` same-GID retained + `16` deterministically upgraded & `.NET`-verified with new GID), **`0`** zombie `removed=True` entries.
- **Global collision check**: **`0`** regex overlap collisions across all `1,372` active groups.
- **Capture syntax check**: **`0`** `VERIFIED` compiled rules contain old `(\d+(?:\.\d+)?)`.
- **Second `sync_skill_state(cfg, force=False)`**: `changed=False` (idempotent fast no-op).
- Backup saved to session scratch directory (`state.before_fold.json`).

### 3. 10-Character Dry-Run Export Plan Check (`build_export_plans`, `defer_manual_review_names=True`)
All 10 target files produced clean `(\d+)` captures, `$1..$5` replacements, and folded constant literals (no writes performed to `PriconneRe-TL`):
- `Daring Tact_141301.txt`: `被クリダメを3％アップ` -> `by 3% (18s)`, `自分のＴＰを30回復` -> `Restores 30 of own TP.` (3 skill rules)
- `Almond Eye_141101.txt`: `6％`, `1％`, `固定量で150回復`, `100回復` (3 skill rules)
- `Gold Ship_141001.txt`: `6％` (both branches), `1000回復` (3 skill rules)
- `Kururu(Christmas)_141901.txt`: `100アップ`, `3％アップ`, `500回復`, `100回復` (3 skill rules)
- `Akari(Angel)_113701.txt`: `400アップ`, `600アップ`, conflicting `ＴＰを(\d+)回復` kept dynamic (3 skill rules)
- `Yui_100201.txt` (4), `Akari_100601.txt` (4), `Kyouka_103601.txt` (2), `Hiyori_100101.txt` (2), `Anna_100901.txt` (2): all clean.

### 4. `mimi skill verify-refs` & `mimi skill verify-pilot`
- `py -3.12 -m mimi skill verify-refs`: **PASS** (`12/12` references, `akari_ok: True`, `0` errors).
- `py -3.12 -m mimi skill verify-pilot`: `references: 12`, `groups: 15`, `shared_owners: 22`, **`generated: 0`** (`holds: ["INCOMPLETE_COVERAGE", "MATCH_FAILURE"]`, exit 5).
  - **Root cause (pre-existing since `4c94e4b`)**: `pilot_specs.py` `SAMPLES[1]` contains `"+25.5"`, `"-36"`, `"4,567"`, `"１，２３４"`, `"８９"`, which cannot match `SKILL_NUMBER_CAPTURE = r"(\d+)"`. Not caused by constant folding; `pilot_specs.py` `OWNERS` pins and Slice 1A/1B invariants remain intact.
