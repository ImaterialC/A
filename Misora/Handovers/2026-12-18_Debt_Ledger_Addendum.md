# MISORA EDITOR — DEBT LEDGER ADDENDUM TO LEAD HANDOVER

Date: 2026-12-18 (Asia/Bangkok)
Baseline Audited:
- `ImaterialC/Misora-Editor` `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`
- `ImaterialC/Misora-Editor` `feature/gloss-01@cd6af1d1437bc516484fd7a1b48c6071513bb39e` (Draft PR #50)
- Open GitHub Issues: #49 (GLOSS-01), #40 (PA-05b2/PA-05c), #25 (CAT workstation direction)
Authority: Recorded under full repository authority granted by owner ImaterialC on 2026-12-18. This document tracks outstanding debt and does not itself waive safety gates, dead-code gates (`DEC-20`), or release authority (`DEC-01A`).

## Purpose
Records active defects, pending manual QA, test/fixture debt, parked slices, deferred constraints, watch items, and housekeeping obligations present in canonical repository ledgers (`docs/project/*.md`) that were omitted or only partially reflected in the 2026-12-18 Lead Project AI Context Handover.

## 1. Active Defects (`docs/project/BUGS.md`)
- **T-08b (P2, ACTIVE):** Narrow/snap-half layout (`960px`/`768px` @ 125% DPI, `620x560` minsize). Responsive fixes shipped in PA-01/PA-02b; remains ACTIVE awaiting formal Project Lead M-1/M-2 sign-off before archival to `ISSUE_HISTORY.md`.
- **T-16 (P2, ACTIVE — REPRO NEEDED):** Reported intermittent low-character-count XUAT popup on Save (`NOT-FOUND` in v1.4.15.11/17 source audits); awaiting screenshot, verbatim text, and `misora_debug.log`.

## 2. Pending Manual QA (`docs/project/MANUAL_QA.md`)
- **PA-04 (`EXPERIMENTAL`) — Live Game Client (blocks `PA-05c`):** Real *Princess Connect! Re:Dive* client test on patched `.unity3d` with continuation boxes across all 5 scenarios (`print#6`, `tag#35`, voiced multi-segment, pre-choice, pre-`end#125`).
- **Issue #46 (`MeCab / DEC-26`) — Native Windows 125% (120 DPI) OS Scaling:** Local QA ran at 96 DPI with Tk scaling `~1.25`; native 120 DPI Light/Dark verification pending across `Dialogue + Dual`, Bottom Dock `Raw Text`, `All Script + Dual`, and `Options -> MeCab`.
- **PA-05a — Native Windows 125% DPI & `test_ntfs_symlink`:** Local QA ran at 96 DPI with Tk `~125%`; `tests.test_pa05a_live_tk::TestCacheTk::test_ntfs_symlink` skipped (`winerror=1314`).
- **Legacy Carry-Over Checks (S11 / v1.4.0):** Legacy Ribbon Cut, Legacy Paste Box (Dialogue & All Script), S11c `Ctrl+Z` Undo after XUAT import following Quick Edit, S11d `Q-08` Synopsis Undo/Redo, S11d `Q-11` DeepL Globe (incl. Box 0), Import from XUAT local smoke test, and `Q-04.1.2`/`Q-04.1.3` confirmation.
- *(Already recorded in primary Handover: GLOSS-01 native 125% OS DPI Light/Dark [merge blocker] and GLOSS-01 real UnityPy bundle save round-trip [`NEEDS-REPRO`, non-hard-gate].)*

## 3. Automated Test & Fixture Debt (`docs/project/TEST_DEBT.md`)
- **Section E.4 Pre-existing Live-Tk Test Debt (outside hosted headless CI):**
  1. `tests/test_pa02b_live_tk.py::test_04` — fails on outdated pre-PA-03 3-button assumption for `OptionsSettingsModal(category="mtl")`.
  2. `tests/test_v15_s01_stability_remediation.py::test_probe_2` — pre-existing PA-05a `use_xuat_cache=True` async pump interaction.
- **Missing Proprietary Fixture (`storydata_1001005.unity3d`):** Excludes `tests/test_misora_core.py` (2 skips) from hosted CI and underlies historical `tests/test_s8b2_memory_guards.py` failures/errors and ~35 fixture-gated skips.
- **Watch Items & Non-CI Local Gates (`E.1`, `E.2`, `TD-04`):** Historical `Tcl_AsyncDelete` cross-test teardown watch (`NEEDS-REPRO`); `tests/test_v15_s02_fonts_ruler_metrics.py` font-metric fragility; local-only verification required for real `AtleCont.dll`, real Sugoi, local `mecab.exe`/dictionaries, live Tk/DPI, and live game client.

## 4. Parked Slices, Open Issues & Feature Backlog (`docs/project/FEATURES.md`, Issues #40 & #25)
- **Parked under Feature Freeze (Issue #40 OPEN):**
  - `PA-05b2`: Optional Custom Offline CLI / arbitrary `.exe` runner.
  - `PA-05c` (`T-11` / `T-13`): Tier-2 `BackUp Translation` sidecar persistence & `Restore Original Source` (`docs/specs/TIER2_BACKUP_CONTRACT.md`); gated on explicit GO + live `PA-04` client QA.
  - `PA-06` (`T-17`, `T-18`, `T-19`): 4-scope Find & Replace & Select All Box 0 default.
  - `Q-18`: Game-style Dialogue Preview Ruby.
  - *(Already recorded in primary Handover: `GLOSS-02` and `T-12`.)*
- **Unscheduled Backlog Proposals (`FEATURES.md`):** `T-08`, `T-05`, `T-22`, `T-21`, `T-20`, `T-06`, `T-06b`, `T-09`, `T-10`, `T-07`, and deferred `T-14` (GitHub Actions release `.zip`/`.exe` pipeline).
- **Open Product Direction Discussion:** Issue #25 (end-to-end game localization CAT workstation).

## 5. Deferred Contracts, Dead-Code Gate & Residual Risks (`DEFERRALS.md`, `ROADMAP.md`, `DECISIONS.md`)
- **`DEF-01..DEF-09`:** `DEF-01` `" "` binary empty-arg sentinel; `DEF-02` real-bundle cmd_id 35/32 verification (blocked by `storydata_1001005.unity3d`); `DEF-03` multi-TextAsset target selector; `DEF-04` Box 0 Summary overflow; `DEF-06` `_is_speaker_pinned`; `DEF-05/07/08/09` unavailable definitions from missing `Phase_2.5_Canonical_Ledger_LOCKED.md`.
- **Wave 3 Dead-Code Verification-Only (`DEC-20`):** `MAP-050..056` and `STAB-EXTRA-03` — no deletion without separate Project Lead charter.
- **Watch Items (`ROADMAP.md`):** `F-GPT-07` (JP-key drift risk on stable-key locks prior to `T-11`); `MAP-046` (sub-720px monitor work-area floor vs `minsize`).
- **Residual Security Risk (`DEC-26`):** Empty `dic_dir` falling back to adjacent `bin\mecabrc` or `etc\mecabrc` is not hashed in `canonical_mecab_identity` (external modification residual risk).

## 6. PR #50 & Release Housekeeping
- **PR #50 Open Checklist:** `Final source/acceptance review` remains unchecked alongside native 125% OS DPI QA and separate owner merge GO.
- **Conditional Post-Merge `DOCS-12` Sync:** Upon any future PR #50 merge, synchronize `PROJECT_STATE.md`, `MILESTONES.md`, `ROADMAP.md`, `TEST_DEBT.md` (`TD-04` 36 -> 37 suites / 370 -> 392 tests), reconcile pre-CI wording in `FEATURES.md`/`TECHNICAL_SPEC.md`, re-verify/sync N-4 on `main`, and close Issue #49.
- **Public Release Gap (`DEC-01A`):** Internal code is `1.4.15.38`; public release remains `1.4.15` (`v1.5.0` cancelled; no release charter authorized).
