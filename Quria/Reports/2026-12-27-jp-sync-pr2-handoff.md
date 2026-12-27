# Quria JP sync PR 2 handoff

Branch `feat/jp-sync` in `D:\Quria-jp-sync-pr2` starts at `eaf5c82d3adafba34ceb5fc5607345adceabe09a` (v0.1.8). Implementation is uncommitted. Include the new untracked module when staging. [Approved plan](../Plans/2026-12-26-kyouka-jp-sync.md) and [Kyouka contract](../Comms/2026-12-27_Lead_Kyouka_Erratum_And_Unified_v1_0_148_Contract.md).

## Changes

- `src/quria/cli/main.py` adds `quria jp sync [--config PATH] [--json] [--repair PNG ...]`. Repeat the flag per existing PNG. Sync also fills ordinary gaps. Exit 0 for completed work, 1 for partial/error, 130 for cancellation. Check coverage and unresolved names separately.
- `src/quria/core/jp_sync.py` adds `sync_jp()`. Preflight requires a shared canonical JP root, compatible read-only settings and a confirmed online DB check. Reprobe after replacement, select gaps from the active version, validate per-bundle results, retry eligible conversion failures once and rescan. Only confirmed corrupt targets use clean sibling extraction and atomic replacement. Standalone folders with existing PNGs need canonical layout before sync.
- `src/quria/core/database.py` ties shared leases to Name and Serif connection close. Exclusive replacement fails fast while readers are active. Locks coordinate Quria processes sharing the same temp directory. Keep independent Kyouka writers idle.
- `src/quria/core/kyouka.py` adds update and exact list extraction, settings fallback and sanitized CLI errors. `src/quria/core/jp_check.py` shares inventory mapping, version and target validation. Sync treats ambiguous DB warnings as unverified. Existing `save_config()` uses `QuriaConfig.to_dict()` and `asdict()` including launcher settings by inspection.

## Test Focus and Remaining Verification

Python 3.12 AST parsing passed once across all five modules. Runtime, tests, lint and CI await verification.

1. [ ] Use disposable Windows copies of Kyouka v1.0.148, config, DB and JP root. Verify all resolved write destinations before invoking sync. Exclude live game, deployed translations and shared databases. Compare real inventory with the selected list. Remove one Serif variant in the copy, verify one extraction, then zero work. Exercise an older DB and verify replacement, recheck and fresh inventory including new units. Avoid bulk downloads.
2. [ ] Exercise Name and Serif readers in separate processes, replacement exclusion both directions, concurrent sync rejection and lock release on failure. Confirm DB is reprobed on failed update. Test same-version repair, locked PNG, healthy PNG, corrupt replacement and destination changed during extraction. Compare sibling, draft, QC, EN and config hashes.
3. [ ] Add lean offline regression tests for config round-trip, old CLI, wrong target/provider, pin, incompatible PNG settings, ambiguous or offline version, empty/partial inventory, list bounds, duplicate or missing reports, wrong paths and settings, policy skips, retry, connection loss, cancellation, malformed JSON and sanitized errors. Inspect both CLI formats and exit codes. Verify partial direct writes on interruption and subsequent resume. Presence scans alone cannot certify a pre-existing PNG.
4. [ ] Run targeted tests, repo verification including offscreen GUI, scoped lint, CLI documentation and hosted checks. Record commands, SHAs, counts, skips and failures.

## Tester and Chores Agent prompt

Continue in the worktree above. Preserve the implementation and unrelated local changes. Follow AGENTS.md and complete the checklist in order. Keep verification outside the live game. Report every unexpected error with command, evidence, impact and final disposition, including transient failures. Expected negative-test outcomes count as passes when assertions hold.

If a real error occurs or mandatory verification is incomplete, stop publication of source changes at the current stage, retain evidence and report the blocker. With clean results, commit the implementation, tests and scoped chores, push the branch and open PR 2 against main. Check required CI on the actual PR head. Merge only after clean verification and satisfied branch rules. Verify main and the automated patch bump. Preserve version.py and the bump ledger for automation.

Clean only disposable artifacts created for this job. Remove the feature worktree and branch after confirmed merge and a clean worktree check. Publish one verification report under ImaterialC/A Quria/Reports with all errors, PR and merge evidence, CI, version and cleanup results. Return both URLs.

## NTFS repair follow-up

- **Changes** — In `src/quria/core/jp_sync.py`, retained the tester's `_stat_signature()` fix for both explicit repair and corrupt new output. Reading the PNG advanced `st_atime`, causing the original full-stat comparison to reject the same file. The typed signature uses mode, inode, device, size, mtime_ns and ctime_ns. `_extract()` now checks again after decoding the destination immediately before replacement.
- **Test Focus** — The tester reported exit 1 before the fix and exit 0 with a valid repaired PNG after excluding access time on disposable Windows data. Repeat on the final revision. Simulate atime-only changes on both reads and real edits during extraction and final validation. Confirm edits survive, healthy files stay intact and access errors prevent replacement.
- **Remaining Chores** — Python 3.12 AST check passed. Resume disposable verification and add deterministic regression coverage for both repair paths. Record the original failure and retest outcome in the verification report. Keep live game outside scope.
