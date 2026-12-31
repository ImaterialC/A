# v1.6.9 Track 0 Windows Live Tk / UnityPy Verification

Date: 2027-01-01 (UTC)
Requested source: `main@6ec7f0ab5e1ea1d9d7e9cc518c96e659440fe4e6`, `v1.6.9`
Observed source: `fix/v169-ui-highlight-shortcuts-focus@630444bd9ebb10a0c8d114fefbc77846b16e949f`, `v1.6.9`
Environment: Windows, Python 3.12, Tk 8.6 (`win32`), UnityPy installed.

This is read-only verification evidence. No production file in `D:\Misora-Editor` was intentionally changed. Results below belong to the observed commit, not the requested `main` commit. The checkout identity mismatch prevents sign-off for the requested pinned target.

## (1) BUG

- **P1 — Wrong source identity for requested audit.** `git rev-parse HEAD` returned `630444bd9ebb10a0c8d114fefbc77846b16e949f`, branch `fix/v169-ui-highlight-shortcuts-focus`; requested HEAD is `6ec7f0ab5e1ea1d9d7e9cc518c96e659440fe4e6` on `main`. Both report `v1.6.9`; version agreement does not establish source identity.
- **P2 — `.pyc` hygiene failed.** Read-only Python walk of `D:\Misora-Editor`, excluding `.git` and virtualenv/node directories, counted **172 `.pyc` files**. `git ls-files '*.pyc'` counted 0 tracked files. Existing bytecode was left in place.
- **P2 — Symbol index check failed.** `py -3.12 -B tools/generate_symbol_index.py --check` exited 1: `CHECK FAIL: generated index differs: docs/architecture/MISORA_SYMBOL_INDEX.md`. No regeneration was performed.
- **P2 — Committed runtime data candidate.** `misora_artificial_boxes.json` is tracked at HEAD and contains schema-versioned artificial-box data, including a `source_path` under `C:\[Gacha]\PriconneRe-TL\src\RedirectedResources\storydata_1424001.unity3d`. This is committed state and may be intentional; flagging for classification, not asserting defect.
- **Headless Tier 1 — PASS on observed commit:** `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1`; 173 tests, 0 failures/errors/skips; exit 0.
- **Headless Tier 2 — PASS on observed commit:** same environment, `-m tests.run_tier --tier 2`; 623 tests, 6 skipped, 0 failures/errors; exit 0. Test output included normal fixture diagnostics and temporary story-job logs under `%TEMP%`.
- **Architecture guard — PASS:** `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -m tests.test_architecture_guard`; 4 tests, 0 failures/errors; exit 0.
- **Release tests — PASS:** `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_release`; 3 tests, 0 failures/errors; exit 0.
- An initial direct-file invocation (`... tests/run_tier.py` and direct `tests/test_*.py`) failed imports (`ModuleNotFoundError: tests` / `tools`). It was an invocation error and was replaced by the module invocations above; no suite result is inferred from it.
- **Live Tk interaction matrix — UNVERIFIED.** Tk initialized as 8.6/Win32, but the requested shortcuts, selection/highlight behavior, focus recovery, panel/modal behavior, and edit/undo assertions were not executed.
- **UnityPy requested bundle classes — PARTIAL / UNVERIFIED.** Found only `D:\A\Misora\sample\7023000.unity3d` in checked sample locations (`D:\A\Misora\sample`, `D:\Misora-Editor\sample`, `tests\fixtures`, `sample_data`, `assets`). It is 8,105 bytes and has a UnityFS header. Using `core.bundle_io.get_unitypy()` (configured fallback `6000.0.58f2`), load succeeded with 4 objects; in-memory `e.file.save()` produced 23,931 bytes and reloading those bytes produced 4 objects. UnityPy emitted fallback-version warnings for the source bundle and serialized file. The sample was not classified as ADV/Movie Subtitle/LipSync, and `core.bundle_integrity.check_integrity` / `revert_autowrap` were not run. No original bundle was written.

## (2) OVERENGINEERED / UNPRACTICAL (OVERENG)

- No confirmed overengineering finding from this verification. The 172 existing `.pyc` files are a hygiene failure; their ownership and cleanup were not investigated or changed.

## (3) OPINI / KRITIK / SARAN (OPINION)

- Rerun the requested manual matrix and three bundle-class probes only after checking out the exact requested commit. Keep results separated by commit identity.
- Identify whether `misora_artificial_boxes.json` is intended versioned user/runtime state. Its present contents point to a local game repository path, so a repository policy decision is needed before changing tracking.

## Raw command and result tally

- `git status --short --branch`: initially clean on `fix/v169-ui-highlight-shortcuts-focus...origin/fix/v169-ui-highlight-shortcuts-focus`; after the user supplied replacement `AGENTS.md` instructions, status showed ` M AGENTS.md`. Preserved; no checkout cleanup or discard performed.
- `git rev-parse HEAD`: `630444bd9ebb10a0c8d114fefbc77846b16e949f`.
- `rg --files` discovery found `misora_artificial_boxes.json`; `git ls-files --stage` confirmed tracked. Tracked `.pyc`: 0. Filesystem `.pyc`: 172.
- `py -3.12 -B tools/generate_symbol_index.py --check`: FAIL (index differs).
- Tier 1: 173 passed, 0 skipped, 0 failed, 0 errors.
- Tier 2: 617 passed, 6 skipped, 0 failed, 0 errors (623 total).
- Architecture guard: 4 passed, 0 skipped, 0 failed, 0 errors.
- Release: 3 passed, 0 skipped, 0 failed, 0 errors.
- Totals are non-additive because Tier 2 includes Tier 1 suites. Raw command counts: Tier 1 173 passed; Tier 2 617 passed + 6 skipped; architecture 4 passed; release 3 passed. All commands had 0 failed and 0 errors.
- Live Tk cases: 0 executed from requested matrix; all unverified.
- UnityPy: one local sample loaded and round-tripped in memory; 0 integrity-check runs, 0 autowrap-revert runs, 0 original-file writes.
- Misora repo changes made by this audit: 0. User-provided `AGENTS.md` status change preserved.
