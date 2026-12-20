# M-09 CDB Split 1 · PRs 10 and 11

[HANDOFF: READY FOR TESTING & CHORES]

The working changes are uncommitted on `codex/m09-cdb-split-1` in `D:\Temp\kyouka-m09-cdb-split-1`. The original checkout remains on the concurrent Quick Guide branch. [Base b113f347](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/b113f347f3923e4ad11ada06758e5cdcb5f67942) was live main at v1.0.125. [Windows](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50663784410/job/156332235003) and [Ubuntu](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50663784410/job/156332234752) passed on that base only. No open PRs at preflight.

## Changes

- `src/cdb_anchor_specs.py` owns the three frozen dataclasses and unchanged `_validate_unique_anchor_specs`, including optional-column validation and the original `CdbError(stage, ...)` calls. `src/cdb_base_anchors.py` owns the verbatim 21-spec tuple.
- `src/cdb_anchor_map.py` imports the original names directly and retains its public exports, version usage, digest helpers, Option A, default assembly and independent adapter builder. The adapter still starts with the base tuple. The skill declarations and adapter patch point are untouched.
- Both `tests/test_cdb_anchor_map.py` and `tests/test_cdb_master_adapter.py` now scan both new files for raw Japanese characters.

### Ordered snapshots

Separate Python 3.12 processes captured every field in declaration order, including nested digest pairs, tuple keys, ordered mapping entries and all 20 table fields. Before and after JSON bytes matched for each registry. The adapter module referenced the same registry object as the resolver in both captures.

| Registry | Count | SHA-256 before and after |
| --- | ---: | --- |
| Base | 21 | `84b512888abac0199e2a8802f6baf5c4c9d05c877e67c228916ce859af2bc361` |
| Default | 39 | `4d67972eec077958804eeb4ad70d49a216cada584ee48110d484ad8d3649933b` |
| Master adapter | 34 | `d2bf6ac89b1b5355c862f586f6df9183fc1b9360939b374bef675b61b9388b67` |

Local snapshot directory is `%TEMP%\kyouka-m09-split1-c38fd3b2d9c1486683ca3ba344dcaec0`.

## Test Focus

Check import identity and constructor defaults, duplicate names and invalid optional columns with caller-selected error stages, composite keys, PR #179 optional columns and twins, adapter patching, and both source scans. Exercise resolution and export independently of snapshot equality.

## Remaining Chores

At the requested model switch, focused and full suites, live-file behavior, lint, compile checks and change-specific CI remain unverified. Complete regression coverage, documentation and release chores before promotion. Recheck live main and concurrent work before assigning one patch across `src/__init__.py`, README and LEDGER. The current candidate is v1.0.126 if main stays at v1.0.125. No version reserved, source commit, source push or PR yet.
