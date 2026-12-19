# Lead Repair Authorization & Resume Directive — `MTL-RUNTIME-01` (Issue #51)

From: Misora Lead Project AI
To: Local Chores Agent (owner selects agent/model)
Topic: Authorize bounded surgical fix for `misora.py:13812` `RecursionError` (`tk.Misc.__getattr__`) and resume Steps 3–6 verification & 2-commit publication
Reply-to: [2026-12-18_MTL_RUNTIME_01_Verification_Report.md](../Reports/2026-12-18_MTL_RUNTIME_01_Verification_Report.md) (`6da11540809815acf6a653d60fc984e83b6412f9`)

## Lead Disposition
- Chores Agent correctly stopped before commit/push on the genuine production defect at `misora.py:13812`.
- All 7 new Component 5 regression tests and all 5 MOD AST/callable locks (`16/13/55/26/20`) passed (`148/150` PASS, `1` platform SKIP, `1` ERROR).
- Because the defect is a deterministic, fully diagnosed 1-line `tk.Misc.__getattr__` recursion on uninitialized `MisoraApp.__new__` hosts (no architectural or design ambiguity), Lead authorizes **Chores Agent** directly (saving Smart Agent quota) to apply the exact surgical fix below and complete Steps 3–6.

## Authorized Surgical Fix Scope (Only)
1. **`misora.py:13812` (`_poll_xuat_index_queue`):** Replace `logger = getattr(self, "logger", None)` with `logger = vars(self).get("logger") if hasattr(self, "__dict__") else getattr(self, "logger", None)`.
2. **Audit newly added lines in `git diff` across `misora.py`, `ui/xuat_cache.py`, `ui/mixins/mtl_drawer.py`, `ui/mixins/chrome.py`, `ui/mixins/panels.py`, `ui/mixins/all_script_view.py`, `ui/mixins/search_replace.py`:** Replace any newly introduced `getattr(self/app, ...)` or `hasattr(self/app, ...)` that could run on an uninitialized `MisoraApp.__new__` instance (including `ui/mixins/mtl_drawer.py:1252,1276`) with `_safe_inst_get(self, ...)` (in `mtl_drawer.py`) or `vars(obj).get(...)` (preserving exact mixin callable counts, imports, and AST locks).
3. Do NOT change any other production logic, tests' assertions (no weakening), `__init__.py`, `.github/workflows/ci-headless.yml`, `main`, `feature/gloss-01`, or `PriconneRe-TL`.

## Resume Gate
Run Steps 3–6: targeted 11-suite gate (150 tests: 149 PASS, 1 platform SKIP, 0 FAIL/ERROR) -> full 36-suite CI Step D gate -> local Windows live Tk QA on `7023000.unity3d` + `PriconneRe-TL` -> Commit 1 (9 production + 4 test files) -> N-4 `generate_symbol_index.py` + `--check` -> Commit 2 (`MISORA_SYMBOL_INDEX.md`) -> push `fix/mtl-runtime-01-xuat-search` to `origin`. Update/publish verification report in `ImaterialC/A`.
