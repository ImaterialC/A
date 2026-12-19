# MTL-UX-01 chores verification

Issue #53 · Windows 11 · Python 3.12 · 2026-12-19

## Delivery

- Source branch: [fix/mtl-ux-01-policy-sugoi-atlas-ux](https://github.com/ImaterialC/Misora-Editor/tree/fix/mtl-ux-01-policy-sugoi-atlas-ux)
- Base: `7cdce410341b520f704474ca1722bc1ad1c76e68`
- Commit 1: [`69de09b5e55e66f035977f2c8cdebb7696b32f43`](https://github.com/ImaterialC/Misora-Editor/commit/69de09b5e55e66f035977f2c8cdebb7696b32f43)
- Commit 2 and pushed branch HEAD: [`54647fc8a139f6f58726800e32e98c06bafa1ba8`](https://github.com/ImaterialC/Misora-Editor/commit/54647fc8a139f6f58726800e32e98c06bafa1ba8)
- Normal push to origin succeeded. Remote branch SHA matched HEAD. No PR was opened or merged.

## Exact staged paths

Commit 1

```text
core/mtl_plugins/atlas_supervisor.py
core/mtl_plugins/http_transport.py
core/mtl_plugins/sugoi_plugin.py
core/xuat_index.py
docs/project/DECISIONS.md
docs/specs/TECHNICAL_SPEC.md
misora.py
tests/test_pa02b_headless_contract.py
tests/test_pa05a_headless_contract.py
tests/test_pa05b_headless_contract.py
ui/dialogs/mtl.py
ui/dialogs/options_modal.py
ui/mixins/mtl_drawer.py
ui/xuat_cache.py
```

Commit 2

```text
docs/architecture/MISORA_SYMBOL_INDEX.md
```

## Hygiene and N-4

- Preflight branch matched. Internal version was `1.4.15.38`. The headless workflow was unchanged.
- `git diff --check` and staged checks exited 0.
- `git ls-files '*.pyc'` returned no paths. Filesystem bytecode count was 78 before and 78 after generation, with 0 new paths. Existing bytecode was left untouched.
- The generator and check exited 0 using the following commands.

```powershell
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

```text
WROTE: docs/architecture/MISORA_SYMBOL_INDEX.md
CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md
```

## Verification scope

The seven security-named test modules were not rerun locally. No test suite was run in this chores pass. Full 36-suite Ubuntu and Windows verification is delegated to Hosted CI upon PR creation. Matrix results remain unverified here. The source branch is clean after the push.

## PR #54 CI Fix & Full 36-Suite Local Verification (2026-12-20)

- Target branch: [fix/mtl-ux-01-policy-sugoi-atlas-ux](https://github.com/ImaterialC/Misora-Editor/tree/fix/mtl-ux-01-policy-sugoi-atlas-ux)
- Previous HEAD: `54647fc8a139f6f58726800e32e98c06bafa1ba8`
- Commit 3 (code fix): [`0f59afc`](https://github.com/ImaterialC/Misora-Editor/commit/0f59afc) — `fix(mtl,options): guard stub cleanup hooks and defer test cancel until after persistence (#53)` (`ui/dialogs/mtl.py`, `ui/dialogs/options_modal.py`)
- Commit 4 (N-4 index) and pushed branch HEAD: [`b098eb5192762a9f7e499f19cd5d67b8348ebc40`](https://github.com/ImaterialC/Misora-Editor/commit/b098eb5192762a9f7e499f19cd5d67b8348ebc40) — `docs(index): regenerate MISORA_SYMBOL_INDEX.md after PR #54 CI fix (#53)` (`docs/architecture/MISORA_SYMBOL_INDEX.md`)
- Surgical fixes applied:
  1. `ui/dialogs/options_modal.py`: guarded `_cancel_mtl_background_tasks` and `_reset_mtl_page_refs` calls in `_clear_page()` and `close()` for bare test stubs; deferred `_cancel_mtl_background_tasks` via `on_persisted=self._cancel_mtl_background_tasks` in `_save_mtl_settings()`.
  2. `ui/dialogs/mtl.py`: added optional `on_persisted: Optional[Callable[[], None]] = None` keyword parameter to `commit_mtl_config_transaction()`, invoked strictly after `save_fn` succeeds (`ok is not False`) and before `runtime.sync_from_config(draft)`; removed pre-commit `self._cancel_in_flight_test()` in `MTLSettingsDialog._commit_save()` and passed `on_persisted=getattr(self, "_cancel_in_flight_test", None)`.
- Test results (`py -3.12 -B -W error::SyntaxWarning`):
  - Targeted 3 contract suites (`test_mecab_ruby_headless_contract`, `test_pa05a_headless_contract`, `test_pa05b_headless_contract`): **121 run — 120 PASS, 1 SKIP (`test_non_windows_token_is_not_persisted`), 0 FAIL, 0 ERROR** (6.433s).
  - Full 36-suite Hosted-CI headless matrix (`.github/workflows/ci-headless.yml` Step D): **379 run — 378 PASS, 1 SKIP (`test_non_windows_token_is_not_persisted`), 0 FAIL, 0 ERROR** (14.939s).
- Hygiene & version checks:
  - `git ls-files '*.pyc'`: empty (0 tracked).
  - Filesystem `*.pyc` count: 0 before and 0 after (0 new `.pyc` files).
  - `__version__`: `1.4.15.38`.
  - `.github/workflows/ci-headless.yml`: untouched.
- N-4 regeneration & verification:

```text
WROTE: docs/architecture/MISORA_SYMBOL_INDEX.md
CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md
```

- Normal push to `origin` succeeded (`54647fc..b098eb5`). No force-push, no merge.
