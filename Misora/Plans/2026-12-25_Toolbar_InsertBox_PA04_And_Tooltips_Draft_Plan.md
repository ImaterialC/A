# Draft Implementation Plan — Row 3 `Insert Box` (`PA-04` / `T-09`) & `DEC-03` Tooltip Standardization

- **Status:** Lead Web AI Draft (for Senior Smart Agent local codebase verification, critique, and finalization)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main` `e01622d7934abd1b20ba8ad5122ed8f19b878b02` (post-PR #73 `DOCS-12`)
- **Proposed Branch:** `fix/toolbar-insert-box-pa04-tooltips` (fresh branch off `main@e01622d7`)
- **Version Authority (`DEC-01A` / `DEC-16`):** Keep `__version__ = "1.4.15.38"` unchanged; Hosted CI remains pinned at **43 suites** (add new unit tests inside existing suites — do not register a 44th suite).
- **Related Records:** Issue #38 (`PA-04`, PR #39), `docs/project/FEATURES.md` (`T-09`, `T-07`), `docs/project/DECISIONS.md` (`DEC-03`, `DEC-04`, `DEC-07`, `DEC-08`, `DEC-19`, `DEC-20`), `docs/project/MANUAL_QA.md`.

---

## 1. Problem Statement & Verified Root Cause

During real Windows desktop editing on `main@95d81e07` (`1.4.15.38`), two concrete UX regressions / mismatches were observed:

1. **Row 3 `+ Insert` (`btn_box_insert`) does NOT invoke `PA-04` Continuation Box:**
   - In `ui/mixins/panels.py`, Row 3 `box_actions_cluster` renders 5 buttons: `Select | Cut | Copy | + Insert | ⇄ Replace`.
   - `btn_box_insert` displays the `+` box icon (`box_insert.png`) and label `"Insert"`, which naturally reads as "insert a new/continuation dialogue box".
   - However, `btn_box_insert` is still wired to `command=lambda: self.on_box_paste(mode="insert")` (clipboard paste-insert). Clicking `+ Insert` when plain text is on the clipboard pastes that clipboard text as a raw `(Narration)` box (observed live: Box #003 `イロハ` `"3—Oops!"` -> clicking `+ Insert` created Box #004 `(Narration)` `"3—Oops!"`).
   - Meanwhile, the actual `PA-04` fix (`MisoraApp.on_insert_continuation_box()` + `core/continuation_box.py`: clone active box `X -> X+1`, preserve speaker/kind/extra_args, strip audio/lip-sync `cmd_id` 12/9, anchor strictly at `_get_box_record_span(source_box)[1] + 1`, blank initial text / `DEF-01`, 6-command hazard scanner, synchronous WCAG warning modal, atomic `DocumentRecordsDelta` undo) was left hidden strictly inside `Edit -> Insert Continuation Box (Experimental)...` per Issue #38 Option 1A.

2. **Stale / Stripped Toolbar Tooltips (perceived regression to older tooltips):**
   - Audit of Git history through `main@e01622d7` confirms zero commits were lost or reverted in `ui/widgets.py`, `ui/mixins/panels.py`, or `ui/pa01_layout.py`.
   - The perceived regression stems from three verified source gaps:
     - `PA-01` (`40872ddc`) shortened several tooltips (e.g., `btn_box_insert` lost `"after Active Box (Ctrl+Alt+V)"` and became `"Insert Dialogue Box(es) from Clipboard"`; `btn_box_replace` lost `"(Ctrl+Alt+V)"` and became `"Replace Dialogue Box(es) from Clipboard"`).
     - `btn_pin_speaker` (`📌`) still reads `"Pin Speaker — Next/Prev jumps to same speaker; New Dialogue Box prefills pinned speaker"`, referencing the unmapped legacy `New Box` (`on_box_new`) while giving no indication that `PA-04` Continuation Box clones the active box's speaker rather than the pin.
     - Multiple toolbar and rail controls omit the canonical `DEC-03` `Name — Action (Shortcut)` format (using bare phrases like `"Toggle Dialogue / All Script View"`, `"Apply hex color tag [RRGGBB]"`, `"MTL Drawer"`, `"AI Prompt Drawer"`, `"NGUI Glossary"`).

---

## 2. Architecture & UX Design Decisions

### 2.1 Row 3 `box_actions_cluster` Topology (`T-09` Reconciliation)

**Recommended Primary Design — Keep Exact 5-Button Box Cluster (Zero Width Growth at `768px` / `620px` @ 125% DPI):**

Keep `box_actions_cluster` at **exact 5 buttons** (11 total buttons in Row 3: `4 Text | 5 Box | 2 History`):

| Position | Widget Attr | Wide Label | Compact Label | Icon (`assets/icons/pa01/`) | Bound Command | Dynamic State |
|---|---|---|---|---|---|---|
| 1 | `btn_box_select_toggle` | `Select` | `S` | `box_sel_{none,partial,all}` | `toggle_pa01_box_selection(self)` | Existing behavior |
| 2 | `btn_box_cut` | `Cut` | `✂` | `box_cut` | `self.on_box_cut` | Existing behavior |
| 3 | `btn_box_copy` | `Copy` | `C` | `box_copy` | `self.on_box_copy` | Existing behavior |
| 4 | `btn_box_insert` | `Insert` | `+` | `box_insert` | **`self.on_insert_continuation_box`** | **Mirrors `Edit -> Insert Continuation Box (Experimental)...` (`normal` only on active ADV dialogue box >= 1; `disabled` on empty doc, 0-box doc, Box 0 Meta, and `LipSyncOthersDocument`)** |
| 5 | `btn_box_replace` | `Replace` | `⇄` | `box_replace` | `lambda: self.on_box_paste(mode="replace")` | Existing behavior |

**Why 5 buttons (rewiring `btn_box_insert` -> `on_insert_continuation_box`) beats adding a 6th button:**
1. **Matches the user's exact mental model:** A `+` box icon labeled `Insert` is universally read as creating/inserting a box (`PA-04` Continuation Box), never as pasting clipboard text.
2. **Zero narrow-screen clipping risk (`T-08b`):** Row 3 at `768x720` (labeled mode, since `PA01_COMPACT_TOOLBAR_WIDTH = 760`) already sits near its horizontal ceiling; adding a 6th labeled button risks clipping `btn_ribbon_redo` right of `actions_bar` at `768px` / 125% DPI (`tests/test_stab_w2_03_t08b1_narrow_reachability.py`).
3. **Zero `assets/icons` mutation (`DEC-04`):** `tests/test_pa04_headless_contract.py` runs `git diff --name-only HEAD -- assets/icons` and requires empty output. Reusing `box_insert.png` (`+` box) touches zero icon PNGs.
4. **Zero `test_v15_s04` / `test_v15_s11e` churn:** Keeps exact `box_actions_cluster` children and keeps unmapped compatibility stubs `btn_box_new` (`on_box_new`) and `btn_box_paste` (`on_box_paste`) unmapped (`winfo_manager() == ""`).

**Preserving Discoverability for Clipboard Paste-Insert (`on_box_paste`):**
- `Ctrl+Alt+V` continues to invoke `self.on_box_paste()` (which opens the 3-way modal chooser: `Insert after Box #N` / `Replace Box #N..#M` / `Cancel`).
- Add a discoverable `Edit` menu entry directly beside `Insert Continuation Box (Experimental)...`:
  - **`Edit -> Paste Dialogue Box(es)...`** (`command=self.on_box_paste`, `accelerator="Ctrl+Alt+V"`), dynamically enabled/disabled in `_sync_edit_menu_states()` (enabled when `current_doc` is loaded and has boxes, or for ADV `StoryDocument` even on Box 0; disabled when no document is loaded or `subtitle_session` is active).
- Update `btn_box_replace`'s tooltip to explicitly surface `Ctrl+Alt+V` for the Insert/Replace clipboard paste chooser.

*(Alternative for Smart Agent to evaluate & push back on if better: If Smart Agent's local 125% DPI measurement shows a 6th compact button or a right-click context menu on `btn_box_replace` is cleaner without violating `test_stab_w2_03` or `DEC-04`, propose the exact pixel-width proof and trade-off.)*

### 2.2 `PA-04` Continuation Box Runtime & State-Sync Contract

1. **Single Source of Truth for `PA-04` Eligibility:**
   - Place a pure helper in `ui/pa01_layout.py` (to preserve `ChromeMixin`'s 16-callable lock and `PanelsMixin`'s 13-callable lock!):
     - `can_insert_continuation_box(app: Any) -> bool`:
       - Returns `True` iff:
         - `vars(app).get("subtitle_session")` is falsy (safe for `SimpleNamespace` / `MisoraApp.__new__` stubs),
         - `doc = getattr(app, "current_doc", None)` is not `None`,
         - `boxes = getattr(doc, "boxes", None)` is non-empty,
         - `cur_idx = getattr(app, "current_box_idx", -1)` is a non-bool `int` with `0 <= cur_idx < len(boxes)`,
         - `not getattr(app, "is_box0_active", False)`,
         - `bool(getattr(doc, "supports_structural_edits", True))` (excludes `LipSyncOthersDocument`).
     - `sync_pa04_insert_button(app: Any) -> bool`:
       - Computes `can_insert = can_insert_continuation_box(app)`.
       - Configures `btn_box_insert` `state="normal" if can_insert else "disabled"` (with `winfo_exists()` guard so headless stubs without Tk widgets never crash).
       - Updates `btn_box_insert` tooltip dynamically (via `set_tooltip_text()`) so when disabled it states *why* (e.g., open a story file / not available on Meta Box #0 / not supported on LipSyncOthers bundles), and when enabled shows the concise `DEC-03` action text.
       - Returns `can_insert` so `ChromeMixin._sync_edit_menu_states()` can reuse the exact same boolean for `self.edit_menu.entryconfigure(idx_cont, state=...)`.
2. **State-Sync Call Sites (Eliminate Stale Enabled/Disabled Button):**
   - `ChromeMixin._sync_edit_menu_states()` is already invoked from:
     - `MisoraApp._update_views()` (empty doc, 0-box doc, Box 0, dialogue/all-script normal path),
     - `MisoraApp.on_insert_continuation_box()`,
     - `edit_menu` `postcommand`.
   - **Check for missed transitions:** Verify all places where `current_box_idx` or `is_box0_active` changes *without* calling `_update_views()` — specifically All Script card click (`_sync_header_controls_for_card` / `_on_as_card_click` / `_on_as_box0_click`) and `_reset_editor_to_empty_state()`!
     - **Important trap:** Clicking Box 0 vs Box #N in All Script calls `_sync_header_controls_for_card(box_idx)` (and `_on_as_box0_click`) without always running a full `_update_views()`. Calling `sync_pa04_insert_button(self)` inside `_sync_edit_menu_states()`, `_sync_header_controls_for_card()`, `_on_as_box0_click()`, and `_reset_editor_to_empty_state()` ensures `btn_box_insert` disables immediately when clicking Box 0 in All Script and re-enables immediately when clicking Box #1!
3. **`SUB-02` Movie Subtitle Workspace Isolation (`ui/subtitle_editor.py`):**
   - `SubtitleWorkspaceController.show()` hides `top_view` / `bottom_view`, so Row 3 toolbar is already hidden during movie editing.
   - For the new `Edit -> Paste Dialogue Box(es)...` menu item:
     - Either include `"Paste Dialogue Box"` in `SubtitleWorkspaceController.movie_menus()` `blocked` prefix tuple AND guard `on_box_paste()` against active `subtitle_session`, OR disable it in `_sync_edit_menu_states()` whenever `current_doc is None` (which is true in `subtitle_session`). Doing **both** is fail-closed and zero-risk.
4. **Legacy `on_box_new()` (`Ctrl+N`) Disposition:**
   - Keep `MisoraApp.on_box_new()` and unmapped `btn_box_new` **100% intact** (`DEC-20` + 5 existing test suites: `test_s2_dirty_contract`, `test_phase1_manual_verification`, `test_v15_s09_core_fixes_54d`, `test_stab_w1_09_jpkey_provenance_xuat_clear`, `test_pa04_headless_contract`).
   - Do **not** silently rewire `Ctrl+N` to `on_insert_continuation_box` unless explicitly checked against `test_p3_s13_ribbon_shortcuts.py`; if a keyboard shortcut for `PA-04` is desired, verify whether `Ctrl+Shift+N` is completely unbound in `_on_misora_shortcut()` / `_bind_shortcuts()` and `test_p3_s13_ribbon_shortcuts.py` before adding it.
5. **`PA-04` Experimental Tag Preservation:**
   - Keep `PA-04` explicitly tagged `(Experimental)` in menu label, confirmation modal, and tooltip until live *Princess Connect! Re:Dive* client QA in `docs/project/MANUAL_QA.md` is signed off.
   - Keep `core/continuation_box.py` and `ui/dialogs/continuation_warning.py` untouched unless a verified bug is uncovered during local inspection.

### 2.3 `DEC-03` Tooltip Standardization Audit (`ui/mixins/panels.py`, `ui/pa01_layout.py`, `ui/mixins/chrome.py`)

Preserve single-box 350 ms `ToolTip` (`ui/widgets.py`, `DEC-03`), `ToolTip.on_destroy()` cycle teardown, monitor work-area clamping (`T-08a`), `PA-01` `"Dialogue Box"` terminology lock, and `DEC-04` `"Some selected"` wording.

Standardize all inconsistent / stale tooltips to concise **`Name — Action (Shortcut)`** format:

| Widget | Current Tooltip (`main@e01622d7`) | Proposed `DEC-03` Tooltip | Test Impact Check |
|---|---|---|---|
| `btn_box_insert` | `"Insert Dialogue Box(es) from Clipboard"` | Enabled: `"Insert Continuation Box (Experimental) — Clone active dialogue box after current box without audio/lip-sync"`<br>Disabled (Box 0): `"Insert Continuation Box (Experimental) — Not available on Meta (Dialogue Box #0)"`<br>Disabled (LipSync): `"Insert Continuation Box (Experimental) — Not supported on LipSyncOthers bundles"`<br>Disabled (No doc/boxes): `"Insert Continuation Box (Experimental) — Open a story file and select a dialogue box"` | Update intentional assertion in `test_pa01_layout_contract.py` |
| `btn_box_replace` | `"Replace Dialogue Box(es) from Clipboard"` | `"Replace Dialogue Box(es) — Overwrite selected dialogue box(es) from clipboard (Ctrl+Alt+V for Paste Insert/Replace)"` | Update assertion in `test_pa01_layout_contract.py` |
| `btn_box_cut` | `"Cut Selected Dialogue Box(es) (Ctrl+Alt+X)"` | `"Cut Dialogue Box(es) — Cut selected dialogue box(es) to clipboard (Ctrl+Alt+X)"` | Check `test_pa01_layout_contract.py` (currently asserts `'Cut Selected Dialogue Box(es) (Ctrl+Alt+X)'` — keep or update cleanly!) |
| `btn_box_copy` | `"Copy Selected Dialogue Box(es) (Ctrl+Alt+C)"` | `"Copy Dialogue Box(es) — Copy selected dialogue box(es) as CSIF (Ctrl+Alt+C)"` | Check `test_pa01_layout_contract.py` (currently asserts `'Copy Selected Dialogue Box(es) (Ctrl+Alt+C)'` — keep or update cleanly!) |
| `btn_pin_speaker` | `"Pin Speaker — Next/Prev jumps to same speaker; New Dialogue Box prefills pinned speaker"` | `"Pin Speaker — Next/Prev jumps to same speaker (legacy Ctrl+N New Box prefills pin; Continuation Box clones active box)"` | Verify no test hard-pins old exact string; check `test_pa01_layout_contract.py` |
| `cb_cont` | `"Toggle Dialogue / All Script View"` | `"All Script / Dialogue View — Switch between single Dialogue Box and All Script stream"` | Verify no exact-match lock |
| `cb_compiled` | `"Toggle Compiled Attribute Preview (read-only)"` (verify exact live string) | `"Compiled Preview — Preview rendered NGUI formatting in Dialogue view (read-only)"` | Verify `test_v15_s11e` / `test_pa01_layout_contract` |
| `btn_color` | `"Apply hex color tag [RRGGBB]"` | `"NGUI Color — Apply active hex color tag [RRGGBB]"` | Verify `test_v15_s11e` |
| `btn_grad` | `"Apply vertical gradient tag [top-bottom]"` | `"NGUI Gradient — Apply vertical gradient tag [top-bottom]"` | Verify `test_v15_s11e` |
| `btn_clear_color` | `"Clear Color — Insert [-] reset tag"` (verify exact live string) | `"Clear Color — Insert [-] color reset tag"` | Verify `test_v15_s11e` |
| `btn_size` | `"Change Font Size (<size=...>)"` | `"Font Size — Wrap selection with <size=...> tag"` | Verify `test_v15_s11e` |
| `btn_rail_mtl` / `btn_rail_ai` / `btn_rail_glossary` | `"MTL Drawer"` / `"AI Prompt Drawer"` / `"NGUI Glossary"` | `"MTL Drawer — Toggle machine translation panel (Ctrl+T)"` / `"AI Prompt Drawer — Toggle AI Prompt presets & Quick Launch"` / `"NGUI Glossary — Toggle NGUI tag reference (F1)"` | Verify `test_pa01_layout_contract` / `test_pa03_headless_contract` |
| `btn_box_select_toggle` | Exact PA-01 3-state strings (`Select All Dialogue Boxes — 0 selected`, `Some selected — ...`, `Deselect All Dialogue Boxes — ...`) | **KEEP VERBATIM** (locked by `test_pa01_layout_helpers`, `test_v15_s04`, `test_v15_s11d`, `DEC-04`) | Zero breakage |
| `btn_lock_box`, `lbl_char_overflow`, `btn_revert`, `btn_save`, `cb_sync_xuat`, `cb_sel_box_*` | Exact PA-01 `Dialogue Box` strings | **KEEP VERBATIM** (locked by `test_pa01_layout_contract`, `test_stab_w2_03`, `test_p3_s15`, `test_t02_next_tooltip`) | Zero breakage |

**Important Guideline for Tooltip Edits:** Only change tooltips that are genuinely stale, misleading, or missing `Name — Action (Shortcut)` clarity. Never churn tooltips that are already accurate and locked by multiple regression tests (e.g., `btn_box_select_toggle`, `btn_lock_box`, `lbl_char_overflow`, `btn_revert`, `btn_save`). Smart Agent should inspect all exact `_legacy_create_tooltip` calls in `ui/mixins/panels.py` and `ui/mixins/chrome.py` on disk and confirm the exact minimal diff list before coding.

---

## 3. Hard Invariants & AST Contract Locks (Verified on `main@e01622d7`)

| Lock | File / Test | Exact Invariant |
|---|---|---|
| `PanelsMixin` method count | `tests/test_mod_07_ui_mixins_panels_extract.py` | **Exact 13 callables** on `PanelsMixin`; **exact 2 `tk.*Var`** (`var_dialogue_box_sel`, `speaker_var`) with `master=self`; `btn_dash` parented to `self` and unmapped; zero `super()`; zero module-level `import misora`. |
| `ChromeMixin` method/var count | `tests/test_mod_06_ui_mixins_chrome_extract.py` | **Exact 16 callables** and **16 `tk.*Var`** on `ChromeMixin`; zero module-level `import misora`. |
| `AllScriptViewMixin` method count | `tests/test_mod_10_ui_mixins_all_script_view_extract.py` | **Exact 55 callables** (if touching `_on_as_box0_click`, call `sync_pa04_insert_button(self)` inline without adding any new mixin method). |
| `MtlDrawerMixin` locks | `tests/test_mod_12_ui_mixins_mtl_drawer_extract.py` | Untouched. |
| `DEC-04` Legacy Icons | `tests/test_pa04_headless_contract.py`, `tests/test_v15_s11e_polish_splash_menu_tooltips.py` | **Zero changes to `assets/icons/**`**; all Row 3 & Row 4 PA-01 icons retain identical pixel dimensions. |
| Narrow Reachability (`T-08b`) | `tests/test_stab_w2_03_t08b1_narrow_reachability.py` | At `946x720` and `768x720`, Row 3 labels stay `"Select"`, `"Cut"`, `"Copy"`, `"Insert"`, `"Replace"` and `btn_ribbon_redo` never clips right of `actions_bar`; at `620x560` compact icon-only mode works cleanly. |
| Unmapped Legacy Stubs | `tests/test_v15_s04_layout_drawer_controls.py`, `tests/test_s8b4_ui_polishing.py` | `btn_box_new` and `btn_box_paste` stay created, non-empty fallback text, tooltips attached, and unmapped (`winfo_manager() == ""`). |
| `on_box_new()` Compatibility | `test_s2_dirty_contract`, `test_phase1_manual_verification`, `test_v15_s09`, `test_stab_w1_09`, `test_pa04_headless_contract` | `MisoraApp.on_box_new()` stays intact and untested paths are not broken. |
| Hosted CI Suite Pin & Version | `.github/workflows/ci-headless.yml`, `__init__.py` | Keep **43 suites** and `__version__ = "1.4.15.38"`; add new regression tests inside existing suites (`test_pa01_layout_contract.py`, `test_pa01_layout_helpers.py`, `test_pa04_headless_contract.py`, `test_pa04_live_tk.py`). |
| Rule 22 & Zero `.pyc` | CI Steps A–E | `import core` loads neither `UnityPy` nor `tkinter`; zero new `.pyc` files; N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md` regenerated and `--check` PASS during Chores pass (also resolving the pre-existing `4f647fe5` post-PR #72 squash revision drift). |

---

## 4. Exact Production & Documentation File Allowlist

**Core / GUI Production Files (Smart Agent):**
1. `ui/pa01_layout.py` — add `can_insert_continuation_box(app)` and `sync_pa04_insert_button(app)` (pure helper + safe widget/tooltip sync, zero module-scope `import misora`).
2. `ui/mixins/panels.py` — rewire `btn_box_insert` command to `self.on_insert_continuation_box`, initialize `state="disabled"`, update stale tooltips to `DEC-03` wording (preserving exact 13 callables & 2 `tk.*Var`).
3. `ui/mixins/chrome.py` — in `_build_menu()`, add `Edit -> Paste Dialogue Box(es)...` (`Ctrl+Alt+V`, `command=self.on_box_paste`, tracking `self._idx_edit_paste_boxes`); in `_sync_edit_menu_states()`, delegate continuation-box eligibility to `sync_pa04_insert_button(self)` and sync `_idx_edit_paste_boxes` enabled/disabled state (preserving exact 16 callables & 16 `tk.*Var`).
4. `misora.py` — call `sync_pa04_insert_button(self)` in `_sync_header_controls_for_card()` and `_reset_editor_to_empty_state()`, and guard `on_box_paste()` against active `subtitle_session` (if not already guarded).
5. `ui/mixins/all_script_view.py` — call `sync_pa04_insert_button(self)` in `_on_as_box0_click()` (preserving exact 55 callables).
6. `ui/subtitle_editor.py` — add `"Paste Dialogue Box"` to `movie_menus()` `blocked` tuple so Movie Subtitle mode cleanly disables it alongside other story-only Edit items.
7. `docs/specs/TECHNICAL_SPEC.md` & `docs/project/FEATURES.md` — update `PA-04` wiring note (now surfaced on Row 3 `Insert` + `Edit` menu, keeping `EXPERIMENTAL` status) and `T-09` cross-link.

**Tests & N-4 Verification Files (Chores Agent after Smart Agent stop-after-coding):**
1. `tests/test_pa01_layout_contract.py` — update intentional assertions for `btn_box_insert` -> `self.on_insert_continuation_box`, updated `btn_box_insert`/`btn_box_replace` tooltips, and new `Edit -> Paste Dialogue Box(es)...` entry.
2. `tests/test_pa01_layout_helpers.py` — add unit tests for `can_insert_continuation_box()` and `sync_pa04_insert_button()` (empty doc, 0-box doc, Box 0 Meta, ADV Box >= 1, `LipSyncOthersDocument` with `supports_structural_edits=False`, active `subtitle_session`, dynamic tooltip state).
3. `tests/test_pa04_live_tk.py` — add live-Tk verification: clicking Row 3 `btn_box_insert.invoke()` triggers `PA-04` Continuation Box (same speaker, blank text, stripped audio, NOT pasting clipboard!), `btn_box_insert` disables immediately on Box 0 / LipSync / empty state (both Dialogue and All Script clicks) and re-enables on ADV Box >= 1, and `Edit -> Paste Dialogue Box(es)...` / `Ctrl+Alt+V` remains functional.
4. `docs/architecture/MISORA_SYMBOL_INDEX.md` — regenerate via `py -3.12 -B tools/generate_symbol_index.py` and verify `--check` `CHECK PASS`.

---

## 5. Verification & Acceptance Criteria

1. **Smart Agent Stop-After-Coding Gate:**
   - BOM-safe in-memory `compile()` across all modified `.py` files (`py -3.12 -B -W error::SyntaxWarning`), zero `.pyc` creation (`NEVER py_compile`).
   - Publish `[HANDOFF: READY FOR TESTING & CHORES]` report to `ImaterialC/A/Misora/Reports/`.
2. **Chores Agent Local + Hosted Verification Gate:**
   - Full 43-suite headless CI passes locally (`0 FAIL / 0 ERROR`).
   - Live Windows 11 Tk suites pass: `test_pa04_live_tk`, `test_stab_w2_03_t08b1_narrow_reachability`, `test_v15_s04_layout_drawer_controls`, `test_v15_s11e_polish_splash_menu_tooltips`, `test_p3_s13_ribbon_shortcuts`, `test_p3_s15_selection_drawer_open`, `test_t08a_tooltip_clamping`.
   - Real disposable program check on `D:\A\Misora\sample\7023000.unity3d`:
     - Put arbitrary plain text on clipboard, stand on a spoken box, click Row 3 **`+ Insert`**: confirms `PA-04` warning modal appears and inserts a blank continuation box with the **same speaker and zero audio**, NOT pasting clipboard text as `(Narration)`.
     - Switch to Box 0 (in both Dialogue and All Script): confirms Row 3 **`+ Insert`** disables immediately with explanatory tooltip.
     - Verify `Ctrl+Alt+V` and `Edit -> Paste Dialogue Box(es)...` still open the Insert/Replace chooser cleanly, and Row 3 **`⇄ Replace`** still replaces selected boxes from clipboard.
     - Verify Light & Dark themes at `946x720`, `768x720`, and `620x560` have zero clipping on `btn_ribbon_redo`.
   - Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` `CHECK PASS`), confirm zero new `.pyc`, push branch, open PR, wait for Hosted CI **3/3 SUCCESS**.

---

## 6. Open Points for Senior Smart Agent Review Before Finalizing

Smart Agent should verify directly against `D:\Misora-Editor` (`main@e01622d7`) and push back on any item below:
1. Check `tests/test_pa01_layout_contract.py` and `tests/test_v15_s11e_polish_splash_menu_tooltips.py` verbatim for every exact tooltip string assertion before finalizing the Section 2.3 tooltip diff table.
2. Check `_on_as_box0_click()` and `_on_as_card_click()` in `ui/mixins/all_script_view.py` plus `_sync_header_controls_for_card()` in `misora.py` to confirm every Box 0 <-> Box #N transition updates `btn_box_insert` state without redundant rebuilds.
3. Verify whether `btn_box_insert` disabled styling in Light & Dark themes has clear visual contrast (classic `tk.Button` `disabledforeground` on `box_btn_bg`) and whether clicking a disabled button is completely inert while hover tooltip still explains why it is disabled.
4. Check `ui/mixins/chrome.py` `edit_menu` indices — ensure adding `Paste Dialogue Box(es)...` does not shift any hardcoded numeric index used in `chrome.py` (`entryconfigure(0, ...)` Undo / `entryconfigure(1, ...)` Redo stay indices `0` and `1` if the new item is placed below them) or any test.
5. Confirm whether `Ctrl+Shift+N` should be added as an optional accelerator for `Insert Continuation Box (Experimental)...` or left unbound in this PR.
