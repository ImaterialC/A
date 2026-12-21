# LipSyncOthers Verification Report

**Date:** 2026-12-21  
**Worktree:** `D:\Kyouka-Asset-Explorer-Beta-lipsync`  
**Branch:** `feat/lipsyncothers-dialogue-export`  
**Final pushed HEAD:** `85ffeb5dcb0d76f6fc88125a6b8d6dbcb448519c`  
**Pinned base:** `origin/main` remained `9c82cffcb3c39dbbfc0400885097427b091a2636` (`v1.0.131`).

## Outcome

The feature branch was pushed to `origin/feat/lipsyncothers-dialogue-export` at `85ffeb5dcb0d76f6fc88125a6b8d6dbcb448519c`. The full discovery suite had exactly one failure, the accepted local external-sample hash mismatch described below. No production logic was changed. The branch worktree was clean after the push.

## Real sample checks

Using isolated copies of manifest-verified cached bundles from manifest `10071810`:

- `lipsync_love_1413`, one `gacha`, and one `home` bundle were converted with `enable_convert=True, convert_text=True`. SHA-256 for each copied raw bundle was unchanged after conversion and export.
- `lipsync_love_1413.lipsync.json` contained 11 records, in order, with voice IDs `141300101`, `141300201`, `141300301`, `141300302`, `141300303`, `141300401`, `141300501`, `141300601`, `141300701`, `141300702`, and `141300703`.
- The real CLI export (`--export-format all`) completed with 12 emitted rows across the three samples. LipSync rows carried `voice_id`, timing, enable state, and face metadata. `unity_jp_coverage.json` reported zero Japanese characters.
- Production preset resolution against the manifest returned 356 Bond Dialogue (`lipsync_love_`) targets, and 1 target when narrowed to `1413`.

## Automated checks

- Focused requested unittest command: **passed**, 130 tests.
- `py -3.12 -m compileall -q src tests`: **passed**.
- `git diff --check`: **passed**.
- Ruff on the modified Python test files found 4 existing findings in `tests/test_monobehaviour_extractors.py` and 11 in `tests/test_unity_text_export.py`; comparison against `origin/main` found **zero added findings**.
- Full unittest discovery: `py -3.12 -m unittest discover -s tests -q` ran 1,024 tests in 193.295 seconds; **1 failure, 6 skipped**. The only failure was `test_nine_additional_story_prefix_samples_parse_without_modification` (`sample='0000011.unity3d'`, in `RealStorySampleAcceptanceTests`).
- Exact mismatch: expected SHA-256 `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`; observed SHA-256 `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73`. Independently hashing `D:\Kyouka-Reference\sample\0000011.unity3d` returned the observed hash. This is the explicitly accepted local external-sample exception; `D:\Kyouka-Reference` was not modified.
- After identifying the sole accepted mismatch, `py -3.12 -m compileall -q src tests` and `git diff --check` passed. The pending test-only changes were committed as `85ffeb5dcb0d76f6fc88125a6b8d6dbcb448519c` and pushed. No source changes were made after the earlier focused test run.

## Changes and remaining work

The pushed branch includes LipSyncOthers extraction/export, UI and preset integration, ledger/README updates, synchronized version `1.0.132` in `src/__init__.py`, `README.md`, and `LEDGER.md`, extractor and export regression coverage, and removal of the path-dependent `tests/test_lipsync_integration_real.py` fixture. PR creation, exact-head hosted CI, and merge remain with the lead.

The isolated sample temporary directory was removed; cached source bundles were not modified. No live GUI preview was separately exercised.
