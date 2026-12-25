# Misora Editor — v1.5.0 & v1.5.1 Roadmap, Bug Reports, Empirical Research & Feature Wishlist Ledger

- **Recorded / Updated:** 2026-12-25 (Project Lead `ImaterialC` / `Cornelia`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@417c40f028bbe48bf9b1f7e55639a9c1a58aacb4` (post-Track 3 merge + N-4 sync `93904fb7`, `ai-slices` `0d3c0b98`, internal `__version__ = "1.4.15.38"`, Hosted CI 43/43 suites GREEN)
- **Purpose:** Authoritative, Lead-agnostic intake ledger and release roadmap so any future Lead Web AI or Coding Agent can pick up, plan, and execute work cleanly without losing empirical measurements, requirements, or governance links.
- **Release Roadmap Charter (Project Lead Directive, 2026-12-25):**
  - **`v1.5.0` Target Release:** All desktop editor bug fixes and features recorded in this ledger (Tracks 1–5 below, **excluding** Misora Auto Story CLI). Once all `v1.5.0` tracks are implemented and verified, a formal release-cut PR will supersede historical `DEC-01A` and promote the release to **`v1.5.0`**. *(During intermediate Track PRs, keep internal `__version__ = "1.4.15.38"` until the explicit release cut so existing version-pin contract tests stay green without churn.)*
  - **`v1.5.1` Target Release:** **Misora Auto Story** (`story.bat` / headless Story CLI automation) enhancements and continued development.
- **Live Game Client Milestone (2026-12-25):** Project Lead confirmed `PA-04` Continuation Box (`Insert Box`) runs smoothly in live *Princess Connect! Re:Dive* with **zero freeze**. `PA-04` is graduated in Track 2 (`main@5d6df2ad`).

---

## Part A — Core Editor Bug Fixes (Track 1 — COMPLETE on `main@66a91bfd`)

All four Track 1 defects are resolved, merged, and verified on `main@66a91bfd` (`445 tests: 443 PASS / 2 SKIP / 0 FAIL / 0 ERROR`, N-4 `CHECK PASS`, 0 new `.pyc`, Hosted CI Run #192 green; report: `../Reports/2026-12-25_V150_Track1_Full43_CI_Check.md`):
- **`BUG-NEW-01` (RESOLVED):** Active-font `54d` calibration across Dialogue ruler, overflow highlight, All Script cards, Dialogue Preview, and Auto Word Wrap.
- **`BUG-NEW-02` (RESOLVED):** Per-file cross-box Undo/Redo (`MAX_HISTORY = 200`) with automatic box jump, scroll/focus, navigation flush, and Undo/Redo button tooltip sync.
- **`BUG-NEW-03` (RESOLVED):** EOF sentinel newline clamped on `<<SelectAll>>`, `<<Copy>>`, `<<Cut>>`, and `select_active_editor_text()` (with `hasattr` stub guards at `a4b002b0`).
- **`BUG-NEW-04` (RESOLVED):** Pure-stdlib eager Win32 `CF_UNICODETEXT` clipboard (`core/win_clipboard.py`) enabling seamless cross-instance `Copy Box -> Paste Box` between two simultaneously open Misora windows, plus Meta-only CSIF paste routing.

---

## Part B — `PA-04` Graduation, Multi-Tier Auto-Resize Ruler & Smart Auto Word Wrap (Track 2 — COMPLETE on `main@5d6df2ad`)

All three Track 2 deliverables (combined 2A + 2B + owner multi-select artificial-delete amendment `958a4fa` + ruler label draw-order fix `4b123c12`) are implemented, verified, merged, and pushed to `main@5d6df2ad` (`43/43` Hosted CI headless suites: `439 PASS / 2 SKIP / 0 FAIL / 0 ERROR`; `8/8` Live Windows Tk suites: `55/55` + `8/8`; N-4 `CHECK PASS` at `4b26e281`; report: `../Reports/2026-12-25_V150_Track2_Verification_Report.md` @ `1a3ffe90`):
- **`WISH-08` (RESOLVED):** `PA-04` graduated out of `EXPERIMENTAL` (warning modal removed, non-blocking hazard note retained); strict single-pointer `Insert Continuation Box` (no mass production); `Delete Inserted Box` (`Ctrl+Alt+Backspace`, Row 2 conditional `[Inserted]` badge & `Delete Box` / `Delete Selected (N)`, All Script `[Inserted]` badge) supporting both single pointer and multi-box `_selected_boxes` deletion in one atomic `DocumentRecordsDelta` while strictly protecting original story boxes, Box 0, and locked boxes; fail-closed SHA-256 + exact descriptor cross-session registry.
- **`WISH-01` (RESOLVED):** Pure-Python `core/ruler_tiers.py` (`T1 <=54d`, `T2 55..59d`, `T3 60..66d / 4L`, `T4 67..74d`, `T5 >=75d / 5L+`), multi-tier pixel ruler with dynamic 4L/5L active capacity highlight, WCAG AA tier header pill (`lbl_char_overflow`), dual-layer `line_overflow_tier2` + `line_overflow` highlights, and `DEC-08` amendment.
- **`WISH-07` (RESOLVED):** Smart Auto Word Wrap (`AutoWordWrapDialog` `Smart Options`: `Allow Tier-2 tolerance (55–59d, <=3 lines)` and `Auto-insert continuation box when >3 lines`) with NGUI tag-stack balancing across split continuation boxes, 4-line short-text split support, multi-segment protection, and single atomic `DocumentRecordsDelta` Undo/Redo.

---

## Part C — Safe Inject Workflow & Destination Inject (Track 3 — COMPLETE on `main@417c40f0`)

Both Track 3 deliverables (`WISH-02` + `WISH-03`, closing `T-06`, `T-20`, `T-21` and the `RedirectedResources` slice of `T-05`) are implemented, verified, merged, and pushed to `main@417c40f0` (`43/43` Hosted CI Step D suites: `445 PASS / 2 SKIP / 0 FAIL / 0 ERROR`; Live Tk: `31 PASS / 1 SKIP` + documented pre-existing `TEST_DEBT.md` E.4 `test_pa02b_live_tk::test_04`; BOM-safe compile `229` files; Rule 22 PASS; standalone `inject_dialog` import PASS; N-4 `CHECK PASS` at `93904fb7`; `0` `.pyc` delta; `0` icon changes; `PROJECT_STATE.md` 6,469 bytes; report: `../Reports/2026-12-25_V150_Track3_Verification_Report.md` @ `76223807`):
- **`WISH-02` (RESOLVED):** Synchronous WCAG >= 4.5 `InjectDialog` (`ui/dialogs/inject_dialog.py`) and pure-stdlib `core/inject_workflow.py` providing explicit Inject confirmation, smart `Current File` vs `All Dirty Opened Files` (`N` dirty, `M` clean skipped) scope selection, live target preview table, collision blocking, and non-bundle `.txt`/`.v2.txt` in-place safeguard.
- **`WISH-03` (RESOLVED):** Primary `Ctrl+Shift+S` (`Inject to Game / Export...`) and footer `btn_save` (`Inject / Export... (Ctrl+Shift+S)` / compact `Inject`) default to Destination Inject targeting canonical `RedirectedResources` (8-layout resolver + `Options -> Paths & Folders` Inject Destination row), preserving raw source bundles & `source_fingerprint`, creating destination `.bak`, recording destination SHA-256 Track 2A artificial-box registry, preserving `DEC-19` XUAT sync and `XU003` guard, separating `last_project_dir` (`T-06`), and keeping explicit in-place source save on `Ctrl+Alt+S` (`Save Source File In-Place`, including Movie Subtitle mode).

---

## Part D — Remaining `v1.5.0` Scope (Tracks 4 & 5)

### WISH-04 — First-Run Setup Wizard When Config Is Empty (Track 4)
- When `misora_config.json` is empty/unconfigured on startup, open a **First-Run Setup Wizard**:
  - **Step 1 (Core Paths):** Auto-detect + Browse for **Game Folder**, **CDN Folder** (also exposed in GUI `Options -> Paths & Folders`, unified with `story_workflow`), and **Glossary Folder** (Native Glossary v4).
  - **Step 2 (Optional):** Offer **Finish & Start Editing** OR **Continue to Additional Settings** (opens `OptionsSettingsModal` for Appearance, MTL Engines, MeCab, AI Quick Launch, etc.).

### WISH-05 — Keyboard Arrow Navigation in `Opened Files` List (Track 4)
- Support `<Up>` / `<Down>` arrow keys (and `<Home>`/`<End>`/`<Return>` + highlight sync) on `self.txt_opened_files` in `ui/mixins/panels.py` / `misora.py` (matching `self.txt_results`).

### WISH-06 — Workspace Drag-and-Drop `.unity3d` Disambiguation & `Import from .unity3d...` (Track 4)
- Dropping a `.unity3d` onto the **editor workspace** displays a clear prompt: (1) **Replace all dialogue blocks** in the active opened file (with preview, lock protection, and 1-step Undo) OR (2) **Add/open as a project file**.
- Provide an explicit **`Import from .unity3d...`** menu/action using the same preview/lock/Undo pipeline.

### WISH-09 — All Script Excel-Like Multi-Selection & Distinct Selected vs Pointer Highlighting (Track 5 · Reconciles `T-10`)
- Allow selecting/checking dialogue boxes via **`Shift + Up/Down` arrows**, **`Shift + Click`**, and mouse clicks across virtualized `_AllScriptPoolCard` slots without rebuilding all cards or exceeding the 1,000-card pool cap.
- Highlight **every selected card** visually (`T-10`) while keeping **Active Pointer** unmistakably distinct from **Selected** cards (plus clear combined Pointer + Selected styling).

### WISH-10 — Dark Scrollbars & Dark Windows Native Title Bar in Dark Themes (Track 5)
- **Windows Native Dark Title Bar:** Pure-stdlib `ctypes` `dwmapi.dll` `DwmSetWindowAttribute` (`DWMWA_USE_IMMERSIVE_DARK_MODE = 20`, fallback `19`) applied to root and `tk.Toplevel` dialogs on startup and live theme switches.
- **Dark Scrollbars:** Theme scrollbars via `ttk.Scrollbar` (`clam` `TScrollbar` style) updated live in `_apply_styles()` / `_apply_theme_and_fonts_live()`, preserving all `test_mod_*` AST locks.

### WISH-11 — Window Title Bar Version Placement at Far Right (Track 5)
- Place Misora's version at the **far right** of the window title bar:
  - **No file open:** `Misora: Story Editor v<version>`
  - **File open:** `<*>filename.unity3d — Episode Title — Misora: Story Editor v<version>` (preserving Q-12 65-char truncation and `*` prefix).

---

## Execution Roadmap (`v1.5.0` vs `v1.5.1`)

| Target Version | Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Track 1 — Core Editor Bug Fixes** | `BUG-NEW-01..04` + `select_active_editor_text` CI guard (`main@66a91bfd`) | **COMPLETE (43/43 CI + Track 1 GREEN)** |
| **`v1.5.0`** | **Track 2 — `PA-04` Graduation, Artificial-Box Delete, Multi-Tier Ruler & Smart Auto Word Wrap** | `WISH-08` (incl. multi-select delete amendment `958a4fa`) + `WISH-01` (`54/59/66/74/75+` + 4L/5L coupling + `DEC-08`) + `WISH-07` (`55..59` tolerance + Auto Insert Box) (`main@5d6df2ad`) | **COMPLETE (43/43 CI + 8/8 Live Tk GREEN)** |
| **`v1.5.0`** | **Track 3 — Safe Inject & Destination Workflow** | `WISH-02` + `WISH-03` (Inject confirmation prompt, Single vs All Dirty, Inject to `RedirectedResources` as primary Inject shortcut, `T-06`/`T-20`/`T-21`) (`main@417c40f0`) | **COMPLETE (43/43 CI + Live Tk GREEN)** |
| **`v1.5.0`** | **Track 4 — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import** | `WISH-04` (First-run Setup Wizard + GUI CDN path), `WISH-05` (`Opened Files` keyboard arrows), `WISH-06` (Workspace `.unity3d` drop disambiguation + `Import from .unity3d...`) | **ACTIVE — Draft Plan Published** |
| **`v1.5.0`** | **Track 5 — All Script Excel Selection & Dark Chrome / Title Polish** | `WISH-09` (All Script `Shift+Arrow`/`Shift+Click` selection + distinct Selected vs Pointer card highlight, `T-10`), `WISH-10` (Dark scrollbars + Win32 dark title bar), `WISH-11` (Window title version at far right) | Queued after Track 4 |
| **`v1.5.0`** | **Release Cut `v1.5.0`** | Supersede `DEC-01A` via Project Lead release charter, bump `__version__ = "1.5.0"`, final QA & release publication | Gated on Tracks 1–5 PASS |
| **`v1.5.1`** | **Misora Auto Story** | Continued development of Misora Auto Story (`story.bat` / headless Story CLI pipeline) | Separate post-`v1.5.0` track |
