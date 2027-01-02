# Misora v1.6.12 — 24-Thread Parallelism, Static CLI Bar, 80-File Wrap Revert, 44/44 LipSync Partial JP & Flat UX Report

- **Date:** 2027-01-02
- **Target Repo:** `D:\Misora-Editor` (uncommitted working tree on `main @ e3fd2cee`, `__version__ = "1.6.12"`)
- **Plan Reference:** [`2027-01-02_V1612_24Thread_Progress_LipSync_Batch_Fix_Plan.md`](https://github.com/ImaterialC/A/blob/main/Misora/Plans/2027-01-02_V1612_24Thread_Progress_LipSync_Batch_Fix_Plan.md)
- **Live Data Safety:** Strictly read-only on `C:\[Gacha]\PriconneRe-TL`, `D:\CDN`, and `D:\Reference\Misora-Reference`; all write proofs executed on disposable `%TEMP%` copies and cleaned up.

## Summary of Changes (18 Files)

1. **Dispatch Visibility & PA-04 Anti-Overflow Guard**
   - [`core/story_launcher.py`](file:///d:/Misora-Editor/core/story_launcher.py): Wired `_confirm_preflight()` (`W=Wrap | B=Auto Box`) into Option 9 Resend/Resume (`_start(..., run=run)`), keeping `word_wrap=False` and `auto_insert_box=False` defaults intact.
   - [`core/repair_session.py`](file:///d:/Misora-Editor/core/repair_session.py): `_prompt_transport(cfg_path=...)` displays current `Auto Word Wrap` and `PA-04 Auto Insert Box` state on both full-session Repair Dispatch and `manage_active_jobs_cli()`.
   - [`core/story_apply.py`](file:///d:/Misora-Editor/core/story_apply.py): Added `skipped_out` reporting (`PA04_SPLIT_SKIPPED_MULTISEG`, `PA04_SPLIT_SKIPPED_HAZARD`) in `apply_auto_insert_boxes()` and wired warning logging in `rebuild()`.

2. **ADV Word-Wrap Revert & Loop Elimination**
   - [`core/bundle_integrity.py`](file:///d:/Misora-Editor/core/bundle_integrity.py): Added `_split_edge_breaks()` and shared `_plan_slot_unwrap()` to unwrap inner body breaks while preserving leading/trailing native `\n`. Added `Health.revertable_wrap_slots` and locked `Health.can_revert_wrap` to exact planner eligibility so zero no-op `"Nothing written"` loops can occur.

3. **Static 1-Line CLI Loading Bar & UnityPy Warning Suppression**
   - [`core/story_progress.py`](file:///d:/Misora-Editor/core/story_progress.py): Rewrote TTY rendering with Windows VT100 (`ENABLE_VIRTUAL_TERMINAL_PROCESSING`) `\r\x1b[2K`, control-char stripping, `unicodedata.east_asian_width()` column clamping to `max(20, cols - 2)`, and ASCII fallback for legacy non-VT Windows ConHost.
   - [`core/bundle_io.py`](file:///d:/Misora-Editor/core/bundle_io.py): Unconditionally suppressed `UnityVersionFallbackWarning` (`"No valid Unity version found..."`) across main and child worker processes.

4. **True 24-Thread / 24-Process Multi-CPU Parallelism Across All Parsers**
   - [`core/story_parallel.py`](file:///d:/Misora-Editor/core/story_parallel.py): Raised `DEFAULT_CPU_CAP = 24`; `default_cpu_workers(0)` now uses all available cores up to 24. Added picklable `init_validate_worker`, `validate_episode_worker`, and `parse_integrity_bundle_worker`.
   - [`core/story_workflow.py`](file:///d:/Misora-Editor/core/story_workflow.py): Added $O(N)$ `_arc_index(run)` (eliminating the $O(N^2)$ `arc_overview` bottleneck in `replay()`), removed `min(8, ...)` caps, and wired `prepare()` `Validating job` to 24-process `parallel_process_map` with automatic thread fallback for mocked tests.
   - [`core/bundle_integrity.py`](file:///d:/Misora-Editor/core/bundle_integrity.py) & [`core/translation_inspector.py`](file:///d:/Misora-Editor/core/translation_inspector.py): Wired 24-process `parse_integrity_bundle_worker` pre-parsing into `check_integrity_with_views()` and `inspect_translations()`.
   - [`core/story_config.py`](file:///d:/Misora-Editor/core/story_config.py), [`core/story_dispatch.py`](file:///d:/Misora-Editor/core/story_dispatch.py), [`core/search_engine.py`](file:///d:/Misora-Editor/core/search_engine.py), [`core/xuat_index.py`](file:///d:/Misora-Editor/core/xuat_index.py): Raised/removed `8`/`16` worker caps to `24`.

5. **44/44 Partial-JP LipSync Detection & Zero `MISORA_GLOBAL_*` False Alarms**
   - [`core/repair_plan.py`](file:///d:/Misora-Editor/core/repair_plan.py): Added `_is_safe_lipsync_inplace()` and `_try_base_l_translate()`, enabling safe Base L in-place JP translation for `GLOBAL_DERIVATIVE` with matching JP layout (38 `Legacy_Global\lipsync_love_Partial\` files) and slot-aligned timing-metadata LipSync (`lipsync_love_1033`), plus `Healthy` classification for fully English JP-layout `GLOBAL_DERIVATIVE` (`lipsync_gacha_1079`) without requiring `MISORA_GLOBAL_*`.
   - [`core/repair_session.py`](file:///d:/Misora-Editor/core/repair_session.py): Prevented `row.status == "REVIEW"` from overriding `decision.action == "Healthy"` in `classify_triage_entry()`.

6. **Legacy Journal Compatibility, Dynamic Folder-Pair Duplicates & Flat Hub UX**
   - [`core/repair_state.py`](file:///d:/Misora-Editor/core/repair_state.py): Added `_COMPAT_RULES = frozenset({"global-repair-3.1", RULES})` so legacy `movie_210200501.json` loads with 0 warnings and upgrades cleanly on `save()`.
   - [`core/repair_duplicates.py`](file:///d:/Misora-Editor/core/repair_duplicates.py) & [`ui/dialogs/bundle_audit_common.py`](file:///d:/Misora-Editor/ui/dialogs/bundle_audit_common.py): Added dynamic `PATTERN_FOLDER_PAIR` 1-click batch resolution for any 2-folder duplicate pair.
   - [`core/story_launcher.py`](file:///d:/Misora-Editor/core/story_launcher.py): Added `Backup & Remove (.bak)` for defective protected files, stopped commit no-op loops, printed explicit `Backups (.bak) saved in: <audit.backups>` path, added batch review actions, and added flat `Search / Inspect Any File`.
   - [`__init__.py`](file:///d:/Misora-Editor/__init__.py): Bumped `__version__ = "1.6.12"`.

## Real-Machine Empirical Proofs (Windows, Python 3.12, 24 Logical Cores)

| Check | Command / Scope | Observed Result |
|---|---|---|
| Syntax check (`compile`, UTF-8-SIG) | All 18 modified `.py` files (`-B -W error::SyntaxWarning`) | **PASS** (`18/18` files, 0 warnings, 0 new `.pyc`) |
| 24-Core `Validating job` | `6,664` live episodes (`20261231-6ea385b499`, read-only) | **`14.09s`** (`473.0 ep/s`) — down from ~15:07 ETA (**~64x faster**) |
| 24-Core Live Integrity Scan | `2,965` live bundles (`C:\[Gacha]\PriconneRe-TL` + `D:\CDN`, state in `%TEMP%`) | **`20.46s` scan / `31.42s` total w/ Session** (down from 71–87s), **0 `UnityVersionFallbackWarning`**, bucket sum `2,965 == 2,965` |
| 44/44 LipSync Partial JP | All `222` live LipSync bundles (read-only) | **`{'HEALTHY': 178, 'UNTRANSLATED_JP': 44}`**, **`0`** `NEEDS_REVIEW`, **`0`** `MISORA_GLOBAL_*` errors |
| Word-Wrap Revert E2E | Disposable `%TEMP%` copy of all `79` revertable `AUTO_WRAP` live ADV bundles | **`79/79` OK (`0` fail)**, `79` `.bak` backups verified, `remaining_revertable=0` (0 loop; 6 files preserve native multi-line inner breaks safely) |
| Legacy `global-repair-3.1` Journal | Read-only load of live `D:\Reference\Misora-Reference\.local` | **6/6 loaded, 0 warnings** (`movie/movie_210200501` `Pending CDN Translation` preserved) |
| Static 1-Line Progress Bar | Narrow 60-col TTY mock + CJK wide chars + embedded `\r\n` | **PASS** (`0` leaked newlines, all frames `<= cols - 2`) |

## Handoff Summary

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: __init__.py (1.6.12), core/bundle_io.py, core/story_progress.py, core/story_apply.py, core/story_parallel.py, core/story_workflow.py, core/story_config.py, core/story_dispatch.py, core/search_engine.py, core/xuat_index.py, core/bundle_integrity.py, core/translation_inspector.py, core/repair_plan.py, core/repair_state.py, core/repair_duplicates.py, core/repair_session.py, core/story_launcher.py, ui/dialogs/bundle_audit_common.py
- Test Focus: (1) Unit/regression tests for _split_edge_breaks/_plan_slot_unwrap + can_revert_wrap lock on leading-\n ADV slots, (2) 24-core ProcessPool worker & fallback parity in story_workflow.prepare / bundle_integrity / translation_inspector, (3) LipSync GLOBAL_DERIVATIVE Base-L partial-JP + Healthy fallback without MISORA_GLOBAL_*, (4) global-repair-3.1 journal compatibility, (5) PATTERN_FOLDER_PAIR duplicate batch resolution, (6) static 1-line ProgressBar visual-width clamping & UnityVersionFallbackWarning suppression, (7) Option 9 preflight W/B visibility & PA04_SPLIT_SKIPPED_* warnings.
- Remaining Chores: Add focused headless regression tests in tests/test_integrity_global_repair_redesign.py, run Tier 1 & Tier 2 suites + Ruff E9,F, sync CHANGELOG.md / PROJECT_STATE.md / docs/architecture/ARCHITECTURE.md + regenerate N-4 symbol index, then commit/PR via authorized branch flow.
```
