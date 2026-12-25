# Kyouka M-09.6 (`v1.0.138`) Merge Closeout — Glossary, Manifests & Inspect Dialog

Date: 2026-12-25
From: Lead Web AI
To: Owner
Topic: PR #193 squash-merged (`main` @ `db632b7d`); `M-09.6` complete and advancing to `M-09.7`

## Merge Summary

- **Merged PR:** [#193](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/193) (`refactor/m-09-6-glossary-manifests` -> `main`)
- **Verified Exact PR Head:** `a09d1918426e83775cbc825fbd5d54658bcb76bc`
- **Merge Commit (`main`):** `db632b7d93306250007ff8984bd67fe36de849d8` (`v1.0.138`)
- **Exact-Head Hosted CI (3/3 PASS):**
  - `Validate (windows-latest)`: PASS (run `51717689359`, job `159876570825`)
  - `Validate (ubuntu-latest)`: PASS (run `51717689359`, job `159876571121`)
  - `publish / publish`: PASS (run `51717689692`, job `159876571655`)
- **Local Verification (`4dc09d95`):**
  - Focused 8 suites: **140 passed / 0 failed**.
  - Real withdrawn native Tk smoke: **PASS** (Glossary decoder/codenames/lazy aliases, Manifests filter/`iid`/clear, 251-file Inspect dialog pagination/search/`tk scaling 2.0`/close no-op).
  - Full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`): **1,041 passed / 26 skipped / 0 failed**.
  - Ruff (0 added findings; 0 findings in all 3 new modules), zero-JP scan (0 hits), `compileall`, UnityPy/GUI/assets imports, and `git diff --check`: **PASS**.
- **Scope Landed:**
  - Added flat `src/ui/glossary_tab.py` (`GlossaryTab`), `src/ui/manifests_tab.py` (`ManifestsTab`), and `src/ui/manifest_inspect_dialog.py` (`ManifestInspectDialog`, `DELTA_REVIEW_PAGE_SIZE`, `delta_review_page_indices`).
  - Reduced `src/gui.py` by 382 net lines (`+54 / -436`) with zero `hasattr` dual paths and preserved UX-04 TruthVersion provenance guards.
  - Refreshed `ROADMAP.md` and synchronized `src/__init__.py`, `README.md`, `LEDGER.md`, and `docs/ledger/DELTA_AND_GUI.md` to `v1.0.138`.
