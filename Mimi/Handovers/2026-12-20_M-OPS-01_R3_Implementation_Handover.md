# M-OPS-01 R3 implementation handoff

[HANDOFF: READY FOR TESTING & CHORES]

The implementation is in the `D:\Leave-it-to-Mimi` main worktree at base `ed40c743db11d985208a7047c84bce8f3ed1e9c6`. Source changes are local and uncommitted. The pre-existing untracked files were preserved. The [approved R3 plan](../Plans/2026-12-20_M-OPS-01_Implementation_PlanR3.md) amends the [R2 implementation sequence](../Plans/2026-12-20_M-OPS-01_Implementation_PlanR2.md).

## Changes

1. **Shared contract.** `ops/manifest.py` verifies the bound generation, live linked targets and reconstructed splitter hashes. It freezes sanitized packets, assignments, rules and the standalone helper under one run. `ops/capacity.py` assigns complete packs in stable order. `workpack/splitter.py` shares the binding builder and enables v2 glossary-overflow checks for dispatch preparation.
2. **Collection, ZIP and Agent.** `ops/collector.py` reconciles receipts before checking outstanding bindings, stages complete packs privately and invokes the strict local importer. `workpack/importer.py` records each receipt in the same transaction as its linked translations and uses `promote_clean=False` for dispatch collection. Each receipt records original review outcomes, linked representative groups and the raw and canonical response digests. `ops/zip_bundle.py` verifies returns without extraction and archives originals after receipt reconciliation. `ops/agent_job.py` and `ops/protocol.py` provide the reusable Codex or Antigravity prompt, next-entry selection, atomic idempotent saves, holds, hold reopening and independent collection of complete packs.
3. **Operator flow.** `mimi.bat`, `cli.py`, configuration and `ops/wizard.py` expose D, P and C and keep the numbered launcher actions. The active dispatch reserves its inputs against legacy writes. The local dashboard shows checkpoint, delivery, receipt and current review counts. `dispatch --review` displays source, English, exact linked groups, validation details and hold reasons locally. Approval still uses the existing scoped approval command. Synthetic workspaces are guarded against legacy staging and export routes.
4. **Private GitHub board.** `ops/github.py` pins the enrolled board and the publication commit, records publication attempts before the ref update, and verifies merged PR diffs and exact landed blobs. The worker leaves the PR open for the maintainer to review and merge. A single correction PR per assignment uses `worker/<run>/<worker>-correction`, with only modified response paths. Collection rejects corrections to packs with committed receipts. The browser offers opt-in, read-only status refresh and keeps its token in the tab’s memory.

## Test Focus

- Start with synthetic v3 and v2 workspaces. Compare splitter bindings with the baseline. Verify strict preflight, privacy projection, capacity boundaries, CLI compatibility and pilot workspace isolation.
- Run two ZIP assignments and verify incremental collection, duplicate and conflicting returns, invalid archives, partial delivery and retry after commit. In all three modes, verify clean drafts, soft warnings and hard flags, then approve one exact ID and confirm progress refreshes without replay.
- Run the Agent prompt separately in Codex and Antigravity. Verify actual folder restrictions and helper access. Interrupt mid-pack, resume with the same prompt, repeat a lost save acknowledgement, hold an ambiguous entry and collect a different complete pack. Check during bilingual review for fluent mistranslations that pass structural checks.
- Mock board enrollment, publication races, timeout after ref update, merge provenance and correction acceptance or rejection before any live board pilot. Verify stale dashboard states, clipboard fallback and token disposal in a browser. Confirm partial polling cannot change local review or receipts.

## Remaining Chores

- **Verified.** Python 3.12 compiled 14 changed Python files and parsed `config/default_config.json` in one syntax check.
- **Unverified.** Tests, Ruff, Windows launcher and browser behavior, golden binding parity, both Agent client permission configurations and all three end-to-end pilots. No live worker-board writes or translation imports were performed.
- Add the phase 5 fixtures and operator guide in the separate verification and finishing pass. Keep `ops.pilot_verified_modes` empty until each mode passes its isolated pilot. Agent isolation depends on client permissions. Maintainer review and merge is the GitHub workflow used here.
- The dashboard shows the latest observation. Pilot metrics such as client-reported token use and time per accepted line still need to be captured during verification.
