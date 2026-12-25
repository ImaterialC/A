# Implementation Report — `v1.5.0` Track 2 (`WISH-08`, `WISH-01`, `WISH-07`)

- **Date:** 2026-12-25
- **Repo / Base:** `ImaterialC/Misora-Editor` @ `main` `66a91bfd0a2b2aec5779e9a295bdd7f10dc430af` (uncommitted working tree ready for Chores verification, commit, merge, and push)
- **Plan Reference:** `Misora/Plans/2026-12-25_V150_Track2_PA04_Ruler_AutoWrap_Implementation_Plan.md` (`b285df6`)
- **Version / CI Policy:** `__version__` kept at `"1.4.15.38"`; Hosted CI stays pinned at 43 suites.

## Changes

- **Track 2A (`WISH-08` — `PA-04` Graduation & Artificial-Box-Only Delete)**
  - `core/continuation_box.py`: Added `_PA04_OWNER_UID_ATTR`, `is_artificial_box()`, `delete_artificial_box()` (fail-closed against original/Box-0/invalid/unowned boxes, localized owned & orphaned synthetic `touch#10` cleanup preventing merges across all nested insert/delete orders), and SHA-256 + exact-descriptor fail-closed cross-session registry (`build_artificial_box_descriptors()`, `save_artificial_box_registry_entry()`, `restore_artificial_box_tags()`, `DEF-01` `" "` bundle parity, 500-entry LRU cap).
  - `ui/pa01_layout.py`: Removed `(Experimental)` from `_CONTINUATION_PREFIX`; added `delete_artificial_action_state()`; extended `sync_box_actions()` to sync `_idx_edit_delete_artificial` and conditional Row 2 `lbl_inserted_badge` / `btn_delete_artificial_box`.
  - `ui/mixins/chrome.py`: Renamed `Edit -> Insert Continuation Box` and added `Edit -> Delete Inserted Box` (`Ctrl+Alt+Backspace`, `_idx_edit_delete_artificial`). Preserved 16 callables / 16 `tk.*Var`s.
  - `ui/mixins/panels.py`: Imported `wcag_relative_luminance`; added initially unmapped Row 2 `lbl_inserted_badge` and `btn_delete_artificial_box`; appended empirical tier guide under `Advisory dialogue box ruler marker:` tooltip prefix. Preserved 13 callables / 2 `tk.*Var`s.
  - `ui/mixins/all_script_view.py`: Reused existing `card.lbl_segs` to show `[Inserted]` on artificial boxes; cleared `line_overflow_tier2` alongside `line_overflow`. Preserved 55 callables.
  - `misora.py`: Removed blocking `ask_continuation_box_confirmation` modal and mid-modal drift gate from `on_insert_continuation_box()` (non-blocking hazard toast suffix & logging retained); added `on_delete_artificial_box()`, `<Control-Alt-BackSpace>` shortcut (`_on_misora_shortcut` + `_bind_shortcuts`), `_get_artificial_box_registry_path()`, `_get_file_sha256_safe()`, `open_file()` restore-before-JP-key-registration (`DEC-19`), and `on_save()` registry update for both `.unity3d` and `.v2.txt`.

- **Track 2B (`WISH-01` Multi-Tier Ruler & `WISH-07` Smart Auto Word Wrap)**
  - `core/ruler_tiers.py` (**NEW**, stdlib-only, Rule 22): Added `TIER_1_MAX_DIGITS..TIER_4_MAX_DIGITS`, `TIER_BOUNDARY_DIGITS`, `DialogueTierResult`, `digit_sample()`, `compute_tier_reference_widths()`, `compute_dialogue_tier()` (`4L -> T3/66d`, `5L+ -> T5/75+d`, `effective = max(horiz, vert)`), and WCAG AA `get_tier_palette()`.
  - `core/word_wrap.py`: Added `skipped_tolerance` field on `WrapResult`, `tolerance_max_width_px` + `max_lines` kwargs on `wrap_text()`, and `split_wrapped_lines_into_boxes()` with ordered NGUI tag-stack carry-over across split continuation boxes.
  - `core/__init__.py`: Re-exported `core.ruler_tiers` symbols and `split_wrapped_lines_into_boxes`.
  - `ui/dialogs/common.py`: Added `Smart Options` section to `AutoWordWrapDialog` (`Allow Tier-2 tolerance (55–59d, ≤3 lines)` and `Auto-insert continuation box when >3 lines`, session-remembered, default `False`, disabled Auto-Insert on non-structural bundles) with DPI-safe sizing.
  - `misora.py`: Added `_get_tier_reference_widths()`; upgraded `_measure_dialogue_metrics()` (all 6 legacy keys preserved + additive tier metadata + `tier2_overflow_raw_start`), `_update_char_overflow_indicator()` (Tier 1..5 text/WCAG fg + legacy 6-key mock fallback + dynamic ruler redraw on `(tier, vert_tier)` change), `_apply_overflow_highlights()` (`line_overflow_tier2` amber over `55..59d`, `line_overflow` red over `>=60d` / `>=4L`), `_draw_single_pixel_ruler()` (`54d/59/66/74/75+` bands, suppressed `50/60/70` decade labels, `last_label_right` collision guard, active-tier capacity highlight), and `apply_auto_word_wrap()` (`allow_tier2_tolerance`, `auto_insert_boxes`, descending targets, 4L short-text split fix, combined multi-seg tolerance check, unsplit multi-seg protection, single atomic `DocumentRecordsDelta` when `inserted_boxes > 0`).

- **Syntax / Import Check (Run Once):**
  - `py -3.12 -B -W error::SyntaxWarning` BOM-safe `compile()` on all 10 touched/added Python files + `import core` Rule 22 check (`tkinter` and `UnityPy` absent from `sys.modules`) -> **`COMPILE + RULE 22 OK`**.
  - Unverified: No unit test suites, live Tk suites, symbol index regeneration, or source-project doc updates were run in this coding pass.

## Test Focus

- **Track 2A:**
  - `is_artificial_box` and `delete_artificial_box` fail-closed protection for original unvoiced `print`/`tag`, Box 0, locked artificial boxes, and active undo batches.
  - Byte-exact `Insert -> Delete` and nested `Insert C1 -> Insert C2 -> Delete C1 -> Delete C2` / `Delete C2 -> Delete C1` across spoken, narration, voiced multi-seg neighbor, same-speaker neighbor, pre-choice `#91`, and before `end#125`.
  - Cross-session SHA-256 registry: `.unity3d` blank `DEF-01` `" "` round-trip, `.v2.txt` round-trip, tampered/modified file fails closed (`0` re-tagged), reopened artificial boxes excluded from `_original_jp_by_uid` and Glossary v4 (`DEC-19`), nested `C1`/`C2` `synth_breakers` ownership restore.
  - Graduated modal-free `on_insert_continuation_box()`, Row 2 `[Inserted]` + `Delete Box` show/hide, `Edit -> Delete Inserted Box`, `<Control-Alt-BackSpace>`, All Script `[Inserted]` badge, and `DocumentRecordsDelta` Undo/Redo + weakref teardown.
- **Track 2B:**
  - `compute_dialogue_tier` matrix (`54/1L->T1`, `55/1L->T2`, `59/3L->T2`, `60/1L->T3`, `10/4L->T3`, `66/4L->T3`, `67/4L->T4`, `74/4L->T4`, `75/1L->T5`, `10/5L->T5`) and WCAG `>=4.5:1` contrast for `get_tier_palette()`.
  - Multi-tier ruler labels (`54d`, `59`, `66`, `74`, `75+`), pairwise non-overlap across font sizes `10/11/14/18`, active-tier 4L/5L highlight, `line_overflow_tier2` vs `line_overflow` layering, Box 0 / Preview / All Script / Quick Edit immunity, and legacy 6-key `_measure_dialogue_metrics()` mock fallback.
  - `wrap_text(..., tolerance_max_width_px=w_59)` (`55..59d` `<=3L` preserved with `skipped_tolerance=True`, `>=60d` or `>=4L` wrapped strictly to `54d`), `split_wrapped_lines_into_boxes()` NGUI tag balancing (`[b]`, `[FF0000]`, `[c0-c1]`, `<size=20>`, `[-]`, `[/]`, `[rub:...]`, `{playername}`), and `apply_auto_word_wrap(..., auto_insert_boxes=True)` (4L short-text split, single atomic `DocumentRecordsDelta` Undo/Redo, multi-seg combined tolerance & unsplit guard, `LipSyncOthersDocument` disabled).
- **Governance / Mixin Locks:** `test_mod_03`, `test_mod_06`, `test_mod_07`, `test_mod_10`, `test_stab_w2_03_t08b1_narrow_reachability`, `test_v15_track1_core_bugfixes`, Rule 22, `DEC-04` icons untouched, `__version__ == "1.4.15.38"`, 43 Hosted CI suites.

## Remaining Chores

- Update intentional test pins in `tests/test_pa01_layout_contract.py`, `tests/test_pa01_layout_helpers.py`, `tests/test_pa04_headless_contract.py`, `tests/test_pa04_live_tk.py`, `tests/test_v15_s02_fonts_ruler_metrics.py`, `tests/test_v15_s09_core_fixes_54d.py`, and `tests/test_t04_overflow_line4_numerator.py`.
- Add new Track 2 unit and live Tk tests inside existing suites (do NOT register a 44th CI suite).
- Update `docs/project/MANUAL_QA.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/project/FEATURES.md`, `docs/project/MILESTONES.md`, `docs/project/DECISIONS.md` (`DEC-08` amendment), and `PROJECT_STATE.md`.
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` and run `--check`.
- Run BOM-safe compile, zero-`.pyc` check, all 43 Hosted CI headless suites, and targeted live Windows Tk suites.
- If 100% green: commit on a Track 2 branch, merge to `main`, push `origin main`, and publish verification report to `ImaterialC/A`.


## Addendum — Owner Multi-Select Artificial Delete Amendment (`958a4fa`)

- `core/continuation_box.py`: Added nested trailing breaker `_pa04_owner_uid` transfer when inserting `Cont2` immediately after `Cont1` before a synthetic trailing `touch#10` (ensures byte-exact nested `Delete C2 -> Delete C1` and `Delete C1 -> Delete C2`).
- `ui/pa01_layout.py`: Extended `delete_artificial_action_state(app)` and `sync_box_actions(app)` to support `_selected_boxes` (partitioning deletable vs original/locked; `lbl_inserted_badge` stays tied to active pointer; `btn_delete_artificial_box` switches label to `Delete Selected (N)` when multi-selecting deletable artificial boxes; fails closed when selection contains 0 deletable artificial boxes).
- `misora.py`: Updated `on_delete_artificial_box()` to support `_selected_boxes` in descending order inside **ONE atomic `DocumentRecordsDelta`**, preserving original/locked boxes, remapping surviving `_selected_boxes` / `_locked_box_uids` by UID, preserving `old_is_box0` when deleting selected boxes from Box 0, and reporting deleted + protected/locked skipped counts. `on_insert_continuation_box()` strictly remains single-pointer (inserts exactly 1 box, ignores `_selected_boxes`).
- Compile re-check: `AMENDMENT COMPILE OK`.
