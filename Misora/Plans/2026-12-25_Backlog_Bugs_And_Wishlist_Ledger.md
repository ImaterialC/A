# Misora Editor — v1.5.0 & v1.5.1 Roadmap, Bug Reports, Empirical Research & Feature Wishlist Ledger

- **Recorded / Updated:** 2026-12-25 (Project Lead `ImaterialC` / `Cornelia`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@66a91bfd0a2b2aec5779e9a295bdd7f10dc430af` (post-Track 1 + PA-01 guard + N-4 sync, internal `__version__ = "1.4.15.38"`, Hosted CI 43 suites GREEN)
- **Purpose:** Authoritative, Lead-agnostic intake ledger and release roadmap so any future Lead Web AI or Coding Agent can pick up, plan, and execute work cleanly without losing empirical measurements, requirements, or governance links.
- **Release Roadmap Charter (Project Lead Directive, 2026-12-25):**
  - **`v1.5.0` Target Release:** All desktop editor bug fixes and features recorded in this ledger (Tracks 1–5 below, **excluding** Misora Auto Story CLI). Once all `v1.5.0` tracks are implemented and verified, a formal release-cut PR will supersede historical `DEC-01A` and promote the release to **`v1.5.0`**. *(During intermediate Track PRs, keep internal `__version__ = "1.4.15.38"` until the explicit release cut so existing version-pin contract tests stay green without churn.)*
  - **`v1.5.1` Target Release:** **Misora Auto Story** (`story.bat` / headless Story CLI automation) enhancements and continued development.
- **Live Game Client Milestone (2026-12-25):** Project Lead confirmed `PA-04` Continuation Box (`Insert Box`) runs smoothly in live *Princess Connect! Re:Dive* with **zero freeze**. `PA-04` is cleared to graduate out of `EXPERIMENTAL` in Track 2A.

---

## Part A — Core Editor Bug Fixes (Track 1 — COMPLETE on `main@66a91bfd`)

All four Track 1 defects are resolved, merged, and verified on `main@66a91bfd` (`445 tests: 443 PASS / 2 SKIP / 0 FAIL / 0 ERROR`, N-4 `CHECK PASS`, 0 new `.pyc`, Hosted CI Run #192 green; report: `../Reports/2026-12-25_V150_Track1_Full43_CI_Check.md`):
- **`BUG-NEW-01` (RESOLVED):** Active-font `54d` calibration across Dialogue ruler, overflow highlight, All Script cards, Dialogue Preview, and Auto Word Wrap.
- **`BUG-NEW-02` (RESOLVED):** Per-file cross-box Undo/Redo (`MAX_HISTORY = 200`) with automatic box jump, scroll/focus, navigation flush, and Undo/Redo button tooltip sync.
- **`BUG-NEW-03` (RESOLVED):** EOF sentinel newline clamped on `<<SelectAll>>`, `<<Copy>>`, `<<Cut>>`, and `select_active_editor_text()` (with `hasattr` stub guards at `a4b002b0`).
- **`BUG-NEW-04` (RESOLVED):** Pure-stdlib eager Win32 `CF_UNICODETEXT` clipboard (`core/win_clipboard.py`) enabling seamless cross-instance `Copy Box -> Paste Box` between two simultaneously open Misora windows, plus Meta-only CSIF paste routing.

---

## Part B — `PA-04` Graduation, Multi-Tier Auto-Resize Ruler & Smart Auto Word Wrap (Tracks 2A & 2B)

### WISH-08 — Graduate `PA-04` (Remove Warning Dialog) & Add Delete Artificial / Inserted Box Only (Track 2A)
- **Basis:** Live *Princess Connect! Re:Dive* client test confirmed `Insert Box` (`PA-04`) works smoothly with zero freeze.
- **Binding Owner Rules (2026-12-25):**
  1. **Remove Experimental Warning Modal:** Clicking Row 3 `Insert` or `Edit -> Insert Continuation Box` inserts directly without showing `ContinuationWarningDialog` (log/toast non-blocking hazard note when adjacent to ADV control commands; update `PA-04` status in `MANUAL_QA.md` / `TECHNICAL_SPEC.md`).
  2. **Strict Single-Pointer Insert Rule (No Mass Production):** `Insert Continuation Box` operates **strictly 1-at-a-time on the active pointer box (`current_box_idx`)** — NEVER mass-inserting across `_selected_boxes` (distinct from legacy behavior). *(Explicit opt-in spillover in `Tools -> Auto Word Wrap...` remains a separate user-triggered tool.)*
  3. **Delete Artificial / Inserted Box Only (Supports Multi-Box Selection):**
     - **Original story boxes are strictly protected and CANNOT be deleted.**
     - Deleting artificial boxes supports **both**:
       - **Multi-box selection (`_selected_boxes` non-empty):** deletes all selected unlocked artificial boxes in descending order inside **ONE atomic `DocumentRecordsDelta`**, skipping/protecting any original boxes, Box 0, and locked boxes (fails closed if selection contains 0 deletable artificial boxes without touching unselected boxes).
       - **Single pointer (`_selected_boxes` empty):** deletes the active pointer box iff it is an unlocked artificial box.
     - Cross-session identity uses the hardened SHA-256 + exact descriptor app-local registry (`misora_artificial_boxes.json` beside `CONFIG_PATH`, fail-closed on any mismatch, zero `.unity3d` binary mutation, zero JP-key assignment on reopen).

### WISH-01 — Multi-Tier Auto-Resize Ruler & Vertical-to-Horizontal Tier Coupling (`DEC-08` Amendment — Track 2B)
- **Empirical *Princess Connect! Re:Dive* In-Game Auto-Resize Measurements (Project Lead Live Test, 2026-12-25):**
  - **Horizontal Auto-Resize Tiers (Lines 1–3):**
    - **Tier 1:** `<= 54d` (default font scale)
    - **Tier 2:** `55d..59d` (1st horizontal auto-shrink)
    - **Tier 3:** `60d..66d` (2nd auto-shrink)
    - **Tier 4:** `67d..74d` (3rd auto-shrink)
    - **Tier 5+:** `>= 75d` (4th+ auto-shrink; exact upper bound unresearched)
  - **Vertical Linebreak Coupling:**
    - **4 lines (linebreak 4):** immediately enters **Tier 3** (`66d` horizontal capacity; escalates to Tier 4/5 if horizontal width exceeds `66d`).
    - **5+ lines (linebreak 5+):** immediately enters **Tier 5** (`75+d` horizontal capacity).
- **Feature:** Pure-Python `core/ruler_tiers.py`, multi-tier pixel ruler markers (`54d / 59 / 66 / 74 / 75+`) with dynamic active-tier highlight on 4L/5L, WCAG-verified tier pill (`lbl_char_overflow`), dual-layer `line_overflow_tier2` + `line_overflow` highlights, and `DEC-08` amendment.

### WISH-07 — Smart Auto Word Wrap (`55..59` Tolerance + Auto Insert Box Integration — Track 2B)
- **Requested Behavior:**
  1. **Tier-2 Tolerance Option:** Leave lines within `55..59d` (`<= 3` lines) unwrapped when enabled; lines `>= 60d` or `>= 4` lines wrap strictly under the **`54/3`** rule.
  2. **Auto Insert Box Integration:** Spill overflow `> 3` lines from single-segment boxes into newly inserted artificial continuation box(es) with lossless NGUI tag-stack balancing across box boundaries, multi-segment safety, locked-box skipping, and single atomic `DocumentRecordsDelta` Undo.

---

## Part C — Safe Inject Workflow, Onboarding, Cross-Import & UX Polish (Tracks 3, 4 & 5)

### WISH-02 — Inject Confirmation Prompt & Explicit Single-File vs All-Dirty-Files Scope (Track 3 · Cross-Link `T-20`, `T-21`)
- Add explicit confirmation/summary prompt before injecting, clearly distinguishing **Inject Current File** vs **Inject All Dirty Opened Files** (listing dirty files to inject and clean files to skip).

### WISH-03 — Export / Inject to Separate Destination (`RedirectedResources` Default) as Primary Inject Shortcut (Track 3 · Cross-Link `T-05`, `T-06`, `T-21`)
- Provide **Export / Inject to Destination** writing patched `.unity3d` bundles to a target folder instead of overwriting opened source files in-place.
- Default target folder: the game's **`RedirectedResources`** directory when Game Folder is configured/auto-detected and accepted.
- Promote this destination Inject flow as the **primary Inject shortcut**, separate from in-place Save.

### WISH-04 — First-Run Setup Wizard When Config Is Empty (Track 4)
- When `misora_config.json` is empty/unconfigured on startup, open a **First-Run Setup Wizard**:
  - **Step 1 (Core Paths):** Auto-detect + Browse for **Game Folder**, **CDN Folder** (also exposed in GUI `Options -> Paths & Folders`), and **Glossary Folder** (Native Glossary v4).
  - **Step 2 (Optional):** Offer **Finish & Start Editing** OR **Continue to Additional Settings**.

### WISH-05 — Keyboard Arrow Navigation in `Opened Files` List (Track 4)
- Support `<Up>` / `<Down>` arrow keys (and `<Return>` / highlight sync) on `self.txt_opened_files` in `ui/mixins/panels.py` (matching `self.txt_results`).

### WISH-06 — Workspace Drag-and-Drop `.unity3d` Disambiguation & `Import from .unity3d...` (Track 4)
- Dropping a `.unity3d` onto the **editor workspace** displays a clear prompt: (1) **Replace all dialogue blocks** in the active opened file (with preview, lock protection, and 1-step Undo) OR (2) **Add/open as a project file**.
- Provide an explicit **`Import from .unity3d...`** menu/action using the same preview/lock/Undo pipeline.

### WISH-09 — All Script Excel-Like Multi-Selection & Distinct Selected vs Pointer Highlighting (Track 5 · Reconciles `T-10`)
- **Requested Behavior (2026-12-25):**
  1. **Excel-Like Range & Multi-Selection in All Script View:**
     - Allow selecting/checking dialogue boxes via **`Shift + Up/Down` arrows** (extending/shrinking a contiguous range from a selection anchor), **`Shift + Click`** (mouse range selection), and normal checkbox/card clicks (`Ctrl + Click` toggle if clean).
     - Maintain clean focus and scroll-into-view when extending selection via keyboard across virtualized `_AllScriptPoolCard` slots (must never rebuild all cards or exceed the 1,000-card pool cap).
  2. **Clear Visual Distinction: Active Pointer vs Selected Cards:**
     - Highlight **every selected card** visually at the card level (`T-10`), while keeping **Active Pointer** (the single focused/cursor box where `Insert Box` and typing operate) unmistakably distinct from **Selected** cards (e.g., distinct accent border + active badge for Pointer vs subtle tinted background/fill for Selected, plus clear combined styling when a card is both Active Pointer and Selected).
- **Synergy:** Directly pairs with Track 2A's multi-select `Delete Inserted Box` and existing multi-box Copy/Cut/Replace/Auto-Word-Wrap.

### WISH-10 — Dark Scrollbars & Dark Windows Native Title Bar in Dark Themes (Track 5)
- **Observed Complaint (2026-12-25):** When using Dark themes (`Misora Classic (Dark)`, `Midnight Violet`, or custom dark palettes), the Windows native title bar and scrollbars remain bright white/light.
- **Technical Design Direction:**
  1. **Windows Native Dark Title Bar:** Pure-stdlib `ctypes` helper calling `dwmapi.dll` `DwmSetWindowAttribute` (`DWMWA_USE_IMMERSIVE_DARK_MODE = 20`, fallback `19`) on the top-level wrapper HWND (`GetParent(winfo_id())`) whenever `_is_light_theme()` is `False` (and `0` when `True`). Apply on `MisoraApp` startup, live theme switches, and all `tk.Toplevel` dialogs (`OptionsSettingsModal`, `AutoWordWrapDialog`, etc.), safely no-oping on non-Windows or unsupported builds.
  2. **Dark Scrollbars:** Replace/theme classic `tk.Scrollbar` controls (which ignore `bg`/`troughcolor` under Windows Win32 rendering) with themed `ttk.Scrollbar` using `clam` style configuration (`TScrollbar`: `background`, `troughcolor`, `arrowcolor`, `bordercolor`, `darkcolor`, `lightcolor` + `style.map` hover/pressed states) updated live in `_apply_styles()` / `_apply_theme_and_fonts_live()`. Audit all scrollbars across `panels.py`, `all_script_view.py`, `bottom_dock.py`, `mtl_drawer.py`, `side_drawer.py`, `options_modal.py`, `subtitle_editor.py`, and dialogs while preserving all `test_mod_*` AST locks.

### WISH-11 — Window Title Bar Version Placement at Far Right (Track 5)
- **Requested / Recommended Format (2026-12-25):**
  - Place Misora's version at the **far right** of the window title bar so the most actionable context (dirty `*`, filename, episode title) stays on the left where Windows taskbar/Alt-Tab/narrow titles never clip it, while the version stays clearly visible at the end:
    - **No file open:** `Misora: Story Editor v<version>` (e.g. `Misora: Story Editor v1.5.0`)
    - **File open:** `<*>filename.unity3d — Episode Title — Misora: Story Editor v<version>` (keeping Q-12 65-char title truncation and `*` dirty prefix on the left).
  - Note: Update `tests/test_v15_s11d_import_ux_productivity.py` (`assertEqual(self.app.title(), "Misora: Story Editor")` on empty close) cleanly when implementing.

---

## Execution Roadmap (`v1.5.0` vs `v1.5.1`)

| Target Version | Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Track 1 — Core Editor Bug Fixes** | `BUG-NEW-01..04` + `select_active_editor_text` CI guard (`main@66a91bfd`) | **COMPLETE (43 CI suites + Track 1 GREEN)** |
| **`v1.5.0`** | **Track 2A — `PA-04` Graduation & Multi-Select Artificial-Box Delete** | `WISH-08` (remove warning modal, strict 1-pointer Insert, single + multi-select Delete Artificial Box only, SHA-256 cross-session registry) | **ACTIVE — Approved to Code** |
| **`v1.5.0`** | **Track 2B — Multi-Tier Auto-Resize Ruler & Smart Auto Word Wrap** | `WISH-01` (`54/59/66/74/75+` + 4L/5L coupling + `DEC-08`) + `WISH-07` (`55..59` tolerance + Auto Insert Box with NGUI tag balancing) | Ready immediately after Track 2A |
| **`v1.5.0`** | **Track 3 — Safe Inject & Destination Workflow** | `WISH-02` + `WISH-03` (Inject confirmation prompt, Single vs All Dirty, Inject to `RedirectedResources` as primary Inject shortcut) | Queued after Track 2B |
| **`v1.5.0`** | **Track 4 — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import** | `WISH-04` (First-run Setup Wizard + GUI CDN path), `WISH-05` (`Opened Files` keyboard arrows), `WISH-06` (Workspace `.unity3d` drop disambiguation + `Import from .unity3d...`) | Queued after Track 3 |
| **`v1.5.0`** | **Track 5 — All Script Excel Selection & Dark Chrome / Title Polish** | `WISH-09` (All Script `Shift+Arrow`/`Shift+Click` selection + distinct Selected vs Pointer card highlight, `T-10`), `WISH-10` (Dark scrollbars + Win32 dark title bar), `WISH-11` (Window title version at far right) | Queued after Track 4 |
| **`v1.5.0`** | **Release Cut `v1.5.0`** | Supersede `DEC-01A` via Project Lead release charter, bump `__version__ = "1.5.0"`, final QA & release publication | Gated on Tracks 1–5 PASS |
| **`v1.5.1`** | **Misora Auto Story** | Continued development of Misora Auto Story (`story.bat` / headless Story CLI pipeline) | Separate post-`v1.5.0` track |
