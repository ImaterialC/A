# UX-04 F01/F02 acceptance blocker — 2026-12-18

## Scope and baseline

- Source repository: [Kyouka-Asset-Explorer-Beta](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta)
- Branch: `codex/ux-04-fast-startup`
- Expected and observed local/remote head before acceptance: `2fec578348a12bf4658dd8a88dce683c5117c8f6`
- PR: [#177](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/177), open and draft
- Working tree initially contained exactly the expected four modified files: `src/version_finder.py`, `src/gui.py`, `tests/test_version_finder.py`, and `tests/test_startup_probe.py`.
- `git diff --check`: passed with no output.
- Exact-head CI at `2fec578`: Windows, Ubuntu, and publish jobs completed successfully.

## Requested local test gate

Command: `python -m unittest discover -s tests`

Result: **failed**, exit code 1; 985 tests ran in 198.564 seconds, with 5 skipped and one failure. The failure is outside the four UX-04 files:

- Test: `test_nine_additional_story_prefix_samples_parse_without_modification`
- Sample: `0000011.unity3d`, resolved from `D:\Kyouka-Reference\sample\0000011.unity3d`
- Expected SHA-256: `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`
- Observed SHA-256: `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73`

The test stopped at its pinned-byte precondition before parsing this sample. No attempt was made to alter the sample or repair the unrelated acceptance test.

## GUI acceptance and publication status

Live Windows GUI acceptance was **not run** because the requested local test gate failed and the task directs stopping on novel failures. Warm/cold reveal and discovery timing, pinned version, offline fallback, manual detection, cancellation, cold foreground takeover, responsive shutdown, and manifest provenance/continuation therefore remain unverified in this run.

No source commit was created and nothing was pushed to `codex/ux-04-fast-startup`. PR #177 remains open and draft at the expected head. Re-run the full unittest gate after the external sample pin mismatch is adjudicated; if it passes, resume the requested live GUI acceptance before committing the four reviewed repair files.
