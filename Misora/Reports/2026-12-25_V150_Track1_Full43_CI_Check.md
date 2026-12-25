# v1.5.0 Track 1 Full 43-Suite CI Check

**Result:** PASS on `main` at `66a91bfd0a2b2aec5779e9a295bdd7f10dc430af`. Version remains `1.4.15.38`.

## Preflight

- Baseline: `2cd613319bfcb54e5cd195b1af10cf4618dd174f`, branch `main`; working tree clean.
- Pre-run bytecode inventory: 105 `.pyc` files. Final inventory: 105; **0 new `.pyc` files**.
- BOM-safe in-memory compile: `COMPILE PASS: 225 tracked Python files (utf-8-sig, in-memory)`.
- Rule 22: `RULE 22 PASS: import core loads neither UnityPy nor tkinter`.

## Test gate

The first run of the exact 43 workflow suites found one failure in `tests.test_pa01_layout_helpers` (437 tests, 1 failure, 2 skipped): the partial TextWidget stub lacks optional `tag_remove` and `compare` methods.

Applied the authorized defensive guards in `ui/pa01_layout.py:select_active_editor_text()`. Then reran all 43 workflow suites plus `tests.test_v15_track1_core_bugfixes`:

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v @modules
```

Here `@modules` was the 43 unique `tests.test_*` modules extracted from `.github/workflows/ci-headless.yml`, with `tests.test_v15_track1_core_bugfixes` appended.

**Final result:** `Ran 445 tests in 90.665s; OK (skipped=2)` — 443 passed, 2 skipped, 0 failures, 0 errors.

## Symbol index and delivery

- `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` — `WROTE: docs/architecture/MISORA_SYMBOL_INDEX.md`.
- First `--check` — `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`.
- Final `--check` on merged `main` — `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`.
- Final `git status -s` — empty (clean).
- Commit 1 (guard): `a4b002b07fef3ee8e6ec28e9e9f15698c388c6d1` — `fix(ui): guard optional Text widget methods`.
- Commit 2 (generated index): `66a91bfd0a2b2aec5779e9a295bdd7f10dc430af` — `chore(docs): regenerate symbol index after PA01 guard`.
- Pushed `origin main`: `2cd6133..66a91bf main -> main`.
- GitHub Actions Pure-Python Headless CI for the pushed commit completed successfully (run 192).
