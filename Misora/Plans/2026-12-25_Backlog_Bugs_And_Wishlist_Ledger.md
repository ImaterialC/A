# Misora Editor — v1.5.0 & v1.5.1 Roadmap, Bug Reports, Empirical Research & Feature Wishlist Ledger

- **Recorded / Updated:** 2026-12-25 (Project Lead `ImaterialC` / `Cornelia`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@df257c4b5a0428217350f0a51ac72e7dee449239` (post-Track 5 merge + N-4 sync `d8829875`, `ai-slices` `d7d782c2`, internal `__version__ = "1.4.15.38"`, Hosted CI 43/43 suites + 6/6 Live Tk GREEN)
- **Purpose:** Authoritative, Lead-agnostic intake ledger and release roadmap so any future Lead Web AI or Coding Agent can pick up, plan, and execute work cleanly without losing empirical measurements, requirements, or governance links.
- **Release Roadmap Charter (Project Lead Directive, 2026-12-25):**
  - **`v1.5.0` Target Release:** All five desktop editor tracks (Tracks 1–5 below, **excluding** Misora Auto Story CLI) are now **100% COMPLETE on `main@df257c4b`**. Ready for the formal **Release Cut `v1.5.0`** PR (superseding `DEC-01A` via Project Lead release charter, bumping `__version__ = "1.5.0"`, syncing version-pin tests/docs/changelog, final verification, and optional Git tag `v1.5.0`).
  - **`v1.5.1` Target Release:** **Misora Auto Story** (`story.bat` / headless Story CLI automation) enhancements and continued development (queued post-`v1.5.0` cut).
- **Live Game Client Milestone (2026-12-25):** Project Lead confirmed `PA-04` Continuation Box (`Insert Box`) runs smoothly in live *Princess Connect! Re:Dive* with **zero freeze**. `PA-04` is graduated in Track 2 (`main@5d6df2ad`).

---

## Completed `v1.5.0` Feature & Fix Tracks (All 5 Tracks COMPLETE on `main@df257c4b`)

### Track 1 — Core Editor Bug Fixes (COMPLETE on `main@66a91bfd`)
- **`BUG-NEW-01` (RESOLVED):** Active-font `54d` calibration across Dialogue ruler, overflow highlight, All Script cards, Dialogue Preview, and Auto Word Wrap.
- **`BUG-NEW-02` (RESOLVED):** Per-file cross-box Undo/Redo (`MAX_HISTORY = 200`) with automatic box jump, scroll/focus, navigation flush, and Undo/Redo button tooltip sync.
- **`BUG-NEW-03` (RESOLVED):** EOF sentinel newline clamped on `<<SelectAll>>`, `<<Copy>>`, `<<Cut>>`, and `select_active_editor_text()` (with `hasattr` stub guards at `a4b002b0`).
- **`BUG-NEW-04` (RESOLVED):** Pure-stdlib eager Win32 `CF_UNICODETEXT` clipboard (`core/win_clipboard.py`) enabling seamless cross-instance `Copy Box -> Paste Box` between two simultaneously open Misora windows, plus Meta-only CSIF paste routing.
- **Evidence:** `../Reports/2026-12-25_V150_Track1_Full43_CI_Check.md` (`d8e7f1d9`).

### Track 2 — `PA-04` Graduation, Artificial-Box Delete, Multi-Tier Ruler & Smart Auto Word Wrap (COMPLETE on `main@5d6df2ad`)
- **`WISH-08` (RESOLVED):** `PA-04` graduated out of `EXPERIMENTAL`; strict single-pointer `Insert Continuation Box`; `Delete Inserted Box` (`Ctrl+Alt+Backspace`, single & multi-select `_selected_boxes`, original boxes protected, fail-closed SHA-256 cross-session registry).
- **`WISH-01` (RESOLVED):** Pure-Python `core/ruler_tiers.py` (`T1 <=54d`, `T2 55..59d`, `T3 60..66d / 4L`, `T4 67..74d`, `T5 >=75d / 5L+`), multi-tier ruler with dynamic 4L/5L active highlight, WCAG AA tier header pill, dual-layer overflow highlights, and `DEC-08` amendment.
- **`WISH-07` (RESOLVED):** Smart Auto Word Wrap (`55–59d` Tier-2 tolerance + Auto Insert Box spillover with NGUI tag-stack balancing and atomic Undo).
- **Evidence:** `../Reports/2026-12-25_V150_Track2_Verification_Report.md` (`1a3ffe90`).

### Track 3 — Safe Inject Workflow & Destination Inject (COMPLETE on `main@417c40f0`)
- **`WISH-02` & `WISH-03` (RESOLVED — closes `T-06`, `T-20`, `T-21`, `T-05` `RedirectedResources` slice):** Pure-stdlib `core/inject_workflow.py` (8-layout canonical `RedirectedResources` resolver + fail-closed planner) and WCAG >= 4.5 `ui/dialogs/inject_dialog.py`; `Ctrl+Shift+S` (`Inject to Game / Export...`) defaults to Destination Inject (`RedirectedResources`) with Single vs All-Dirty scope confirmation, preserving raw CDN source & `source_fingerprint`, recording destination SHA-256 artificial-box registry, keeping `DEC-19` XUAT sync and `XU003` guard, separating `last_project_dir`, and preserving explicit in-place save on `Ctrl+Alt+S` (`Save Source File In-Place`).
- **Evidence:** `../Reports/2026-12-25_V150_Track3_Verification_Report.md` (`76223807`).

### Track 4 — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import (COMPLETE on `main@40033c80`)
- **`WISH-04` (RESOLVED — completes `T-05` GUI path onboarding):** Pure-stdlib `core/setup_wizard.py` and 2-step `FirstRunSetupWizard` (`ui/dialogs/setup_wizard.py`) with test-safe gating (`allow_first_run_wizard=False` default, `--no-wizard`), Game/CDN/Glossary v4 validation, `story_workflow.cdn_root` unification, and scrollable GUI `Options -> Paths & Folders` CDN row + `Run Setup Wizard...`.
- **`WISH-05` (RESOLVED):** Keyboard arrow & activation navigation (`<Up>`, `<Down>`, `<Home>`, `<End>`, `<Return>`, `<KP_Enter>`) in `Opened Files`.
- **`WISH-06` (RESOLVED):** Lossless `core/bundle_import.py` extractor (ADV, `LipSyncOthers`, Movie Subtitle with `dispose_unity_env` in `finally:`), `DragQueryPoint`/`ClientToScreen` workspace drop disambiguation (`Replace` / `Open` / `Cancel`), and `File -> Import from .unity3d...` wired through preview, lock-skipping, `XU003`, and 1-step Undo.
- **Evidence:** `../Reports/2026-12-25_V150_Track4_Verification_Retry_Report.md` (`645a8d19`).

### Track 5 — All Script Excel Selection & Dark Chrome / Title Polish (COMPLETE on `main@df257c4b`)
- **`WISH-09` (RESOLVED — reconciles `T-10`):** Excel-like `Shift+Up/Down` and `Shift+Click` range selection (including Box 0 `-1`, disjoint base selection preservation, `<Escape>` clear, and virtualized pool focus continuity without rebuilding cards) + 4 distinct WCAG-verified card states (`Normal`, `Active Pointer`, `Selected`, `Active Pointer + Selected`) via `ui/theme_utils.py:get_all_script_card_palette()` and `ui/mixins/all_script_view.py` (preserving exact 55-callable `test_mod_10` lock).
- **`WISH-10` (RESOLVED):** Pure-stdlib `core/win_chrome.py` (`DwmSetWindowAttribute` `20` fallback `19` + `SWP_FRAMECHANGED`, skipping `overrideredirect` popups, non-Windows no-op) applied across root and `tk.Toplevel` dialogs on startup/map/live theme switch; all 19 classic `tk.Scrollbar` instances migrated to flat `clam` `ttk.Scrollbar` (`TScrollbar`) across 8 UI files.
- **`WISH-11` (RESOLVED):** Right-aligned version in window title bar (`Misora: Story Editor v<version>` / `<*>filename — Episode Title — Misora: Story Editor v<version>` with preserved Q-12 65-char truncation).
- **Evidence:** `../Reports/2026-12-25_V150_Track5_Verification_Report.md` (`13468233` — Step A 232 files PASS, 43/43 Step D 461 PASS / 2 SKIP / 0 FAIL, 6/6 Live Tk 36/36 PASS, N-4 `CHECK PASS` at `d8829875`, `ai-slices` `d7d782c2`).

---

## Execution Roadmap (`v1.5.0` Release Cut & `v1.5.1`)

| Target Version | Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Track 1 — Core Editor Bug Fixes** | `BUG-NEW-01..04` + `select_active_editor_text` CI guard (`main@66a91bfd`) | **COMPLETE** |
| **`v1.5.0`** | **Track 2 — `PA-04` Graduation, Artificial-Box Delete, Multi-Tier Ruler & Smart Auto Word Wrap** | `WISH-08` + `WISH-01` + `WISH-07` (`main@5d6df2ad`) | **COMPLETE** |
| **`v1.5.0`** | **Track 3 — Safe Inject & Destination Workflow** | `WISH-02` + `WISH-03` (`main@417c40f0`) | **COMPLETE** |
| **`v1.5.0`** | **Track 4 — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import** | `WISH-04` + `WISH-05` + `WISH-06` (`main@40033c80`) | **COMPLETE** |
| **`v1.5.0`** | **Track 5 — All Script Excel Selection & Dark Chrome / Title Polish** | `WISH-09` (`T-10`) + `WISH-10` + `WISH-11` (`main@df257c4b`) | **COMPLETE** |
| **`v1.5.0`** | **Release Cut `v1.5.0`** | Project Lead charter superseding `DEC-01A`, bump `__version__ = "1.5.0"`, sync 5 version-pin tests + `CHANGELOG.md` / `PROJECT_STATE.md` / `AGENTS.md` / `MILESTONES.md` / `FEATURES.md` / `ARCHITECTURE.md` / `TECHNICAL_SPEC.md`, full CI + Live Tk gate, optional `v1.5.0` Git tag | **ACTIVE — Draft Plan Published** |
| **`v1.5.1`** | **Misora Auto Story** | Continued development of Misora Auto Story (`story.bat` / headless Story CLI pipeline) | Queued post-`v1.5.0` |
