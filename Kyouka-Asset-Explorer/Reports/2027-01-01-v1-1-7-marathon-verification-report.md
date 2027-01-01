# v1.1.7 marathon verification

**Verdict — BLOCKED / partial verification.** No source commit or push was made. The source remains at version 1.1.6. Full verification and the requested restoration are incomplete.

## Source state

- Local branch `fix/v1-1-7-audit-remediation-marathon`, HEAD `45a73c318e35039d9025123dd800d944eb9ab6c2`, two commits ahead of its remote.
- Remote branch `1f1174f8cbc8e56ed2a84a65910e8a0c3b0d1761` and remote main `703ec9b448d7c24353cbd3ee85d3b6e1cf4a8efd` were checked with `git ls-remote`.
- GitHub returned no push workflow runs or combined statuses for the local HEAD and no open PR matching the branch. No PR or merge was created.
- Local `src/__init__.py` now resolves exports lazily and caches them. Additional source changes are mechanical lint changes only. The separate main worktree was not modified.

## Restored and new tests

Restored from `399f91a9a124543bb528dc2e0d2d1fba88ea8479` with mechanical reconciliation

- `tests/test_atlas_utility.py`
- `tests/test_config_migration.py`
- `tests/test_delta_update.py`
- `tests/test_preset_store.py`
- `tests/test_process_control.py`

New modules

- `tests/test_marathon_public_api_cli.py` covers lazy exports, fresh-process imports and CLI arguments.
- `tests/test_marathon_data_contracts.py` covers tier discovery, media paths, per-field settings, instance caching, typed record keys and preset retention.

The remaining 12 curated suites were not restored. Some requested security-focused work could not be performed within the available scope.

## Verification results

- `py -3.12 -m unittest tests.test_marathon_data_contracts tests.test_marathon_public_api_cli tests.test_delta_update tests.test_process_control -q` passed 43 tests.
- A selected suite from the restored modules passed 34 tests, comprising 6 atlas, 12 config migration and 16 preset store tests. These are selections, not complete module runs. Total distinct tests passed across the two runs was 77.
- Both requested fresh-process G-09 and public API commands passed. Public API reported 1.1.6.
- UnityPy import, GUI import, and `compileall -q` passed. Compilation used a temporary bytecode directory that was removed.
- Real CLI subprocesses passed for `--app-version`, `--help`, `--resolve-alias chirps`, `--normalize-bundle-names <temp_dir> --json` and CP932-environment help.
- Native Windows Tk smoke passed for app build, busy re-entry and disposal, delta review at 1,000 and 1,001 targets with search and clamping, bundle renamer invalidation, metadata recovery, Quick Guide open/close and explorer tail breadcrumbs. Runtime settings and user presets were isolated for the smoke.
- `git diff --check` passed. Diff-only Japanese-character scan found 0 hits.
- Ruff checked 72 changed Python paths. The current total was 365 versus 387 on the same paths at `703ec9b4`. Comparing counts per file and rule still found 11 additional instances across PLW1510, S110, BLE001, B031, RUF022, SIM103, SIM102 and FURB167. F401, F821 and F841 were all zero. The zero-added-findings gate did not pass.
- Live document citation check found 31 missing paths out of 39 in `IMPLEMENTATION_STATUS.md` and 8 out of 16 in `docs/ledger/QUALITY_AND_REUSE.md`. No version or documentation sync was performed because the preceding gates remain incomplete.

## Unverified gates

The full Tier 2 and full unittest discovery gates were not run. The exact full-suite counts and a clean final tree therefore remain unverified. The requested conditional source commit and push were withheld. There is no pushed source HEAD for this task.

An initial selected-test harness could not use Windows multiprocessing from stdin, and two initial Tk smoke harness assertions/imports needed correction. The corrected selected tests and native smoke passed. No production failure was established by those harness errors.
