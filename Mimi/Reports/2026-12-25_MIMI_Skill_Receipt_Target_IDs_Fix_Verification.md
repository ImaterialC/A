# Mimi skill receipt target IDs fix verification

## Result

PASS. The pinned fix passed the disposable live-run recovery smoke, focused regressions, Ruff, full pytest, portability checks, diff checks and protected-file hash comparison. The feature and merge were pushed to origin.

## Git

- Base and previous main: `e9dca395dce535cae34e07a9804be35444c14608`
- Verified fix: `35fcb542ff9365f550c735b79dc41e1b84b341ac`
- Regression commit and pushed feature head: `89d7ca40c4bb0f632f9ac24b0ba39b153af81ae6`
- Pushed main merge: `0934e22596c0cdb476ceb3ae00f3362c94bf59dd`
- Local checkout is clean on main. Remote heads were checked with `git ls-remote`.

## Disposable recovery

Copied the live database, operations pointer, skill state and dispatch directory into a Python `tempfile.TemporaryDirectory()`. The agent jobs directory was read in place. No live inputs were written.

- Run `20261225T142542Z_d8b306477ad4`, Hybrid PUBLISHED.
- `collector.inventory()` reported 531 packs and 177 receipts without error. The target `skills_units_p01_g0002_ef493389714b` passed receipt verification.
- `health.inspect_dispatch_health(check_github=False)` returned healthy with no global receipt issues for the target.
- `auto_flow._active_dispatch_summary()` returned successfully with 177 of 531 packs received.

## Regression and gates

Added `tests/test_skill_receipt_target_ids.py` with 10 cases covering legacy unsorted receipts through collection, sorted new targets with presentation order preserved, distinct receipt errors, cross-lane digest parity and corrupted-receipt menu and close resilience.

- AST check of `src/mimi/ops/protocol.py` found zero `mimi.*` imports. `config/default_config.json` passed the portability check.
- `py -3.12 -m ruff check --no-cache tests src/mimi/skill/workflow.py src/mimi/ops/collector.py src/mimi/ops/health.py src/mimi/ops/protocol.py src/mimi/ops/auto_flow.py src/mimi/ops/wizard.py` passed with 0 findings.
- `py -3.12 -m pytest -q --tb=short` passed all 251 tests.
- `git diff --check` passed.
- Environment used `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS="-p no:cacheprovider"`.

During focused test development, a fixture passed a Boolean to the close option where a run ID was required. Correcting the fixture and import ordering resolved the initial focused failure and Ruff finding. No production files were changed during verification.

## Protected SHA-256

Before and after values matched for all four explicitly hashed files.

| File | SHA-256 |
| --- | --- |
| `data/mimi.db` | `591A7FA0B4A899F6DAB0DBB64B7936050AB69219298D0E96A7A9DF744922044F` |
| `data/.mimi.db.ops.json` | `A895A19127CC81DE8F45F14B456BF0BB8FC044CC6BF89E92D03495ACC7B83281` |
| `data/skill_effects/state.json` | `802EEC81862A6D2320221B96E9C42D7D41E698FD8263B2B4A865831151011B` |
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `DE49CFE1D653523E60823024D3144C3F51925CC0258A42734B86AAD13BE5310D` |

The job directory was kept read-only. The retained pre-run hash baseline covered 428 of 4,639 files, and all 428 matched afterward. The remaining 4,211 files lack a retained pre-run hash comparison. The latest observed file modification time predates verification.
