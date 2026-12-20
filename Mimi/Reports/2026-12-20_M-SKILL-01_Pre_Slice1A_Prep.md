# M-SKILL-01 Pre-Slice 1A preparation

## Clean source baseline

- Mimi main: `bfb2f7110eef8c5c7faec05551d867419d9bfd46` (pushed and remote head confirmed).
- Parent: `004b2b9ac58d97631e0f8af2c5ca6a8ade0c813d`.
- Untracked `Leave-it-to-Mimi.zip`, `TO DO LIST.txt` and `update_docs.py` from Git only. All three remain on disk with unchanged SHA-256 hashes. No source or test edits were made.
- `py -3.12 -m ruff check --no-cache src tests` passed.
- `py -3.12 -m pytest -q` passed with 291 tests. The initial run had 5 failures and 286 passes with CP932 subprocess decoding errors. The successful run used `PYTHONUTF8=1`. Both runs used `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS=-p no:cacheprovider`, with `RUFF_NO_CACHE` unset.

## Derived database provenance

- Kyouka main: `56c68403ce894434a5a9406745e7c7900ca870e7`, version `1.0.124`. Source checkout remained clean. No Kyouka push was made.
- Cached input: `cdb_cache/a/masterdata_master_0003.cdb`, truth version `10071810`, 30,387,860 bytes.
- Input SHA-256: `cbdde085fc62128fa3e12192463e33b26be936ce9125a7c93d7149131d3ef019`.
- Before DB SHA-256: `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`.
- After DB SHA-256: `19d7c6d4499610cb846cdf1de142fd32148706ae1ab8aabfe7230b6ca7c66b90`.
- Adapter contract SHA-256: `4104ad832ce424604a163aa2e003e0ec51e158e80f94341cf86310ab16b244dc`.
- Built with `build_derived_master_db`, `skip_signature=True`, and the pinned input size and SHA-256. Provenance records `skipped_by_config` for RSA, `authenticated` for AES-GCM and `partial` for decryption outcome. Installed the validated DB and updated its provenance and local metadata sidecars.

## Read-only verification

| Table | Verified columns | Additions |
| --- | --- | --- |
| `skill_data` | `action_1..20`, `depend_action_1..20` | 33 |
| `skill_action` | `action_value_1..7` | 4 |
| `unit_skill_data` | `main_skill_5..10`, `main_skill_evolution_2`, `sp_skill_3`, `sp_skill_revolution_1` | 9 |

All 46 additions were present relative to the previous DB. Provenance records `unavailable_columns: []` for the three skill tables and 13 `all_zero` unmapped unit columns per twin. Read-only SQLite `quick_check` returned `ok`. No `-wal`, `-shm` or `-journal` files were present beside the installed DB.

## Handoff

- Changes: Git index cleanup in Mimi and local Kyouka derived DB rebuild.
- Test Focus: Skill slot ordering, value bindings and unit skill mappings for Slice 1A.
- Remaining Chores: Slice 1A implementation and its tests remain unverified.
