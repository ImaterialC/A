# SUB-02 verification — passed

Branch `feat/sub-02-desktop-ui`, pushed HEAD `1aedc4c8378b1846071105f14c962e9d3bb514d0`.

- Commit 1 `f8dc9d34cc8484738792fe5f876b5c8f181ca383` — workspace, interchange, tests and canonical docs.
- Commit 2 `1aedc4c8378b1846071105f14c962e9d3bb514d0` — N-4 symbol index.

## Windows Python 3.12

- Structural locks: 66 passed.
- Live Tk disposable movie save/reopen preserved UTF-8 and float32 timings. Stale drop rejected after switching; normal app weakref teardown passed.
- Focused suites: 90 tests, 80 passed, 10 skipped. Final SUB-02 suite: 8 tests, 7 passed, 1 skipped (local CDN opt-in).
- Exact 42-suite CI before and after commits: 455 tests, 453 passed, 2 skipped, 0 failures/errors. Previously failing glossary save guard passed.
- BOM-safe compile, Rule 22, 85 glossary exports and N-4 generation/check passed. Tracked machine path scan returned zero hits. Recursive .pyc count zero and worktree clean.
- Live game-client playback under PrincessRedirector 2.0.0 remains pending. No PR opened.
