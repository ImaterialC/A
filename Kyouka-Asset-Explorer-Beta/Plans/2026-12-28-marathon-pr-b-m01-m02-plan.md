# Kyouka Marathon Coordination Plan (Rev 2.3 — Tracks 1 & 2 Checkpointed, Track 3 Final Coding Ready)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` merged, `0` open PRs)
- **Active Marathon Worktree & Branch:** `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02` (branched from `origin/main` @ `73a9214d`; `D:\Kyouka-Asset-Explorer-Beta` and `D:\Kyouka-renamer-b` left untouched)

---

## Marathon Protocol (One Track Per Prompt, Deferred Testing)

1. **One Track Per Smart Agent Session (NO `/plan` Mode):** Each track has its own tempered, source-verified Lead blueprint below and is dispatched one by one. Smart Agent never enters `/plan` mode, while remaining free to critique, fix real live-source gaps, and refine seams inline within that track's scope.
2. **Defer ALL Testing Until Track 3 Finishes:** During Tracks 1–3, Smart Agent does **NOT** write or edit `tests/*`, does **NOT** run `unittest`/`pytest`/Ruff/discovery, does **NOT** bump version/docs, and does **NOT** push/PR/merge. Each track ends cleanly with `py_compile`, 1 local checkpoint commit, and 1 concise handoff report in `ImaterialC/A`.
3. **Single Consolidated Verification & Release Pass at the End:** Immediately after Track 3 finishes `checkpoint(3/3)`, **Chores / Tester Agent** enters `D:\Kyouka-marathon` to author all focused tests, update guard suites (including `test_completion_popup_and_tray.py` lines 504–518 spotted in Track 1 `316bb1be` and `test_preset_capabilities_and_ui.py` export-menu counts for Track 3), run native Windows Tk & CLI smokes, verify Ruff / G-09 / `build_sqlite_file_uri` AST / zero-JP / full discovery, sync version & owning docs, push, open PR, wait for Windows + Ubuntu + publish CI ALL GREEN, and squash-merge to `main`.

---

## Live Marathon Progress & Tempered Blueprints

| Track | Status | Tempered Blueprint (`ImaterialC/A`) | Local Checkpoint SHA & Handoff Report |
|---|---|---|---|
| **Track 1 of 3** — `Wishlist PR B` (`BundleRenamerDialog`) | **CHECKPOINTED (`py_compile` PASS)** | [`2026-12-28-bundle-renamer-pr-b-gui-plan.md`](./2026-12-28-bundle-renamer-pr-b-gui-plan.md) (**Rev 3.1**, `883ee511`) | `7a94846a` → [`Reports/2026-12-28-bundle-renamer-pr-b-implementation-report.md`](../Reports/2026-12-28-bundle-renamer-pr-b-implementation-report.md) (`316bb1be`) |
| **Track 2 of 3** — `M-01` (Master DB Browser & Character Map) | **CHECKPOINTED (`py_compile` PASS)** | [`2026-12-28-m-01-master-db-browser-plan.md`](./2026-12-28-m-01-master-db-browser-plan.md) (**Rev 3**, `3fcf5a81`) | `90cc31c2` → [`Reports/2026-12-28-m-01-implementation-report.md`](../Reports/2026-12-28-m-01-implementation-report.md) (`16db07ed`) |
| **Track 3 of 3** — `M-02` (Unit JSONL Export & Mimi Bridge) | **READY NOW (FINAL CODING TRACK)** | [`2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md`](./2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md) (**Rev 3**, `1ba7ea26`) | `checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff` → `Reports/2026-12-28-m-02-implementation-report.md` |
| **Final Gate** — Consolidated Testing & Autonomous Green Merge | **NEXT AFTER TRACK 3** | Chores / Tester Agent on `D:\Kyouka-marathon` | `Reports/2026-12-28-marathon-verification-report.md` |

## Parked / Excluded From Marathon
- `M-03` (field-test evaluation), `M-05` (awaiting original Union Burst GIF), `M-06` (`0004.cdb`), `M-07` (OCR), Issue `#96`.
