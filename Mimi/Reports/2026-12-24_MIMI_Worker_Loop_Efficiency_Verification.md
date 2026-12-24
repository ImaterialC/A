# Mimi Worker Loop Efficiency Verification

- Source repository: [ImaterialC/Leave-it-to-Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi)
- Branch: `fix/worker-loop-efficiency`
- Base: `origin/main` at `0de27ef04738080c22924a1f0a53756a9f253c3f`
- Verified and pushed head: `f39ad6711f5b63caa405d7c8b5360cafd180ef6b`

## Changes

- Successful `step <file>` removes eligible regular answer files inside the job root; stdin, protected paths, `in/`, `results/`, and outside paths are preserved.
- Stale batch diagnostics identify the supplied and active tokens and give the one-command batch recovery hint.
- Skill `act` wire data retains only slot and translator-facing duration, radius, range, and constant fields.
- Prompt and batch rules explain post-compaction recovery and silent batch transitions.
- Step JSON errors include line and column plus an escaped context snippet, sanitized for canonical glossary tokens. Skill placeholder mismatches report missing and unexpected indices; skill normalization repairs stray `$N` and `${N}` when `{N}` is expected.

## Verification

All commands ran from `D:\\Leave-it-to-Mimi` with `PYTHONUTF8=1` and `PYTHONDONTWRITEBYTECODE=1`; pytest also used `PYTEST_ADDOPTS="-p no:cacheprovider"`.

| Check | Result |
| --- | --- |
| Disposable real-worker smoke: `batch` → `step _out.json`, auto-delete, stale-token hint, malformed JSON diagnostic, compact skill act | PASS, exit 0 |
| `py -3.12 -m ruff check --no-cache src/mimi/ops/protocol.py src/mimi/ops/agent_job.py tests/test_worker_protocol_v2.py` | PASS, exit 0 |
| `py -3.12 -m pytest -q --tb=short --ignore=tests/archive` | PASS, exit 0; 106 passed |
| `git diff --check` | PASS, exit 0 |

Focused tests cover protected and outside-path cleanup safety, skill payload sizing at 14 entries, recovery guidance, token sanitization in JSON diagnostics, and placeholder repair. No checkpoint recovery behavior was changed.
