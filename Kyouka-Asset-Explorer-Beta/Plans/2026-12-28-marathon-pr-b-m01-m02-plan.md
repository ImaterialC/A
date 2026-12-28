# Kyouka Marathon Coordination Plan (Rev 2.4 — All 3 Coding Tracks Checkpointed, Final Chores Gate Ready)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` merged, `0` open PRs)
- **Active Marathon Worktree & Branch:** `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02` (branched from `origin/main` @ `73a9214d`; `D:\Kyouka-Asset-Explorer-Beta` and `D:\Kyouka-renamer-b` left untouched)
- **Target Release Version:** `1.0.153` (if `origin/main` remains `1.0.152` at push time)

---

## Live Marathon Progress — Coding Complete (3/3 Checkpoints)

| Track | Status | Tempered Blueprint (`ImaterialC/A`) | Local Checkpoint SHA & Handoff Report |
|---|---|---|---|
| **Track 1 of 3** — `Wishlist PR B` (`BundleRenamerDialog`) | **CHECKPOINTED (`py_compile` PASS)** | [`2026-12-28-bundle-renamer-pr-b-gui-plan.md`](./2026-12-28-bundle-renamer-pr-b-gui-plan.md) (**Rev 3.1**, `883ee511`) | `7a94846a` → [`Reports/2026-12-28-bundle-renamer-pr-b-implementation-report.md`](../Reports/2026-12-28-bundle-renamer-pr-b-implementation-report.md) (`316bb1be`) |
| **Track 2 of 3** — `M-01` (Master DB Browser & Character Map) | **CHECKPOINTED (`py_compile` PASS)** | [`2026-12-28-m-01-master-db-browser-plan.md`](./2026-12-28-m-01-master-db-browser-plan.md) (**Rev 3**, `3fcf5a81`) | `90cc31c2` → [`Reports/2026-12-28-m-01-implementation-report.md`](../Reports/2026-12-28-m-01-implementation-report.md) (`16db07ed`) |
| **Track 3 of 3** — `M-02` (Unit JSONL Export & Mimi Bridge) | **CHECKPOINTED (`py_compile` PASS)** | [`2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md`](./2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md) (**Rev 3**, `1ba7ea26`) | `51a615f3` → [`Reports/2026-12-28-m-02-implementation-report.md`](../Reports/2026-12-28-m-02-implementation-report.md) (`55feff55`) |
| **Final Gate** — Consolidated Testing & Autonomous Green Merge | **ACTIVE NOW** | Chores / Tester Agent on `D:\Kyouka-marathon` | `Reports/2026-12-28-marathon-verification-report.md` |

## Consolidated Post-Marathon Verification & Autonomous Release Scope
1. **Real-Program & Smoke First:** Run real native Windows Tk smoke (`980x680` @ `tk scaling 2.0`: `BundleRenamerDialog`, `Metadata -> Search` unclipped footer, `Metadata -> DB Browser`, `Ctrl+K` Quick Find, `Character Map`, `SQL Console`) + real CLI `--export-unit-jsonl` smoke before/alongside test authoring.
2. **Author 4 Focused Zero-Network, Zero-JP Test Suites:** `tests/test_bundle_renamer_dialog.py`, `tests/test_db_browser.py`, `tests/test_db_browser_tab.py`, `tests/test_unit_jsonl_export.py`.
3. **Update 4 Existing Guard/Lookup Suites:** `tests/test_preset_capabilities_and_ui.py`, `tests/test_metadata_tab.py`, `tests/test_gui_settings_and_presets.py`, `tests/test_completion_popup_and_tray.py`.
4. **Full Static & CI Parity Gate:** Ruff (`0` added), G-09 AST (`0`), `build_sqlite_file_uri` AST (`0`), zero-JP (`0`), `compileall`, UnityPy/GUI/assets imports, full `unittest discover` (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), `git diff --check`.
5. **Version & Doc Sync (`v1.0.153`):** `src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/ARCHITECTURE.md`, `docs/ledger/MASTER_DB.md`, `docs/ledger/DELTA_AND_GUI.md`.
6. **Autonomous Green Release:** Commit, push `feat/marathon-renamer-m01-m02`, open PR to `main`, wait for Windows + Ubuntu + publish CI ALL GREEN, squash-merge to `main`, and verify post-merge `main` CI (fallback to Lead only if local `gh` is unauthenticated).

## Parked / Excluded From Marathon
- `M-03` (field-test evaluation), `M-05` (awaiting original Union Burst GIF), `M-06` (`0004.cdb`), `M-07` (OCR), Issue `#96`.
