# Misora Editor — Project Lead Bug Reports, Empirical Research & Feature Wishlist Ledger

- **Recorded:** 2026-12-25 (Project Lead `ImaterialC` / `Cornelia`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@39ee80ae70186fde969cc76faae5c69e15df2b22` (post-PR #74, internal `__version__ = "1.4.15.38"`)
- **Purpose:** Durable, Lead-agnostic intake ledger so any future Lead Web AI or Coding Agent can pick up, prioritize, charter, and implement these items without losing requirements, empirical measurements, or cross-links to existing repository T-IDs / `DEC-*` rules.
- **Governance Note (`DEC-24`):** Recording items here does **not** grant blanket implementation authorization; each item/bundle requires explicit Project Lead GO and scoped planning before coding.

---

## Part A — Confirmed / Reported Bugs (Actionable Defects)

### BUG-NEW-01 — Pixel Ruler & Overflow Highlight Off by ~10 Digits (Triggers at 45 Instead of 55; All Script Clips at 44 Instead of 54)
- **Severity / Evidence:** High · Live Windows 11 screenshots provided by Project Lead on `main@39ee80ae` (`Dialogue` view Box 32/87 & `All Script` view Boxes #004–#007).
- **Observed Behavior:**
  - In **Dialogue View** (`110/54d · 5/3L`), typing repeating `1234567890` shows both the `54d` vertical ruler boundary and the red `line_overflow` highlight starting at the **45th digit** (after 44 digits) instead of the **55th digit** (after 54 digits).
  - In **All Script View**, the card editor box fits only **44 digits** (Box `#004` ends cleanly at digit 44, while Box `#005` clips the 45th digit at the right edge) instead of **54 digits**.
- **Code Pointers to Investigate:**
  - `misora.py`: `_get_dialogue_measure_font()`, `_get_ruler_measure_font()`, `_get_54d_reference_safe_w()`, `_measure_dialogue_metrics()`, `_draw_single_pixel_ruler()`, `_apply_overflow_highlights()`.
  - `ui/mixins/all_script_view.py`: card editor width / `54d` calibration.
  - Likely root cause: font/weight/DPI/padding mismatch between `_get_ruler_measure_font()` (reference Nunito Bold measurement) and the rendered editor font/size in `txt_dialogue` & All Script cards.

### BUG-NEW-02 — Undo in Dialogue View Appears Confined to 1 Dialogue Box Instead of Cross-Box Per Opened File
- **Severity / Evidence:** High · Reported during live editing in Dialogue view.
- **Observed Behavior:** Pressing Undo while testing in Dialogue view only undid edits in a single dialogue box and did not step back across previously edited boxes in the same opened file.
- **Expected Contract (Project Lead Requirement):**
  - Undo/Redo must operate **per opened file** (each opened file owns its full edit history across **all** dialogue boxes in that file, not limited to the currently focused box, and not unintentionally jumping into other unrelated files unless explicitly a multi-file bulk op).
  - Pressing Undo must automatically **jump/select the dialogue box where the undone edit occurred** so the translator sees the exact reverted box immediately.
- **Code Pointers to Investigate:**
  - `core/undo_journal.py` (`MasterUndoJournal`, per-file stacks, coalescing).
  - `misora.py` (`on_undo()`, `on_redo()`, `_apply_delta()`, `_commit_widget_edit()`, `_on_dialogue_edited()`, `on_prev_box()` / `on_next_box()` flush behavior, and `<Control-z>` bindings on `txt_dialogue`). Verify whether widget-level key handling, flush timing, or delta focus restoration is dropping cross-box undo steps.

### BUG-NEW-03 — `Ctrl+A -> Copy -> Paste` Is Not Identical (Adds Extra Linebreak)
- **Severity / Evidence:** Medium · Reported during live editing.
- **Observed Behavior:** Performing `Ctrl+A` -> `Ctrl+C` -> `Ctrl+V` inside the editor inserts an extra trailing linebreak instead of producing an identical copy.
- **Code Pointers to Investigate:**
  - `ui/pa01_layout.py`: `select_active_editor_text()` (already uses `tag_add("sel", "1.0", "end-1c")`).
  - `misora.py`: `_on_misora_shortcut()`, `_bind_shortcuts()`, `on_text_copy()`, `on_text_paste()`, and default Tk `Text` `<Control-a>` binding (Tk's built-in `Text` select-all selects `"1.0"` to `"end"`, which includes Tk's implicit sentinel trailing `\n`, unlike `"end-1c"`). Audit `txt_dialogue`, `txt_quick_edit`, and All Script card text widgets.

---

## Part B — Empirical In-Game Auto-Resize Research & Ruler Enhancement

### WISH-01 — Multi-Tier Auto-Resize Ruler & Vertical-to-Horizontal Tier Coupling (Requires `DEC-08` Amendment When Authorized)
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
  - Dynamically reflect active tier coupling when a dialogue box reaches 4 lines (maps to Tier 3 / `66`) or 5 lines (maps to Tier 5 / `>75`), so translators can judge safe in-game fit accurately without guessing.
- **Governance Link:** Must be paired with fixing `BUG-NEW-01` first, and requires an explicit `DEC-08` amendment before altering overflow rules/indicators.

---

## Part C — Feature Wishlist & Workflow Improvements

### WISH-02 — Inject Confirmation Prompt & Explicit Single-File vs All-Dirty-Files Scope (Cross-Link `T-20`, `T-21`)
- **Verified Current Behavior (`main@39ee80ae`):**
  - `Ctrl+Shift+S` (`MisoraApp.on_save()`) saves/patches **only the single currently active file in-place** and shows **no confirmation prompt** unless an external disk conflict (`DEC-18` / `DEC-21`) is detected.
  - Batch multi-file inject of all dirty opened files does not exist yet (tracked as `T-20`).
- **Requested Behavior:**
  - Add an explicit confirmation/summary prompt before injecting so users never inject blindly without knowing scope.
  - Clearly distinguish **Inject Current File** vs **Inject All Dirty Opened Files** (listing dirty files to inject and clean files to skip, reconciling `T-20` and `T-21`).

### WISH-03 — Export / Inject to Separate Destination (`RedirectedResources` Default) as Primary Inject Shortcut (Cross-Link `T-05`, `T-06`, `T-21`)
- **Requested Behavior:**
  - Provide an **Export / Inject to Destination** option that writes the patched `.unity3d` output to a **target folder** rather than overwriting the opened source file in-place (protects raw CDN source bundles from accidental mutation).
  - **Default target folder:** the game's specific **`RedirectedResources`** directory (e.g., `BepInEx\Translation\en\RedirectedResources\` or configured subfolder) automatically when the Game Folder is configured/auto-detected and confirmed.
  - Promote this **Inject to Destination (`RedirectedResources`)** flow to be the **primary Inject shortcut** (instead of overwriting the opened source file in-place), while keeping in-place Save clearly separated.

### WISH-04 — First-Run Setup Wizard When Config Is Empty (Game, CDN, Glossary + Optional Full Setup)
- **Verified Current Gap (`main@39ee80ae`):**
  - `Options -> Paths & Folders` (`ui/dialogs/options_modal.py`) manages Game/Project/Backup/External Editor paths, while **CDN folder & manifest scanning** currently lives only in the CLI `story_workflow` section (`core/story_workflow.py` / `story.bat` -> `misora_config.json["story_workflow"]`) and is **not** exposed in Misora's GUI `Paths & Folders` settings.
- **Requested Behavior:**
  - When `misora_config.json` is empty or unconfigured on startup, launch a clean **First-Run Setup Wizard**.
  - **Step 1 (Core Paths — Required/Primary):** Configure (with auto-detect + Browse) the 3 essential directories:
    1. **Game Folder** (`BepInEx` / `RedirectedResources` / XUAT `en\Text`)
    2. **CDN Folder** (unify with `story_workflow` / expose in GUI `Options -> Paths & Folders`)
    3. **Glossary Folder** (Native Canonical Glossary v4 directory)
  - **Step 2 (Optional Next Step):** Offer a clean choice: **Finish & Start Editing** OR **Continue to Additional Settings** (Appearance, MTL Engines, MeCab Furigana, AI Quick Launch, etc.).

### WISH-05 — Keyboard Arrow Navigation in `Opened Files` List
- **Verified Current Behavior (`main@39ee80ae`):**
  - `ui/mixins/panels.py` binds `<Button-1>` and `<Button-3>` on `self.txt_opened_files`, with **zero** keyboard navigation bindings (whereas `self.txt_results` already binds `<Up>` and `<Down>` via `_on_results_step`).
- **Requested Behavior:**
  - Support `<Up>` / `<Down>` arrow keys (and `<Return>` / highlight sync) inside the `Opened Files` panel to navigate and switch active opened files cleanly using the keyboard.

### WISH-06 — Workspace Drag-and-Drop `.unity3d` to Replace All Blocks (Disambiguation Prompt) & Dedicated `Import from .unity3d...`
- **Requested Behavior (Drag & Drop):**
  - Dropping a `.unity3d` bundle onto the **editor workspace area** (distinct from adding a file to the project/Opened Files list) must present a clear **choice prompt**:
    1. **Replace all dialogue blocks** in the currently active opened file using text from the dropped `.unity3d` (with safety preview/validation, lock awareness, and 1-step Undo), OR
    2. **Open / Add file to Opened Files** (existing multi-file project open behavior).
  - Avoid silent collisions between "replace blocks in current file" and "open another file in project".
- **Requested Behavior (Explicit Import Action):**
  - Add a first-class **`Import from .unity3d...`** menu/action (alongside `Import Script (CSIF / Text)...` and `Import from XUAT...`) using the same block-import preview, lock-skipping, and transactional Undo pipeline.

---

## Recommended Grouping / Execution Order (For Future Planning — Not Yet Authorized)

1. **Track 1 — Editor Correctness & Core Reliability (Highest Priority Bugs):**
   - `BUG-NEW-01` (44/45 vs 54 ruler & All Script width calibration)
   - `BUG-NEW-02` (Per-file cross-box Undo + auto-jump to last-edited box in Dialogue view)
   - `BUG-NEW-03` (`Ctrl+A -> Copy -> Paste` extra trailing newline fix)
   - `WISH-05` (`Opened Files` keyboard `<Up>`/`<Down>` navigation — low-risk companion win)
2. **Track 2 — Safe Inject Workflow & Multi-Tier Ruler:**
   - `WISH-01` (Multi-tier ruler `54 / 59 / 66 / 74 / Tier 5+` + 4L/5L vertical coupling, with `DEC-08` amendment)
   - `WISH-02` + `WISH-03` (Inject-to-`RedirectedResources` as primary Inject shortcut + confirmation prompt + single vs all-dirty batch inject per `T-20`/`T-21`)
3. **Track 3 — Onboarding & `.unity3d` Cross-Import:**
   - `WISH-04` (First-run Setup Wizard + unify CDN path into GUI `Options -> Paths & Folders`)
   - `WISH-06` (Workspace `.unity3d` drag-and-drop disambiguation prompt + `Import from .unity3d...`)
