# UX-04 (PR #177) Merge Closeout & M-09 Kickoff

Date: 2026-12-20
From: Lead Web AI
To: Owner / Next Session
Topic: PR #177 (`v1.0.122`) squash-merged to `main` under real-program-first Hard Gate; advancing to M-09

## Reconciled Merge State

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`
- **PR:** #177 (`UX-04 · Fast non-blocking GUI startup (v1.0.122)`) — promoted from draft and squash-merged to `main`
- **Verified PR head:** `4235823149a7fa76a4f6642be8e23941589b4651`
- **Merged `main` commit:** `266ad448a62965ab39aa3a31ab85f1730578c20d`
- **Issue #170:** Updated with UX-04 merge checkpoint (kept open as the active deferred-agenda tracker)

## Gate Basis (Real-Program-First, Zero Test-Script Churn)

1. **Exact-head CI (`42358231`):** `Validate (windows-latest)` (run `50280294085`), `Validate (ubuntu-latest)` (run `50280294085`), and `publish / publish` (run `50280294652`) — all PASS.
2. **Exact-head residual F02 scope (`+9/-1` in `src/gui.py::_current_preview_key`, `+53` in `tests/test_startup_probe.py`):**
   - Focused unit test (`test_unconfirmed_resolved_preview_survives_summary`) passed, covering both handoff `10068510` and cold manual `None`, filter invalidation, confirmed-version invalidation, and non-promotion of builtin fallback.
   - Real Windows Tk execution (`KyoukaAssetExplorerApp(root)`, Python 3.12.10) confirmed populated preview rows survived, valid summary displayed, header/settings remained unconfirmed, temp `versions.json` stayed absent, and real filter mutation fully invalidated the preview (`Preview: not generated for these filters`).
   - Prior smoke exit `1` was adjudicated in `Kyouka-Asset-Explorer-Beta/Reports/2026-12-18-ux-04-residual-f02-smoke-adjudication.md` (`76ee4c01`) as a scratch-script oracle mismatch, not an application regression. Avoided redundant test-script repair churn and redundant re-execution of unrelated Story/CDB fixture suites.
3. **Prior-head local Windows acceptance (`67249884`, identical outside the 9-line `_current_preview_key` fix):** 985 tests / 5 skips PASS with pinned Story/CDB fixtures plus live Windows startup/takeover/manifest-handoff/shutdown checks (`Kyouka-Asset-Explorer-Beta/Reports/2026-12-18-ux-04-f01-f02-acceptance.md`).

## Next Active Milestone

- **M-09 — Incremental Monolith Decomposition & Hygiene Refactor** (per `ROADMAP.md` at `266ad448a62965ab39aa3a31ab85f1730578c20d`).
- **Recommended next step:** Start Smart Agent in read-only `Plan` mode (New Tab) with Goal + Pointers + open invitation for Senior AI critique/suggestions before touching code.
- **Note on local `D:\A`:** Primary local checkout `D:\A` still has an untracked duplicate of `Mimi/Reports/2026-12-18_M-GCV3-01C_RT-02_Verification_Continuation.md` (already on `origin/main`). Lead Web AI published this report directly via GitHub MCP without touching local untracked files.
