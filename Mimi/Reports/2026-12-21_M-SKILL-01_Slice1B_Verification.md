# M-SKILL-01 Slice 1B verification

## Result

Offline pilot passed on `feat/m-skill-01-slice1b`, based on `main@fd42204a1cd050272c248fc359a1a9f073b50d4f`. [Approved plan](https://github.com/ImaterialC/A/blob/7a8c3ee2/Mimi/Plans/2026-12-21_M-SKILL-01_Slice1B_Implementation_Plan.md).

## Checks

- `py -3.12 -m ruff check .` passed after binding the regex callback's match variable explicitly.
- `py -3.12 -m pytest` initially returned 331 passed and 5 failed. Windows subprocess readers used CP932 to decode UTF-8 output. With `PYTHONUTF8=1`, `py -3.12 -m pytest -q --tb=short` passed all 336 tests in 47.72 seconds.
- `py -3.12 -m mimi --json skill verify-refs` passed 12/12 references and the Akari checks.
- `py -3.12 -m mimi --json skill verify-pilot` and the same command with `--unit 113701` both passed. Each reported 16 generated skill cases, 15 rules, 369 match checks and zero holds. Both returned fingerprint `b1f01833ce60a173aed96215e578261c1aff774f86e92ec34ed82623263c2db0`.
- PowerShell 7.6.9 with .NET 10.0.14 ran the batch with a 250 ms regex timeout and 60 s process deadline. All 24 reference, 338 generated and 7 control checks passed. No additional cross-key pairs were shortlisted. The synthetic overlap control passed.
- The shared Akari group covered 22 owners. The four requested skills passed. The inventory for 1137013 has one M.ATK boost followed by three damage clauses, with four independent captures.

## Private evidence

The latest run wrote `data/skill_effects/pilot_review.json`, `pilot_rules.txt` and `pilot_verification.json`. The rules file readback hash matched the recorded hash.

- Rules SHA-256 `e07a4cfe613757be1aaa3d4206c2948a6331c9d375c2503f75dafe4fef4fa3ae`
- Review SHA-256 `a4578da17b75b23df128c8ff32dde1eb9723c18494f708f02b6f6752b4da2439`
- The pilot checked the pinned database identity and the four reference file hashes. Raw source text and rule lines remain local.

## Remaining work

The PC client trace for unit 102101 / skill 1021002 remains outstanding. Record client and plugin versions, tuple boundaries, whitespace, nested calls and the winning lookup before broader implementation or worker dispatch. The source changes remain local and uncommitted. Existing unrelated untracked files were preserved.
