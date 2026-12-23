# LIPSYNC-02 Desktop UI Verification Report

- **Date:** 2026-12-23
- **Worktree:** `D:\Misora-Editor-lipsync-02`
- **Source branch:** `feat/lipsync-02-desktop-ui`
- **Source HEAD checked:** `7aa16e851f2b67a52b5412c01fc77e04815a9f77` (requested base)
- **Source push:** **NOT PUSHED**. The requested source branch changes remain uncommitted because verification gates did not all pass. No pushed source HEAD SHA exists.
- **Core report:** [2026-12-23 LIPSYNC-02 Desktop UI Core Report](2026-12-23_LIPSYNC02_Desktop_UI_Core_Report.md)

## Movie Bundle Open Behavior

`storydata_movie_900672401.unity3d` was opened through a withdrawn `MisoraApp` with an isolated temporary config. `open_file()` returned `False`, displayed the handled **Bundle Load Error** dialog, and preserved the active document and path. The loader first reported `NoTextAssetBundleError` from the story bundle loader, followed by `MonoBehaviourNotFoundError` from the LipSyncOthers fallback. Neither exception escaped `open_file()`; there was no unhandled crash or hang. This is a safe handled load error before SUB-02.

No `misora_debug.log` existed at the worktree root during precheck, so there was no owner-test movie traceback in that file to record. The captured loader exception chain above was handled by the UI.

## Live Desktop Smoke

Using `MISORA_CDN_ROOT` pointed at the local read-only CDN:

- `lipsyncothers_lipsync_love_1812.unity3d` opened as a `LipSyncOthersDocument` with 11 rows. Dialogue and All Script views, Dual View, Raw Commands, Raw Text, and Quick Edit were exercised. A text edit, Undo, and Redo restored the expected old/new values. Save to a disposable copy succeeded.
- The saved English copy was **not reopened in the desktop smoke**. The UI save/reopen translated-copy gate with `require_japanese=False` remains unverified. Existing bundle IO focused tests passed separately.
- Mixed `gacha_1001` opened with one editable row.
- Zero-JP `gacha_1036`, zero-JP `gacha_1323`, and dummy `home_1812` each returned `False` with an Unsupported LipSyncOthers Bundle dialog and preserved the active tab/document.
- The movie bundle behavior is recorded above.
- `D:\CDN` was treated as read-only.

## Source and Test Changes Prepared

The existing eight LIPSYNC-02 implementation files remain modified in the worktree. Added `tests/test_lipsync_editor_integration.py`, updated the SUB-01 silent-skip mock for the story → subtitle → lipsync fallback, and added the missing structural-guard no-op to the PA04 headless fixture. The version remains `1.4.15.38`; the workflow still lists 42 suites. No hardcoded `D:\CDN` or `D:\Reference` strings were found in changed files.

## Verification Results

- **Focused LIPSYNC/SUB-01 run:** 46 tests, passed, 3 skipped with `MISORA_CDN_ROOT=D:\CDN` (the LipSync IO suite did not resolve nested sample paths at that root).
- **Focused LIPSYNC IO rerun:** 31 tests, all passed, zero skipped with `MISORA_CDN_ROOT` pointed at the CDN `lipsyncothers\assetbundle` directory.
- **Requested focused safety/UI batch:** initially 73 tests with 1 failure, 1 error, and 5 skipped. The PA04 failure was a test stub missing `_reject_unsupported_structural_op`; after adding the no-op fixture method, its targeted test passed. The remaining `tests.test_stab_w1_08_state_undo_lifecycle_safety.TestStabW108PrefsExitAndDialogTeardown.test_10_stab_extra_02_config_tmp_orphan_cleanup_and_permission_error` fails at `app.logger.warning.assert_called()`. The corresponding config cleanup implementation is unchanged by this LIPSYNC-02 diff.
- **Exact 42-suite headless CI invocation:** 455 tests, passed, 1 skipped, zero failures/errors. All `test_mod_*` suites in the workflow passed.
- **BOM-safe in-memory compile:** 224 tracked Python files compiled successfully with UTF-8 BOM handling and `SyntaxWarning` as errors.
- **Rule 22:** passed; `import core` loaded neither `UnityPy` nor `tkinter`.
- **Hardcoded path guard:** passed for changed files.
- **`.pyc` check:** failed; 83 `.pyc` files were present in the worktree. Their provenance was not established in the initial precheck, so they were preserved.
- **N-4 symbol index:** not regenerated. `tools/generate_symbol_index.py` refuses to run while indexed Python sources are uncommitted. The authorized source commit was withheld because a requested focused gate remains failing.

## Delivery and Remaining Work

Source commits, source push, post-commit CI, and the index commit were not performed. The source branch is therefore not ready for the requested push. Resolve or explicitly disposition the STAB-EXTRA-02 warning assertion, establish the `.pyc` baseline/cleanup state, and complete the desktop translated-copy reopen smoke; then commit source/tests, regenerate and check N-4, commit the index, re-run verification on the committed HEAD, and push the feature branch.

This report is published on `ImaterialC/A` `main` as authorized. Its publication does not imply source verification acceptance.

```
[HANDOFF: BLOCKED]
- Changes: LIPSYNC-02 source work and tests are prepared in the requested worktree; source changes remain uncommitted.
- Test Focus: 42-suite headless CI passed (455 tests, 1 skipped); the requested STAB-EXTRA-02 focused case fails; 83 `.pyc` files are present; desktop translated-copy reopen and N-4 remain unverified.
- Remaining Chores: resolve/disposition the focused failure, establish bytecode baseline, complete translated-copy reopen smoke, regenerate/check N-4, commit in the required order, rerun gates, then push the feature branch.
- Report: this file on ImaterialC/A main.
```
