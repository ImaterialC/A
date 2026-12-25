# Lead Plan Review — `v1.5.0` Track 2 (`PA-04` Graduation, Artificial-Box Delete, Multi-Tier Ruler & Smart Auto Word Wrap)

- **Verdict:** **`READY WITH 1 OWNER AMENDMENT` — Track 2A Approved for Immediate Core/GUI Coding**
- **Reviewed Plan:** `ImaterialC/A` `Misora/Plans/2026-12-25_V150_Track2_PA04_Ruler_AutoWrap_Implementation_Plan.md` (`b285df6f9abc63d114b0ba9f7e2b334f522778e0`)
- **Verified Baseline:** `ImaterialC/Misora-Editor` `main@66a91bfd0a2b2aec5779e9a295bdd7f10dc430af` (Track 1 + PA-01 guard + N-4 green across all 43 Hosted CI suites + `test_v15_track1_core_bugfixes`: 443 PASS / 2 SKIP / 0 FAIL)
- **Version & CI Policy:** Keep internal `__version__ = "1.4.15.38"` and 43 Hosted CI suites during Tracks 2A and 2B.

## 1. Lead Decisions on Smart Agent's 3 Review Items

1. **2-PR Split (`Track 2A` -> `Track 2B`) — APPROVED:** Execute Track 2A (`WISH-08`) first, merge and verify cleanly, then immediately launch Track 2B (`WISH-01` + `WISH-07`).
2. **Option A Cross-Session Artificial-Box Registry (`misora_artificial_boxes.json` beside `CONFIG_PATH`, SHA-256 + 100% exact descriptor match, fail-closed) — APPROVED:** Zero `.unity3d` binary mutation, zero game-folder clutter, automatic `CONFIG_PATH` test isolation, and handles `DEF-01` blank `""` / `" "` parity cleanly.
3. **Intentional Test-Pin Updates & All 9 Engineering Catches — APPROVED:** Especially catching the Windows SAS `Ctrl+Alt+Delete` trap (`Ctrl+Alt+Backspace` is the right chord), `_pa04_owner_uid` nested breaker ownership transfer, `still_over_3`/`total_targets` key parity, 4-line short-text split trigger, `DEC-19` reopen JP-key exclusion, and ruler decade-label collision suppression.

## 2. Binding Owner Amendment for Track 2A (Project Lead Directive, 2026-12-25)

Incorporate these two exact interaction rules into Track 2A before coding:

1. **Strict Single-Pointer Insert Rule (No Mass Production):**
   - `on_insert_continuation_box()` MUST ALWAYS insert **exactly 1** continuation box after the active pointer (`current_box_idx`), ignoring `_selected_boxes` (never batch-inserting across selected boxes).
2. **Multi-Box Selection Support for `Delete Inserted Box`:**
   - Extend `on_delete_artificial_box()` and `delete_artificial_action_state(app)` / `sync_box_actions(app)` to support `_selected_boxes` in addition to the single active pointer:
     - **When `_selected_boxes` is non-empty:**
       - Target the valid dialogue indices in `sorted(_selected_boxes)` (ignoring Box 0 `-1`).
       - Partition targets into **deletable** (`is_artificial_box(doc, i) and not is_box_locked(i)`) vs **protected** (original story boxes, Box 0, or locked artificial boxes).
       - If **0** deletable artificial boxes exist in the selection: fail closed (keep menu/button disabled when checked via `delete_artificial_action_state`, and if invoked directly show a clear toast such as `"No deletable inserted boxes in selection — original story boxes are protected"` without deleting any unselected box!).
       - If `>= 1` deletable artificial boxes exist: delete all of them in **descending index order** inside **ONE atomic `DocumentRecordsDelta`** (never deleting original or locked boxes!), remap remaining `_selected_boxes` and `_locked_box_uids` by surviving UIDs, focus a clean surviving index, and show a clear summary toast (e.g., `"Deleted N inserted Dialogue Box(es)"` + skipped count if original/locked boxes were in the selection).
     - **When `_selected_boxes` is empty:**
       - Retain the exact single-pointer behavior from Plan `b285df6f` (operates on `current_box_idx` iff unlocked artificial box).
   - **Row 2 UI Hint:** Keep Row 2 `[Inserted]` badge tied to whether the *active pointer* box is artificial, and show/enable Row 2 `Delete Box` (or `Delete Selected (N)` when multi-selected artificial boxes exist) cleanly through `sync_box_actions(app)` without adding any Row 3 button or breaking `768px` width / `PanelsMixin` 13-callable lock.

## 3. Execution Order

1. **Now — Track 2A Coding (Smart Agent, `Tidak perlu Plan`):** Branch `feat/v150-track2a-pa04-graduation-delete` off `main@66a91bfd`; implement Track 2A production files (`core/continuation_box.py`, `ui/pa01_layout.py`, `ui/mixins/chrome.py`, `ui/mixins/panels.py`, `ui/mixins/all_script_view.py`, `misora.py`) + 1x BOM-safe in-memory `compile()` check; stop and hand off to Chores Agent.
2. **Next — Track 2A Chores & Merge:** Update tests/docs, run 43-suite CI + `test_pa04_live_tk`, regenerate N-4, merge to `main`.
3. **Immediately After — Track 2B Coding (`WISH-01` + `WISH-07`):** Branch off post-2A `main` per Plan `b285df6f` (zero additional planning needed).
