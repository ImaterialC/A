# Wishlist 2026-12-22 PR A verification

**FAIL.** Both new offline modules fail the required stdlib-only import gate. Return to the Smart Agent for a production fix before continuing release verification.

## Preflight

- Worktree `D:\Kyouka-renamer-a` on `feat/canonical-bundle-renamer-and-reuse`. Local HEAD, tracking main, and live remote main agreed at `b675ad007ebdabd4d91d559647261c91936d10e9` (`1.0.151`).
- The worktree contained exactly the five tracked Smart Agent edits and the two untracked modules `src/bundle_renamer.py` and `src/local_bundle_reuse.py`. The forbidden-path diff was empty. No commands targeted the primary source checkout.
- Reviewed Rev 4 at `4af7b1dc` and the implementation handoff at `a57623b6`. The remote feature branch lookup returned no ref. Local `gh` has no authenticated host.

## Failing gate

Run once per module in a fresh Python 3.12 process from the isolated worktree. Replace MODULE with each module below.

```powershell
py -3.12 -c "import importlib, sys; importlib.import_module(sys.argv[1]); loaded = sorted(set(sys.modules) & {'tkinter','src.gui','UnityPy','PIL','pystray','requests'}); assert not loaded, (sys.argv[1], loaded)" MODULE
```

```text
AssertionError: ('src.bundle_renamer', ['requests'])
Exit 1
AssertionError: ('src.local_bundle_reuse', ['requests'])
Exit 1
```

Both imports initialize the `src` package first. Its eager Dataminer import loads the downloader and `requests`. A fresh process importing only `src` also showed `requests` in `sys.modules`, identifying the existing initializer as the cause of the new modules' contract failure. A production change to the import path is outside the authorized mechanical fixes.

## Release state

Regression test authoring and focused unittest suites were unrun. Unittest counts are unavailable. CLI and reuse smoke, Ruff, G-09 AST, zero-JP, final compile and import gates, full discovery, and final diff checks are unverified. The version and owning docs remain unchanged. No source commit, push, PR, or merge was performed. Source commit, PR head, merge SHA, hosted CI, and post-merge Riri teardown are therefore unavailable.
