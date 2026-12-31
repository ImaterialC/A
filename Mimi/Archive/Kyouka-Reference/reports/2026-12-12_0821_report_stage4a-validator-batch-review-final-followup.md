# Stage 4A Final Follow-up Report

- Timestamp: 2026-12-12 08:21 Asia/Bangkok (2026-12-12 01:21 UTC)
- Agent/model: Codex, GPT-6
- Branch: `feat/stage4a-validator-batch-review`
- PR/Issue: Draft PR #12; Issue #11 remains open for Slice 4B
- Base SHA: `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- Exact head SHA: `5ce4039742008102b5c8d036ffd56de3af2e2249`
- CI: run `48911456128`, success; `Validate (ubuntu-latest)` and `Validate (windows-latest)` both passed on the exact head SHA
- Verification: repository hygiene passed; Ruff passed; full pytest passed (2 skipped)

## Changes in this follow-up

- Corrected Gate 5 magnitude handling so `allowed_jp_compounds` count as explicit tier matches while `excluded_jp_compounds` suppress tier and unknown-compound reporting. Added coverage for both behaviors and for omission of the required tier word.
- Added mixed `approve_seed_run` coverage for current and stale policy rows, flagged and already-approved rows, mandatory spot-check events, unknown seed-run Exit 2, and the zero-eligible no-op.
- Added Stage 4 `RECHECK_APPLY` coverage for strict target selection and immutable revision promotion, plus Class D drift, Class B/C collisions against drafted translations, mid-flight staleness, TL root fingerprint mismatch, and the empty external index guard.

## Verification details

- `python scripts/check_repo_hygiene.py` — passed.
- `python -m ruff check src tests scripts` — passed.
- `python -m pytest -q --basetemp=.pytest-final-surgical -p no:cacheprovider` — passed; 2 skipped.
- GitHub Actions run `48911456128` — completed successfully for both Ubuntu and Windows on `5ce4039742008102b5c8d036ffd56de3af2e2249`.
- PR #12 was verified open and Draft; Issue #11 was verified open.

The local repository contains pre-existing pytest temporary directories that Windows denied cleanup access to; they are untracked and were not included in the feature commit.
