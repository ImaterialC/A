# Draft Implementation Plan — `v1.5.0` Track 2: `PA-04` Graduation & Artificial-Box Delete, Multi-Tier Auto-Resize Ruler (`DEC-08`), and Smart Auto Word Wrap

- **Status:** Lead Web AI Draft (for Senior Smart Agent local verification, expansion, critique, and finalization)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main` `2cd613319bfcb54e5cd195b1af10cf4618dd174f` (post-Track 1)
- **Version Policy (`DEC-01A` / `DEC-16`):** Keep internal `__version__ = "1.4.15.38"` during Track 2 development; promotion to `v1.5.0` happens only in the dedicated final release-cut PR after Tracks 1–4 pass. Keep Hosted CI pinned at **43 suites** (add new unit tests inside existing suites — do not register a 44th suite unless justified and synced across all governance pins).
- **Roadmap Pointer:** `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`68ade666605af13ff528aa8e3e35125bd873b004`).

---

## 0. Pre-Track-2 Hygiene Prerequisite (Track 1 CI Guard)

During Lead's post-merge diff audit of Track 1 (`f302c5fb`), one potential CI break was spotted in `ui/pa01_layout.py:select_active_editor_text()`:
- Track 1 added unconditional calls `widget.tag_remove("sel", "1.0", "end")` and `widget.compare("1.0", "<", "end-1c")`.
- `tests/test_pa01_layout_helpers.py` (`TextWidget` stub, part of the 43 Hosted CI suites) only defines `tag_add` and `mark_set`.
- **Action:** Verify `py -3.12 -B -m unittest tests.test_pa01_layout_helpers` on disk first; if it fails (and has not already been patched on `main`), include the 2-line defensive `hasattr` guard (`hasattr(widget, "tag_remove")` / `not hasattr(widget, "compare") or widget.compare(...)`) at the start of Track 2.

---

## 1. Component A — `WISH-08`: `PA-04` Graduation & Delete Artificial / Inserted Box Only

### 1.1 Graduate `PA-04` Out of `EXPERIMENTAL` (Remove Warning Modal)
Live *Princess Connect! Re:Dive* client testing (2026-12-25) confirmed `PA-04` Continuation Box runs smoothly without freezing.

1. **Remove Blocking Confirmation Modal from `MisoraApp.on_insert_continuation_box()`:**
   - Executing Row 3 **`+ Insert`** or **`Edit -> Insert Continuation Box`** inserts the continuation box directly after flushing pending edits and verifying preconditions (no active undo batch, valid ADV document, not Box 0, not `LipSyncOthersDocument`, not Movie Subtitle mode) — **no `ContinuationWarningDialog` modal**.
   - Retain `scan_continuation_hazards()` in `core/continuation_box.py`: if hazards (`91, 92, 122, 14, 80, 125`) exist adjacent to the insert site, log them and optionally append a concise non-blocking note in the toast/status bar rather than blocking the workflow.
   - Keep `ui/dialogs/continuation_warning.py` present on disk (do not delete under `DEC-20` so existing imports and `_compute_dialog_palette` stay intact unless explicitly retired later).
2. **UI & Governance Copy Updates:**
   - `ui/mixins/chrome.py`: update menu label from `"Insert Continuation Box (Experimental)..."` to `"Insert Continuation Box"`.
   - `ui/pa01_layout.py`: update `_CONTINUATION_PREFIX` from `"Insert Continuation Box (Experimental) — "` to `"Insert Continuation Box — "`.
   - `misora.py`: update success toast from `"Inserted continuation Dialogue Box #N (Experimental)"` to `"Inserted continuation Dialogue Box #N"`.
   - `docs/project/MANUAL_QA.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/project/FEATURES.md`, `docs/project/MILESTONES.md`: record Project Lead live-client sign-off and graduated status.
   - **Verified Test Pins to Update Explicitly:**
     - `tests/test_pa01_layout_contract.py` (currently asserts `label="Insert Continuation Box (Experimental)..."` and `Insert Continuation Box (Experimental) — `).
     - `tests/test_pa01_layout_helpers.py` (currently asserts `Insert Continuation Box (Experimental) — ...`).
     - `tests/test_pa04_headless_contract.py` (currently asserts `PA-04 (\`EXPERIMENTAL\`) — Live Game Client` in `MANUAL_QA.md` and tests `ask_continuation_box_confirmation` mock).
     - `tests/test_pa04_live_tk.py` (currently drives `ContinuationWarningDialog` via `on_insert_continuation_box()`).

### 1.2 Delete Artificial / Inserted Box Only (Original Boxes Protected)

**Hard Safety Requirement:** Original story boxes must remain **protected / undeletable** by this feature. Only artificial (inserted) continuation boxes may be deleted.

1. **How Artificial vs Original Identity Is Proven (Fail-Closed):**
   - **CRITICAL CONSTRAINT:** Never inject fake commands or extra bytes into Priconne's binary ADV `.unity3d` script, and **never** use heuristic guessing like `"voice_cue == ''"` (real Priconne scripts have hundreds of original unvoiced spoken/narration boxes!).
   - **Layer 1 — Authoritative In-Session Tagging (Already Present):**
     - `core/continuation_box.py` stamps `_pa04_continuation = True` on inserted records (`is_continuation_record(rec)`).
     - Add pure helper `is_artificial_box(doc: Any, box_idx: int) -> bool` in `core/continuation_box.py`: returns `True` iff `doc` is a valid `StoryDocument`, `0 <= box_idx < len(doc.boxes)`, `box.segs` is non-empty, and `all(is_continuation_record(s.record) for s in box.segs)`.
     - Verify `copy.deepcopy(doc.records)` inside `DocumentRecordsDelta` preserves `_pa04_continuation` across `Insert -> Undo -> Redo` and `Delete -> Undo -> Redo`!
   - **Layer 2 — Cross-Session Persistence Across Save & Reopen (Design Choice for Smart Agent to Finalize):**
     - If a user inserts artificial boxes, saves `.unity3d`, closes Misora, and reopens that `.unity3d` later, in-memory `_pa04_continuation` is gone unless tracked outside the binary.
     - **Candidate Option A (Lightweight Local Sidecar Ledger — Recommended if clean):** Record artificial box structural/content fingerprints per canonical bundle path in an app-local sidecar (e.g., alongside `misora_config.json` or `.misora` workspace) on save, and re-tag unambiguous 1:1 matches on reopen while **failing closed** (treating ambiguous/modified boxes as protected original boxes).
     - **Candidate Option B (Session-Strict + `.misora` Workspace):** Keep deletion strictly bound to `_pa04_continuation` created in the active session (or recorded in `.misora` workspace), explicitly documenting that saved/reopened standalone `.unity3d` boxes default to protected original boxes (safety over false deletion).
     - *Ask Smart Agent to weigh Option A vs Option B critically for reliability vs complexity and lock the safest design.*

2. **Pure AST Deletion Helper (`core/continuation_box.py:delete_artificial_box`):**
   - Signature: `delete_artificial_box(doc: StoryDocument, box_idx: int, *, is_box0: bool = False) -> int` (returns recommended next active box index, e.g., `max(0, box_idx - 1)`).
   - Guards (fail closed with `ValueError`/`IndexError`): invalid/empty doc, `is_box0`, out-of-range `box_idx`, `not is_artificial_box(doc, box_idx)`.
   - **Exact Record & Breaker Cleanup (Mirroring `insert_continuation_box`):**
     - Locate the artificial box's active segment record `rec` at `rec_pos` in `doc.records`.
     - Remove `rec` AND remove the single immediately preceding active empty `touch#10` (the synthetic leading breaker created by `insert_continuation_box`, skipping tombstoned `removed_records`).
     - Check whether an extra synthetic trailing empty `touch#10` exists immediately after `rec_pos`: remove it ONLY if removing `rec` + its leading `touch#10` would leave two consecutive active empty `touch#10` breakers at the splice boundary OR an orphan `touch#10` directly before `end#125` when the previous box already has its own breaker — **never** scan or delete unrelated `touch#10` records/UIDs elsewhere in `doc.records`, and **never** merge the preceding original box with a following same-speaker original box!
     - Call `doc._rebuild_boxes()` and verify `len(doc.boxes) == old_len - 1` and all untouched box UIDs survive intact.
     - **Byte-Exact Round-Trip Verification:** `Insert -> Delete` on any box (spoken, narration, pre-choice, before `end#125`, multi-segment neighbor) must reproduce the exact original `doc.to_binary()` byte-for-byte!

3. **Host Wiring, Locks, Undo & UI Surface (`misora.py`, `ui/pa01_layout.py`, `ui/mixins/chrome.py`):**
   - `MisoraApp.on_delete_artificial_box(self) -> bool`:
     - Fail closed on active `subtitle_session`, non-structural doc (`LipSyncOthers`), Box 0, active undo batch, locked box (`is_box_locked`), or non-artificial box (`not is_artificial_box`).
     - Flush Quick Edit / All Script cards / active widget before mutation.
     - Capture `DocumentRecordsDelta` (preserving `old_records`, `old_removed`, `old_locked_uids`, `old_jp_by_uid`, `old_modified_uids`), execute `delete_artificial_box()`, remap `_selected_boxes` and `_locked_box_uids` by surviving UID, unregister any stale UIDs if needed, mark document dirty, jump focus cleanly to `max(0, box_idx - 1)`, refresh views + Dual View + `sync_box_actions(self)`.
   - **UI Entry Points (Zero Row 3 Narrow Clipping & Mixin Lock Preservation):**
     - `ui/mixins/chrome.py`: add **`Edit -> Delete Inserted Box`** right after `Edit -> Insert Continuation Box` (capturing `self._idx_edit_delete_artificial`, preserving `ChromeMixin` 16 callables / 16 `tk.*Var`s).
     - `ui/pa01_layout.py`: extend `box_action_state(app)` / `sync_box_actions(app)` to compute `can_delete_artificial` and sync `_idx_edit_delete_artificial` (plus any toolbar/card badge if added).
     - **Visual Distinction of Artificial Boxes:** Surface a subtle tag/cue (e.g., `[Inserted]` in Dialogue header / All Script card header) so users immediately see which boxes are artificial and deletable vs original and protected.
     - *(Open question for Smart Agent: Should there also be a compact delete button on artificial All Script cards or near the Dialogue header, or is `Edit -> Delete Inserted Box` + optional `Ctrl+Alt+Delete` / context action cleaner without disturbing `T-08b` `768px` width or `PanelsMixin` / `AllScriptViewMixin` locks?)*

---

## 2. Component B — `WISH-01`: Multi-Tier Auto-Resize Ruler & Vertical-to-Horizontal Coupling (`DEC-08`)

### 2.1 Empirical Priconne In-Game Auto-Resize Model (Project Lead Live Measurements, 2026-12-25)

Create a single pure-Python specification (in `core/word_wrap.py` or a new pure stdlib `core/ruler_tiers.py` — zero Tk, Rule 22 compliant) shared across the pixel ruler, overflow metrics, header pill, and Auto Word Wrap:

| Tier | Horizontal Limit (Lines 1–3) | Trigger / Meaning | Vertical Coupling Rule |
|---|---|---|---|
| **Tier 1** | `<= 54d` | Default in-game font scale (safe target) | Lines `1–3` |
| **Tier 2** | `55d..59d` | 1st horizontal auto-shrink step (slight tolerance zone) | Lines `1–3` |
| **Tier 3** | `60d..66d` | 2nd auto-shrink step | **4 lines (linebreak 4)** immediately enters **Tier 3** (exact `66d` horizontal capacity) |
| **Tier 4** | `67d..74d` | 3rd auto-shrink step | Lines `1–4` (if horizontal > 66d on line 4, verify whether line 4 escalates to Tier 4 at 67..74d!) |
| **Tier 5+** | `>= 75d` (`> 74d`) | 4th+ auto-shrink step (upper bound unresearched) | **5+ lines (linebreak 5+)** immediately enters **Tier 5** (`>75d` horizontal capacity) |

**Exact Tier Computation Function (`compute_dialogue_tier`):**
- Given `max_line_digits` (or per-line pixel widths vs active-font pixel boundaries `w_54, w_59, w_66, w_74`) and `line_count`:
  - Horizontal tier from width:
    - `<= w_54` -> `1`
    - `<= w_59` -> `2`
    - `<= w_66` -> `3`
    - `<= w_74` -> `4`
    - `> w_74` -> `5`
  - Vertical floor tier from `line_count`:
    - `<= 3` -> `1`
    - `== 4` -> `3` (exact capacity `66d`)
    - `>= 5` -> `5` (capacity `75+d`)
  - `effective_tier = max(horiz_tier, vert_tier)`
  - `effective_limit_digits` = `{1: 54, 2: 59, 3: 66, 4: 74, 5: None}` (where `None` renders as `75+`).
  - **Backward Compatibility:** Retain `has_width_overflow` (width > `w_54`) and `has_line_overflow` (`line_count > 3`) in `_measure_dialogue_metrics()` return dict so existing tests (`test_v15_s02`, `test_v15_s09`, `test_v15_track1`) do not break! Add new additive fields (`tier`, `effective_limit_digits`, `tier_widths_px`, `exceeds_tier2`, etc.).

### 2.2 Pixel Ruler, Overflow Highlights & Header Metric Pill (`misora.py`)

1. **Pixel Width Calibration (Building on Track 1 `BUG-NEW-01`):**
   - Measure `w_54`, `w_59`, `w_66`, `w_74` using `_get_dialogue_measure_font()` (active editor font, exact digit string `"1234567890" * ...`).
   - Helper `_get_tier_reference_widths(self) -> Dict[int, int]` returning `{54: w_54, 59: w_59, 66: w_66, 74: w_74}`.
2. **Ruler Drawing (`_draw_single_pixel_ruler()`):**
   - Render tick marks every 10 digits plus distinct tier boundary lines & subtle band tints (WCAG-readable in both Light and Dark themes):
     - `0..54d`: normal safe band; purple/accent marker at `54d` (`"54d"`).
     - `54..59d`: subtle amber/yellow Tier 2 tint; vertical tick at `59d` (`"59"`).
     - `59..66d`: subtle orange Tier 3 tint; vertical tick at `66d` (`"66"`).
     - `66..74d`: deeper orange/coral Tier 4 tint; vertical tick at `74d` (`"74"`).
     - `>74d`: red Tier 5+ zone (`"75+"`).
   - Keep zero label overlap between `54d`, `59`, `66`, `74`, and `75+` (verify with actual measured font widths at sizes 10..20 and 125% DPI; if `54d` and `59` are too close at tiny font sizes, gracefully omit intermediate numeric label while keeping the vertical tick line!).
   - Note: Check `tests/test_v15_s02_fonts_ruler_metrics.py` & `tests/test_v15_s09_core_fixes_54d.py` for any assertion on literal `">54d"` text on the ruler canvas!
3. **Header Metric Pill (`lbl_char_overflow` in `_update_char_overflow_indicator()`):**
   - Tier 1 (`<=54d`, `<=3L`): `"{d}/54d · {L}/3L"` (muted/normal — preserves exact existing format!).
   - Tier 2 (`55..59d`, `<=3L`): `"{d}/59d · {L}/3L · T2"` (amber/gold WCAG foreground).
   - Tier 3 (`60..66d` or `4L` within `66d`): `"{d}/66d · {L}/3L · T3"` (orange WCAG foreground).
   - Tier 4 (`67..74d`, `<=4L`): `"{d}/74d · {L}/3L · T4"` (deep orange/red WCAG foreground).
   - Tier 5 (`>=75d` or `>=5L`): `"{d}/75+d · {L}/3L · T5"` (red bold WCAG foreground).
   - Preserve `"Advisory dialogue box ruler marker:"` prefix in `lbl_char_overflow` tooltip (`test_pa01_layout_contract.py` lock) and append the concise tier table (`T1: 54d | T2: 59d | T3: 66d (4L) | T4: 74d | T5: 75+d (5L)`).
4. **Editor Overflow Tagging (`_apply_overflow_highlights()`):**
   - Keep `line_overflow` tag active on overflow characters (so existing tests checking `tag_ranges("line_overflow")` remain green), optionally differentiating Tier 2 (`55..59`) vs Tier 3/4/5 visually with a secondary subtle tag or clear color gradation.
5. **Governance Update (`docs/project/DECISIONS.md`):**
   - Amend `DEC-08` to record the Project Lead's empirical multi-tier auto-resize measurements (`54 / 59 / 66 / 74 / 75+` and 4L→Tier 3 / 5L→Tier 5 coupling) and active-font calibration.

---

## 3. Component C — `WISH-07`: Smart Auto Word Wrap (`55..59` Tolerance + Auto Insert Box Integration)

### 3.1 Pure-Python Core Logic (`core/word_wrap.py`)

Extend `core/word_wrap.py` (pure stdlib, zero Tk, zero `misora` imports) with clean, backward-compatible parameters:

1. **Tier-2 Tolerance (`tolerance_max_width_px: Optional[int] = None`, default `None`):**
   - When `tolerance_max_width_px` is provided (e.g., `w_59`, active-font pixel width of 59 digits) AND `reflow_existing_breaks` is checked appropriately:
     - Inspect all lines of the input text:
     - If `len(lines) <= max_lines` (`3`) AND every line's measured width is `<= tolerance_max_width_px` (i.e., fits within `59d`, covering `55..59d`):
       - Return early with `changed=False`, `wrapped_text=text` (preserved untouched!).
     - Otherwise (any line `> tolerance_max_width_px`, i.e., `>= 60d`, OR `len(lines) > max_lines`):
       - Execute standard `wrap_text()` using the strict **`max_width_px = w_54`** (`54/3` rule)!
   - Edge case to verify: If `reflow_existing_breaks=True` and the *existing* text already has 2–3 lines all `<= 59d`, should tolerance preserve it or reflow first and then check tolerance? Recommend: check existing lines first when `reflow_existing_breaks=False`; when `reflow_existing_breaks=True`, reflow paragraphs to `54d` unless the un-reflowed single paragraph itself is `<= 59d` and `<= 3` lines. Smart Agent should confirm the most intuitive behavior.

2. **Chunking Wrapped Lines for Auto Insert Box (`split_wrapped_lines_into_boxes(text: str, max_lines: int = 3) -> List[str]`):**
   - Pure helper in `core/word_wrap.py`:
     - Splits `text.split("\n")` into consecutive chunks of at most `max_lines` (`3`) lines, joined with `"\n"`.
     - If `len(chunks) <= 1`, no extra box is needed.
     - Preserve trailing/leading NGUI tags across box boundaries? **IMPORTANT EDGE CASE!**
       - What if an NGUI color/style tag like `[FF0000]long text spanning 5 lines[-]` or `[b]...[/b]` wraps across line 3 -> line 4 into a new continuation box?
       - If we naively split on `\n`, Box 1 has an unclosed `[FF0000]` and Box 2 starts without `[FF0000]` (and has an orphan `[-]`)!
       - Check how `core/word_wrap.py` currently tokenizes NGUI tags (`_Token`, `ngui_tags.py`): add a clean NGUI tag-balance carry-over (close active open tags at the end of Box `k` and reopen them at the start of Box `k+1`, or detect and handle `[b]/[i]/[u]/[s]/[sub]/[sup]/[RRGGBB]` cleanly). That's a classic hidden Priconne bug that's easy to prevent cleanly in pure Python!

### 3.2 Host Integration (`misora.py:apply_auto_word_wrap`) & Dialog (`ui/dialogs/common.py:AutoWordWrapDialog`)

1. **Backward-Compatible `apply_auto_word_wrap()` Signature:**
   ```python
   def apply_auto_word_wrap(
       self,
       scope: str = "all",
       reflow_existing_breaks: bool = False,
       *,
       allow_tier2_tolerance: bool = False,
       auto_insert_boxes: bool = False,
   ) -> Dict[str, int]:
   ```
   - Defaults (`allow_tier2_tolerance=False, auto_insert_boxes=False`) preserve 100% compatibility with all existing callers and `tests/test_v15_s06_tools_word_wrap.py`!
2. **Execution & Atomicity when `auto_insert_boxes=True`:**
   - Guard: if `not getattr(self.current_doc, "supports_structural_edits", True)` (e.g., `LipSyncOthersDocument`), disable/ignore `auto_insert_boxes` fail-closed and log/notify clearly.
   - **Reverse-order processing (or UID-tracked forward processing):**
     - Process target box indices in **descending order** (or track insertions carefully) so inserting `K` continuation boxes after Box `i` never invalidates indices of unprocessed boxes `< i`.
     - **Single-segment boxes (`len(box.segs) == 1`):**
       - Run `wrap_text(..., max_width_px=w_54, tolerance_max_width_px=w_59 if allow_tier2_tolerance else None)`.
       - If wrapped lines `> 3`: split into chunks `[c0, c1, ..., cK]` (3 lines each, NGUI-tag-balanced):
         - Update original box with `c0` via `inject_box(idx, box.speaker, c0)` (keeps original voice cue & immutable JP key!).
         - For each `c_m` in `c1..cK`, call `insert_continuation_box(doc, insert_after_idx)` and immediately set the new artificial box's text to `c_m` (preserving `_pa04_continuation = True` so every auto-inserted box is also deletable via `Delete Inserted Box`!).
     - **Multi-segment boxes (`len(box.segs) > 1`):**
       - Mid-box staging commands (`face`, `lip`, `se`, `wait`) sit between `segs[0]` and `segs[-1]`.
       - Safe default: wrap each segment in-place as today; if the *combined* box still exceeds 3 lines, do **not** tear apart mid-box staging commands — either spill only overflow trailing lines from the **last** segment after `segs[-1]`, or leave multi-segment boxes unsplit and increment `still_over_3_lines` (Smart Agent to verify `apply_auto_word_wrap()` multi-segment logic on disk and lock the cleanest rule).
   - **Single Atomic Undo Transaction:**
     - If `auto_insert_boxes=True` actually inserts `>= 1` continuation box, record the ENTIRE operation (all text wraps + all inserted continuation boxes) in ONE **`DocumentRecordsDelta`** (capturing pre-op `old_records`, `old_removed`, `old_locked_uids`, `old_jp_by_uid`, `old_modified_uids` and post-op snapshots) so one `Ctrl+Z` reverts everything byte-for-byte!
     - If 0 boxes were inserted, keep the existing lightweight `undo_journal.batch()` of `BoxEditDelta`s.
   - **Stats & Feedback:**
     - Return dict keeps existing keys (`wrapped`, `skipped_locked`, `still_over_3_lines`) and adds `inserted_boxes`, `skipped_tolerance`.
     - Status / toast summarizes cleanly, e.g., `"Auto Word Wrap: wrapped X | inserted Y continuation box(es) | skipped Z locked"`.
3. **`AutoWordWrapDialog` UI (`ui/dialogs/common.py`):**
   - Preserve `AutoWordWrapDialog` export identity (`test_mod_03_ui_dialogs_common_extract.py`) and zero module-scope `import misora`.
   - Add two clean checkboxes below the existing `Reflow existing line breaks` option:
     1. **`Allow Tier-2 tolerance (55–59d, ≤3 lines)`** — *"Leave lines up to 59 digits (≤3 lines) unwrapped; wrap lines ≥60 digits using strict 54d / 3-line rule."*
     2. **`Auto-insert continuation box when >3 lines`** — *"Automatically split overflow lines (>3) into new continuation box(es) with same speaker and no audio/lip-sync."* (Automatically disabled with muted hint when active document is `LipSyncOthersDocument`.)
   - Persist or remember user's preferred defaults? (Smart Agent to decide whether session-remembered or config-persisted in `misora_config.json` is cleaner; keep defaults safe for tests.)

---

## 4. Architecture & Mixin Locks to Preserve

- **`PanelsMixin` (`test_mod_07`):** Exact 13 callables, exact 2 `tk.*Var` (`var_dialogue_box_sel`, `speaker_var`), `btn_dash` unmapped, zero `super()`, zero module-scope `import misora`.
- **`ChromeMixin` (`test_mod_06`):** Exact 16 callables, exact 16 `tk.*Var`, zero module-scope `import misora`.
- **`AllScriptViewMixin` (`test_mod_10`):** Exact 55 callables.
- **`MtlDrawerMixin` (`test_mod_12`):** Exact 26 callables, 3x `after(50)`, 1 `StringVar`.
- **`ui/dialogs/common.py` (`test_mod_03`):** Preserve all re-exported symbol identities in `misora.py` (`AutoWordWrapDialog`, `DIALOGUE_MAX_DIGITS`, `DIALOGUE_MAX_LINES`, etc.) and zero module-scope `import misora`.
- **`DEC-04` Icons:** Zero edits to `assets/icons/**`.
- **Rule 22:** `import core` loads neither `UnityPy` nor `tkinter`.
- **Hosted CI & Version:** Keep 43 suites and `__version__ = "1.4.15.38"` (all new unit tests go into existing suites or an explicit Track 2 test suite if appropriate — note adding a 44th suite requires syncing all governance pins across `test_pa04`, `test_mecab_ruby`, `test_story_family`, etc.; extending existing suites avoids pin churn!).

---

## 5. Sub-PR Split Recommendation (For Smart Agent Evaluation)

Track 2 spans three tightly connected features, and can be executed either as:
- **Option 1 (Recommended — 2 Focused Sequential PRs, lower blast radius):**
  - **Track 2A:** Track 1 `select_active_editor_text` CI guard + `WISH-08` (`PA-04` Graduation: remove warning modal + `Delete Inserted Box` with artificial-only protection & byte-exact Undo/Redo).
  - **Track 2B:** `WISH-01` (Multi-Tier Auto-Resize Ruler `54/59/66/74/75+` + 4L/5L coupling + `DEC-08` amendment) + `WISH-07` (Smart Auto Word Wrap `55..59` tolerance + Auto Insert Box integration).
- **Option 2 (Single Track 2 PR):** Implement all three together if the diff stays compact and cleanly testable in one pass.

Smart Agent should inspect the exact code on disk and recommend Option 1 vs Option 2 in the finalized plan.

---

## 6. Open Points for Senior Smart Agent Verification on Local Disk

1. **Track 1 CI check:** Run `py -3.12 -B -m unittest tests.test_pa01_layout_helpers` (read-only) to confirm whether `select_active_editor_text()` currently fails on `main@2cd61331`.
2. **Cross-session artificial-box deletion (`WISH-08`):** Evaluate Option A (app-local sidecar fingerprint registry) vs Option B (session-strict + `.misora` workspace) — verify zero false positives on original unvoiced boxes and zero binary mutation.
3. **Delete UI placement (`WISH-08`):** Confirm whether `Edit -> Delete Inserted Box` (plus `[Inserted]` badge on artificial boxes) is sufficient or if a lightweight non-toolbar affordance is better without impacting `T-08b` `768px` width or mixin locks.
4. **Ruler label tests (`WISH-01`):** Inspect `tests/test_v15_s02_fonts_ruler_metrics.py`, `tests/test_v15_s09_core_fixes_54d.py`, and `tests/test_p3_s17_pixel_rulers.py` verbatim for every exact ruler text/geometry assertion (`"54d"`, `">54d"`, overlap checks).
5. **Line-4 horizontal > 66d rule (`WISH-01`):** Clarify how a 4-line box whose line width is `67..74d` behaves (`max(horiz_tier=4, vert_tier=3) == Tier 4 / 74d`), and verify no ambiguity in pill/ruler display.
6. **Multi-segment & NGUI tag carry-over in Auto Word Wrap + Auto Insert (`WISH-07`):** Inspect `core/word_wrap.py` and `misora.py:apply_auto_word_wrap()` directly to verify how NGUI tag balancing across spilled continuation boxes and multi-segment boxes should behave cleanly.
7. **Exact test-gate inventory:** Enumerate every existing assertion in `test_pa01_layout_contract.py`, `test_pa01_layout_helpers.py`, `test_pa04_headless_contract.py`, `test_pa04_live_tk.py`, and `test_v15_s06_tools_word_wrap.py` that will intentionally change.
