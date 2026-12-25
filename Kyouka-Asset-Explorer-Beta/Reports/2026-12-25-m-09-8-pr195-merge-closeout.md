# Kyouka M-09.8 (`v1.0.140`) Merge Closeout — GUI Decomposition Track Complete

Date: 2026-12-25
From: Lead Web AI
To: Owner
Topic: PR #195 squash-merged (`main` @ `8483ee68`); M-09 GUI track (`M-09.1`–`M-09.8`) 100% complete; advancing to `M-09.9A` (`src/dataminer.py`)

## Merge Summary

- **Merged PR:** [#195](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/195) (`refactor/m-09-8-download-delta-ui` -> `main`)
- **Verified Exact PR Head:** `2ea61e67f7308abac6ee5327bb69bede6d38cfd5`
- **Merge Commit (`main`):** `8483ee68112a36f24abc4d7b301a3bc6cf303053` (`v1.0.140`, 0-line diff vs PR head)
- **Hosted CI Results:**
  - Pre-merge rerun (`run 51779457508`, attempt 2): `Validate (windows-latest)` PASS (`160087335544`), `Validate (ubuntu-latest)` PASS (`160087337666`).
  - Post-merge `main` @ `8483ee68` (4/4 PASS): `Validate (windows-latest)` (`160089566181`), `Validate (ubuntu-latest)` (`160089565718`), `publish / publish` (`160089567469`), and `Sync Uncompressed Files to Google Drive` (`160089566078`).
- **Scope Landed:**
  - Added flat `src/ui/download_tab.py` (`DownloadTab`, `apply_preset_tree_rows`), `src/ui/preview_tab.py` (`PreviewTab`, `clear_preview_tree`, `populate_preview_rows`), and `src/ui/delta_review_dialog.py` (`DeltaReviewDialog`, `format_delta_evidence`, `build_delta_review_row`).
  - Reduced `src/gui.py` by 570 net lines (`+168 / -738`) and completed the entire GUI decomposition track of `M-09` (`M-09.1`–`M-09.8`).
  - Synchronized `src/__init__.py`, `README.md`, `LEDGER.md` (including M-09.7 anchor fix), and `docs/ledger/DELTA_AND_GUI.md` to `v1.0.140`.
- **Workspace Hygiene:** Local `main` fast-forwarded to `8483ee68`, M-09.6/7/8 local branches & worktree cleaned, and orphan remote `pr195-ai-slices` deleted (`origin` holds only `main` and `ai-slices`).
- **Separate Follow-Up Defect Recorded (Out of M-09 Scope):**
  - Pre-existing intermittent Windows extended-path SQLite URI bug (`\\?\` / `//%3F/`) in `src/db_updater.py` (L569–570) and audit of similar SQLite URI helpers — tracked separately to keep M-09 strictly behavior-preserving.
