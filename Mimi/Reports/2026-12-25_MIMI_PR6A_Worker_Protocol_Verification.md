# Mimi PR 6A Worker Protocol Verification

**Date:** 2026-12-25
**Repository:** `ImaterialC/Leave-it-to-Mimi`
**Branch verified:** `feat/worker-protocol-v3-lean-p6a`
**Base:** `d3a794a39eac8b9bcbab96083187353d83dd0845`
**Status:** PASS — verified, committed, merged to `main`, and pushed.

## Preflight and preservation

The feature branch was at the requested base. The pre-existing local diff in `config/default_config.json` was preserved and never staged. The PR 6A commit contains only the 11 requested `src/mimi/` files and `tests/test_pr6a_worker_protocol.py`. The live `data/mimi.db`, `data/skill_effects/state.json`, `out/xuat/`, `reports/`, `boss_desc.py`, `deterministic_rules.py`, and `C:\[Gacha]\PriconneRe-TL` were not modified. The skill audit used a temporary copy of `state.json`; worker artifacts and the clean-config full-suite worktree were disposable.

## Verification gates

### Scoped Ruff

Command:

```text
ruff check src/mimi/glossary/auto_swap.py src/mimi/glossary/assignment.py src/mimi/ops/protocol.py src/mimi/ops/agent_job.py src/mimi/ops/manifest.py src/mimi/ops/collector.py src/mimi/ops/auto_flow.py src/mimi/cli.py src/mimi/skill/workflow.py src/mimi/skill/state.py src/mimi/skill/cli.py tests/test_pr6a_worker_protocol.py
```

Output:

```text
All checks passed!
```

### Focused PR 6A tests

Command:

```text
$env:PYTHONUTF8='1'; py -3.12 -m pytest -q tests/test_pr6a_worker_protocol.py
```

Output:

```text
......                                                                   [100%]
6 passed in 1.97s
```

The six test groups cover glossary auto-swap safety and wire pruning; scoped mechanical normalization; block/JSON reply parsing and idempotency; token diagnostics and wire-size advisory; protected Agent files and bounded jobs; and skill-state audit/reset classification and idempotency. The `re.IGNORECASE` fix correctly marks the `YUUKI` versus `Yuuki` case-only avoid as case-sensitive.

### Full suite with clean config overlay

To avoid reading or changing the pre-existing dirty local config, the suite ran in a disposable detached worktree at the requested base. The 12 PR 6A files were copied into that worktree; its config remained `git show origin/main:config/default_config.json`. The exact test command inside the overlay was:

```text
py -3.12 -m pytest --ignore=tests/archive -q
```

Output:

```text
........................................................................ [ 39%]
........................................................................ [ 79%]
.....................................                                    [100%]
181 passed in 12.29s
```

The temporary worktree was removed after the run.

### Disposable live-worker smoke

Ran in `tempfile.TemporaryDirectory()` with a mixed ordinary and `skill_effects` assignment:

- Published `w01`; `AGENTS.md` was present and its digest matched the source digest.
- Ran `worker.py batch` and submitted each returned batch with `worker.py step _out.txt`. Both ordinary and skill batches completed; `_out.txt` auto-unlinked after each accepted submission.
- `agent_job.observe()` returned `saved=2`, `pending=0`, and `complete_packs=2`.
- Deleted only the disposable worker copy of `AGENTS.md`; `observe(..., reconcile_missing=True)` recreated it and its digest verified. Tampering remains fail-closed in the focused test.
- Copied `data/skill_effects/state.json` into the temporary directory and ran `py -3.12 -m mimi --config <temporary-clean-config> --json skill audit --reset-bad --state-path <temporary-state-copy>` twice. First run: `reset_count=140`, timestamped backup present. Second run: `reset_count=0`.

Smoke result:

```text
PUBLISH: mixed ordinary + skill job; w01/AGENTS.md digest verified
BATCH/STEP 1: ordinary, 1 slot(s), _out.txt auto-unlinked
BATCH/STEP 2: skill_effects, 1 slot(s), _out.txt auto-unlinked
OBSERVE: saved=2, pending=0, complete_packs=2
RECONCILE: missing AGENTS.md recreated and digest verified
SKILL AUDIT: first reset_count=140, backup verified; second reset_count=0
DISPOSABLE_SMOKE=PASS
```

## Git delivery

- Feature commit: `ae18d8fd7aded8ab1f8250f0d4782f83ea865742` (`test(mimi): verify PR 6A worker protocol`).
- `main` fast-forwarded from `d3a794a39eac8b9bcbab96083187353d83dd0845` to the feature commit; resulting main SHA: `ae18d8fd7aded8ab1f8250f0d4782f83ea865742`.
- `git push origin main` succeeded.
- Remote verification: `git ls-remote origin refs/heads/main` returned `ae18d8fd7aded8ab1f8250f0d4782f83ea865742`.
- After push, `git status -sb` showed `## main...origin/main` plus only the preserved `M config/default_config.json` local diff.
