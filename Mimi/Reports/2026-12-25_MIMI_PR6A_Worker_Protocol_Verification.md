# Mimi PR 6A Worker Protocol Verification

**Date:** 2026-12-25
**Repository:** `ImaterialC/Leave-it-to-Mimi`
**Branch:** `feat/worker-protocol-v3-lean-p6a`
**Base / current HEAD:** `d3a794a39eac8b9bcbab96083187353d83dd0845`
**Status:** BLOCKED before full-suite, live-worker smoke, source commit, merge, and push.

## Preflight

`git status -sb` confirmed the requested feature branch. `config/default_config.json` is the sole pre-existing local config diff and remains untouched. The eleven requested implementation paths and new `tests/test_pr6a_worker_protocol.py` are present as uncommitted PR 6A work. No PR 6A source files were staged or committed.

## Gates run

- `ruff check src/mimi/glossary/auto_swap.py src/mimi/glossary/assignment.py src/mimi/ops/protocol.py src/mimi/ops/agent_job.py src/mimi/ops/manifest.py src/mimi/ops/collector.py src/mimi/ops/auto_flow.py src/mimi/cli.py src/mimi/skill/workflow.py src/mimi/skill/state.py src/mimi/skill/cli.py tests/test_pr6a_worker_protocol.py`: **PASS** — `All checks passed!`
- `$env:PYTHONUTF8='1'; py -3.12 -m pytest -q tests/test_pr6a_worker_protocol.py`: **1 failed, 5 passed** (six PR 6A test groups). The failure is a genuine production classifier defect below, so the prescribed mismatch rule stopped later gates.
- Full `py -3.12 -m pytest --ignore=tests/archive`: **NOT RUN**.
- Disposable live-worker smoke: **NOT RUN**.
- Hygiene, commit, merge to `main`, and push `origin/main`: **NOT RUN**.

## Blocking failure for Smart Agent

`tests/test_pr6a_worker_protocol.py::test_glossary_auto_swap_classifier_and_wire_projection` fails on the case-only sensitivity assertion for canonical English `YUUKI` and avoid `Yuuki`:

```text
Expected: [{'bad': 'Yuuki', 'case_sensitive': True}]
Actual:   [{'bad': 'Yuuki', 'case_sensitive': False}]
```

The failure comes from `src/mimi/glossary/auto_swap.py` in `compute_safe_swap_avoids()`. The function sets `case_sensitive = pat.flags == 0`. Python compiled regular expressions retain the default `re.UNICODE` flag even when case-sensitive, so testing for exactly zero incorrectly marks this case as insensitive. This violates the specified Glossary v4 case-only sensitivity behavior. The regression assertion is in `tests/test_pr6a_worker_protocol.py` under `case_only`.

The focused test output ended with:

```text
F.....                                                                   [100%]
1 failed, 5 passed in 2.02s
```

Please fix the case-sensitivity flag detection and rerun the full prescribed gates. Source work remains uncommitted on the feature branch pending that fix and all-green verification.
