# Implementation Plan (Lead Initial Version) — `v1.5.4`: CAT ADV Step 2 (Opt-In Existing Command Editing, Settings Gate, Atomic Undo & Command-Only Save Guard)

- **Author:** Lead Web AI (Gemini) — **Initial Lead Plan for Senior Smart Agent local codebase audit, critique, hole-finding, and tempering**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.3` (`main@6581892c9d6a16bc524d518f9e5043fe1b07d3e2`, `ai-slices@1dc6cdedb41c356849756f434f4f95d16e23c794`)
- **Target Version (`DEC-31`):** **`1.5.4`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **Prior Context & Blueprints:**
  - Step 1 Verification Report: `ImaterialC/A` `Misora/Reports/2026-12-27_V153_CAT_ADV_Ruler_Step1_Verification_Report.md` (`9182bb5b`)
  - CAT ADV UX & 3-Step Architecture Blueprint: `ImaterialC/A` `Misora/Plans/2026-12-26_V153_CAT_ADV_Commands_And_Ruler_Plan.md` (`38afb439`)
  - IL / XUnity / 93-Bundle Study: `ImaterialC/A` `Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md` (`8fbd32fe`)
- **CI & Architecture Governance:**
  - Keep Hosted CI pinned at exactly **43 suites** (add new pure-Python headless tests inside existing registered suites; add live-Tk tests in existing live-Tk suites).
  - Preserve **Rule 22** (`import core` loads neither `tkinter` nor `UnityPy`), **`DEC-04`** (`assets/icons/**` untouched), **5-category `OptionsSettingsModal` lock** (`test_pa02b_headless_contract.py`), and **all mixin AST locks** (`PanelsMixin` 13 callables / 2 `tk.*Var` in `test_mod_07`, `ChromeMixin` 16/16 in `test_mod_06`, `AllScriptViewMixin` 55 in `test_mod_10`, `ShellIntegrationMixin` 27/5 zero `after_cancel` in `test_mod_11`).
  - Respect byte caps (`AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`) and keep `PYTHONDONTWRITEBYTECODE=1` / `-B` hygiene (0 new `.pyc`).

---

## 1. Goal & Scope Boundary

Ship **Step 2 of the CAT ADV track** cleanly on top of the merged `v1.5.3` Step 1 inspector (`core/adv_commands.py`, `ui/adv_inspector.py`, `ui/dialogue_ruler.py`):

1. **Opt-In Editing Gate (`misora_config.json` + `Options & Settings`):**
   - Persist top-level `"adv_command_editing": false` (default locked; only strict JSON `true` unlocks).
   - Surface a staged checkbox inside `Options & Settings -> Appearance & Customize` (`Native ADV commands` group, outside Live Preview traces and Reset Defaults) with transactional `Apply & Save`, error handling, and immediate live refresh across open stories.
2. **Pure-Stdlib Existing-Command Edit Planner (`core/adv_edits.py`):**
   - Validate and plan in-place single-argument replacements for **existing** `36 TEXT_SIZE` and `85 CHANGE_WINDOW` commands without mutating live documents until host validation succeeds.
   - Enforce strict fail-closed eligibility: block assumed defaults (no preceding command), malformed/multi-arg commands, mixed-segment boxes, branch-uncertain paths (`7/8/11`), unresolved/duplicate UIDs, active Raw Edit mode, and any locked box anywhere in the command's projected reach.
3. **Inline Direct-Activation Editing & Unsaved `*` Tracking (`ui/adv_inspector.py`, `misora.py`):**
   - Keep `Size` and `Window` labels as direct targets (`Double-click` / `Enter` / `Space`) plus the `ADV locked ▾` / `ADV unlocked ▾` menu button and ribbon `Size ▾` entry.
   - Open the inline editor (inside `AdvInspector`, keeping Dual View spacer alignment synced) when unlocked and eligible; open `Details` with the exact block reason when locked or view-only.
   - Require explicit confirmation of the named range before enabling Apply on multi-box shared commands (`Change K boxes`); allow direct `Apply to box #N` when the command reaches only the active box.
   - Track per-source unsaved command edits against saved checkpoints (`*` + amber `Unsaved` marker; clears on Undo back to baseline or successful primary Save; preserved on failed Save).
4. **Atomic Undo & Command-Only Save XUAT Guard (`misora.py`):**
   - Apply edits in one atomic `DocumentRecordsDelta` transaction preserving record UIDs, locks, JP keys, and `PA-04` artificial-box descriptors.
   - Guard active Save (`on_save()` for both bundle and v2 paths) so a **command-only save** (no dialogue text/speaker/metadata changes) skips the current-box XUAT fallback sync while preserving mixed text+command saves and pending XUAT retries.

**Explicitly Out of Scope for `v1.5.4`:**
- **NO local 1-box command insertion/restoration (`Step 3` / `v1.5.5`)** — inserting new `36`/`85` commands and restoring prior values stays deferred until live client placement/visibility/voice ordering is qualified.
- **NO changes** to `core/story_ast.py` wire maps/serializers, `core/word_wrap.py`, `assets/icons/**`, or Story CLI / `story.bat` (Auto Story remains HELD for Mimi).
- **NO changes** to calibrated `s23-normal` ruler steps (`57/60/67/72/96/115/144`) or confidence policy (editing `36` from `23` to `38` or `85` to `Emphasis` naturally transitions the ruler to `Normal reference only` via the existing Step 1 pipeline).

---

## 2. File-by-File Implementation Design

### 2.1 Version & Governance (`__init__.py`, `docs/project/DECISIONS.md`, `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`, `docs/specs/TECHNICAL_SPEC.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.3"` -> `__version__ = "1.5.4"` (`DEC-31`).
2. **`docs/project/DECISIONS.md`:** Narrow `DEC-08` addendum authorizing opt-in, config-gated in-place editing of existing single-argument `36 TEXT_SIZE` and `85 CHANGE_WINDOW` commands in clean story Dialogue (`v1.5.4` Step 2) while keeping local command insertion unauthorized until Step 3 client qualification.
3. **Doc sync** in `CHANGELOG.md`, `PROJECT_STATE.md` (`<= 15,360 B`), `docs/project/MILESTONES.md`, and `docs/specs/TECHNICAL_SPEC.md`.

---

### 2.2 New Pure-Stdlib Module: `core/adv_edits.py` (Rule 22 Compliant)

Zero `tkinter` or `UnityPy` imports. Consumes `core.adv_commands` (`TEXT_SIZE`, `CHANGE_WINDOW`, `WINDOW_NAMES`, `AdvSetting`, `BoxAdvState`, `resolve_document_adv_state`) and duck-typed `StoryDocument`.

1. **Candidate Value Sets (Verified from 93-Bundle Census `8fbd32fe`):**
   - `ALLOWED_TEXT_SIZE_VALUES: Tuple[int, ...] = (23, 28, 30, 32, 38, 40, 45, 50, 60)`
   - `ALLOWED_WINDOW_VALUES: Tuple[int, ...] = (1, 2, 3)` (`1=Normal`, `2=Feeling`, `3=Emphasis`)
   - *(Audit point for Smart Agent: confirm whether Step 2 should stay strictly on these 9 observed `TEXT_SIZE` values or accept validated positive ints; staying on the 9 observed presets is fail-closed and prevents untested extremes.)*

2. **Immutable Data Models:**
   ```python
   @dataclass(frozen=True)
   class AdvEditTarget:
       cmd_id: int
       source_uid: int
       source_row: int
       old_args: Tuple[str, ...]
       old_value: int
       first_box: int          # 0-based inclusive
       last_box: int           # 0-based inclusive
       affected_boxes: Tuple[int, ...]
       is_shared: bool         # len(affected_boxes) > 1

   @dataclass(frozen=True)
   class AdvEditAvailability:
       cmd_id: int
       editable: bool
       reason: str             # "" when editable, specific human reason when blocked
       target: Optional[AdvEditTarget]

   @dataclass(frozen=True)
   class AdvEditProposal:
       cmd_id: int
       target: AdvEditTarget
       new_value: int
       new_arg: str
       doc_revision: Any       # host-supplied opaque revision token (e.g., (id(doc), id(doc.boxes), undo_rev))
       forecast_note: str      # e.g. "23 → 38 · Normal reference only"
   ```

3. **Pure Planning & Validation API:**
   - `assess_existing_adv_edit(doc, projection, box_idx, cmd_id, *, locked_boxes=(), raw_edit_active=False) -> AdvEditAvailability`:
     1. Validate `cmd_id in (TEXT_SIZE, CHANGE_WINDOW)`, `doc` has `records`/`removed_records`/`boxes`, and `0 <= box_idx < len(doc.boxes)`.
     2. If `raw_edit_active`: return blocked (`"Finish or cancel Raw Commands editing first"`).
     3. Look up `state = projection.get(box_idx)`. Fail closed if missing, `not state.segments`, or any segment has `unresolved` (`"Unresolved PRINT record"`).
     4. Fail closed if any segment has `branch` (`"Control-flow branch precedes this box"`).
     5. Inspect `{seg.get(cmd_id) for seg in state.segments}`:
        - If `len > 1`: fail closed (`"Mixed command sources across segments"`).
        - If `setting is None`: fail closed (`"No size/window command before this box"`).
        - If `setting.value is None` or `len(setting.args) != 1`: fail closed (`"Malformed or multi-argument command; edit in Raw Commands"`).
     6. Cross-check live `doc.records`: verify exactly ONE active record (not in `doc.removed_records`) has `uid == setting.source_uid`, `cmd_id == cmd_id`, `tuple(args) == setting.args`, and lives at `setting.row`.
     7. Compute exact `affected_boxes`: every box index `i` in `projection` where ANY segment references `setting.source_uid` (not just assuming contiguous `range(first_box, last_box + 1)` in case a mid-range box is mixed or skipped!).
     8. Check locks across ALL `affected_boxes`: if `locked_hit := [i for i in affected_boxes if i in locked_set]`, fail closed with explicit box numbers (e.g., `"Box #12 in affected range is locked"`).
     9. Check `PA-04` artificial continuation safety across `affected_boxes`: verify editing `args[0]` on `setting.source_uid` preserves `is_artificial_box` / descriptor integrity (block if any unexpected structural conflict is found).
     10. Return `AdvEditAvailability(cmd_id, True, "", AdvEditTarget(...))`.

   - `plan_existing_adv_edit(doc, projection, box_idx, cmd_id, new_value, *, doc_revision, locked_boxes=(), raw_edit_active=False) -> Tuple[Optional[AdvEditProposal], str]`:
     1. Call `assess_existing_adv_edit(...)`; return `(None, avail.reason)` if not editable.
     2. Validate `type(new_value) is int` and `new_value` in allowed values (`ALLOWED_TEXT_SIZE_VALUES` / `ALLOWED_WINDOW_VALUES`).
     3. Reject no-op: if `new_value == avail.target.old_value`, return `(None, "Value is unchanged")`.
     4. Build honest `forecast_note`: simulate post-edit state on the target box (combining `new_value` with the *other* field's existing state and any `123 TEXT_SPACING_Y` / inline size / other reasons) so changing `38 -> 23` while still in `Emphasis` still reports `"Normal reference only"`.
     5. Return `(AdvEditProposal(...), "")`.

   - `apply_existing_adv_edit_to_records(doc, proposal) -> Tuple[List[Any], Set[int]]`:
     - Re-verifies unique active target record matching `(source_uid, cmd_id, old_args)` on `doc.records` (raising `ValueError` on any drift).
     - Snapshots `old_records = copy.deepcopy(doc.records)` and `old_removed = set(doc.removed_records)`.
     - Mutates ONLY `target_record.args = [proposal.new_arg]` (preserving `uid`, `cmd_id`, `cmd_name`, `category`).
     - Calls `doc._rebuild_boxes()` and asserts box count and per-box segment UIDs are unchanged (rolling back `doc.records`/`doc.removed_records` + `_rebuild_boxes()` on any failure!).
     - Returns `(old_records, old_removed)` for the host's `DocumentRecordsDelta`.

4. Re-export public symbols cleanly from `core/__init__.py` and import via both package/script branches in `misora.py`.

---

### 2.3 Opt-In Permission Preference & `Options & Settings` UI (`misora.py`, `ui/dialogs/options_modal.py`)

1. **Host Config Load & Transactional Save (`misora.py`):**
   - In `MisoraApp.__init__`: initialize `self.adv_command_editing: bool = False`.
   - In `_load_user_prefs()`: read `raw.get("adv_command_editing")` and assign `self.adv_command_editing = (raw.get("adv_command_editing") is True)` (strict boolean `True` only; missing/`False`/`1`/`"true"` all resolve to `False`).
   - In `_save_user_prefs(..., adv_command_editing_override: Optional[bool] = None) -> bool`:
     - Include `"adv_command_editing": bool(self.adv_command_editing if adv_command_editing_override is None else adv_command_editing_override)` in `payload` so unrelated saves preserve the flag and transactional saves can stage a candidate value before mutating `self.adv_command_editing`.
   - Fix `_apply_theme_and_fonts_live(self, save: bool = True, *, adv_command_editing_override: Optional[bool] = None) -> bool`:
     - Currently `_apply_theme_and_fonts_live` ignores `_save_user_prefs()`'s return bool! Return `ok = self._save_user_prefs(..., adv_command_editing_override=adv_command_editing_override)` when `save=True` (and `True` when `save=False`), and commit `self.adv_command_editing = bool(adv_command_editing_override)` ONLY when `ok` is `True`, followed by immediate `self._on_adv_editing_permission_changed()` refresh!
   - Add `self._on_adv_editing_permission_changed()`:
     - If `self.adv_inspector` exists: discard any open native draft if relocked, refresh field labels/menu (`ADV locked ▾` <-> `ADV unlocked ▾`), and refresh ribbon `Size ▾` state without touching dirty state, undo history, or XUAT!

2. **Settings Modal (`ui/dialogs/options_modal.py`):**
   - Keep exact **5 categories** (`Appearance & Customize`, `Paths & Folders`, `MTL & XUAT Settings`, `AI Quick Launch`, `Log`).
   - Inside `Appearance & Customize` (making the Appearance panel scrollable if needed so the footer stays reachable at 768p & 125% DPI!):
     - Add a visually separated **`Native ADV commands`** `tk.LabelFrame` / section below typography & Live Preview.
     - Add `self.var_adv_command_editing = tk.BooleanVar(master=self.window, value=bool(getattr(app, "adv_command_editing", False)))`.
     - **CRITICAL:** Do NOT attach `_on_appearance_changed` Live Preview traces to `self.var_adv_command_editing`, and do NOT reset it in `reset_defaults()`!
     - Checkbox text: `"Allow editing Size and Window in story dialogue"` + muted note: `"Applies to all open stories. A command can affect several boxes. Box locks still apply."`
     - Inline status/error label in the footer/section for failed saves (e.g., if relocking fails on disk write: `"Could not save setting — native ADV editing remains enabled."`).
   - Update `apply_and_save()`:
     - Pass `adv_command_editing_override=bool(self.var_adv_command_editing.get())` into `_apply_appearance(save=True)` (which calls one atomic `_save_user_prefs(...)`).
     - Close modal and show toast ONLY if save returns `True`; on `False`, keep modal open, preserve prior `app.adv_command_editing`, show explicit inline error, and allow retry or Cancel.
   - Support opening straight to this section via `app._open_options_dialog("appearance", focus_adv_editing=True)` (focusing the checkbox and scrolling it into view).

---

### 2.4 Host Apply Transaction, Saved Command Baseline & Command-Only Save XUAT Guard (`misora.py`)

1. **Per-Document Saved ADV Command Baseline:**
   - Add helper `_capture_adv_command_baseline(doc) -> Dict[int, Tuple[int, Tuple[str, ...]]]`:
     - Maps each active `TRACKED` (`36`, `85`) record's `uid` to `(cmd_id, tuple(args))`.
   - Store `adv_cmd_baseline` alongside `_saved_state_checkpoints[key]` whenever `_record_saved_checkpoint()` runs (on `open_file`, successful primary `on_save`, and `_reload_diverged_entry_from_disk`), and also snapshot/restore per-document in `open_documents[open_k]`.
   - When `on_apply_raw_commands()` replaces all record UIDs, mark `adv_cmd_baseline = None` (comparison unavailable until next primary save) rather than comparing stale UIDs.
   - Helper `_get_unsaved_adv_sources(self) -> Optional[Dict[int, Tuple[int, Tuple[str, ...]]]]`:
     - Returns `None` if baseline is unavailable; otherwise returns `{uid: (cmd_id, baseline_args)}` for every active `36`/`85` record whose current `tuple(args) != baseline_args`.
     - Because this compares live `doc.records` against the saved checkpoint dynamically:
       - `Undo` back to the saved value automatically clears `*` and `Unsaved`!
       - `Redo` restores `*` and `Unsaved`!
       - Successful primary `on_save()` refreshes the baseline and clears `*`!
       - Failed `on_save()` does NOT advance the baseline, keeping `*` visible!

2. **Host Apply Method (`MisoraApp.apply_native_adv_edit(self, proposal: AdvEditProposal) -> Tuple[bool, str]`):**
   1. Guard `self.adv_command_editing is True`, not in Raw Edit mode, not inside an active undo batch, and `self._current_adv_state() is not None`.
   2. Flush pending text edits FIRST (`self._commit_widget_edit()`, `self._flush_quick_edit_session()`).
   3. Re-validate live state against `proposal`:
      - Rebuild/fetch fresh `projection`, re-check `doc_revision` (or exact live `(source_uid, cmd_id, old_args, affected_boxes, locked_boxes)` match!). If anything drifted during flush (e.g., text flush caused an error, lock changed, or document/box changed), return `(False, "Document changed — review refreshed impact and apply again")` without mutating!
   4. Execute `old_records, old_removed = apply_existing_adv_edit_to_records(doc, proposal)`.
   5. Build and record ONE `DocumentRecordsDelta`:
      - Preserve `old_box_idx == new_box_idx == self.current_box_idx`, `old_is_box0 == new_is_box0 == False`, `old_locked_uids == new_locked_uids`, `old_jp_by_uid == new_jp_by_uid`, and `old_modified_uids == new_modified_uids == set(self._modified_box_uids)` (so Undo/Redo of a command edit NEVER alters `_modified_box_uids` or `_original_jp_by_uid`!).
      - On `undo_journal.record()` exception, roll back `doc.records = old_records`, `doc.removed_records = old_removed`, `doc._rebuild_boxes()`, and return `(False, f"Failed to record undo state: {exc}")`.
   6. Invalidate `self._adv_projection = None`, mark dirty (`self._mark_document_dirty(self.current_file_path)`), update `_dirty_state_changed()`, refresh Dialogue ruler/indicator/inspector/disabled Raw view together while preserving `txt_dialogue` caret & selection!
   7. Return `(True, f"Updated {label} ({old_disp} → {new_disp})")`.

3. **Command-Only Save XUAT Guard (`misora.py:on_save()`):**
   - Inspect both bundle and v2 save branches in `on_save()` where `sync_xuat` runs `_sync_modified_boxes_to_xuat(...)` and currently falls back to syncing `self.current_box_idx` even when `_modified_boxes` / `_modified_box_uids` are empty.
   - Add helper `_is_command_only_unsaved_change(self, file_path: Path) -> bool`:
     - True iff `not self._modified_boxes` AND `not self._modified_box_uids` AND `not self._has_unsaved_metadata_change()` (i.e., Box 0 metadata unchanged vs saved checkpoint) AND `bool(self._get_unsaved_adv_sources())` (native ADV commands changed since last save).
   - When `_is_command_only_unsaved_change(...)` is `True`:
     - Skip the active-box XUAT fallback sync on BOTH bundle and v2 saves!
     - Still run any genuinely pending XUAT retries if present, still run normal primary save + `_record_saved_checkpoint()` + `save_artificial_box_registry_entry()`, and still sync XUAT normally whenever text OR mixed text+command edits exist!

---

### 2.5 `AdvInspector` Inline Editing UI & Ribbon `Size ▾` Sync (`ui/adv_inspector.py`, `misora.py`)

Keep `PanelsMixin` exact 13-callable / 2-`tk.*Var` AST lock untouched (`ui/mixins/panels.py` needs 0 new methods and 0 new `tk.*Var`s).

1. **Unlocked Status Cue & Menu (`AdvInspector`):**
   - Update `self.menu_button` dynamically:
     - Locked (`app.adv_command_editing is False`): slate `"ADV locked ▾"`
     - Unlocked (`app.adv_command_editing is True`): WCAG-verified blue `"ADV unlocked ▾"`
   - Rebuild menu items cleanly on open/refresh:
     - When unlocked & `Size` editable -> `Edit size…`, plus `Size details…` (and same for `Window`).
     - Always include separator + `"ADV editing settings…"` (calling `app._open_options_dialog("appearance", focus_adv_editing=True)`).

2. **Field Labels (`Default` / `Script` / `Inherited` + `View only` + `*` Unsaved):**
   - Unsaved source command: append `*` to value (`Size 38* · Inherited`) + compact amber `"* Unsaved"` cue on the row (distinct from ruler warnings and original non-default values).
   - Unlocked + field not editable: append `" · View only"` beside the field label (wrapping cleanly in narrow Dual View).

3. **Inline Draft Editor (`AdvInspector.edit_frame`):**
   - Placed in the same expandable slot as `self.details` (mutually exclusive: opening editor closes Details, opening Details discards draft, calling `_align()` so Dual View `source_ruler_spacer` stays pixel-matched!).
   - Layout:
     - Top row: Field title + read-only `ttk.Combobox` (candidates: `ALLOWED_TEXT_SIZE_VALUES` or `Normal / Feeling / Emphasis`) + live `old → new · forecast` status label.
     - Reach / scope row:
       - Single-box source (`not target.is_shared`): `"Source row 42 · Box #13 only"` + `[Cancel]` `[Apply to box #13]`.
       - Shared multi-box source (`target.is_shared`): `"Source row 42 · Boxes #12–#14 (includes earlier box #12)"` + unchecked `ttk.Checkbutton` (`"Confirm shared change across boxes #12–#14"`) + `[Cancel]` `[Change 3 boxes]` (button enabled ONLY when value differs AND shared checkbox is ticked!).
     - Inline error label (visible only on stale-draft refresh or apply rejection).
   - **Accidental-Edit Guards:**
     - Single click on field label only focuses; double-click / `Enter` / `Space` opens editor (when unlocked & eligible) or Details (otherwise), consuming the event (`"break"`).
     - Wheel events over the row or closed Combobox route to `app._on_gd_mousewheel` (never changing the value!).
     - `Escape` or `[Cancel]` discards draft and returns focus to the invoking field; box navigation, document change, Raw Edit entry, or relocking in Settings discards draft silently.

4. **Ribbon `Size ▾` Menu (`misora.py:_on_size_dropdown_clicked`):**
   - Check `app.adv_command_editing` and `assess_existing_adv_edit(...)`:
     - If unlocked & editable: top command reads `"Edit native size…"` (accelerator `f"{state.field(TEXT_SIZE)} · Unlocked"`), invoking `self.adv_inspector.open(TEXT_SIZE)`.
     - Otherwise: `"Inspect native size…"` with accelerator `… · Locked` or `… · View only`.
   - Leave `Inline size (Legacy)` submenu and `on_insert_font_size` completely unchanged.

---

## 3. Test Placement Matrix (Keep Hosted CI Pinned at 43 Suites)

| Registered / Existing Suite | Runner | New Regression Coverage |
|---|---|---|
| `tests/test_stab_w1_05_ast_voice_span.py` | Hosted CI (43) | `core/adv_edits.py`: eligibility matrix (explicit `Script`, `Inherited`, `Default (~23)` blocked, `Invalid` blocked, `Mixed` blocked, `Branch` blocked, `Raw edit` blocked, locked box anywhere in shared reach blocked), no-op rejection, allowed candidate validation, single-arg mutation preserving UIDs/boxes/other commands, binary & v2 round-trip diffing ONLY the target argument, `PA-04` artificial-box descriptor parity |
| `tests/test_bugfix_w1b_replace_undo_save_kernel.py` | Hosted CI (43) | Host `apply_native_adv_edit` (`DocumentRecordsDelta` undo/redo, stale-draft rejection, no `_modified_box_uids` mutation), `adv_command_editing` strict JSON `True`-only load/save (`True`, `False`, `1`, `"true"`, missing) + preservation across unrelated `_save_user_prefs`, unsaved `*` baseline clear on Undo/Save & retain on failed Save, **command-only save skips XUAT fallback** on bundle & v2 while mixed text+command save still syncs XUAT |
| `tests/test_v15_s02_fonts_ruler_metrics.py` | Live Tk | `OptionsSettingsModal` `Native ADV commands` checkbox (staged outside Live Preview / Reset Defaults, Cancel discards, failed Apply keeps prior flag & stays open with error, successful Apply refreshes inspector immediately, relocking discards open draft while preserving already-applied undoable edit); direct double-click/Enter/Space/menu/Ribbon activation; single-box direct Apply vs shared-range explicit confirmation; wheel safety; Escape focus return; Dual View spacer alignment with inline editor open |

---

## 4. Open Critique & Hole-Finding Prompts for Senior Smart Agent

Please attack this initial plan ruthlessly against the live `main@6581892c` codebase and push back wherever you find a hole, hidden coupling, or cleaner design:

1. **`DocumentRecordsDelta` Undo/Redo Interaction with `_modified_box_uids`, `_saved_state_checkpoints`, and `open_documents`:**
   - Inspect `_apply_delta(DocumentRecordsDelta)` in `misora.py` line-by-line: what happens to `_modified_box_uids`, `_selected_boxes`, `_as_selection_anchor`, `sync_manager`, `_evaluate_checkpoints_for_op()`, and `is_dirty` when we record a `DocumentRecordsDelta` for a command-only edit? Could `Undo` after a command-only edit accidentally leave the document false-dirty, or could `Redo` after a `Save` miscompute the `*` unsaved badge?
2. **Command-Only Save vs `on_save()` and `_save_document_entry()` (Inactive Dirty Tabs & Close/Exit Save!):**
   - Check EVERY save path in `misora.py` (`on_save()`, `_save_document_entry()`, `on_inject()` / `_inject_document_entry()`, and `_on_app_exit()`): does `_save_document_entry()` or Inject also trigger XUAT sync or need the same `adv_cmd_baseline` refresh when saving an inactive dirty tab?
3. **`PA-04` Continuation Box Registry & `save_artificial_box_registry_entry()`:**
   - When a file contains `PA-04` artificial boxes AND the user edits an upstream `36`/`85` command, `file_sha256` changes on save! Verify that `on_save()` re-saves the artificial-box registry under the new `file_sha256` cleanly and `restore_artificial_box_tags()` succeeds on reopen.
4. **Shared-Range Contiguity & `AdvSetting.first_box..last_box`:**
   - In `core/adv_commands.py:resolve_document_adv_state`, `ranges` stores `[first_box, last_box]`. What if a mid-range box has a `BRANCH` command or `Mixed` segment or another setter does NOT occur—could `range(first_box, last_box + 1)` ever disagree with the actual boxes referencing `source_uid`? Should `AdvEditTarget` also inspect whether a `BRANCH` (`7`/`8`/`11`) occurs *after* the setter inside the same script (so downstream branch targets might also inherit the edited command without knowing it)? **Check this carefully!**
5. **`OptionsSettingsModal` Appearance Scrolling & `test_pa02b_headless_contract.py` / `test_pa02b_live_tk.py`:**
   - Inspect `ui/dialogs/options_modal.py` Appearance layout and all tests touching `OptionsSettingsModal` (`test_pa02b_headless_contract.py`, `test_pa02b_live_tk.py`, `test_v15_track4_live_tk.py`, `test_v15_track5_live_tk.py`) to confirm adding the `Native ADV commands` group preserves the 5-category lock, scrollability at 768p/125% DPI, and `_apply_theme_and_fonts_live()` return-value callers.
6. **Allowed `TEXT_SIZE` Values & User Value Input:**
   - Confirm whether the 9 observed presets `(23, 28, 30, 32, 38, 40, 45, 50, 60)` in a read-only Combobox are the right Step 2 contract, or if a user might ever open a story whose existing `36` has another valid integer (e.g., `20` or `35`) that needs to appear cleanly as the current value in the picker!
7. **Live-Client Qualification Requirement:**
   - Flag clearly which behavioral invariants of editing an existing `36`/`85` record (e.g., `2102099` row 858 `50 -> 23`) can be proved purely from static AST/bundle round-trip vs. what still warrants a quick live game smoke check before declaring `v1.5.4` complete.
