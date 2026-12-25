# Repair Report — `v1.5.0` Track 2 Ruler Tier-Label Draw Order (`_draw_single_pixel_ruler`)

- **Date:** 2026-12-25
- **Repo / Base:** `ImaterialC/Misora-Editor` @ `main` `66a91bfd0a2b2aec5779e9a295bdd7f10dc430af` (uncommitted working tree with Track 2 source + Chores' partial test/doc updates)
- **Root Cause:** In `misora.py:_draw_single_pixel_ruler()`, the tick loop rendered generic decade labels (`0, 10, 20, 30, 40, 80, ...`) *before* the tier boundary markers, advancing monotonic `last_label_right` past `x74` and causing the overlap guard to delete all 5 tier labels (`54d`, `59`, `66`, `74`, `75+`).

## Changes

- `misora.py` (`_draw_single_pixel_ruler`, lines 9629–9690):
  - Replaced monotonic `last_label_right` tracking with interval-overlap tracking (`occupied_spans: List[Tuple[int, int]]`).
  - Reordered rendering so priority tier boundary lines and labels (`54d`, `59`, `66`, `74`, `75+`) draw and reserve bounding boxes *first*, before generic ticks and decade labels (`0, 10, 20, 30, 40, 80, ...`).

## Verification

- `py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_v15_s02_fonts_ruler_metrics.TestV15S02FontsRulerMetrics.test_probe_3_measure_font_uses_prefs_and_ruler_stays_constant tests.test_v15_s09_core_fixes_54d.TestV15S09CoreFixes54d.test_probe_4_shared_54d_reference_pixel_contract_and_box0_immunity` → **`Ran 2 tests in 13.523s — OK`**.
- **Unverified / Remaining:** Full focused test set (77+ tests), remaining live Tk suites, 43 Hosted CI headless suites, BOM-safe compile, Rule 22 check, `N-4` symbol index regeneration/`--check`, zero-`.pyc` check, `DEC-04` icon diff, and Git commit/merge/push.

## Test Focus

- Confirm `54d`, `59`, `66`, `74`, `75+` are always rendered and pairwise non-overlapping across font sizes `10`, `11`, `14`, `18` and Light/Dark themes.
- Confirm generic decade labels (`0`, `10`, `20`, `30`, `40`, `80`, ...) still render wherever they do not overlap reserved tier label spans.

## Remaining Chores

- Re-run and finish remaining Track 2 test additions, doc sync, `MISORA_SYMBOL_INDEX.md` regen + `--check`, compile/Rule 22/zero-`.pyc`/`DEC-04`, all 43 Hosted CI suites, and all targeted live Windows Tk suites.
- If 100% green: commit on `feat/v150-track2-pa04-ruler-autowrap`, merge into `main`, push `origin main`, and publish verification report to `ImaterialC/A`.
