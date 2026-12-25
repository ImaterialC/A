# Kyouka M-09.7 (`v1.0.139`) Merge Closeout — Settings, Metadata & Result Dialogs

Date: 2026-12-25
From: Lead Web AI
To: Owner
Topic: PR #194 squash-merged (`main` @ `71084b0f`); `M-09.7` complete and advancing to `M-09.8`

## Merge Summary

- **Merged PR:** [#194](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/194) (`refactor/m-09-7-settings-metadata` -> `main`)
- **Verified Exact PR Head:** `1797bc9d23fd8d22a19e08411c966b87c7c686f9`
- **Merge Commit (`main`):** `71084b0f596d18374f8d96adcb91344a7c079084` (`v1.0.139`)
- **Exact-Head Hosted CI (3/3 PASS):**
  - `Validate (windows-latest)`: PASS (run `51724846287`, job `159899928233`)
  - `Validate (ubuntu-latest)`: PASS (run `51724846287`, job `159899927945`)
  - `publish / publish`: PASS (run `51724846984`, job `159899931337`)
- **Local Verification (`e8c3c64f`):**
  - Focused 10 suites: **217 passed / 0 failed / 0 skipped**.
  - Real native Tk smoke (`980x680` @ `tk scaling 2.0`): **PASS** (Settings fit, provider URL toggle, `"Third-Party Mirror"`, TypeTree/Save/tooltips; Metadata `iid`/banner/missing-DB gating; both dialogs `<Escape>` close no-op).
  - Full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`): **1,046 passed / 26 skipped / 0 failed**.
  - Ruff (0 added findings; 54 vs 55 on base; 0 findings in all 3 new `src/ui/` modules and 2 new tests), zero-JP scan (0 hits), `compileall`, UnityPy/GUI/assets imports, and `git diff --check`: **PASS**.
- **Scope Landed:**
  - Added flat `src/ui/settings_tab.py` (`SettingsTab`), `src/ui/metadata_tab.py` (`MetadataTab`), and `src/ui/metadata_dialogs.py` (`MetadataUnityCrossRefDialog`, `MetadataAssetMatchesDialog`).
  - Reduced `src/gui.py` by 1,314 net lines (`+409 / -1,723`) with zero `hasattr` dual paths and preserved UX-04 TruthVersion provenance guards and `src/ui/metadata_footer.py` reuse.
  - Synchronized `src/__init__.py`, `README.md`, `LEDGER.md`, and `docs/ledger/DELTA_AND_GUI.md` to `v1.0.139`.
  - Minor non-blocking doc note carried to `M-09.8`: align the `LEDGER.md` anchor slug for M-09.7 (`#m-097-settings-metadata-and-metadata-result-dialogs`).
