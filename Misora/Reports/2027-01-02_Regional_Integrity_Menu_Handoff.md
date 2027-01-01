# Regional integrity and Auto Repair visibility

2027-01-02 · Misora-Editor main · local changes on 8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81 · no source commit or PR.

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

- `core/bundle_integrity.py` and `core/regional_integrity.py` separate verified GLOBAL_OK and REGIONAL_DIFFERENCE results from problems in `check_integrity` and `compare`. A matched empty field with nonempty JP text can establish MISSING_CONTENT. Unresolved alignments alone cannot. `Health.can_repair` centralizes eligibility for aligned container repairs.
- `core/voice_evidence.py` separates unavailable audio evidence from confirmed cue discrepancies. `core/translation_inspector.py` preserves diagnostics. `core/regional_merge.py` adds read-only `compare_with_jp` with current input checks. Draft review still requires MISORA_MERGE_PREVIEW=1 and installation remains disabled.
- `core/story_launcher.py`, `ui/dialogs/bundle_audit_common.py` and `ui/dialogs/bundle_integrity_dialog.py` show Auto Repair counts and disabled reasons. CLI groups, paging and search and desktop filters expose regional and audio details separately. Desktop repair acts on one selected eligible file. `tools/release/build_exe.py` includes the pinned Global catalog.

## Test Focus

- Replay 6029204 against TruthVersion 10072000 on disposable copies. For the reported exact Global input with 22 vs 23 PRINT and no independent findings, expect REGIONAL_DIFFERENCE plus separate AUDIO_UNVERIFIED. Check matching Global, aligned blank, missing JP, genuine absent cues, duplicates, local edits, health and parse failures. The unsupported CueName decoder remains unchanged.
- Verify informational-only exit status, navigation, search, desktop selection, cancellation, stale files and external read-only mode. Check zero and positive repair counts, confirmation, rollback and protection in batches. Verify opt-in review and frozen catalog lookup.

## Remaining Chores

Windows x64 CPython 3.12.10. One syntax check passed for all nine paths using `py -3.12 -B -W error::SyntaxWarning -X utf8 -` and in-memory `compile(Path(p).read_bytes(), p, 'exec')`. No runtime tests, scans or builds ran. Pass, skip, failure and error counts remain unverified.

Pending focused regression tests, tier checks, desktop QA, build smoke, lint, source docs, symbol index generation and check, and source delivery. Roll back by removing only this task's local hunks in the nine paths above. No installed bundles changed.
