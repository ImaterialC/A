# Misora Editor — v1.5.0 & v1.5.1 Roadmap, Bug Reports, Empirical Research & Feature Wishlist Ledger

- **Recorded / Updated:** 2026-12-25 (Project Lead `ImaterialC` / `Cornelia`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@39ee80ae70186fde969cc76faae5c69e15df2b22` (post-PR #74, internal `__version__ = "1.4.15.38"`)
- **Purpose:** Authoritative, Lead-agnostic intake ledger and release roadmap so any future Lead Web AI or Coding Agent can pick up, plan, and execute work cleanly without losing empirical measurements, requirements, or governance links.
- **Release Roadmap Charter (Project Lead Directive, 2026-12-25):**
  - **`v1.5.0` Target Release:** All desktop editor bug fixes and features recorded in this ledger (Tracks 1–4 below, **excluding** Misora Auto Story CLI). Once Tracks 1–4 are implemented and verified, a formal release-cut PR will supersede historical `DEC-01A` and promote the release to **`v1.5.0`**. *(During intermediate Track PRs, keep internal `__version__ = "1.4.15.38"` until the explicit release cut so existing version-pin contract tests stay green without churn.)*
  - **`v1.5.1` Target Release:** **Misora Auto Story** (`story.bat` / headless Story CLI automation) enhancements and continued development.
- **Live Game Client Milestone (2026-12-25):** Project Lead confirmed `PA-04` Continuation Box (`Insert Box`) runs smoothly in live *Princess Connect! Re:Dive* with **zero freeze**. `PA-04` is cleared to graduate out of `EXPERIMENTAL` in Track 2.

---

## Part A — Confirmed / Reported Bugs (Actionable Defects — Track 1 Priority)

### BUG-NEW-01 — Pixel Ruler & Overflow Highlight Off by ~10 Digits (Triggers at 45 Instead of 55; All Script Clips at 44 Instead of 54)
- **Severity / Evidence:** High · Live Windows 11 screenshots provided by Project Lead on `main@39ee80ae` (`Dialogue` view Box 32/87 & `All Script` view Boxes #004–#007).
- **Observed Behavior:**
  - In **Dialogue View** (`110/54d · 5/3L`), typing repeating `1234567890` shows both the `54d` vertical ruler boundary and the red `line_overflow` highlight starting at the **45th digit** (after 44 digits) instead of the **55th digit** (after 54 digits).
  - In **All Script View**, the card editor box fits only **44 digits** (Box `#004` ends cleanly at digit 44, while Box `#005` clips the 45th digit at the right edge) instead of **54 digits**.
- **Code Pointers:**
  - `misora.py`: `_get_dialogue_measure_font()`, `_get_ruler_measure_font()`, `_get_54d_reference_safe_w()`, `_measure_dialogue_metrics()`, `_draw_single_pixel_ruler()`, `_apply_overflow_highlights()`.
  - `ui/mixins/all_script_view.py`: card editor width / `54d` calibration.

### BUG-NEW-02 — Undo in Dialogue View Confined to 1 Dialogue Box Instead of Cross-Box Per Opened File
- **Severity / Evidence:** High · Reported during live editing in Dialogue view.
- **Observed Behavior:** Pressing Undo while testing in Dialogue view only undid edits within a single dialogue box and did not step back across previously edited boxes in the same opened file.
- **Expected Contract (Project Lead Requirement):**
  - Undo/Redo must operate **per opened file** across **all** dialogue boxes in that file (not restricted to the currently active box, and not leaking into unrelated opened files unless an explicit multi-file op).
  - Triggering Undo/Redo must automatically **jump/select the dialogue box where the undone/redone edit occurred** so the translator immediately sees the reverted box.
- **Code Pointers:**
  - `core/undo_journal.py` (`MasterUndoJournal`, per-file stacks, coalescing).
  - `misora.py` (`on_undo()`, `on_redo()`, `_apply_delta()`, `_commit_widget_edit()`, `_on_dialogue_edited()`, `on_prev_box()` / `on_next_box()`, `<Control-z>` bindings on `txt_dialogue`).

### BUG-NEW-03 — `Ctrl+A -> Copy -> Paste` Is Not Identical (Adds Extra Linebreak)
- **Severity / Evidence:** Medium · Reported during live editing.
- **Observed Behavior:** Performing `Ctrl+A` -> `Ctrl+C` -> `Ctrl+V` inside the editor inserts an extra trailing linebreak instead of producing an identical copy.
- **Code Pointers:**
  - `ui/pa01_layout.py`: `select_active_editor_text()`.
  - `misora.py`: `_on_misora_shortcut()`, `_bind_shortcuts()`, `on_text_copy()`, `on_text_paste()`, and default Tk `Text` `<Control-a>` binding (which selects through `"end"` sentinel `\n` instead of `"end-1c"` across `txt_dialogue`, `txt_quick_edit`, and All Script card text widgets).

### BUG-NEW-04 — Cross-Instance `Copy Box -> Paste Box` Between Two Open Misora Windows Fails
- **Severity / Evidence:** High · Reported during live multi-window editing (2026-12-25).
- **Observed Behavior:** When two Misora application instances are open simultaneously, using `Copy Box` in Instance A and attempting to `Paste Box` into Instance B does not work directly; the user has to go through a `.txt` file first before the paste prompt appears.
- **Expected Contract (Project Lead Requirement):**
  - `Copy Box` in Instance A writes portable CSIF / box clipboard data to the OS system clipboard, and `Paste Box` (`Edit -> Paste Dialogue Box(es)...`, `Ctrl+Alt+V`, or Row 3 `Replace`) in Instance B must recognize and paste those copied boxes seamlessly without requiring an intermediate `.txt` file (while preserving existing internal lossless `BoxSnapshot` fast-path within the same instance and preserving security/glossary guards).
- **Code Pointers:**
  - `misora.py`: `on_box_copy()`, `on_box_paste()`, `_show_box_paste_mode_dialog()`, `on_paste_cross_box()`, `safe_clipboard_get()`, `safe_clipboard_set()`.
  - `core/script_codec.py`: `serialize()`, `parse()`, `sniff_format()`.

---

## Part B — `PA-04` Graduation, Multi-Tier Auto-Resize Ruler & Smart Auto Word Wrap (Track 2)

### WISH-08 — Graduate `PA-04` (Remove Warning Dialog) & Add Delete Artificial / Inserted Box Only
- **Basis:** Live *Princess Connect! Re:Dive* client test confirmed `Insert Box` (`PA-04`) works smoothly with zero freeze.
- **Requested Behavior:**
  1. **Remove Experimental Warning Modal:** Clicking Row 3 `Insert` or `Edit -> Insert Continuation Box` inserts the continuation box directly without popping up the `EXPERIMENTAL` warning dialog (cleanly retiring/bypassing `ContinuationWarningDialog` on standard flow; update `PA-04` status from `EXPERIMENTAL` to graduated/accepted in `MANUAL_QA.md` and `TECHNICAL_SPEC.md`).
  2. **Delete Inserted / Artificial Box Only:** Add a dedicated delete action that deletes **only artificial/inserted boxes**, while **original story boxes remain locked/protected and cannot be deleted**.
     - *Design note for Smart Agent:* Define clearly how artificial vs original boxes are distinguished both in-session (e.g. `_pa04_continuation` / absence from `RawTextLoadSnapshot`) and across save/reopen cycles (if a saved file is reopened later), ensuring original boxes never become deletable by mistake and deletion is fully undoable via `DocumentRecordsDelta`.

### WISH-01 — Multi-Tier Auto-Resize Ruler & Vertical-to-Horizontal Tier Coupling (Requires `DEC-08` Amendment)
- **Empirical *Princess Connect! Re:Dive* In-Game Auto-Resize Measurements (Project Lead Live Test, 2026-12-25):**
  - **Horizontal Auto-Resize Tiers (Lines 1–3):**
    - **Tier 1:** `54` characters (1st boundary — default font scale)
    - **Tier 2:** `59` characters (2nd boundary — 1st auto-shrink step)
    - **Tier 3:** `66` characters (3rd boundary — 2nd auto-shrink step)
    - **Tier 4:** `74` characters (4th boundary — 3rd auto-shrink step)
    - **Tier 5+:** `> 75` characters (exact horizontal limits for Tier 5+ not yet researched)
  - **Vertical Linebreak Coupling (Auto-Shrink Triggered by Line Count):**
    - **4 lines (linebreak 4):** immediately enters **Tier 3**, giving the exact same horizontal width capacity as the `66`-char boundary.
    - **5 lines (linebreak 5):** immediately enters **Tier 5**, where the horizontal boundary is `> 75` characters (exact upper bound still TBD).
- **Requested Feature:**
  - Upgrade the horizontal pixel ruler to display **tiered boundary markers** (`54` / `59` / `66` / `74` / `75+` Tier 5).
  - Dynamically reflect active tier coupling when a dialogue box reaches 4 lines (Tier 3 / `66`) or 5 lines (Tier 5 / `>75`).

### WISH-07 — Auto Word Wrap Tier-1 Tolerance (`55..59`) & Auto Insert Box Integration
- **Requested Behavior:**
  1. **Tolerance Option in Auto Word Wrap:** Add a configurable tolerance option allowing slight horizontal overflow within **Level 1 / Tier 2 (`55`–`59` digits, `<= 3` lines)** to remain unwrapped when enabled; if a line reaches **`>= 60` digits** (or exceeds line budget), perform Auto Word Wrap strictly under the **`54/3`** rule.
  2. **Auto Insert Box Integration:** Integrate Auto Word Wrap with `PA-04` Continuation Box insertion so that when wrapped dialogue exceeds 3 lines (overflows a single dialogue box), Misora can automatically spill the remaining lines into newly inserted artificial continuation box(es) (preserving speaker, stripping voice/lip-sync, atomic Undo, and skipping locked boxes).
- **Code Pointers:** `core/word_wrap.py`, `core/continuation_box.py`, `ui/dialogs/common.py` (`AutoWordWrapDialog`), `misora.py` (`apply_auto_word_wrap()`).

---

## Part C — Safe Inject Workflow, Onboarding & Cross-Import Features (Tracks 3 & 4)

### WISH-02 — Inject Confirmation Prompt & Explicit Single-File vs All-Dirty-Files Scope (Cross-Link `T-20`, `T-21`)
- **Verified Current Behavior (`main@39ee80ae`):** `Ctrl+Shift+S` (`on_save()`) saves/patches **only the single currently active file in-place** with no confirmation prompt unless an external disk conflict (`DEC-18`/`DEC-21`) occurs.
- **Requested Behavior:** Add an explicit confirmation/summary prompt before injecting, clearly distinguishing **Inject Current File** vs **Inject All Dirty Opened Files** (listing dirty files to inject and clean files to skip).

### WISH-03 — Export / Inject to Separate Destination (`RedirectedResources` Default) as Primary Inject Shortcut (Cross-Link `T-05`, `T-06`, `T-21`)
- **Requested Behavior:**
  - Provide an **Export / Inject to Destination** flow writing the patched `.unity3d` bundle to a destination folder rather than overwriting the opened source file in-place.
  - **Default target folder:** the game's **`RedirectedResources`** directory when the Game Folder is configured/auto-detected and accepted.
  - Make this **Inject to Destination (`RedirectedResources`)** flow the **primary Inject shortcut** (separate from in-place Save).

### WISH-04 — First-Run Setup Wizard When Config Is Empty (Game, CDN, Glossary + Optional Full Setup)
- **Verified Current Gap (`main@39ee80ae`):** CDN folder/manifest discovery exists only in CLI `story_workflow` (`story.bat`), not in GUI `Options -> Paths & Folders`.
- **Requested Behavior:**
  - When `misora_config.json` is empty/unconfigured on startup, open a **First-Run Setup Wizard**.
  - **Step 1 (Core Paths):** Configure (with auto-detect + Browse) **Game Folder**, **CDN Folder** (also exposed in GUI `Options -> Paths & Folders`), and **Glossary Folder** (Native Glossary v4).
  - **Step 2 (Optional):** Offer **Finish & Start Editing** OR **Continue to Additional Settings** (Appearance, MTL Engines, MeCab, AI Quick Launch, etc.).

### WISH-05 — Keyboard Arrow Navigation in `Opened Files` List
- **Verified Current Behavior (`main@39ee80ae`):** `self.txt_opened_files` in `ui/mixins/panels.py` only binds `<Button-1>` and `<Button-3>` (unlike `self.txt_results`, which binds `<Up>` / `<Down>`).
- **Requested Behavior:** Support `<Up>` / `<Down>` arrow keys (and `<Return>` / highlight sync) in `Opened Files` to switch opened files via keyboard.

### WISH-06 — Workspace Drag-and-Drop `.unity3d` to Replace All Blocks (Disambiguation Prompt) & Dedicated `Import from .unity3d...`
- **Requested Behavior:**
  - Dropping a `.unity3d` onto the **editor workspace** displays a clear **choice prompt**: (1) **Replace all dialogue blocks** in the active file using text from the dropped `.unity3d` (with preview, lock protection, and 1-step Undo) OR (2) **Add/open as a project file**.
  - Add an explicit **`Import from .unity3d...`** menu/action using the same preview/lock/Undo pipeline.

---

## Execution Roadmap (`v1.5.0` vs `v1.5.1`)

| Target Version | Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Track 1 — Core Editor Bug Fixes** | `BUG-NEW-01` (Ruler 45→55 & All Script 44→54), `BUG-NEW-02` (Per-file cross-box Undo + auto-jump), `BUG-NEW-03` (`Ctrl+A -> Copy -> Paste` extra linebreak), `BUG-NEW-04` (Cross-instance Copy/Paste Box between 2 Misora windows) | **ACTIVE — Starting Plan Now** |
| **`v1.5.0`** | **Track 2 — PA-04 Graduation, Multi-Tier Ruler & Smart Auto Word Wrap** | `WISH-08` (Remove PA-04 warning + Delete artificial box only; protect original boxes), `WISH-01` (Multi-tier ruler `54/59/66/74/75+` & 4L/5L coupling + `DEC-08`), `WISH-07` (Auto Word Wrap `55..59` tolerance + Auto Insert Box integration) | Queued after Track 1 |
| **`v1.5.0`** | **Track 3 — Safe Inject & Destination Workflow** | `WISH-02` + `WISH-03` (Inject confirmation prompt, Single vs All Dirty, Inject to `RedirectedResources` as primary Inject shortcut) | Queued after Track 2 |
| **`v1.5.0`** | **Track 4 — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import** | `WISH-04` (First-run Setup Wizard + GUI CDN path), `WISH-05` (`Opened Files` keyboard arrows), `WISH-06` (Workspace `.unity3d` drop disambiguation + `Import from .unity3d...`) | Queued after Track 3 |
| **`v1.5.0`** | **Release Cut `v1.5.0`** | Supersede `DEC-01A` via Project Lead release charter, bump `__version__ = "1.5.0"`, final QA & release publication | Gated on Tracks 1–4 PASS |
| **`v1.5.1`** | **Misora Auto Story** | Continued development of Misora Auto Story (`story.bat` / headless Story CLI pipeline) | Separate post-`v1.5.0` track |
