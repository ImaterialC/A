# Final Read-Only Code & Safety Audit --- Riri-the-splitter PR #95

**Repository:** `ImaterialC/Riri-the-splitter`\
**PR:** #95 --- `feat/gui-v4.1-ci-mirror-workspace`\
**Audited HEAD:** `31702161b53e4d5ee248d63892e54f7d02ee292c`\
**Base:** `main` @ `831c3d87683a829404791e4dfbf9c84654531ae9`\
**Audit mode:** Read-only. No repository files, branches, commits,
reviews, or PR state were modified.

The published `pr95-ai-slices` map identifies the requested source HEAD,
and the PR metadata confirms the requested HEAD and base. The PR remains
open and unmerged.

The Windows 125%/150% DPI validation remains a separate maintainer-owned
merge gate, not an automatically classified code defect.

------------------------------------------------------------------------

## Findings

### P1 --- Fix Before Merge

#### P1-01. Previously detected secret warnings can be cleared without a fresh complete preview

**Affected file:** `src/riri_splitter/gui.py`

**Orig Lines:** - `3333–3348` --- `_on_ci_repo_path_edited()` -
`4821–4845` --- `_ci_refresh_repository()` - `5059–5085` ---
`_invalidate_ci_preview_and_secret_ack()` - `6068–6083` ---
`ci_inspect_error` handler - `6060–6067` --- `ci_inspect_done` handler

**Failure scenario:**

1.  A complete CI preview detects secret-pattern matches in repository
    A.
2.  `_ci_secret_warnings` is populated and workflow writes are blocked.
3.  The user edits the repository path but retains the same canonical
    repository (for example, changes its path spelling or selects it
    again).
4.  `_on_ci_repo_path_edited()` calls
    `_invalidate_ci_preview_and_secret_ack(preserve_warning=False)`.
5.  That clears both the previous warning list and
    `_ci_secret_stale_obligation`.
6.  Refreshing the same repository cannot recover the warning: although
    `_ci_refresh_repository()` calculates `same_secret_root`, the
    warning state has already been destroyed.
7.  The successful inspection restores `_ci_repo`, and workflow writing
    can become enabled without another complete secret preview.

There is a second clearing path: a failed inspection of the same
repository invokes the same invalidation function with
`preserve_warning=False` at lines 6074--6075.

**Why this matters:** The explicit secret-warning acknowledgement
safeguard can be bypassed through repository-path editing or an
inspection failure, even though the repository itself has not changed.

**Additional reproduction edge:**

There is another path that makes this finding stronger.

`_ci_refresh_repository()` calculates `same_secret_root` using the
selected `target` path before repository inspection. However,
`inspect_repository()` can resolve a selected nested directory to its
Git repository root.

Consequently: - Previously warned repository: `/project` - Newly
selected directory: `/project/src` - Actual Git root returned by
inspection: `/project`

The pre-inspection comparison incorrectly considers these different
roots and clears the previous warning obligation.

There is also an additional clearing condition in `ci_inspect_done`: an
empty `new_canon` clears warnings, even though an empty root does not
establish that a different repository was successfully inspected.

**Correct fix:** Preserve the obligation throughout inspection. Clear it
only after a successful inspection returns a nonempty canonical Git root
that differs from the previously warned root. Inspection errors and
rootless results must preserve it.

**Minimal fix:** - Preserve the warning obligation during path edits. -
Preserve it on inspection errors. - Let the existing canonical-root
comparison in `ci_inspect_done` determine when a genuinely different
repository permits clearing the previous warning. - Add regression tests
for same-canonical-root path edits, nested-folder selections, failed
refreshes, rootless results, and subsequent successful inspections. -
Verify that writing remains disabled until a fresh complete preview
resolves the obligation.

The existing
`test_secret_warning_obligation_survives_budget_edit_until_complete_preview()`
(Orig Lines `1199–1260`) tests budget edits and incomplete previews, but
does not cover the invalidation paths above.

------------------------------------------------------------------------

## P2 --- Non-Blocking / Post-Merge

### P2-01. Clean subprocess allowlist does not require an explicit deletion mode

**Orig Lines:** - `src/riri_splitter/gui.py:624–643` -
`src/riri_splitter/engine.py:6982–6990` -
`src/riri_splitter/engine.py:7338–7339`

The clean-command allowlist rejects duplicate deletion modes and rejects
combining `--recycle-bin` with `--permanent-delete`.

However, it accepts a command containing neither mode.

Concrete example:

``` python
["clean", "/some/output", "--yes"]
```

This passes `assert_safe_subprocess_args()`.

The engine defaults to permanent deletion when `--recycle-bin` is
absent. With `--yes`, confirmation is suppressed.

This is a defense-in-depth weakness in the subprocess boundary.

**Current exposure:** No current GUI call site was found that omits the
mode. `build_clean_engine_args()` explicitly supplies one, and CI legacy
cleanup explicitly requires Recycle Bin.

**Recommendation:** Require exactly one explicit deletion mode in the
GUI allowlist. Preserve the additional CI-specific Recycle Bin
requirement.

### P2-02. Residual cross-process TOCTOU in workflow replacement

**Orig Lines:** - `src/riri_splitter/repo_ci_workflow.py:539` -
`src/riri_splitter/repo_ci_workflow.py:596–613` -
`tests/test_repo_ci_workflow.py:260–268`

`_atomic()` correctly: 1. Verifies the original file. 2. Writes a
temporary file. 3. Flushes and fsyncs it. 4. Rechecks the original file.
5. Performs atomic replacement.

However, the final verification and `os.replace()` are separate
operations.

`_WRITE_LOCK` is a Python `threading.RLock`, so it does not serialize
separate Riri processes or external editors.

**Failure scenario:** Another process modifies the workflow immediately
after the final `_verify()` but before `os.replace()`. The external edit
is overwritten.

The existing concurrent-edit test injects its modification during
`fsync`, before the final verification. It does not exercise this final
race window.

**Recommendation:** Consider cross-process coordination and explicitly
define the concurrency guarantee. Add a regression test that injects a
competing modification immediately before replacement.

This is a narrow race, not evidence that ordinary single-instance
operation is unsafe.

### P2-03. Git probe reaping is not strictly bounded

**Orig Lines:** - `src/riri_splitter/repo_ci_workflow.py:688–703` -
`src/riri_splitter/gui.py:4070–4155` -
`tests/test_riri_gui.py:1374–1404`

The GUI engine subprocess lifecycle is correctly hardened: -
`stdin=subprocess.DEVNULL`. - Child registration. - Terminate followed
by kill. - Bounded UI-thread reaping. - One terminal worker outcome.

However, the separate Git subprocess in `_Git.run()` also uses
`stdin=subprocess.DEVNULL` and an eight-second timeout, but its
timeout/cancellation branch executes:

``` python
child.kill()
child.wait()
```

The final `wait()` has no timeout.

This runs inside a daemon worker, so it does not ordinarily block Tk
shutdown. Nevertheless, it is not strictly bounded child reaping.

The existing GUI subprocess test does not exercise this Git-specific
path.

**Recommendation:** Harden post-kill Git child cleanup and add a
cancellation test covering `_Git.run()`.

### P2-04. Documentation ambiguously contradicts automatic PR mirror deletion

**Orig Lines:** - `README.md:41,46` -
`docs/user/GETTING_STARTED.md:46,54` -
`tests/test_packaging_and_docs.py:140`

Both user-facing documents correctly explain that generated
`pr<N>-ai-slices` branches are automatically removed when the PR closes
or merges.

They subsequently state:

> Riri never automatically stages, commits, pushes, or deletes remote
> branches.

The broad wording contradicts the preceding automatic teardown behavior.

The technical distinction is valid: the desktop GUI does not directly
perform remote branch deletion; the configured GitHub Actions workflow
handles its own generated PR mirror branches.

**Recommendation:** Clarify that distinction in both documents and
update the test that currently enforces the ambiguous sentence.

### P2-05. The 15-minute test timeout is not protected by the regression test

**Orig Lines:** - `.github/workflows/tests.yml:11` -
`tests/test_packaging_and_docs.py:250–254`

The actual workflow correctly contains:

``` yaml
timeout-minutes: 15
```

The packaging/docs regression test checks the operating-system matrix
and Python versions, but does not assert the timeout on
`self.tests_workflow`.

It currently asserts the timeout for the separate reusable publishing
workflow instead.

**Recommendation:** Add an assertion specifically for the `python-tests`
job's 15-minute timeout.

This is a regression-coverage gap, not a current CI failure.

------------------------------------------------------------------------

## Areas That Passed

  -----------------------------------------------------------------------
  Audit area                          Result
  ----------------------------------- -----------------------------------
  Argparse abbreviations              PASS

  Short-option injection              PASS

  Duplicate non-repeatable flags      PASS

  Repeatable `--ignore` handling      PASS

  `--max-file-mb=0` preview bypass    PASS

  Unexpected positional arguments     PASS

  Non-dry-run `--repo-mode`           PASS

  CI repository invalidation on path  PASS, except P1-01
  edits/errors                        secret-obligation persistence

  Operation terminal outcome          PASS
  uniqueness                          

  Owning `operation_id` busy release  PASS

  Clean repository-root and           PASS, with P2-01 allowlist
  deletion-mode binding               hardening

  Uninstall remote-mirror             PASS
  revalidation                        

  Uninstall refresh lock              PASS

  GUI engine subprocess shutdown      PASS

  macOS verified `/var` alias         PASS

  Arbitrary symlink rejection         PASS

  Windows reparse/junction rejection  PASS

  Hardlink rejection                  PASS

  Legacy `repo_*` preservation        PASS

  Default profile normalization       PASS

  CI-only zero `profiles.json` writes PASS

  Dynamic Tk minimum-size             PASS
  recalculation                       

  Independent wrapping button rows    PASS

  Scoped mouse-wheel bindings         PASS

  Complete CleanPlanSheet contents    PASS

  Persistent partial-write            PASS
  notification                        

  Centralized `after()` teardown      PASS

  Documentation content coverage      PASS, with P2 wording issue
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## CI Verification

**Result: 9/9 successful**

Independently verified against the requested HEAD:

  Workflow job          Result
  --------------------- ---------
  Ubuntu Python 3.10    Success
  Ubuntu Python 3.12    Success
  Ubuntu Python 3.13    Success
  Ubuntu Python 3.15    Success
  Windows Python 3.10   Success
  Windows Python 3.12   Success
  Windows Python 3.13   Success
  Windows Python 3.15   Success
  publish / publish     Success

The changed-file list also matches the approved 13-file scope exactly.
No unexpected files were added.

------------------------------------------------------------------------

## Final Verdict

# REQUEST CHANGES

**One P1 finding requires correction before merge.** The remaining
findings are P2 and do not independently block merging.

### Minimal merge-blocking fix list

1.  Fix P1-01: Preserve previously detected secret warnings across
    repository-path edits, nested-folder selections, inspection errors,
    and rootless inspection results.
2.  Clear the obligation only after a successful inspection establishes
    a genuinely different canonical Git repository root.
3.  Add regression tests proving that workflow writes remain disabled
    until a fresh complete preview resolves the warning obligation.

After that correction, rerun the complete test matrix and independently
verify the new HEAD.

**Windows 125%/150% DPI visual QA remains a separate outstanding
maintainer gate.** No reason was found to classify that pending manual
validation as a source-code defect.

The PR should remain open and unmerged until P1-01 is resolved.
