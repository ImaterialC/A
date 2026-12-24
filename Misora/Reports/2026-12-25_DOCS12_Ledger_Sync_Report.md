# DOCS-12 Ledger Sync Report

## Delivery

- Source repository [Misora-Editor](https://github.com/ImaterialC/Misora-Editor), branch `docs/docs-12-post-pr72-ledger-sync`.
- Base `main@95d81e07892aa2f33c64138f2b0add8d39ce8201`. Pushed commit `ef3f434a3c5849e6e22344edb2c37d852d217cd9`.
- [PR #73](https://github.com/ImaterialC/Misora-Editor/pull/73) opened against main. Not merged.

## Scope

Updated `PROJECT_STATE.md` and `docs/project/{MILESTONES,ROADMAP,FEATURES,TEST_DEBT,MANUAL_QA}.md`. The ledgers cover the post-PR #47 merges through #72, native Glossary v4 and superseded decisions, CLI Track 2, active defects, manual gates and parked proposals. DEC-02 and DEC-24 separation is preserved.

`git diff --stat` showed six Markdown files, 92 insertions and 50 deletions. No Python, version, workflow, AGENTS or symbol-index changes were committed.

## Verification

- Windows / Python 3.12.10. `py -3.12 -B -W error::SyntaxWarning -m unittest -v` with the 43 module names from `.github/workflows/ci-headless.yml` ran 435 tests in 25.034 s. **433 PASS / 2 SKIP / 0 FAIL / 0 ERROR**, exit 0.
- `py -3.12 -B tools/generate_symbol_index.py --check` returned **CHECK FAIL**, exit 1. In-memory comparison showed only the indexed source revision differs, `4f647fe5` versus the squash-merge `95d81e07`. The generated index is outside this task's allowlist. Separate authorization is needed to regenerate it.
- [Post-merge hosted run #51518151549](https://github.com/ImaterialC/Misora-Editor/actions/runs/51518151549) failed N-4 on both platforms before Step D. The [PR #72 audited-head run #51517941817](https://github.com/ImaterialC/Misora-Editor/actions/runs/51517941817) succeeded with 43 suites. The [post-merge mirror](https://github.com/ImaterialC/Misora-Editor/actions/runs/51518152176) succeeded.
- `PROJECT_STATE.md` is 5,842 bytes, within the 15,360-byte DEC-02 limit. `AGENTS.md` is unchanged at 5,093 bytes. Internal version remains `1.4.15.38`.
- Bytecode inventory before and after was 105 pre-existing `.pyc` files. Zero new, changed or removed files. `git diff --check` passed.

## Limitations and rollback

N-4 remains unverified as passing for the pinned source. Native Windows 125% OS DPI and live client checks remain in MANUAL_QA. Revert source commit `ef3f434a` to roll back the documentation synchronization.

