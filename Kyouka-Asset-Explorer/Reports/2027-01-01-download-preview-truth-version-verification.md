# Download Preview TruthVersion Verification

## Scope and revisions

- Source repository: `ImaterialC/Kyouka-Asset-Explorer`
- Base: `origin/main` `81101d7ca86c8df257622cf626fa017fa5e532f5` (`v1.1.5`)
- Branch: `fix/download-preview-truth-version`
- Pushed head: `e8693b1350396f1fa12ef2cdf754891c934f022a`
- Version sync: `1.1.6` in `src/__init__.py`, `README.md`, and `LEDGER.md`

## Native Windows runtime

Ran the native GUI/Dataminer flow before version sync, as requested; its window title displayed `v1.1.5`. Automatic TruthVersion discovery confirmed `10072000`. The Visual Novel Backgrounds preset resolved to 5,676 targets in the exact `bg2_assetmanifest` manifest. Its completed preview showed 1.36 GB estimated and 0 excluded; rows began with `bg_bg_000001.unity3d`. The rows remained visible after switching to Explorer and back to Preview.

Changed the filter from the Unit CG `Images only` profile to `All supported content`; the old preview was invalidated. The Unit CG preview had 435 targets and 229.49 MB estimated. Then pinned TruthVersion to `10072001`; the preview tab showed “No preview generated for the current filters.” Restored the setting to `auto` and rebuilt the same 5,676-target preview successfully.

Started download from the completed 5,676-target preview with `skip_any`. The Datamine Summary completed with 5,676 processed, 5,676 skipped, zero downloaded, zero converted, and zero download or conversion failures. The completed preview was reused. During the Unit CG cold preview, one local bundle had a 14-byte size mismatch against its manifest (979,741 vs. 979,727 bytes); it was retained as unknown and queued for first-time inspection. No preview or download logic failure was observed.

## Local gates

- `ruff check src/dataminer.py src/gui.py`: 66 findings. The exact `81101d7c` base also had 66 (28 in `dataminer.py`, 38 in `gui.py`); the change added none.
- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`: passed before and after version sync.
- `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"`: passed before and after version sync.
- `python -X faulthandler -m tests.run_tier --tier 1 -v`: passed before and after version sync; each run reported 71 tests, 1 environment skip, and 0 failures.
- `python -X faulthandler -m tests.run_tier --tier auto --base 81101d7c -v`: passed; selected Tier 1 and reported 71 tests, 1 environment skip, and 0 failures.
- Final `git diff --check`: passed.

## Publication status

Committed as `e8693b13` with message `fix(gui,dataminer): preserve resolved TruthVersion in download preview key (1.1.6)` and pushed to `origin/fix/download-preview-truth-version`. `gh auth status` reported that no GitHub hosts are authenticated, so no PR was opened; hosted checks and release publication remain pending.
