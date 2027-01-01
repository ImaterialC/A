# Wave 5 desktop GUI coding handoff · 2027-01-01

[HANDOFF: READY FOR TESTING & CHORES]

Local Misora-Editor branch `fix/v1610-wave0-ci-youagain-hygiene` was clean before and after this single checkpoint. Wave 4 `e138374c78e830dfc6caac8ed817837f9ef8de64` → Wave 5 `f39ad886e2c800548d531cdf881ccca6edb3f36b`. No source push, PR, version change or index regeneration. Roll back with `git revert f39ad886e2c800548d531cdf881ccca6edb3f36b`.

## Changes

- W5a–c (S01, S02, S03) cover input ownership in misora.py and ui/mixins, Split focus and locks in live_preview.py, shared ruby rendering, theme and ruler behavior, All Script and console updates. DualViewController._snapshot_for_index avoids rebuilding a document tuple. Console seeding uses shared log entry identity because history and queue expose the same objects without sequence numbers.
- W5d (S05) covers ui/modal_grab.py, dialog lifecycle, options, staged preferences, empty wrap/revert and audit shutdown. Both audit views expose W0 spacing counts.
- W5e (S06) covers drawer drafts keyed separately from provider state, request cancellation, Assistant and batch controls, glossary and MTL undo boundaries. ui/kernels/xuat_host_kernel.py reports W2 rollback and reconciliation outcomes and invalidates affected caches.
- 40 Python files total. Headless cases stay in test_pa01_layout_helpers.py, test_pa05a_headless_contract.py and test_v161_headless_contract.py. No Tk widget tests or core changes.

D2 keeps S03-B03/B06 on hold together pending owner approval. S03-B07 (ADJ-08) remains quarantined. S06-OP07 stays on hold with XU003 armed only. S02-B21/B22 retain existing behavior. D3 defers focused Split updates until confirmed focus loss on the same live document and box.

## Coding checks

Windows x64, CPython 3.12.10, `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -`. One in-memory UTF-8-SIG compile pass succeeded for 40/40 staged Python files. Rule 22 had zero tkinter imports across 84 files. Repository bytecode count was zero.

The combined command exited 1 because the recursive AST assertion included three existing TYPE_CHECKING-only MisoraApp imports in mtl_assistant_dialog.py, mtl_batch_dialog.py and mtl_settings_dialog.py. Inspection of all three against tests/test_architecture_guard.py lines 29–46 confirmed zero direct module-body misora imports across 72 UI files. No retry or source workaround.

## Test Focus

Exercise AltGr, disabled Shift-click, selection and locked Split transitions. Compare compiled and ruby previews, Dual View refresh after undo, nested grab failure, options cancellation, empty wrap/revert toggles and failed preference saves. Check edited and deliberately blank drafts against unedited results across navigation, mode changes, XUAT reload, late replies and engine replacement. Inject worker launch, journal and partial rollback failures. Verify warnings, cache invalidation and spacing totals.

## Remaining Chores and Verification

All [Rev 6 Final Gate stages](../Plans/2027-01-01_Wave5_Desktop_GUI_And_Final_Gate_Plan.md) are UNVERIFIED. G0 reconciles scope, evidence, version and canonical docs. G1 covers build, lint and headless suites including Tier 1/2 and drawer contracts. G2 covers Windows runtime and manual QA. G3 uses real UnityPy copies. G4 regenerates and checks the symbol index and handles authorized delivery. No suites or runtime checks ran during coding.
