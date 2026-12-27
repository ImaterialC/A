# Implementation Plan (Lead Rev 2 — Settled Decisions) — `v1.5.5`: CAT ADV Step 3 (Local 1-Box Overrides — `This box only` Insert & Restore Pairs)

- **Author:** Lead Web AI (Gemini) — **Rev 2 sharpened for Senior Smart Agent (Astra) codebase verification & final plan production (all product/policy decisions settled below so minimal/zero user Q&A is needed)**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.4` (`main@3f5568020fb9c7e9c3c7a9e08420068933e6920a`, `ai-slices@720a2bbb0e193d4b576cfecb5194c89dc1aecce2`, PR #75 merged)
- **Target Version (`DEC-31`):** **`1.5.5`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **Prior Context & Blueprints:**
  - Step 2 Completion Report: `ImaterialC/A` `Misora/Reports/2026-12-27_V154_CAT_ADV_Step2_Policy_Relaxation_Report.md` (`e46243e7`)
  - CAT ADV UX & 3-Step Blueprint: `ImaterialC/A` `Misora/Plans/2026-12-26_V153_CAT_ADV_Commands_And_Ruler_Plan.md` (`38afb439`)
  - IL / XUnity / 93-Bundle Census: `ImaterialC/A` `Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md` (`8fbd32fe`)

---

## 1. Settled Product & Policy Decisions (Do Not Re-Ask User Unless Code Contradicts)

Every product/UX ambiguity has been resolved upfront so planning can proceed directly from codebase inspection:

| # | Topic | Settled Decision for `v1.5.5` (Step 3) |
|---|---|---|
| **D1** | **Policy Gate & Live-Game Scope** | **No `QUALIFIED_TRANSITIONS` / client-evidence gate** (same as `v1.5.4` PR #75 owner decision). Once `adv_command_editing` is enabled in Options and structural + detached-simulation guards pass, local 1-box overrides are immediately active for `36 TEXT_SIZE` (`4–100`, canonical ASCII decimal, presets `18..60`) and `85 CHANGE_WINDOW` (`1..3`). Live-game playback is **OUT OF SCOPE** as a merge gate (recorded as optional spot-check in `MANUAL_QA.md`). |
| **D2** | **Override on `Default (~23)` / `Default (~Normal)`** | **ALLOWED** on clean, branch-free paths. Insert the new `36`/`85` before the target box and restore canonical **`36("23")`** or **`85("1")`** before the next box (unless an existing valid same-ID setter already precedes the next box, or target is the final box). Disclose explicitly in the editor summary (`restore default 23` / `restore default Normal`). |
| **D3** | **Last Box in Story (EOF)** | **Omit trailing restore record** when `box_idx == len(doc.boxes) - 1` (insert ONLY the leading setter), **provided** zero active `BRANCH_COMMANDS` (`7, 8, 11`) appear in `(target_end, len(doc.records))`. Label clearly: `(last box — no restore needed)`. |
| **D4** | **Dedicated 1-Box Setter Precedence** | When an existing valid setter already covers **only** the active box (`not shared_target.shared`), offer **ONLY** Step 2's in-place replacement (`Apply to box #N`) — **no scope radios** and **no redundant stacking**. |
| **D5** | **Shared Setter Scope Default & Locks** | When both `local` and `shared` are eligible on a multi-box setter, show both radio options and **default to `(●) This box only (#N)`**. Shared scope keeps its explicit consent checkbox. A lock on a *sibling* box (e.g., `#12` locked while editing `#13`) blocks `Shared` (shown disabled with reason) while **allowing `This box only (#13)`**. A lock on the target box itself blocks both. |
| **D6** | **`PA-04` Artificial Continuations** | **Downstream `PA-04` boxes** (outside target box, e.g., Box `#20` when overriding `#10`): **ALLOWED** — their `record_idx` shifts by `+1`/`+2`, synthetic `touch#10` adjacency `abs(pos[breaker] - pos[owner]) == 1` stays intact, and existing save/inject paths re-save the SHA-256 registry under the new file hash.<br>**Target box IS artificial (`_pa04_continuation`) OR immediately followed by an artificial continuation (`box_idx + 1` has `_pa04_continuation`)**: **FAIL CLOSED (`code="continuation"`)** in `v1.5.5`. Do not infer parent chains from adjacency. |
| **D7** | **Inserted `Record` Wire Shape** | Construct new records matching exact binary-decoded shape so binary/v2 round-trips have zero rename drift: `Record(cmd_id=36, cmd_name="cmd_36", args=[str(value)], category="Other")` and `Record(cmd_id=85, cmd_name="cmd_85", args=[str(value)], category="Other")`. |
| **D8** | **Zero False `* · Unsaved` on Restored Neighbor** | Show `* · Unsaved` on Box `#k` ONLY when Box `#k`'s **effective value** differs from its saved effective value (with `Default` normalized to `23` / `1`) OR its pre-existing saved source UID changed `args`. Thus overriding `#13` (`23 -> 38`) marks `#13` as `38* · Script · Unsaved`, while `#14` (restored to `23` by a newly inserted restore record) stays **unmarked** (no false `* Unsaved`). |
| **D9** | **Backward-Compat `DocumentRecordsDelta.native_adv`** | Preserve Step 2's exact 3-tuple `(lifetime, target, argument)` for `"replace"` ops (existing `tests/test_bugfix_w1b_replace_undo_save_kernel.py` unpacks `lifetime, target, argument = delta.native_adv`!). Use a distinct discriminator for Step 3 local overrides (e.g., 4-tuple `("local_override", lifetime, target, inserted_specs)` or a dedicated optional field `native_adv_override: Optional[tuple] = None` on `DocumentRecordsDelta`) so zero Step 2 tests break. |
| **D10** | **No Auto-Delete on Reopen & Out-of-Scope Boundaries** | Never auto-delete presumed pairs after reopen (Undo removes inserted records during the session; post-reopen edit back to `23`/`Normal` updates the dedicated setter in-place). Keep `core/story_ast.py`, `core/word_wrap.py`, `assets/icons/**`, ruler steps `57/60/67/72/96/115/144`, 43 CI suites, 5 Options categories, mixin AST locks (`test_mod_06/07/10/11`), and Story CLI (`story.bat`, HELD for Mimi) untouched. |

---

## 2. Concrete Technical Design (Exact Seams on `main@3f556802`)

### 2.1 Pure-Stdlib Local Override Engine (`core/adv_edits.py`, Rule 22 Compliant)

Keep all existing Step 2 functions (`assess_existing_adv_edit`, `plan_existing_adv_edit`, `snapshot`, `saved_sources`, `command_only`, `replay_matches`) working cleanly, and add Step 3 local-override support:

1. **Exact Anchor Algorithm (`assess_local_adv_override(doc, index, command, *, locked=(), clean=True, trusted=True, bundle=True)`):**
   - **Target preconditions:**
     - `clean`, `trusted`, `isinstance(doc, StoryDocument)`, `0 <= index < len(doc.boxes)`, `command in (TEXT_SIZE, CHANGE_WINDOW)`, `index not in locked`.
     - Unique record UIDs, valid `int`/`str` types, `box.segs` non-empty, every segment record is `cmd_id == 6`, `cmd_name == "print"`, `len(args) >= 2` (blocks legacy `tag#35` narration).
     - `states = resolve_document_adv_state(doc)`: zero `unresolved` / `branch` segments on `states[index]`; `{s.get(command) for s in states[index].segments}` has cardinality `1` (either `{None}` for `Default` or `{valid_setting}` with `valid_setting.value is not None` and `_valid(...)`).
     - **PA-04 target/adjacent-continuation guard:** fail closed (`"continuation"`) if any record in `box.segs` has `_pa04_continuation` OR (`index + 1 < len(doc.boxes)` and any record in `doc.boxes[index + 1].segs` has `_pa04_continuation`).
     - **Prior value:** `(source.value, source.args[0], False)` if `source is not None` else `(23 if command == TEXT_SIZE else 1, "23" if command == TEXT_SIZE else "1", True)`.
   - **Leading anchor (`insert_before_idx`):**
     - `target_start, target_end, _ = doc._get_box_record_span(doc.boxes[index])` *(already includes `box.voice_record` `12 VO`, so inserting at or before `target_start` NEVER detaches voice cues even though `36 in DEFAULT_BREAKER_IDS`!)*.
     - `prev_bound = (doc._get_box_record_span(doc.boxes[index - 1])[1] + 1) if index > 0 else 0`.
     - Verify zero active `BRANCH_COMMANDS` (`7, 8, 11`) anywhere in `[0, target_start)`.
     - Walk active records in `[prev_bound, target_start)` backward from `target_start - 1`:
       - Stop immediately on `10 TOUCH` (never cross previous box's closing tap).
       - If an active `41 WINDOW_VISIBLE` with `len(args) == 1 and args[0].lower() == "true"` is encountered, set `insert_before_idx = pos` and stop.
       - Otherwise `insert_before_idx = target_start`.
     - Verify `insert_before_idx` does not fall strictly between a `_pa04_owner_uid` breaker and its `_pa04_continuation` owner.
   - **Trailing restore anchor (`restore_before_idx: Optional[int]`):**
     - If `index == len(doc.boxes) - 1` (EOF): verify zero active `BRANCH_COMMANDS` in `(target_end, len(doc.records))`; set `restore_before_idx = None`.
     - Else (`next_start = doc._get_box_record_span(doc.boxes[index + 1])[0]`):
       - Scan active records in `(target_end, next_start)`:
         - Any active `BRANCH_COMMANDS` -> fail closed (`"branch"`).
         - First active `r.cmd_id == command`: if `_valid(...)` -> `restore_before_idx = None` (already reset before next box); else -> fail closed (`"boundary"`).
       - If restore is required:
         - Find first active `10 TOUCH` in `(target_end, next_start)`; let `after_tap = tap_pos + 1` if found else `target_end + 1`.
         - Scan active records in `[after_tap, next_start)`: if an active `41 WINDOW_VISIBLE` (`arg0.lower() == "true"`) exists, set `restore_before_idx = pos_41_true`; else set `restore_before_idx = next_start`.
         - Verify `restore_before_idx` does not split a `_pa04_owner_uid` breaker from its `_pa04_continuation` owner.
   - **Detached Simulation Proof (`_simulate_local_override`):**
     - Deep-copy `doc.records` + `doc.removed_records` onto a detached `StoryDocument`.
     - Insert restore record FIRST at `restore_before_idx` (if not `None`), then insert leading setter record at `insert_before_idx`.
     - Rebuild via `trial._rebuild_boxes()` and assert ALL of:
       1. `_shape(doc) == _shape(trial)` (exact box count, box UIDs, kinds, speakers, `voice_cue`, `voice_record.uid`, and segment `(uid, text)`!).
       2. Downstream `PA-04` `_ownership` integrity: same count of `_pa04_continuation` tags, same count of `_pa04_owner_uid` links, every link maintains `abs(active_pos[breaker] - active_pos[owner]) == 1`, and `build_artificial_box_descriptors(trial, is_bundle=bundle)` preserves every artificial box's `(box_idx, kind, speaker, text_sha256, extra_args)` with exact shifted `record_idx`!
       3. `resolve_document_adv_state(trial)`:
          - On `index`: `command` resolves to the newly inserted setter (`args == (str(value),)`), all other tracked fields unchanged.
          - On every `j != index`: effective parsed value of `command` (default normalized to `23`/`1`) and every other tracked field matches pre-edit state!

2. **Generalized `command_only(before, after)` & `saved_box_effective_values(doc)`:**
   - `command_only(before, after)`:
     - Require non-empty `before` and `[r[1:] for r in before] != [r[1:] for r in after]`.
     - Strip records where `r[1] in (TEXT_SIZE, CHANGE_WINDOW) and _valid(r[1], r[2], r[4])` from both `before` and `after`.
     - Return `True` iff remaining `(cmd_id, cmd_name, category, args)` tuples are identical!
   - `saved_box_effective_values(doc)`:
     - Returns `tuple((box_first_seg_uid, eff_size, eff_window), ...)` from `resolve_document_adv_state(doc)` where clean `Default` maps to `23` / `1`, explicit valid maps to `setting.value`, and `Invalid`/`Mixed`/`Unknown` maps to `None`.

3. **Undo/Redo Replay (`replay_matches` / `replay_local_override_matches`):**
   - Payload stores `(lifetime, target, inserted_specs)` where each entry in `inserted_specs` is `(insert_idx, uid, cmd_id, cmd_name, category, arg_str, prev_active_uid_or_None, next_active_uid_or_None)`.
   - **Undo (`reverse=True`):** verify `doc._adv_lifetime is lifetime`, every inserted `uid` exists once in active `doc.records` with exact `(cmd_id, cmd_name, [arg_str])`, removing them leaves the exact active `(uid, cmd_id, cmd_name)` sequence expected by `delta.old_records` (allowing interleaved text-only edits on other boxes while failing closed on interleaved structural inserts/deletes!), then remove those exact UIDs and call `doc._rebuild_boxes()`.
   - **Redo (`reverse=False`):** verify `doc._adv_lifetime is lifetime`, none of the inserted UIDs exist in `doc.records`, active `(uid, cmd_id, cmd_name)` sequence matches `delta.old_records`, re-insert cloned `Record` objects with those exact UIDs at their verified positions, and call `doc._rebuild_boxes()`.

---

### 2.2 Host Wiring, Checkpoints & Save Paths (`core/undo_journal.py`, `misora.py`)

1. **`core/undo_journal.py`:**
   - Keep `DocumentRecordsDelta.native_adv: Optional[tuple] = None` backward-compatible (Step 2 3-tuple `(lifetime, target, argument)` untouched) and add either a dedicated `native_adv_override: Optional[tuple] = None` (or a tagged 4-tuple handled cleanly in `record_native_adv`, `on_undo`, `on_redo`, `_apply_delta`). Prefer `native_adv_override` or explicit discriminator so zero Step 2 tests break!
2. **`misora.py`:**
   - Store `_adv_saved_effective[key] = adv_edits.saved_box_effective_values(doc)` alongside `_adv_baselines` / `_adv_saved_sources` in `_record_saved_checkpoint()` and clear on `close_file()` / `_close_all_documents_without_prompt()`.
   - Extend `_adv_availability(command)` / `_adv_propose(command, value, scope="local"|"shared")` / `_apply_native_adv(proposal)`:
     - Keep Step 2's exact `_adv_flush()`, `_adv_busy`, `_adv_pending`, `_adv_consent` (required for `shared`, not required for `local`), `journal._lock` snapshot + rollback (restoring `doc.records`, `doc.removed_records`, `doc._rebuild_boxes()`, `is_dirty`, `entry["dirty"]`, undo/redo stacks, revision, `_last_active_file`), and `journal.record_native_adv` before `_evaluate_checkpoints_for_op()`.
   - In `_apply_delta`: handle `"local_override"` before the generic `DocumentRecordsDelta` branch, preserving live `_modified_boxes`, `_modified_box_uids`, `_locked_box_uids`, `_original_jp_by_uid`, `sync_manager`, and selection.
   - Verify `on_save()` (`command_only` now automatically covers Step 3 inserts!), `_save_document_entry()`, and `_inject_document_entry()` all update `_adv_saved_effective` and re-register `PA-04` descriptors under the new file SHA-256.

---

### 2.3 Two-Scope Inline Editor & Unsaved Marker (`ui/adv_inspector.py`)

- **Scope UI inside `self.edit` (packed cleanly with `Panel.TRadiobutton` / `Panel.TLabel` styles for Dark/Light WCAG contrast):**
  - **Dedicated 1-box source:** No radios; direct `Apply to box #N` (unchanged Step 2).
  - **Default (`~23` / `~Normal`) with `local` ok:** No radios; summary says `This box only (#N) · Insert 36 before #N, restore default 23 before #N+1` (or `last box — no restore needed`), direct `Apply to box #N`.
  - **Shared source (multi-box):** Show radio row `(●) This box only (#N)` (default when `local` is ok) and `( ) Shared (#first–#last)` (with consent checkbox shown ONLY when `Shared` is selected). If one scope is blocked (e.g., sibling box locked), keep that radio disabled with its concise reason while letting the other scope work!
- **Unsaved `* · Unsaved` marker:** Compare current box effective value against `_adv_saved_effective` (plus existing saved-source arg diff for pre-existing source UIDs) so restored neighbor Box `#N+1` never gets a false `* · Unsaved` badge.
- Call `self._align()` whenever scope/consent widgets pack or unpack so Dual View spacer alignment stays pixel-matched.

---

## 3. Verification & Docs Polish Scope

- **Keep Hosted CI at 43 suites:**
  - Extend `tests/test_stab_w1_05_ast_voice_span.py` (Step 3 anchor placement around `12 VO`/`41`/`10 TOUCH`, redundant restore skip, EOF, branch barriers, `Default (~23)`/`Default (~Normal)`, sibling lock vs target lock, `command_only()` for `+1`/`+2` inserts, binary/v2 round-trip).
  - Extend `tests/test_bugfix_w1b_replace_undo_save_kernel.py` (host `"local_override"` commit, Undo/Redo UID preservation & interleaved-edit safety, rollback on journal/checkpoint failure, zero false `* Unsaved` on restored neighbor, command-only XUAT suppression on inserted pair, subsequent edit updates dedicated setter in-place).
  - Extend `tests/test_pa04_headless_contract.py` (downstream `PA-04` continuation survives upstream `+2` insert through real temp registry save -> binary reopen -> `restore_artificial_box_tags()` -> delete artificial box; target/adjacent artificial box stays fail-closed).
  - Extend `tests/test_v154_adv_live_tk.py` (two-scope radio default `This box only` vs `Shared` consent, locked sibling allows local, `Default` override + Undo/Redo, neighbor has zero false `Unsaved` badge, Dual View spacer alignment, Dark theme WCAG contrast).
- **Docs Sync:** Update `DECISIONS.md` (`DEC-08` Step 3), `TECHNICAL_SPEC.md`, `MANUAL_QA.md`, and clean up the leftover `v1.5.4` `(candidate, unmerged)` / `## [Unreleased]` wording in `CHANGELOG.md`, `PROJECT_STATE.md` (`<= 15,360 B`), and `MILESTONES.md`.

---

## 4. Technical Seams for Smart Agent (Astra) Codebase Verification

All product/policy decisions above are settled. Please inspect live `main@3f556802` and verify only the concrete code seams (pushing back if any code reality contradicts a detail above):
1. Verify `core/story_ast.py` `Record` round-trip (`cmd_36`/`cmd_85`, `category="Other"`) and `_get_box_record_span()` / `_rebuild_boxes()` behavior when `36` (`DEFAULT_BREAKER_IDS`) is inserted before `41(true)` or `target_start` across real JP layouts (`7023000`, `9000003`, `4015001`).
2. Verify `DocumentRecordsDelta` replay (`misora.py:_apply_delta`, `on_undo`, `on_redo`) cleanly distinguishes Step 2 3-tuple `native_adv` from Step 3 local-override payload without breaking any existing `test_bugfix_w1b` assertion.
3. Verify `PA-04` `_ownership()` check when downstream artificial boxes shift `record_idx` by `+1`/`+2` and confirm `restore_artificial_box_tags()` round-trips cleanly after save.
4. Verify `ui/adv_inspector.py` radio/consent layout at narrow Dual View / 125% DPI and Dark/Light `Panel.TRadiobutton` styling.
