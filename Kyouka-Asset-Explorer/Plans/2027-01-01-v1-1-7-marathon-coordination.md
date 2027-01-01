# Kyouka Asset Explorer `v1.1.7` — 6-Track Audit Remediation Marathon Coordination

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Live Baseline Verified (`main`):** `703ec9b448d7c24353cbd3ee85d3b6e1cf4a8efd` (4 commits ahead of `v1.1.6` tag `81fcce33` due to 4 misrouted audit `.md` files committed directly to the app repo; cleaned up in Track 1).
- **Source Reference:** Master Dual-AI Audit Synthesis Rev 2 (`ImaterialC/A` @ `4eba8bb7`, `Kyouka-Asset-Explorer/Reviews/2027-01-01-master-dual-ai-audit-synthesis-v1-1-6.md`).
- **Execution Model:** **6-Track Continuous Marathon — Tests Deferred to Final Session.**
  - Shared isolated worktree & branch: `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon` rooted at `origin/main` (`703ec9b4`). Leave `D:\Kyouka-Asset-Explorer` untouched.
  - **Tracks 1–6 (Smart Agent — 1 track per session, NO `/plan` mode):** Implement production fixes strictly from each track's blueprint, critically challenge/improve weak seams inline, run syntax/compile check ONLY (`py -3.12 -m py_compile` on touched `.py` files + YAML/shell syntax check if applicable), commit ONE clean local checkpoint commit (`checkpoint(N/6): ...`), and hand off to `ImaterialC/A/Kyouka-Asset-Explorer/Reports/` without pushing or running test suites.
  - **Final Session (Chores / Tester Agent — Consolidated Verification & Green Release `v1.1.7`):** Restore ~17 high-signal headless test suites from `399f91a9` (`v1.1.3`), author lean regression tests for all 6 tracks, run native Windows Tk / `UnityPy` / multi-process / CP932 runtime verification, pass `ruff`, `compileall`, `run_tier --tier 2`, sync final version (`1.1.7`) & live docs (`IMPLEMENTATION_STATUS.md`, `ROADMAP.md`, `QUALITY_AND_REUSE.md`, `LEDGER.md`, `README.md`), push branch, and publish `v1.1.7` once ALL hosted CI (`Validate (windows-latest)`, `Validate (ubuntu-latest)`, `windows-exe`) pass.

## 6-Track Blueprint & Checkpoint Register

| Track | Scope & Audit Sources | Blueprint File (`ImaterialC/A/Kyouka-Asset-Explorer/Plans/`) | Status & Local Checkpoint |
| :--- | :--- | :--- | :--- |
| **1 / 6** | CI Safety Net (`run_tier.py`), Docs-vs-EXE Decoupling, Release/Discord/GDrive Hardening, Launchers, Py3.10 Fix & Stray Audit Cleanup (`S11` + `S09 R1`) | `2027-01-01-track1-ci-release-launchers-plan.md` (`516aa1c8`, Rev 2) | **DONE (`07978947`)** · Report `550b9bef` |
| **2 / 6** | CDB Single-Copy Resilience (`10072000`+), Reentrant Per-Path DB Locks, Adapter Isolation & Transactions, MDB Read-Only & Bounded Full-Extract Sort (`S01`) | `2027-01-01-track2-cdb-masterdb-plan.md` (`e097a01f`, Rev 3) | **DONE (`635000ac`)** · Report `ca918a6e` |
| **3 / 6** | Pipeline, Delta Generation Safety, Canonical Media Retry Paths, Config/Lock/Downloader Resilience & Media/Renamer Transactions (`S03` + `S05`) | `2027-01-01-track3-pipeline-delta-media-plan.md` (`336d0f9e`, Rev 3) | **DONE (`00e1ef52`)** · Report `f5243931` |
| **4 / 6** | M-01/M-02 DB Browser & JSONL Identity + Unity/Parser G-07, Pre-Read Bounds, Story Strictness & Cache/Layout Safety (`S02` + `S04`) | `2027-01-01-track4-db-browser-jsonl-unity-plan.md` | **Blueprint Rev 3 (Ultra-Surgical) — Ready to Run Now** |
| **5 / 6** | Search Precision, Presets Preservation & CLI Contracts (`S06` + `S07`) | `2027-01-01-track5-search-presets-cli-plan.md` | **Blueprint Ready (`b5a539f7`)** |
| **6 / 6** | GUI Lifecycle, Event Ordering, `_set_busy` Toplevel Registry & UI Hygiene (`S08` + `S09` + `S10` + GUI `S06`) | `2027-01-01-track6-gui-lifecycle-ui-plan.md` | **Blueprint Ready (`da457383`)** |

## Deferred Final-Session Headless Test Restoration Target (Chores Session Only)
To fix `S11-02` / `B1` without reintroducing brittle Tk widget-mock bloat, the Final Chores Session will selectively restore high-signal headless suites from git commit `399f91a9a124543bb528dc2e0d2d1fba88ea8479` (`v1.1.3`) and reconcile them against `v1.1.7` changes:
- **Core Pipeline & State (Tier 1/2):** `test_config_migration.py`, `test_process_control.py`, `test_download_reliability.py`, `test_dataminer_planners.py`, `test_download_handoff.py`, `test_local_bundle_reuse.py`, `test_delta_update.py`, `test_db_updater.py`, `test_preset_store.py`.
- **Parsers, CDB, Unity, Atlas & Exports (Tier 2):** `test_cdb_master_adapter.py`, `test_cdb_full_extract.py`, `test_asset_inventory.py`, `test_unity_text_export.py`, `test_atlas_utility.py`, `test_db_browser.py`, `test_unit_jsonl_export.py`, `test_metadata_catalog.py`.
- **Excluded (stay deleted):** all heavy Tkinter widget-mock / AST-policing suites (`test_explorer_tab.py`, `test_preset_capabilities_and_ui.py`, `test_gui_settings_and_presets.py`, `test_completion_popup_and_tray.py`, etc.).
