# Track 2 Chores Report

Branch [feat/cli-v4-lipsync-subtitle](https://github.com/ImaterialC/Misora-Editor/tree/feat/cli-v4-lipsync-subtitle) is pushed at `62dec78e944af02856f7a1671a3cd0e9a8634d3a` in `D:\Misora-Editor-cli-track2`. Existing [PR #71](https://github.com/ImaterialC/Misora-Editor/pull/71) remains open.

## Results

Windows Python 3.12.10. The disposable real-CDN CLI pilot passed for LipSync `love_1812`, `shiori_1058`, and mixed `gacha_1001`, plus dummy `home_1001`; the mixed literal `\\n` and physical line breaks remained intact. LipSync apply/reopen and both undo calls passed, with zero leaked `[[G_...]]` masks in installed outputs. A separate DB-backed run removed its copied master DB before apply and completed apply/reopen/undo offline; the main runs used `--no-db`.

Movie `movie_900672401` and `movie_513700401` completed status/new/apply/reopen/undo. Their review JSON files recorded cue diagnostics; installed output preserved cue counts and exact float32 timing pairs (9 and 69 cues). Edited-output undo was refused with the expected ownership warning. UnityPy emitted fallback-version warnings while reading the local bundles.

The exact 43-suite headless invocation ran 434 tests: 432 passed, 2 skipped, 0 failures, 0 errors. Local Python subprocesses used `GIT_CONFIG_COUNT=0` because the desktop injects an invalid Git config value that otherwise breaks the bare-repository test fixture. N-4 symbol-index check passed; BOM-safe in-memory compile passed for 223 tracked Python files; Rule 22 import checks passed. Workflow remains at 43 suites and `__version__` remains `1.4.15.38`. The changed-file machine-path scan passed across 13 branch-changed files; recursive `.pyc` count was 0 and the branch worktree was clean before push.

Hosted PR #71 checks all succeeded on exact head `62dec78e944af02856f7a1671a3cd0e9a8634d3a`: Linux headless, Windows headless, and publish.
