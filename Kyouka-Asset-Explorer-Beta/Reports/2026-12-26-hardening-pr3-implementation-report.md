# Hardening PR 3 implementation handoff · 2026-12-26

The changes are uncommitted in `D:\Kyouka-pr3` on `fix/hardening-pr3-search-gui-cli-polish`, created from origin/main at `3100820932960811a950fcf30c9d30c01f6bf813` (1.0.146). The original checkout was left intact. Version 1.0.147 is pending Chores review. No source commit, push, PR or merge was made.

## Changes and refinements against [Blueprint Rev 2](https://github.com/ImaterialC/A/blob/beb73253033f7134b7bdc8dc15f352c82df8db0b/Kyouka-Asset-Explorer-Beta/Plans/2026-12-26-hardening-pr3-search-gui-cli-polish-plan.md)

- **A-04, A-14, A-23** — Explorer applies the CDB guard after alias and glossary resolution, preserving plain All-facet 0003 lookup. Resolved short character names suppress incidental substring hits. IntentResolver loads omitted aliases from SQLite, marks prefix-only events as candidates and flags character conflicts. Metadata uses the matched feature key and filters available UB slots before the row limit, including combined character queries. Unit queries share MAX_RESOLVED_UNIT_IDS (12).
- **A-15 through A-18** — Busy mode preserves alias menu states and guards direct calls. Startup geometry is clamped. Settings keeps actions fixed and reflows the scrollable body by measured width. Download, Spine and both inventory dialogs remove variable traces on teardown. The dialogs share one binding helper. Close drains for up to 15 seconds with a forced exit path.
- **A-19 through A-22** — Activity drops are counted under a lock. Deferred refresh reuses the idle path. Removed the unused method, clarified the English launcher hint, distinguished explicit GUI failure from automatic fallback and clamped explicit worker counts including zero. Omitted counts preserve settings.

## Changed files

- `src/cdn_explorer_tree.py`, `src/intent_resolver.py`, `src/alias_catalog.py`, `src/metadata_catalog.py`
- `src/gui.py`, `src/ui/settings_tab.py`, `src/ui/download_right_panel.py`, `src/ui/download_tab.py`, `src/ui/spine_tab.py`
- `pae_gui.py`, `src/cli.py`, `priconne_asset_extractor.py`
- `tests/test_cdn_explorer_tree.py`, `tests/test_intent_resolver.py`, `tests/test_metadata_catalog.py`
- `tests/test_settings_tab.py`, `tests/test_download_tab.py`, `tests/test_spine_tab.py`
- `tests/test_gui_settings_and_presets.py`, `tests/test_completion_popup_and_tray.py`, `tests/test_cli_exit_codes.py`

## Targeted verification

Windows, Python 3.12, from the isolated worktree. The first syntax check passed for all 21 files. The initial nine-module run took 21.319 s and ran 167 tests with seven errors and one failure. A duplicate CDB filter condition in the selection mutation path referenced an undefined facet. The empty-registry test also loaded matching event rows from the synthetic DB. Removed the duplicate condition and isolated the unit aliases from those event tables while keeping the separate SQLite loading assertion.

The two affected modules then passed all 43 tests in 8.813 s. The other seven modules passed all 124 tests on the first run, including real Tk geometry at scaling 2.0 for 980×680 and an exact 956×331 notebook page. The page test simulates the shell allocation. No skips. The complete set and py_compile were not repeated after correction.

```powershell
py -3.12 -m py_compile src/cdn_explorer_tree.py src/intent_resolver.py src/alias_catalog.py src/metadata_catalog.py src/gui.py src/ui/settings_tab.py src/ui/download_right_panel.py src/ui/download_tab.py src/ui/spine_tab.py pae_gui.py src/cli.py priconne_asset_extractor.py tests/test_cdn_explorer_tree.py tests/test_intent_resolver.py tests/test_metadata_catalog.py tests/test_settings_tab.py tests/test_download_tab.py tests/test_spine_tab.py tests/test_gui_settings_and_presets.py tests/test_completion_popup_and_tray.py tests/test_cli_exit_codes.py
$env:PYTHONPATH="D:\Kyouka-pr3\tests;$env:PYTHONPATH"; py -3.12 -m unittest -v test_cdn_explorer_tree test_intent_resolver test_metadata_catalog test_settings_tab test_download_tab test_spine_tab test_gui_settings_and_presets test_completion_popup_and_tray test_cli_exit_codes
py -3.12 -m unittest -v test_cdn_explorer_tree test_intent_resolver
```

## Remaining Verification

- [ ] Chores — rerun focused suites together and smoke-test the live full shell at high DPI, scrolling, busy state, teardown, cancellation, close timeout and CLI fallback.
- [ ] Check Ruff for zero added findings, G-09 AST imports and zero raw Japanese in touched files. Run compileall and full discovery with KYOUKA_STORY_SAMPLE_DIR=__nonexistent__.
- [ ] Recheck live main, sync version and owning docs, then commit and push the source branch.
- [ ] Lead — open the PR, verify exact-head CI before merge and verify main and its CI afterward. Hosted checks on the baseline do not validate these local changes.

[HANDOFF: READY FOR TESTING & CHORES]
