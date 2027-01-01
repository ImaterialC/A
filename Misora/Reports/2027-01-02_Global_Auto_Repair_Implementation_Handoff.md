# Global Auto Repair and selected Auto Story dispatch

2027-01-02 · [Revision 3](../Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md) · Implementation handoff

Misora-Editor main at `8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81` plus local work. The source changes remain uncommitted. Only this report is published. The working tree already contained nine modified files. Preserve earlier changes, especially in the three overlapping files marked below.

## Changes

- `core/repair_plan.py` assesses Global, installed and CDN JP evidence. `core/regional_merge.py` (overlap) supplies mapping and scratch validation. Incomplete episodes use JP structure and carry forward matched translations. Complete mixed episodes retain local structure. Uncertain addresses stay in review. Independent translation during a conflict requires matching ADV layouts and identical, uniquely voiced JP slots.
- `core/repair_state.py` handles preparation, revalidation, backup, installation, undo and the repair journal. `core/global_reference.py` follows backup receipts. `core/installed_bundles.py` retains the config path. `core/story_config.py` and `core/story_workflow.py` account for reservations and verified no-text evidence. Discarding Global and queueing the CDN episode are separate decisions. Removal without translation requires empty evidence across all three views.
- `core/repair_story.py` sends and collects one compatible selection. `core/story_packet.py`, `core/story_dispatch.py` and `core/story_worker.py` select unresolved JP occurrences and scope worker instructions. Agent output goes to `work_dir/RepairJobs/<run>`. ZIP results go beside it as `<run>.results.zip`. Hybrid creates local Agent and ZIP output. Web requires explicit publication. Oversized transport selections require fewer episodes or Agent.
- `core/repair_session.py`, `core/story_launcher.py` (overlap) and `ui/dialogs/bundle_audit_common.py` (overlap) expose the recap, JSON mapping preview and episode actions. Check Integrity opens `integrity_report.html` and links to `integrity_log.html` under the audit state's `IntegrityReports/<session>`. Refresh the page after actions. Use Pending Auto Story to send and Collect & Apply to install complete episodes.

## Test Focus

1. Exercise Revision 3 A/B/C/D as one Agent folder with four episodes, six boxes and six segments. Inspect the actual packet, worker views, order and returned addresses. Include English siblings, repeated text, protected breaks, movie and LipSync. Verify partial checkpoints, holds, conflicting replies and retries across restarts.
2. Verify JP insertion in the middle, preserved edits, ambiguous matches, audio, manual mapping and unchanged sources. Require a validated reopen and rescan. Test backup, interrupted writes, undo, active jobs and drift in local bytes, CDN, glossary or registry on disposable copies.
3. Test Japanese-only removal and deferred queueing separately from verified no-text removal, config persistence, invalidation and sync. Check both HTML files, escaped content, browser failure, cancellation and GUI/CLI parity. Verify transport limits and Web recovery in an authorized test environment.

## Remaining Chores

Windows x64 CPython 3.12.10. One syntax-only invocation of `python -B -W error::SyntaxWarning -X utf8 -` compiled the 14 files above in memory using `compile(path.read_bytes(), str(path), "exec")`. All 14 compiled. Imports, tests, lint, real bundle writes, runtime UI, worker and network paths are unverified. No installation or translation job was run. Run focused tests and repository gates, review packaging and symbol index, update source docs and version as appropriate, then review the source diff before delivery.

For source rollback, remove only this task's additions and hunks, retaining prior edits. For installed data, use the repair journal's Undo after confirming target and backup identity. If publication was interrupted, check remote status before redispatch. Stopping a local job cannot cancel work already sent.
