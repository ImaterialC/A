# Mimi PR 8C audit hardening verification

**Result: BLOCKED.** Targeted verification failed. Source commit, merge, push and branch deletion were not performed. Full pytest was not run.

## Preflight

- Branch matched `fix/audit-p8c-xuat-assignment-undo`. Status contained exactly the 14 requested paths, including one untracked test.
- Supplied base `96238f35dce535cae34e07a9804be35444c14608` did not resolve (bad object). Local main and branch HEAD were `96238f35dce53094e85c76a06598179aec303d1b`. Resolve this discrepancy before finalization.
- Protected paths had no unstaged or staged diff. Protocol AST check found 0 `mimi.*` imports. `git diff --check` passed.
- Scoped Ruff initially found 2 F401 errors in the new test. Removed the two unused imports and reran successfully with 0 findings.

## Commands and results

```powershell
git branch --show-current
git rev-parse main
git rev-parse HEAD
git status --short
git diff --name-only
git ls-files --others --exclude-standard
git show -s --format='%H%n%P%n%s' main
git show -s --format='%H%n%P%n%s' 96238f35dce535cae34e07a9804be35444c14608
git diff --name-only -- src/mimi/ops/protocol.py src/mimi/db/schema.sql config/default_config.json
git diff --cached --name-only -- src/mimi/ops/protocol.py src/mimi/db/schema.sql config/default_config.json
py -3.12 -c "import ast,pathlib; p=pathlib.Path('src/mimi/ops/protocol.py'); t=ast.parse(p.read_text(encoding='utf-8')); hits=[(n.lineno, ast.unparse(n)) for n in ast.walk(t) if (isinstance(n,ast.Import) and any(a.name.startswith('mimi.') for a in n.names)) or (isinstance(n,ast.ImportFrom) and (n.module or '').startswith('mimi.'))]; print('mimi.* imports:',len(hits),hits); raise SystemExit(bool(hits))"
git diff --check
$files = @('src/mimi/xuat/archiver.py','src/mimi/xuat/exporter.py','src/mimi/xuat/codec.py','src/mimi/xuat/patterns.py','src/mimi/xuat/ownership.py','src/mimi/glossary/assignment.py','src/mimi/glossary/placeholder.py','src/mimi/workpack/importer.py','src/mimi/workpack/validator.py','src/mimi/workpack/warning_review.py','src/mimi/ops/manifest.py','src/mimi/ops/collector.py','tests/test_glossary_v4_core.py','tests/test_pr8c_audit_hardening.py')
py -3.12 -m ruff check @files
py -3.12 -m pytest -q tests/test_pr8c_audit_hardening.py tests/test_glossary_v4_core.py tests/test_xuat_codec_and_forms.py tests/test_pr4a_regex_and_templates.py tests/test_export_routing_and_indexing.py
```

Ruff command ran twice. Targeted pytest initially returned 56 passed, 5 failed due to fixture keyword mismatches. Corrected `_seed_snapshot` keyword and `ActiveGlossaryV4` constructor arguments in the new test, then reran the same pytest command. Result 56 passed, 5 failed in 3.51s. Full `pytest -q` was not run. Ruff passed before the fixture corrections.

## Failure evidence

The following four tests hit the same SQLite exception.

- `test_crash_resumable_full_undo_and_recover` at test line 160
- `test_crash_between_undo_db_commit_and_manifest_flip_is_idempotent` at test line 269
- `test_reconcile_missing_preserves_managed_files_row_on_undo_and_recover` at test line 308
- `test_import_responses_fails_closed_when_local_assignment_missing_or_tampered` at test line 438

For the first three, the traceback continued through `src/mimi/xuat/exporter.py:1280`, `with store.transaction() as conn:`. The shared terminal traceback was

```text
src/mimi/db/store.py:193: in transaction
    self._conn.execute("BEGIN IMMEDIATE")
E   sqlite3.OperationalError: cannot start a transaction within a transaction
```

The fourth test called `with store.transaction() as conn:` directly at line 438. Check fixture transaction handling before interpreting these failures as production defects.

The fifth test, `test_xuat_percent3d_rejection_and_hazard_semantics`, reached this assertion

```text
tests/test_pr8c_audit_hardening.py:593: AssertionError
>           assert not (staging / "0_MasterDB" / "Enemies.txt").exists()
E           AssertionError: assert not True
```

The preceding assertion `res.entries_skipped_codec >= 1` passed. Investigate the staged file contents and expected behavior. No source behavior fix was attempted.

## Final state

Source remains on the feature branch with the requested 14 paths modified or new. Only the two unused imports and test fixture arguments were adjusted during verification. No source commit or push, merge, or branch deletion occurred. Main remains at the locally observed SHA above. Repair and reverify before requesting finalization.
