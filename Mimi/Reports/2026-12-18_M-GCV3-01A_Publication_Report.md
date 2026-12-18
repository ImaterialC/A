# M-GCV3-01A Publication Report

Date: 2026-12-18

## Result

The isolated glossary v3 snapshot loader slice was committed and pushed for Lead review. No merge was performed. The PR remains to be opened because the available GitHub CLI is not authenticated (`gh auth status` exited 1: not logged into any GitHub hosts).

## Repository and commit evidence

- Repository: `ImaterialC/Leave-it-to-Mimi`
- Base: `862433781d793977b01cd05eaff270302d01e366`
- Branch: `feat/m-gcv3-01a-loader`
- Commit: `c94d8b6bbfd4dbaf40d9eabaf54aaf9bc4e5e04e`
- Parent: `862433781d793977b01cd05eaff270302d01e366`
- Commit message: `Add isolated glossary v3 snapshot loader`
- Remote branch head matched the commit SHA after push.
- Committed diff contains exactly two added files; the working tree was clean after commit and push.

## Committed file hashes

| File | SHA-256 |
|---|---|
| `src/mimi/extract/glossary_v3.py` | `85179ee76f117c7e89c8e7ff379728514f36335ce325a8018b7fcbfb5378af2c` |
| `tests/test_glossary_v3_loader.py` | `002b83276eb52c4ffd0b372dbd5e5908e69b53dcf317c1cb6ff5087d7d0935c6` |

Working-file, staged-index blob, and committed blob SHA-256 values matched for both files. Staged and committed paths were exactly the two listed above.

## Pre-publication local verification evidence

These are the recorded checks from before publication, not fresh exact-head CI:

- `py -3.12 -m pytest -q` — exit 0; 105 passed in 8.45s.
- `py -3.12 -m ruff check src tests` — exit 0; all checks passed.
- The binary bytes for `docs/glossary/glossary.json` were retrieved from pinned upstream commit `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`; SHA-256 was `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.
- `load_glossary_v3(path)` accepted those pinned JSON bytes. Observed snapshot: schema version 3, contract revision 1, profile `v3-safe-external-1`, 348 entries, 27 voices, 2 unit overrides, and 12 non-playable unit mappings.

## Pull request

Target: `main`. The requested PR wording should reference coordination issue #5 as `Part of #5` or `Refs #5`; it must not use a closing keyword. No merge is authorized. At report publication time, PR creation was blocked because `gh auth status` reported no logged-in GitHub host. The pushed feature branch is available at:

`https://github.com/ImaterialC/Leave-it-to-Mimi/tree/feat/m-gcv3-01a-loader`