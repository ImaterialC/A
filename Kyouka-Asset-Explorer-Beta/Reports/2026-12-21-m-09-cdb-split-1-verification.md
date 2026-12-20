# M-09 CDB Split 1 verification

[Draft PR 181](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/181) contains the consolidated PR 10–11 extraction at `2c5c76799ab5d825031c2a8a8ddf62094732eea3`, based on `b113f347f3923e4ad11ada06758e5cdcb5f67942`. Version 1.0.126 was calculated from live main at 1.0.125.

## Scope

The frozen types and validator live in `src/cdb_anchor_specs.py` and the verbatim base tuple in `src/cdb_base_anchors.py`. The resolver retains compatibility exports, Option A and independent adapter assembly. The adapter patch seam remains intact. Both zero-Japanese scans cover the new modules. Added regression coverage for declaration identity and validation error stages. Updated the Master DB ledger and version headers.

## Verification

- Ordered snapshots matched all 20 fields before and after for 21 base, 39 default and 34 adapter specs. See the [implementation handoff](2026-12-21-m-09-cdb-split-1-handoff.md) for hashes.
- `python -B -m unittest tests.test_cdb_anchor_map tests.test_cdb_master_adapter` passed 55 tests with 2 skips before the additional compatibility test.
- `python -m unittest discover -s tests -v` passed 1005 tests with 27 skips, including the compatibility test.
- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` and UnityPy and GUI import checks passed.
- Ruff passed on both new modules. Scoped Ruff on existing files reported 17 findings, identical by rule and message to the base. No unrelated cleanup was performed.
- [Windows](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50668224502/job/156346108010) and [Ubuntu](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50668224502/job/156346107802) validation succeeded on the PR head above.

## Remaining

Real CDB behavior was not separately verified in this run. PR 181 remains a draft for review. No merge or post-merge CI verification has occurred. PR 12 and PR 13 remain separate.
