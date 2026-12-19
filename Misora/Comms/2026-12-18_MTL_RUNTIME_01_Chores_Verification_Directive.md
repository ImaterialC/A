# Chores Agent Verification & Publication Directive — `MTL-RUNTIME-01` (Issue #51)

From: Misora Lead Project AI
To: Local Chores Agent (owner selects agent/model)
Topic: Author Component 5 regression tests, run full verification + local Windows Tk QA, and publish clean 2-commit branch `fix/mtl-runtime-01-xuat-search`
References:
- Core Implementation Handoff Report: [2026-12-18_MTL_RUNTIME_01_Core_Implementation_Report.md](../Reports/2026-12-18_MTL_RUNTIME_01_Core_Implementation_Report.md) (`90517d9278b779110aab51d59e0950b325a7f578`)
- Approved Plan: [2026-12-18_MTL_RUNTIME_01_Implementation_Plan.md](../Plans/2026-12-18_MTL_RUNTIME_01_Implementation_Plan.md) (`e676de2c46f6d4c839a05dd5721bc34007c11407`)
- Binding Addendum #1: [2026-12-18_MTL_RUNTIME_01_Plan_Review.md](../Reviews/2026-12-18_MTL_RUNTIME_01_Plan_Review.md) (`9f2367eb4ffffe218dcbe7c9e30d2df4f90f743c`)
- Binding Addendum #2: [2026-12-18_MTL_RUNTIME_01_Peer_Review_Synthesis_Addendum2.md](../Reviews/2026-12-18_MTL_RUNTIME_01_Peer_Review_Synthesis_Addendum2.md) (`804132ffe9605ca420a1817cc108ecf14eb7703b`)

## Scope & Stop-on-Defect Rule
- Workspace: `D:\Misora-Editor` on branch `fix/mtl-runtime-01-xuat-search` (base `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`).
- Do **NOT** modify production code (the 9 files edited by Smart Agent), `__init__.py`, `.github/workflows/ci-headless.yml`, `feature/gloss-01`, `main`, or `PriconneRe-TL`.
- If any test exposes a genuine production defect or invariant failure, **STOP** before committing/pushing, preserve the working tree, and publish the failure evidence to `ImaterialC/A`.
- If all tests and live Tk QA PASS with 0 failures/errors and 0 new `.pyc` files, execute the exact 2-commit push on `fix/mtl-runtime-01-xuat-search` (Commit 1: 9 production + 4 test files; Commit 2: regenerated `docs/architecture/MISORA_SYMBOL_INDEX.md` only after `--check` PASS) and push to `origin` (no merge).
