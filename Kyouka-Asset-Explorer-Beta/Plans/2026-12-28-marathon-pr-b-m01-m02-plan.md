# Kyouka Marathon Coordination Plan (Rev 2.1 — All 3 Standalone Blueprints Tempered & Locked)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` merged, `0` open PRs)
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-marathon` on branch `feat/marathon-renamer-m01-m02` (branched once from `origin/main` @ `73a9214d`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched)

---

## Marathon Protocol (One Track Per Prompt, Deferred Testing)

1. **One Track Per Smart Agent Session (NO `/plan` Mode):** Each track has its own tempered, source-verified Lead blueprint below and is dispatched via its own separate prompt (one by one). Smart Agent never enters `/plan` mode, while remaining free to critique, fix real live-source gaps, and refine seams inline within that track's scope.
2. **Defer ALL Testing Until Track 3 Finishes:** During Tracks 1, 2, and 3, Smart Agent does **NOT** write or edit `tests/*`, does **NOT** run `unittest`/`pytest`, does **NOT** run Ruff/discovery, does **NOT** bump version/docs, and does **NOT** push/PR/merge. Each track ends cleanly with:
   - `py -3.12 -m py_compile` on that track's touched/new files
   - 1 clean local checkpoint commit on `feat/marathon-renamer-m01-m02` in `D:\Kyouka-marathon`
   - 1 concise track handoff report committed to `ImaterialC/A` (`main`)
3. **Single Consolidated Verification & Release Pass at the End:** Only after Track 3 completes its local checkpoint commit does **Chores / Tester Agent** enter `D:\Kyouka-marathon` to author all focused tests, update guard suites, run native Windows Tk & CLI smokes, verify Ruff / G-09 / zero-JP / full discovery, sync version & owning docs, push, open PR, wait for Windows + Ubuntu + publish CI ALL GREEN, and squash-merge to `main`.

---

## Tempered Standalone Blueprints (Execute Strictly One by One)

| Track | Scope | Tempered Authoritative Blueprint (`ImaterialC/A`) | Checkpoint Commit & Handoff Report |
|---|---|---|---|
| **Track 1 of 3** | `Wishlist 2026-12-22` PR B — `Options` Menu `BundleRenamerDialog` (`src/ui/bundle_renamer_dialog.py`, `src/gui.py`) | [`2026-12-28-bundle-renamer-pr-b-gui-plan.md`](./2026-12-28-bundle-renamer-pr-b-gui-plan.md) (**Rev 3.1**, `883ee511`) | `checkpoint(1/3): Wishlist PR B BundleRenamerDialog` → `Reports/2026-12-28-bundle-renamer-pr-b-implementation-report.md` |
| **Track 2 of 3** | `M-01` — Read-Only Master DB Browser & Character Map (`src/db_browser.py`, `src/ui/db_browser_tab.py`, `src/gui.py`) | [`2026-12-28-m-01-master-db-browser-plan.md`](./2026-12-28-m-01-master-db-browser-plan.md) (**Rev 2**, `581e3e2f`) | `checkpoint(2/3): M-01 read-only Master DB browser and Character Map` → `Reports/2026-12-28-m-01-implementation-report.md` |
| **Track 3 of 3** | `M-02` — Streaming Per-`Unit ID` JSONL Export & Mimi Handoff Bridge (`src/translation_export.py`, `src/master_db_translation.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/ui/metadata_footer.py`, `src/ui/metadata_tab.py`, `src/ui/db_browser_tab.py`, `src/gui.py`) | [`2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md`](./2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md) (**Rev 2**, `e103c963`) | `checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff` → `Reports/2026-12-28-m-02-implementation-report.md` |
| **Final Gate** | Consolidated Test Authoring, Native Tk & CLI Smoke, Ruff/G-09/Zero-JP, Full Discovery, Version/Doc Sync & Autonomous Green Merge | Chores / Tester Agent on `D:\Kyouka-marathon` | `Reports/2026-12-28-marathon-verification-report.md` |

## Parked / Excluded From Marathon
- `M-03` (field-test evaluation), `M-05` (awaiting original Union Burst GIF), `M-06` (`0004.cdb`), `M-07` (OCR), Issue `#96`.
