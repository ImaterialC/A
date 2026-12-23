# SUB-02 verification — stopped

Base `acfb750bb773f22784c252c1565a51e88c890f25`, branch `feat/sub-02-desktop-ui`, seven-file uncommitted handoff from `98874ef3`. No source commits or push were made. No PR was opened.

## Blocking failure

Windows Python 3.12, `py -3.12 -B -W error::SyntaxWarning -m unittest -v` with the 42 modules in `.github/workflows/ci-headless.yml` ran 455 tests, 1 failure, 2 skipped. The same test failed in isolation and passed on a clean archive of the base.

```text
FAIL: test_all_seven_armed_persistence_guards_and_secondary_xuat_abort (tests.test_glossary_v3_headless_contract.Test15ActiveInactiveSaveAndSecondaryXuat.test_all_seven_armed_persistence_guards_and_secondary_xuat_abort)
Traceback (most recent call last):
  File "D:\Misora-Editor-sub-02\tests\test_glossary_v3_headless_contract.py", line 1521, in test_all_seven_armed_persistence_guards_and_secondary_xuat_abort
    self.assertFalse(app.on_save())
AssertionError: True is not false
```

The headless fixture lacks an instance `subtitle_session`; `_safe_host_attr` resolves a truthy `Mock` through the Tk mock. This routes `on_save` into the new subtitle save path. A normal initialized app sets the attribute to None. Review the routing and headless compatibility before delivery. The failed assertion is the active plain-text placeholder guard.

## Evidence

- Structural `test_mod_*` discovery ran first, 66 passed.
- Real Windows Tk app on disposable CDN copies opened 9-, 30- and 69-row movies. Discovery appeared once and the hidden preference persisted across app reinstantiation. Cue edit Undo/Redo preserved float32 times. Timing and Add Undo/Redo passed.
- SRT, ASS, SSA, VTT and subtitle JSON round trips passed on 69 rows. ASS comments, overrides, commas, escapes and vector rejection passed. Single-file drop review and one-step Undo passed; multi and stale drops were rejected.
- Switched through ADV, LipSyncOthers love_1812 and plain text with pending cue edits. Save, backup, reopen and UTF-8/float32 parity passed. App weakref teardown passed without Tk callback exceptions. Save used the existing verified bundle writer; independent non-target hash evidence was not collected.
- Focused run: 165 tests, 157 passed, 8 skipped. New SUB-02 tests included the opt-in read-only CDN check.
- The first extended smoke paused at the expected multi-drop warning dialog. The subsequent run intercepted that warning and passed.

## Remaining

Commit 1, N-4 generation/check, Commit 2, final-HEAD verification and push were not performed. Full CI is failing. Live game-client playback with PrincessRedirector 2.0.0 remains pending. Preserve the worktree for correction by the implementation agent.
