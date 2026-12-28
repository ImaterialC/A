# Kyouka Marathon Coordination Plan (Rev 2.2 — Live Track 1 Complete, Track 2 & 3 Ready)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` merged, `0` open PRs)
- **Active Marathon Worktree & Branch:** `D:\Kyouka-renamer-b` (branched from `origin/main` @ `73a9214d`; Track 1 implemented & uncommitted here → renamed to `feat/marathon-renamer-m01-m02` and checkpointed at start of Track 2; leave `D:\Kyouka-Asset-Explorer-Beta` untouched)

---

## Marathon Protocol (One Track Per Prompt, Deferred Testing)

1. **One Track Per Smart Agent Session (NO `/plan` Mode):** Each track has its own tempered, source-verified Lead blueprint below and is dispatched one by one. Smart Agent never enters `/plan` mode, while remaining free to critique, fix real live-source gaps, and refine seams inline within that track's scope.
2. **Defer ALL Testing Until Track 3 Finishes:** During Tracks 1–3, Smart Agent does **NOT** write or edit `tests/*`, does **NOT** run `unittest`/`pytest`/Ruff/discovery, does **NOT** bump version/docs, and does **NOT** push/PR/merge. Each track ends cleanly with `py_compile`, 1 local checkpoint commit, and 1 concise handoff report in `ImaterialC/A`.
3. **Single Consolidated Verification & Release Pass at the End:** Only after Track 3 finishes does **Chores / Tester Agent** enter `D:\Kyouka-renamer-b` to author all focused tests, update guard suites (including `test_completion_popup_and_tray.py` lines 504–518 spotted in Track 1 `316bb1be`!), run native Windows Tk & CLI smokes, verify Ruff / G-09 / zero-JP / full discovery, sync version & owning docs, push, open PR, wait for Windows + Ubuntu + publish CI ALL GREEN, and squash-merge to `main`.

---

## Live Marathon Progress & Tempered Blueprints

| Track | Status | Tempered Blueprint (`ImaterialC/A`) | Checkpoint & Handoff Report |
|---|---|---|---|
| **Track 1 of 3** — `Wishlist PR B` (`BundleRenamerDialog`) | **CODING DONE** (`py_compile` PASS, uncommitted in `D:\Kyouka-renamer-b`) | [`2026-12-28-bundle-renamer-pr-b-gui-plan.md`](./2026-12-28-bundle-renamer-pr-b-gui-plan.md) (**Rev 3.1**, `883ee511`) | [`Reports/2026-12-28-bundle-renamer-pr-b-implementation-report.md`](../Reports/2026-12-28-bundle-renamer-pr-b-implementation-report.md) (`316bb1be`) — checkpointed as `checkpoint(1/3)` at start of Track 2 |
| **Track 2 of 3** — `M-01` (Master DB Browser & Character Map) | **READY NEXT** | [`2026-12-28-m-01-master-db-browser-plan.md`](./2026-12-28-m-01-master-db-browser-plan.md) (**Rev 3**) | `checkpoint(2/3): M-01 read-only Master DB browser and Character Map` → `Reports/2026-12-28-m-01-implementation-report.md` |
| **Track 3 of 3** — `M-02` (Unit JSONL Export & Mimi Bridge) | **QUEUED** | [`2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md`](./2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md) (**Rev 2**, `e103c963`) | `checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff` → `Reports/2026-12-28-m-02-implementation-report.md` |
| **Final Gate** — Consolidated Testing & Autonomous Green Merge | **DEFERRED UNTIL TRACK 3** | Chores / Tester Agent on `D:\Kyouka-renamer-b` | `Reports/2026-12-28-marathon-verification-report.md` |

## Parked / Excluded From Marathon
- `M-03` (field-test evaluation), `M-05` (awaiting original Union Burst GIF), `M-06` (`0004.cdb`), `M-07` (OCR), Issue `#96`.
