# Misora Editor — v1.5.0 & v1.5.1 Roadmap, Bug Reports, Empirical Research & Feature Wishlist Ledger

- **Recorded / Updated:** 2026-12-25 (Project Lead `ImaterialC` / `Cornelia`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@40033c80d4bab3dafdc13222ea0a8d2ef627c0a5` (post-Track 4 implementation + N-4 `3b33490f` + PA-02b layout reconciliation `40033c80`, `ai-slices` mirror pending post-push sync, internal `__version__ = "1.4.15.38"`, Hosted CI 43/43 suites + Live Tk GREEN)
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
- **`WISH-08` (RESOLVED):** `PA-04` graduated out of `EXPERIMENTAL`; strict single-pointer `Insert Continuation Box`; `Delete Inserted Box` (`Ctrl+Alt+Backspace`, single & multi-select, original boxes protected, SHA-256 registry).
- **`WISH-01` (RESOLVED):** Pure-Python `core/ruler_tiers.py` (`T1..T5`), multi-tier ruler, 4L/5L coupling, `DEC-08` amendment.
- **`WISH-07` (RESOLVED):** Smart Auto Word Wrap (`55–59d` tolerance + Auto Insert Box with NGUI tag balancing).

---

## Part C — Safe Inject Workflow & Destination Inject (Track 3 — COMPLETE on `main@417c40f0`)

Both Track 3 deliverables (`WISH-02` + `WISH-03`, closing `T-06`, `T-20`, `T-21` and the `RedirectedResources` slice of `T-05`) are implemented, verified, merged, and pushed to `main@417c40f0` (`43/43` Hosted CI Step D suites: `445 PASS / 2 SKIP / 0 FAIL / 0 ERROR`; N-4 `CHECK PASS` at `93904fb7`; report: `../Reports/2026-12-25_V150_Track3_Verification_Report.md` @ `76223807`).

---

## Part D — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import (Track 4 — COMPLETE on `main@40033c80`)

All three Track 4 deliverables (`WISH-04`, `WISH-05`, `WISH-06`, completing `T-05` GUI path onboarding) are implemented, verified, and pushed to `main@40033c80` (`76b2bc72` + N-4 `3b33490f` + PA-02b layout reconciliation `40033c80`; `43/43` Hosted CI Step D suites: `445 PASS / 2 SKIP / 0 FAIL / 0 ERROR`; Live Tk retry GREEN; report: `../Reports/2026-12-25_V150_Track4_Verification_Retry_Report.md` @ `645a8d19`):
- **`WISH-04` (RESOLVED):** Pure-stdlib `core/setup_wizard.py` and 2-step synchronous `FirstRunSetupWizard` (`ui/dialogs/setup_wizard.py`) with test-safe gating (`allow_first_run_wizard=False` by default, `--no-wizard`), Game/CDN/Glossary v4 validation, `story_workflow.cdn_root` unification, GUI `Options -> Paths & Folders` CDN row + `Run Setup Wizard...`, and `setup_wizard_completed` persistence.
- **`WISH-05` (RESOLVED):** Keyboard arrow & activation navigation (`<Up>`, `<Down>`, `<Home>`, `<End>`, `<Return>`, `<KP_Enter>`) on `Opened Files` (`ui/mixins/panels.py` + `misora.py`) preserving `PanelsMixin` AST locks.
- **`WISH-06` (RESOLVED):** Lossless `core/bundle_import.py` extractor (ADV, `LipSyncOthers`, Movie Subtitle with `dispose_unity_env` in `finally:`), `ask_workspace_bundle_drop_action()` + `DragQueryPoint`/`ClientToScreen` workspace drop disambiguation (`ShellIntegrationMixin` locks preserved), and `File -> Import from .unity3d...` wired through preview, lock-skipping, `XU003`, and 1-step Undo.

---

## Part E — All Script Excel Selection & Dark Chrome / Title Polish (Track 5 — NEXT UP)

### WISH-09 — All Script Excel-Like Multi-Selection & Distinct Selected vs Pointer Highlighting (Reconciles `T-10`)
- Allow selecting/checking dialogue boxes via **`Shift + Up/Down` arrows**, **`Shift + Click`**, and mouse clicks across virtualized `_AllScriptPoolCard` slots without rebuilding all cards or exceeding the 1,000-card pool cap.
- Highlight **every selected card** visually (`T-10`) while keeping **Active Pointer** unmistakably distinct from **Selected** cards (plus clear combined Pointer + Selected styling).

### WISH-10 — Dark Scrollbars & Dark Windows Native Title Bar in Dark Themes
- **Windows Native Dark Title Bar:** Pure-stdlib `ctypes` `dwmapi.dll` `DwmSetWindowAttribute` (`DWMWA_USE_IMMERSIVE_DARK_MODE = 20`, fallback `19`) applied to root and `tk.Toplevel` dialogs on startup and live theme switches.
- **Dark Scrollbars:** Theme scrollbars via `ttk.Scrollbar` (`clam` `TScrollbar` style) updated live in `_apply_styles()` / `_apply_theme_and_fonts_live()`, preserving all `test_mod_*` AST locks.

### WISH-11 — Window Title Bar Version Placement at Far Right
- Place Misora's version at the **far right** of the window title bar:
  - **No file open:** `Misora: Story Editor v<version>`
  - **File open:** `<*>filename.unity3d — Episode Title — Misora: Story Editor v<version>` (preserving Q-12 65-char truncation and `*` prefix).

---

## Execution Roadmap (`v1.5.0` vs `v1.5.1`)

| Target Version | Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Track 1 — Core Editor Bug Fixes** | `BUG-NEW-01..04` + `select_active_editor_text` CI guard (`main@66a91bfd`) | **COMPLETE (43/43 CI + Track 1 GREEN)** |
| **`v1.5.0`** | **Track 2 — `PA-04` Graduation, Artificial-Box Delete, Multi-Tier Ruler & Smart Auto Word Wrap** | `WISH-08` + `WISH-01` + `WISH-07` (`main@5d6df2ad`) | **COMPLETE (43/43 CI + 8/8 Live Tk GREEN)** |
| **`v1.5.0`** | **Track 3 — Safe Inject & Destination Workflow** | `WISH-02` + `WISH-03` (`main@417c40f0`) | **COMPLETE (43/43 CI + Live Tk GREEN)** |
| **`v1.5.0`** | **Track 4 — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import** | `WISH-04` + `WISH-05` + `WISH-06` (`main@40033c80`) | **COMPLETE (43/43 CI + Live Tk Retry GREEN)** |
| **`v1.5.0`** | **Track 5 — All Script Excel Selection & Dark Chrome / Title Polish** | `WISH-09` (All Script `Shift+Arrow`/`Shift+Click` selection + distinct Selected vs Pointer card highlight, `T-10`), `WISH-10` (Dark scrollbars + Win32 dark title bar), `WISH-11` (Window title version at far right) | **ACTIVE — Draft Plan Published** |
| **`v1.5.0`** | **Release Cut `v1.5.0`** | Supersede `DEC-01A` via Project Lead release charter, bump `__version__ = "1.5.0"`, final QA & release publication | Gated on Track 5 PASS |
| **`v1.5.1`** | **Misora Auto Story** | Continued development of Misora Auto Story (`story.bat` / headless Story CLI pipeline) | Separate post-`v1.5.0` track |
