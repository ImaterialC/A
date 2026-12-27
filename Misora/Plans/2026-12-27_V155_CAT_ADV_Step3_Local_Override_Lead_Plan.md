# Implementation Plan (Lead Initial Version) — `v1.5.5`: CAT ADV Step 3 (Local 1-Box Overrides — `This box only` Insert & Restore Pairs)

- **Author:** Lead Web AI (Gemini) — **Initial Lead Plan for Senior Smart Agent local codebase audit, critique, hole-finding, and tempering**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.4` (`main@3f5568020fb9c7e9c3c7a9e08420068933e6920a`, `ai-slices@720a2bbb0e193d4b576cfecb5194c89dc1aecce2`, PR #75 merged)
- **Target Version (`DEC-31`):** **`1.5.5`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **Prior Context & Blueprints:**
  - Step 2 Policy Relaxation & Merge Report: `ImaterialC/A` `Misora/Reports/2026-12-27_V154_CAT_ADV_Step2_Policy_Relaxation_Report.md` (`e46243e7`)
  - CAT ADV UX & 3-Step Architecture Blueprint: `ImaterialC/A` `Misora/Plans/2026-12-26_V153_CAT_ADV_Commands_And_Ruler_Plan.md` (`38afb439`)
  - IL / XUnity / 93-Bundle Census: `ImaterialC/A` `Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md` (`8fbd32fe`)
  - 30-Screenshot Resize Calibration: `ImaterialC/A` `Misora/Research/2026-12-26_Dialogue_Resize_Formula_And_Command_Design.md` (`fca16da9`)
- **CI & Architecture Governance:**
  - Keep Hosted CI pinned at exactly **43 suites** (add new pure-Python headless tests inside existing registered CI suites; extend `tests/test_v154_adv_live_tk.py` or existing Live Tk suites).
  - Preserve **Rule 22** (`import core` loads neither `tkinter` nor `UnityPy`), **`DEC-04`** (`assets/icons/**` untouched), **5-category `OptionsSettingsModal` lock**, and **all mixin AST locks** (`test_mod_06/07/10/11`).
  - Keep `core/story_ast.py` serializers/wire maps, `core/word_wrap.py`, and Story CLI (`story.bat`, HELD for Mimi) untouched.
  - Respect byte caps (`AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`) and `-B` / `PYTHONDONTWRITEBYTECODE=1` zero-new-`.pyc` hygiene.

---

## 1. Goal & Why Step 3 Matters

In `v1.5.4` (Step 2), translators can edit existing `36 TEXT_SIZE` (`4–100`) and `85 CHANGE_WINDOW` (`1–3`) commands once opted in. However, the 93-bundle census (`8fbd32fe`) proved that **33 of 36** matched JP/Global episodes contain **no `36 TEXT_SIZE` command at all** (and 28/36 contain no `85 CHANGE_WINDOW`), and existing commands often span 4–15 boxes.

**Step 3 (`v1.5.5`) completes the practical CAT workflow** by adding safe, atomic **Local 1-Box Overrides (`This box only`)** alongside Step 2's shared-command edit in the same `AdvInspector` inline editor:

1. **Two Clear Scopes in One Inline Editor (`ui/adv_inspector.py`):**
   - **Shared source covers multiple boxes (e.g., `#6–#15`):**
     - `(●) This box only (#N)` *(default when local override is safe)* — inserts `36(new)` / `85(new)` before Box `#N` and restores `36(prior)` / `85(prior)` after Box `#N` (skipping redundant restore if a valid same-ID setter already precedes the next box, or at EOF).
     - `( ) Shared (#first–#last)` — existing Step 2 in-place replacement (still requiring explicit shared-range consent!).
   - **Dedicated single-box source (`not target.shared`):**
     - Keep Step 2's direct in-place edit (`Apply to box #N`) — **never stack duplicate `36`/`85` commands** when the active box already has its own dedicated setter!
   - **No preceding setter (`Default (~23)` / `Default (~Normal)`) on a clean branch-free path:**
     - Offer **`This box only (#N)`** directly, inserting `36(new)` / `85(new)` before Box `#N` and restoring the canonical default **`36("23")`** / **`85("1")`** after Box `#N` (clearly labeled in the editor summary: e.g. `Insert 36('38') before #13 · Restore 36('23') before #14`).
     - *(Explicit critique point for Smart Agent: verify whether restoring canonical `23`/`1` on `Default (~23)` / `Default (~Normal)` should carry an explicit note in the summary/Details, and whether any edge case exists on Box #1 / first box of a story.)*
2. **Strict Safety Invariants (Fail-Closed):**
   - Never detach a box's `12 VO` (`voice_record` / `voice_cue`) — critical because `36` is in `DEFAULT_BREAKER_IDS = {0, 1, 4, 10, 36}`!
   - Never change box count, segment membership, speaker, voice cue, or other boxes' effective `36`/`85` values (proved by full detached simulation before commit).
   - Never break or mis-anchor `PA-04` artificial continuation boxes or their synthetic `touch#10` breakers (`abs(pos[breaker] - pos[owner]) == 1`).
   - Block unsafe paths: branch barriers (`7/8/11` before box or across insertion/restore span), locked target box (note: for `This box only`, a lock on an *unrelated* sibling box #12 should NOT block a proven local override on unlocked box #13!), Raw Edit mode, malformed/mixed target segments, and legacy `tag#35` narration boxes.
3. **One Reversible Transaction & Clean Save/Star Semantics:**
   - Insertion + restoration commits as **ONE atomic `DocumentRecordsDelta`** (`native_adv` extended cleanly for `"replace"` vs `"local_override"`), preserving live `_modified_box_uids`, locks, JP keys, and selection on Undo/Redo.
   - Generalize `adv_edits.command_only()` so saves that only add/edit valid single-arg `36`/`85` records STILL suppress speculative current-box XUAT fallback!
   - Fix per-box `* Unsaved` star semantics so Box `#13` shows `38* · Script · Unsaved`, while Box `#14` (whose effective value was restored to `23` by a newly inserted restore record) does **NOT** show a false `* Unsaved` resize badge!

**Explicitly Out of Scope for `v1.5.5`:**
- No automatic deletion of presumed pairs after reopen (reversible removal stays via Undo; editing back to `23`/`Normal` updates the dedicated setter in-place).
- No multi-size (`S=38/50`) ruler recalibration (remains `Normal reference only` until live-client captures are supplied).
- No changes to `core/story_ast.py`, `core/word_wrap.py`, `assets/icons/**`, or Story CLI (`story.bat`, HELD for Mimi).

---

## 2. File-by-File Implementation Design

### 2.1 Version & Governance (`__init__.py`, `docs/project/DECISIONS.md`, `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/project/MANUAL_QA.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.4"` -> `__version__ = "1.5.5"` (`DEC-31`).
2. **`docs/project/DECISIONS.md`:** Narrow `DEC-08` Step 3 addition authorizing opt-in (`adv_command_editing`) local 1-box insertion+restoration pairs for `36 TEXT_SIZE` (`4–100`) and `85 CHANGE_WINDOW` (`1–3`) in clean story Dialogue view with detached-simulation proof, voice/breaker/PA-04 safety, atomic undo, and command-only XUAT suppression.
3. **Doc Sync & `v1.5.4` Status Polish:** Clean up the leftover `(candidate, unmerged)` / `## [Unreleased]` wording from `v1.5.4` PR #75 in `CHANGELOG.md`, `PROJECT_STATE.md` (`<= 15,360 B`), and `docs/project/MILESTONES.md`, and record `v1.5.5` Step 3 cleanly in `TECHNICAL_SPEC.md` and `MANUAL_QA.md`.

---

### 2.2 Pure-Stdlib Local Override Planner (`core/adv_edits.py`, Rule 22 Compliant)

Extend `core/adv_edits.py` (keeping all Step 2 APIs and existing shared-edit semantics intact):

1. **Canonical Inserted `Record` Construction:**
   - Verify exact `Record` constructor arguments used by `StoryDocument.from_binary()` and `from_v2_text()` in `core/story_ast.py`:
     - `36 TEXT_SIZE`: `Record(cmd_id=36, cmd_name="cmd_36", args=[str(value)])` (or canonical name matching binary decode — Smart Agent to verify `to_binary()` / `to_v2_text()` exact round-trip for `cmd_36` vs `situation` and `Record.category`!).
     - `85 CHANGE_WINDOW`: `Record(cmd_id=85, cmd_name="cmd_85", args=[str(value)])`.
   - Never rely on `_INV_CMD_MAP` display aliases; always set explicit numeric `cmd_id`.

2. **Exact Anchor Resolution Algorithm (`_find_local_anchors(doc, states, box_idx, command)`):**
   - **Preconditions for target `box_idx`:**
     - Active story box `0 <= box_idx < len(doc.boxes)`, clean Dialogue view, trusted lifetime, unlocked (`box_idx not in locked`), `box.segs` non-empty, all segments are `cmd_id == 6` (`print`, `len(args) >= 2`), zero `unresolved` / `branch` segments, zero mixed sources for `command` across segments, zero duplicate UIDs, and target box itself is not an unverified `PA-04` continuation (check both: is target box artificial, OR is `box_idx + 1` an artificial continuation of `box_idx`?).
     - **Prior value resolution:**
       - If target box has a single valid explicit/inherited setter `source`: `prior_value = source.value`, `prior_arg = source.args[0]`, `prior_is_default = False`.
       - If target box has `source is None` (`Default`): `prior_value = 23 if command == TEXT_SIZE else 1`, `prior_arg = str(prior_value)`, `prior_is_default = True`.
       - If target box has malformed `source` (`source.value is None`): fail closed (`"Malformed command; edit in Raw Commands"`).
     - **Preceding branch barrier check:** No active `BRANCH_COMMANDS` (`7, 8, 11`) anywhere before `target_start` (consistent with Step 1/2 linear certainty).
   - **Leading insertion index (`insert_before_idx`):**
     - Compute `target_start, target_end, _ = doc._get_box_record_span(doc.boxes[box_idx])` (which ALREADY starts at `min(first_seg_idx, voice_idx)` so `12 VO` stays strictly AFTER `insert_before_idx`!).
     - Compute `prev_bound = doc._get_box_record_span(doc.boxes[box_idx - 1])[1] + 1` if `box_idx > 0` else `0`.
     - Scan active records in `[prev_bound, target_start)` backward from `target_start - 1`:
       - Stop at `10 TOUCH` (never cross before the previous box's closing tap!).
       - If an active `41 WINDOW_VISIBLE` with `arg0.lower() == "true"` sits in that staging gap, anchor **immediately BEFORE `41(true)`** (preserving Cygames's `41(false) -> 36/85 -> 41(true)` pattern).
       - Otherwise anchor **immediately BEFORE `target_start`** (which is strictly before `12 VO` and `6 PRINT`).
     - Verify the insertion point does NOT split a `PA-04` synthetic breaker (`_pa04_owner_uid`) from its owned `_pa04_continuation` record!
   - **Trailing restoration index (`restore_before_idx` — `Optional[int]`):**
     - Determine whether a following box exists (`box_idx + 1 < len(doc.boxes)`):
       - If `box_idx == len(doc.boxes) - 1` (last box in story): scan `[target_end + 1, len(doc.records))` for any active `BRANCH_COMMANDS` (`7, 8, 11`) — if present, fail closed (`"Branch after box cannot be verified"`). Otherwise **no restore record is needed** (`restore_before_idx = None`, `restore_reason = "Last box in story"` — or check if an explicit restore after final `10 TOUCH` is cleaner; flag for Smart Agent!).
       - If a following box exists: let `next_start, _, _ = doc._get_box_record_span(doc.boxes[box_idx + 1])`.
       - Scan active records in `(target_end, next_start)`:
         - If any active `BRANCH_COMMANDS` (`7, 8, 11`) appears in `(target_end, next_start)`: fail closed (`"Control-flow branch after this box"`).
         - If a valid active same-ID setter (`r.cmd_id == command` and `_valid(...)`) ALREADY appears in `(target_end, next_start)` (and no malformed same-ID setter precedes it): **no restore record is needed** (`restore_before_idx = None`, `restore_reason = "Existing command resets before next box"`).
         - If a malformed same-ID setter appears in `(target_end, next_start)`: fail closed (`"Invalid next setter"`).
         - Otherwise, find the clean restore anchor in `(target_end, next_start)`:
           1. Find the first active `10 TOUCH` after `target_end` (closing tap of the active box). If found at `tap_pos`, start search after `tap_pos + 1`; if no `10 TOUCH` exists between `target_end` and `next_start`, anchor at `next_start` (before next box's `12 VO` / `6 PRINT`) — or before `41(true)` if present in `(tap_pos, next_start)`.
           2. Specifically, if an active `41 WINDOW_VISIBLE("true")` sits in `(after_tap, next_start)`, place restore **immediately BEFORE `41(true)`** (after any `41(false)`), matching Cygames's exact `10 TOUCH -> 41(false) -> 36(23) -> 41(true)` sequence!
           3. Verify the restore anchor does NOT split a `PA-04` synthetic breaker from its continuation owner!

3. **Detached Simulation Verification (`_simulate_local_override`):**
   - Clone `doc.records` + `doc.removed_records` onto a detached `StoryDocument`.
   - Insert trailing restore record FIRST (if `restore_before_idx is not None`), then leading setter record at `insert_before_idx` (so indices stay exact!).
   - Call `trial._rebuild_boxes()` and verify ALL invariants fail-closed:
     1. `_shape(doc) == _shape(trial)` — **exact same box count, box UIDs, kinds, speakers, `voice_cue`, `voice_record.uid`, and per-box `(seg.record.uid, seg.text)`!** (Proves `36` never detached a voice cue or split/merged any box!)
     2. `_ownership_topology_preserved(doc, trial, bundle)` — all `_pa04_continuation` tags, `_pa04_owner_uid` links, adjacent breaker invariant `abs(pos[breaker] - pos[owner]) == 1`, and `build_artificial_box_descriptors(trial)` count/text hashes/speakers/kinds match! (Note: downstream `record_idx` shifts by `+1`/`+2` as expected; `box_idx` must stay identical!)
     3. `resolve_document_adv_state(trial)` check across **EVERY box `0..len(boxes)-1`**:
        - For `box_idx`: `command` resolves to the newly inserted setter (`args == (str(value),)`), and all other tracked fields are unchanged!
        - For **every other box `j != box_idx`**: effective parsed value of `command` (and every other tracked field!) equals its pre-edit effective parsed value (including `Default (~23)` / `Default (~Normal)` vs explicit restored `23` / `Normal` on downstream boxes)!
     4. Also verify binary/v2 round-trip safety on the inserted records (e.g. `to_v2_text()` / `from_v2_text()` or canonical arg check).

4. **Generalize `command_only(before, after)` & Per-Box Effective Baselines:**
   - Update `command_only(before, after)` in `core/adv_edits.py`:
     - Reject empty `before` or identical content (`[r[1:] for r in before] == [r[1:] for r in after]`).
     - Strip all records matching `r[1] in (TEXT_SIZE, CHANGE_WINDOW) and _valid(r[1], r[2], r[4])` from `before` and `after` (ignoring UID `r[0]`).
     - Return `True` iff the remaining non-`36`/`85` record sequences are **100% equal** AND every `36`/`85` record in both `before` and `after` is valid (or any invalid `36`/`85` record remained untouched at the exact same relative slot)!
     - Result: both in-place Step 2 edits AND Step 3 `+1`/`+2` record insertions classify as `command_only == True`, while any dialogue text, speaker, metadata, `PA-04`, or other command change classifies as `False`!
   - Add `saved_box_effective_values(doc)` (or extend `saved_sources` companion):
     - Maps each box's first active segment UID to `(effective_size_value_or_None, effective_window_value_or_None)` at the last saved checkpoint (where `Default` is canonical `23` / `1`, `Invalid`/`Unknown`/`Mixed` is `None`).
     - In `AdvInspector`: show `*` + `· Unsaved` on Box `#k` for `command` ONLY when Box `#k`'s **effective value** differs from its saved effective value (or its single-box/inherited saved source arg changed *and* effective value/spelling on this box changed), so restoring `23` before Box `#14` marks **Box `#13` (`38* · Script · Unsaved`)** and does **NOT** falsely mark **Box `#14`**!

---

### 2.3 Reversible Undo/Redo & Host Commit (`core/undo_journal.py`, `misora.py`)

1. **Extend `DocumentRecordsDelta.native_adv` Payload (`core/undo_journal.py`, `core/adv_edits.py`, `misora.py`):**
   - Support two explicit tagged variants (backward-compatible with Step 2's 3-tuple or normalized into a small frozen descriptor):
     - **`"replace"` (Step 2 shared / single-box in-place edit):** existing 1-arg swap without box rebuild.
     - **`"local_override"` (Step 3 insert + optional restore):** carries `(lifetime, target_summary, inserted_ops)` where `inserted_ops` records the exact inserted `(anchor_prev_uid_or_None, insert_idx, record_snapshot)` entries (including their exact allocated `Record.uid`s!).
   - **`replay_matches()` & `_apply_delta()` for `"local_override"`:**
     - **Undo (`reverse=True`):** verify `lifetime`, verify every inserted `Record.uid` exists once in `doc.records` with exact expected `(cmd_id, cmd_name, args)`, remove ONLY those exact UIDs from `doc.records`, call `doc._rebuild_boxes()`, and assert box count/UIDs match!
     - **Redo (`reverse=False`):** verify `lifetime`, verify none of the inserted UIDs currently exist, re-insert fresh clones carrying those exact UIDs at their verified anchor indices, call `doc._rebuild_boxes()`, and assert box count/UIDs match!
     - **Preserve live state:** NEVER overwrite live `_modified_boxes`, `_modified_box_uids`, `_locked_box_uids`, `_original_jp_by_uid`, `sync_manager`, or selection!
     - **Journal-before-checkpoint rollback:** Reuse Step 2's exact `journal._lock` snapshot/rollback pattern (undo/redo stacks, revision, `_last_active_file`, `doc.records`, `doc.removed_records`, `doc._rebuild_boxes()`, `is_dirty`, `entry["dirty"]`).

2. **Host Methods (`misora.py`):**
   - Extend `_adv_availability(command)` to return BOTH:
     - `shared` availability (existing Step 2 in-place target when a setter exists), AND
     - `local` availability (Step 3 `This box only` target when local override is safe, including on `Default (~23)` / `Default (~Normal)` or when a shared source covers multiple boxes!).
     - Note: if a setter ALREADY covers only the active box (`not shared_target.shared`), collapse cleanly to ONE direct action (`Apply to box #N`, in-place edit — no redundant `This box only` insert option!).
   - Extend `_adv_propose(command, value, scope="local"|"shared")` and `_apply_native_adv(proposal)`:
     - Shared scope (`target.shared`) continues requiring explicit `_adv_consent is proposal`.
     - Local scope (`This box only`) applies directly once a different valid value is entered/picked (no shared-range checkbox needed, since no other box's effective value changes!).
   - Verify `on_save()`, `_save_document_entry()`, and `_inject_document_entry()` all:
     - Re-save `PA-04` artificial-box registry under the new `file_sha256` (so shifted `record_idx` values persist accurately for reopen!).
     - Refresh `_adv_baselines` and `_adv_saved_sources` / effective box baselines cleanly.

---

### 2.4 Inline Scope UI (`ui/adv_inspector.py`)

Keep `AdvInspector`'s exact Step 1/2 direct activation (`Double-click` / `Enter` / `Space`, `ADV locked ▾` / `ADV unlocked ▾`, ribbon `Size ▾`, `Escape` focus restore, wheel safety, Dual View spacer `_align()`).

```text
Shared source example (Box #10 inside #6–#15, unlocked):
Size 23 · Inherited     Window Normal · Inherited     ADV unlocked ▾
Edit Size   [38 ▾]      23 → 38 · Normal reference only
(●) This box only (#10) · Insert 36 before #10, restore 23 before #11
( ) Shared (#6–#15)     · Edit [094] (10 boxes, 4 earlier)
    [ ] I confirm this change for all boxes #6–#15   (shown only when Shared selected)
                                            [Apply to box #10] [Cancel]

Default (~23) example (Box #13, no preceding 36, unlocked):
Size Default (~23)      Window Default (~Normal)      ADV unlocked ▾
Edit Size   [38 ▾]      ~23 → 38 · Normal reference only
This box only (#13) · Insert 36 before #13, restore 23 before #14
                                            [Apply to box #13] [Cancel]
```

- **Default scope selection:** Whenever BOTH `local` and `shared` are available, default to **`This box only`** (`local`). If only one scope is available, show the unavailable scope disabled with its concise reason (e.g., `"Shared unavailable: Box #6 is locked"` while `"This box only (#10)"` remains usable!).
- Switching the radio button between `This box only` and `Shared` calls `_choose()` to recompute the proposal, reset any shared confirmation checkbox, update the live forecast, and update the button label (`Apply to box #10` vs `Apply to boxes #6–#15`).
- In `Details` view for Box `#14` (after Box `#13` restored `23`), list the restore record cleanly without showing a false `* Unsaved` badge on Box `#14`.

---

## 3. Test Placement Matrix (Keep Hosted CI Pinned at 43 Suites)

| Suite | Runner | New Regression Coverage |
|---|---|---|
| `tests/test_stab_w1_05_ast_voice_span.py` | Hosted CI (43) | `core/adv_edits.py` Step 3 local overrides: anchor placement before `12 VO` (proving `36` breaker NEVER detaches voice cue!), anchor before `41(true)` / after `10 TOUCH` / between `41(false)` and `41(true)`, redundant restore skipped when next same-ID setter already precedes next box, EOF last-box handling, branch barriers (`7/8/11` before box / in gap / after last box), `Default (~23)` & `Default (~Normal)` override + canonical restore (`23`/`1`), locked sibling does NOT block unlocked local override while locked target DOES block, `command_only()` `True` for `+1`/`+2` valid `36`/`85` inserts and `False` if text/speaker/other cmd also changes, binary & v2 round-trip parity |
| `tests/test_bugfix_w1b_replace_undo_save_kernel.py` | Hosted CI (43) | Host `_apply_native_adv` for `"local_override"` (single atomic `DocumentRecordsDelta`, exact Undo removes inserted UIDs & Redo re-inserts same UIDs, live `_modified_box_uids`/locks/JP keys untouched, journal/checkpoint rollback on failure), **Box `#13` gets `* Unsaved` while restored Box `#14` does NOT**, **command-only save with inserted `36`/`85` pair suppresses XUAT fallback**, subsequent edit on Box `#13` edits its new dedicated setter in-place without stacking duplicates |
| `tests/test_pa04_headless_contract.py` | Hosted CI (43) | Downstream `PA-04` continuation box & synthetic breaker survive upstream Step 3 local-override `+2` record shift through real temp registry save -> binary reopen -> `restore_artificial_box_tags()` -> delete artificial box cleanly; target box with linked continuation handled fail-closed |
| `tests/test_v154_adv_live_tk.py` | Live Tk | Two-scope radio toggle (`This box only` default vs `Shared` with consent checkbox), disabled unavailable scope reason (e.g., locked sibling allows local while blocking shared), `Default (~23)` / `Default (~Normal)` local override apply + Undo + Redo, restored neighbor box has zero false `Unsaved` badge, narrow Dual View spacer alignment with scope radios visible |

---

## 4. Open Audit & Hole-Finding Prompts for Senior Smart Agent

Please attack this initial Step 3 plan ruthlessly against live `main@3f556802` and push back wherever you see a flaw, hidden coupling, or cleaner design:

1. **Exact `Record` Serialization Shape for Inserted `36` / `85` (`core/story_ast.py`):**
   - Inspect `Record`, `to_binary()`, `from_binary()`, `to_v2_text()`, and `from_v2_text()` in `core/story_ast.py`: what exact `(cmd_id, cmd_name, category, args)` must newly constructed `36` and `85` records use so v2 and binary round-trips stay lossless and `adv_edits._valid()` accepts them before AND after reopen?
2. **`36` Breaker vs Staging Commands (`4 FOCUS`, `50 BUSTUP`, `12 VO`, `3 FACE`, `41 WINDOW_VISIBLE`):**
   - Inspect real JP bundles (`7023000.unity3d`, `9000003.unity3d`, `4015001.unity3d`) and `StoryDocument._rebuild_boxes()` in `core/story_ast.py`: what is the exact safest leading and trailing insertion anchor relative to `10 TOUCH`, `41(false)`/`41(true)`, `4 FOCUS`, `50 BUSTUP`, and `12 VO`? Is there any scenario where inserting `36` before `target_start` splits an earlier box's `voice_record` or changes `box.voice_cue`?
3. **Editing `Default (~23)` / `Default (~Normal)` vs Explicit Prior Value:**
   - Is allowing `This box only` on `Default (~23)` / `Default (~Normal)` (restoring explicit `36("23")` / `85("1")`) safe and aligned with the 2026-12-27 owner decision, and how should the UI/Details label the assumed restore so the translator sees clearly that `23`/`1` will be written?
4. **Last Box in Story (EOF) & Trailing `58 AUTO_END` / `27 BLACK_OUT` / `41(false)`:**
   - When overriding the very last dialogue box in a story, should we omit the trailing restore record (since no dialogue follows) or append one after the final `10 TOUCH` (as `9000003` does at `[497]/[498]`)? What if the story has no `10 TOUCH` after the last box?
5. **Target Box With Linked `PA-04` Continuation Boxes vs Downstream `PA-04` Boxes:**
   - Verify whether downstream `PA-04` boxes truly survive `+1`/`+2` index shift on save + `restore_artificial_box_tags()` reopen, AND decide whether a target box that *itself* has an artificial continuation right after it should stay fail-closed (`"Continuation group cannot be verified"`) or restore after the last linked continuation.
6. **Undo/Redo + Interleaved Text/Structural Edits:**
   - Suppose a translator does: (1) Step 3 local override on Box #13, (2) edits dialogue text on Box #15, (3) Undo text on #15, (4) Undo local override on #13 — or (1) Step 3 local override on #13, (2) PA-04 Insert Continuation on #5 (shifting indices!), (3) tries Undo. How should `replay_matches()` and `_apply_delta()` verify anchor integrity so interleaved edits never corrupt records?
7. **`saved_box_effective_values` & False `* Unsaved` Badge on Restored Neighbor Box:**
   - Verify the cleanest way to keep Box #14 free of a false `* Unsaved` badge when Box #13 inserts `36(23)` before Box #14 — including when Box #14 previously had `Default (~23)` vs explicit inherited `36("23")` vs `36("023")`!
