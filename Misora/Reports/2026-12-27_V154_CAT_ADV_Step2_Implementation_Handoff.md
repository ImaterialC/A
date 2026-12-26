# v1.5.4 CAT ADV Step 2 implementation handoff

27 December 2026 · [Approved plan](../Plans/2026-12-27_V154_CAT_ADV_Step2_Editing_Final_Plan.md) · D:\Misora-Editor · local uncommitted branch `feat/v154-cat-adv-editing` on `6581892c9d6a16bc524d518f9e5043fe1b07d3e2`. No source PR or push.

## Changes

- `__init__.py` sets 1.5.4. `core/__init__.py` registers the new **untracked** `core/adv_edits.py` with pure target, range, PA-04, transition, snapshot, replay and command-only classification logic.
- `core/undo_journal.py` adds native metadata to DocumentRecordsDelta and record_native_adv. `misora.py` owns preference persistence, document lifetime, flush, forecast, consent revalidation, _apply_native_adv, replay, checkpoint markers and the active save XUAT guard.
- `ui/dialogs/options_modal.py` adds the default-off checkbox and persistence rollback. `ui/adv_inspector.py` adds direct activation, inline controls, shared-range confirmation and unsaved markers.

**Release blocker.** QUALIFIED_TRANSITIONS is empty by design. Even with adv_command_editing enabled, both commands remain View only until exact transitions have client evidence. Raw replacement requires a fresh verified reload. No runtime or release claim.

## Check and rollback

Windows PowerShell, Python 3.12, one in-memory syntax check succeeded for 7/7 files. No imports, tests, lint, live Tk, bundles, client checks, index regeneration or hosted checks ran. Preserve the unrelated untracked misora_artificial_boxes.json and existing bytecode (119 at intake). To roll back before commit, archive the seven paths, isolate subsequent edits and reverse only this task's changes. After merge use a reviewed revert.

```powershell
py -3.12 -B -c "from pathlib import Path; files = ['__init__.py','core/__init__.py','core/adv_edits.py','core/undo_journal.py','misora.py','ui/adv_inspector.py','ui/dialogs/options_modal.py']; [compile(Path(f).read_bytes(),f,'exec') for f in files]; print(len(files))"
```

## Prompt for the tester and chores agent

> [ALLOW_FULL] Take over the local branch and the seven files above. Follow the approved plan in full, especially section 6, and repository AGENTS.md. Verify base and diff, preserve unrelated work, use disposable copies and an isolated clean candidate. You are authorized to add tests, fix scoped defects, complete chores and conditionally commit, push, merge and clean up as follows.
>
> 1. Extend test_stab_w1_05_ast_voice_span, test_bugfix_w1b_replace_undo_save_kernel, test_pa02b_headless_contract and test_pa04_headless_contract. Exercise real host checkpoint, journal and XUAT bindings, both import modes and v1.5.3 compatibility. Test denied production policy first. For positive synthetic cases inject a test-only policy from info.target.transition(23) for the corresponding assessed target. Never ship a bypass. Cover malformed, unknown, no-op, reset, shared and stale targets, branch barriers including after the last PRINT, continuation ownership and PA-04 before/after simulation.
> 2. Trace JP 9000003 [7] 50 to 23, box 1 Emphasis and restores [16]/[17], [94] boxes 6–15, 2102099 box 58 unknown and 4015001 [40]. Check exact bytes and unchanged neighbors. Qualify each permitted 36/85 transition only with reproducible client evidence per plan including build and asset hashes, XUnity settings, timing, affected range and restored state. Record evidence before adding precise production entries and rerun gates on the final candidate. Missing client evidence blocks release.
> 3. Inject failures during flush, consent, refresh, journal publication, history trim at 200, undo/redo and save. Check exact rollback, dirty stars across save/undo/redo, closed/reopened documents, tab switches and registry isolation. Use disposable real bundle and v2 fixtures for active/inactive, Save All, exit, Inject, Raw, divergence, disk replay and reload. Prove zero XUAT work only for eligible command-only saves. Verify mixed edits, pending text, retry UID mapping and checkpoint failures.
> 4. Run Windows live Tk including test_v15_s02_fonts_ruler_metrics, test_pa02b_live_tk, Track 4/5 ribbon and Legacy p3_s13. Check direct activation, keyboard, cancel, preview, modal grabs, scrolling, DPI, persistence failure and disabled mode. Verify Rule 22, UnityPy, one root, mixin order, counts and icons.
> 5. Sync DEC-08 with approved scope, technical spec, state, changelog, milestones and QA. Run section 6 gates A–E including BOM-safe compile, byte caps, strict N-4, 43 suites and zero bytecode in isolation. Run applicable lint and record actual commands, environment, counts, skips and failures. Once local source gates are green, commit scoped source/tests/docs including the new module. Run py -3.12 -B tools/generate_symbol_index.py then its --check mode, commit generated index separately and verify the final tree. Push the feature candidate only after all local gates are green so hosted CI can run.
> 6. Merge and push main only when every required gate is green including client evidence and hosted Windows/Linux on the exact candidate SHA. Revalidate after any change. If blocked or unverified, preserve evidence, report the blocker and do not merge. Verify remote main and required post-merge checks before removing only your own disposable artifacts and fully merged feature branches. No force pushes, broad cleanups or deletion of user files, backups or fixtures. Publish a verification report in ImaterialC/A with evidence, SHAs, CI links, remaining risks and cleanup outcome.
