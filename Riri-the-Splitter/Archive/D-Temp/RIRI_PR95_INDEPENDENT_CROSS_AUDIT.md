# Independent Cross-Audit — Riri PR #95

**To:** AI Lead / Architecture and Release Owner  
**Date:** 2026-12-14 (Asia/Jakarta)  
**Disposition:** HOLD — corrective slice required; do not merge  
**Scope:** Read-only audit of macOS CI failures/hangs and Issue #92 hard invariants

## 1. Audit identity and executive verdict

| Item | Verified value |
|---|---|
| Repository | `ImaterialC/Riri-the-splitter` |
| Pull request | [#95](https://github.com/ImaterialC/Riri-the-splitter/pull/95), Draft, `Closes #92` |
| Branch | `feat/gui-v4.1-ci-mirror-workspace` |
| Head | `13f6637e22017db26f1370386964c5560ac380e4` |
| Base | `831c3d87683a829404791e4dfbf9c84654531ae9` |
| Authority | [Issue #92 — Final Locked Brief](https://github.com/ImaterialC/Riri-the-splitter/issues/92) |
| Source mirror | [PR #95 source map](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/00_MAP.md), matching requested head, `Dirty: false` |
| CI | [Riri Splitter checks, run #681](https://github.com/ImaterialC/Riri-the-splitter/actions/runs/49209535266) |

The two-workspace architecture is broadly sound, and the specified headless regression subset is green in CI. Nevertheless, the PR is not eligible for merge: macOS 3.15 has two filesystem errors and one layout failure; three other macOS jobs had not completed at audit time. Source inspection additionally identifies a stale-repository race and a missing cancellation completion event. The literal legacy-profile preservation requirement also has one explicit exception requiring Lead adjudication.

**Finding tally:** 0 confirmed P0; 4 confirmed P1; 1 unresolved P1 hang investigation; 2 P2; 1 profile-contract exception requiring a Lead decision. These are audit classifications, not claims that every candidate explains the observed CI behavior.

## 2. Independently verified CI evidence

| Runner | Python versions | Audit-time status |
|---|---|---|
| Ubuntu | 3.10, 3.12, 3.13, 3.15 | 4/4 pass; headless Tk skips |
| Windows | 3.10, 3.12, 3.13, 3.15 | 4/4 pass |
| macOS | 3.15 | Failed |
| macOS | 3.10, 3.12, 3.13 | In progress in `Run tests`; reported hung >9 min |

The completed [macOS 3.15 job](https://github.com/ImaterialC/Riri-the-splitter/actions/runs/49209535266/job/151385736182) ran **581 tests in 96.118 seconds**, with **1 failure, 2 errors, 10 skips**, exit code 1. This proves three concrete test failures, not a Tk deadlock on 3.15.

Unfinished jobs: [3.10](https://github.com/ImaterialC/Riri-the-splitter/actions/runs/49209535266/job/151385736068), [3.12](https://github.com/ImaterialC/Riri-the-splitter/actions/runs/49209535266/job/151385736059), [3.13](https://github.com/ImaterialC/Riri-the-splitter/actions/runs/49209535266/job/151385736207). The attempted unfinished 3.12 log retrieval returned `BlobNotFound`; no last-running test or actual Tcl/Tk patch level was established for these jobs.

## 3. Severity-ranked findings

All source line numbers below are **original repository lines** at the pinned head, not local slice line numbers. Source links point to the pinned commit.

### P1-01 — macOS system `/var` alias rejected by directory safety guard (confirmed by CI)

- [`repo_ci_workflow.py:547–557`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/src/riri_splitter/repo_ci_workflow.py#L547-L557): `_directories()` rejects symlink ancestors.
- `repo_ci_workflow.py:796–798, 949–957`: `_duplicates()` and `plan_workflow()` invoke the guard.
- [`tests/test_riri_gui.py:720–725, 817–865`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/tests/test_riri_gui.py#L719-L725): failing plan-decline and uninstall-TrashError tests.

Both tests raise `WorkflowError: Unsafe directory: /var`. The fixture paths are under macOS temporary directories; `/var` is a system-managed alias to `/private/var`. The runtime path is also susceptible because repository inspection calls `_directories()` at lines 854–860.

**Corrective direction:** Reuse the existing narrow, OS-owned alias verifier [`repo_scope.py:86–110`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/src/riri_splitter/repo_scope.py#L86-L110), already used in `trash.py:60–64`. Handle lexical versus canonical root spelling consistently (`/var/...` vs `/private/var/...`) for containment checks. Do not blindly resolve arbitrary symlinks or relax hardlink/reparse-point protection. Add positive alias and negative arbitrary-symlink cases. These errors are not Tk failures.

### P1-02 — Dynamic layout violates minimum-height invariant on macOS (confirmed by CI)

- [`gui.py:2008–2034`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/src/riri_splitter/gui.py#L2008-L2034): startup-only responsive minimum geometry calculation.
- `gui.py:1189–1200, 2555–2583, 4108–4116`: Log Drawer, workspace switch and budget expansion.
- `tests/test_riri_gui.py:660–665`: real-Tk layout assertion.

Actual assertion: `AssertionError: 542 not less than or equal to 540`.

The test expands the Log Drawer, switches to CI, and expands Slice Budgets. The root's requested height exceeds its startup minimum. Recompute minimum geometry after settled layout changes, coalesce resize callbacks, and preserve scrolling and work-area constraints. Do not add an arbitrary two-pixel margin or weaken the assertion. Verify both workspaces, drawer states, budget expansion and supported DPI settings.

### P1-03 — Stale repository snapshot can remain actionable during refresh (source-confirmed race)

- [`gui.py:3874–3909`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/src/riri_splitter/gui.py#L3874-L3909): `_ci_refresh_repository()` increments generation but retains `_ci_repo` and does not immediately disable stale actions.
- `gui.py:4138–4188, 4472–4501, 4585–4591`: capabilities, planning, uninstall read the cached snapshot.

Select repository B while A is cached. Before B's inspection finishes, a mutation plan can be started with A's snapshot but B's new generation. Generation checks alone do not bind the plan to the intended repository identity. This is a wrong-target risk, not an observed destructive incident; final review and core validation remain additional safeguards.

**Corrective direction:** Introduce explicit inspection-pending state; invalidate old actionable snapshots immediately; bind reviewed plans to generation plus repository identity; disable mutation actions until matching inspection completes. Regression: delayed A→B refresh, stale result delivery, attempted Install/Pause/Uninstall/Clean while inspecting.

### P1-04 — Cancelled planning worker may never release `busy` (source-confirmed race)

- [`gui.py:4504–4521`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/src/riri_splitter/gui.py#L4504-L4521): worker suppresses success/error queue events if cancellation is set.
- `gui.py:4883–4893`: terminal handlers release busy state.

Cancellation after `plan_workflow()` returns but before queue publication can leave the UI permanently busy. An exception coinciding with cancellation can likewise suppress the terminal event.

**Corrective direction:** Every started worker emits exactly one terminal success/cancel/error event. Release busy only for the matching operation; test cancellation after successful plan computation and during exception handling. This defect is not established as the cause of macOS CI hangs.

### P1-05 — Aqua/Tk hang investigation (unresolved; candidates only)

| Original source lines | Risk to investigate |
|---|---|
| `tests/test_riri_gui.py:54–72` | Withdrawn root; `root.update()` / `update_idletasks()` are individually unbounded. A fixed iteration count does not bound a blocked call. |
| `tests/test_riri_gui.py:791–812` | Real uninstall modal under a withdrawn parent; first targeted test candidate. |
| `gui.py:1530–1533` | Immediate `grab_set()` after `deiconify()` without established visibility. |
| `gui.py:1266–1268, 1388–1390` | Equivalent grab lifecycle in ExtensionsDialog and PlanSheet. |
| `gui.py:2608–2615, 4538–4546, 4628–4637, 4713–4716` | Nested modal waits; review visibility, close and cancellation ordering. |
| `gui.py:2520–2525` | Unconditional wraplength updates on Configure; potential feedback loop. |
| `gui.py:1110–1137` | Button regridding during Configure; width guard exists but oscillation is still a candidate. |

The uninstall-sheet test itself does **not** invoke `wait_window()`; production callers do. Do not misattribute the test's possible hang directly to `wait_window()`. The macOS 3.15 uninstall-sheet test passed. No source/CI evidence currently proves that Tk 8.6 vs 9.0 causes the other three jobs to hang.

Recommended diagnostics: actual `info patchlevel`, `package require Tk`, `tk windowingsystem`, Python version; per-test progress; `faulthandler.dump_traceback_later()`; bounded subprocess/test execution. Isolate the uninstall-sheet test, then the layout and persistence tests. For Aqua-specific modal fixes, prefer explicit parent ownership, verified visibility and deterministic grab release; ensure a missing visibility event cannot itself create an indefinite wait.

### P2-01 — Incomplete Tk teardown and real-Tk test isolation (source-confirmed risk)

- `tests/test_riri_gui.py:531–541`: no guaranteed root cleanup registered immediately after creation.
- `tests/test_riri_gui.py:644–676`: assertions can bypass `_on_close()`; the failed macOS layout assertion does so.
- `gui.py:1900, 1968, 1985`: untracked deferred startup callbacks.
- `gui.py:1020`: untracked toast timer.
- `gui.py:3311–3332`: only three tracked timers cancelled; no coordinated worker shutdown.
- `gui.py:4593–4604`: uninstall refresh worker has no cancellation token.

Use guaranteed, idempotent test cleanup for every created root/dialog, explicit timer ownership, and coordinated cancellation before destruction. Audit nested modal behavior during close. The principal source-probe, MRU, inspection and engine workers inspected communicate via queues rather than directly accessing Tk; retain that architecture. These lifecycle risks are not a proven explanation of the older-Python macOS hangs.

### P2-02 — Issue #92 allowlist discrepancy (confirmed changed-file list)

PR #95 modifies `src/riri_splitter/bootstrap.py`, which is not explicitly listed among authorized runtime files in Issue #92 §1. The DPI work appears consistent with §3.1, so obtain explicit Lead authorization instead of treating this as an established architectural violation. No excluded engine, CLI, workflow, version, trash or packaging metadata file appeared in the PR changed-file list.

## 4. Issue #92 hard-invariant matrix

| Invariant | Verdict | Original line evidence / qualification |
|---|---|---|
| CI-only session performs zero profile writes | PASS (static + limited real-Tk coverage) | `gui.py:1977–1984, 2527–2553, 5055–5074`; `tests/test_riri_gui.py:543–587` |
| Missing profile stays missing; no lock created | PASS | `profiles.py:291–305, 345–369`; GUI test `543–587` |
| `STORE_VERSION = 1` | PASS | `profiles.py:18, 365` |
| Preserve all stored `repo_*` verbatim | PARTIAL FAIL / LEAD DECISION | `profiles.py:135–152, 257–266`; `gui.py:2684–2719`; explicit `repo_use_root` exclusion |
| `ci_*` not persisted in profile store | PASS | `profiles.py:262–266`; `gui.py:2684–2719` |
| Unsaved reset not persisted on close | PASS | `gui.py:2760–2776, 5055–5067`; GUI test `638–642` |
| No GUI `--repo-mode` write execution | PASS | `gui.py:533–549, 3504, 4333–4360`; `repo_ci_workflow.py:1044–1059` |
| Teardown-first Uninstall | PASS | `gui.py:1535–1563, 1606–1613`; `repo_ci_workflow.py:959–962, 996–1006` |
| Uninstall uses Trash; no permanent fallback / `.gitignore` edit | PASS | `repo_ci_workflow.py:996–1006` |
| CI legacy cleanup locked to Recycle Bin | PASS | `gui.py:4653–4663, 3763–3777`; GUI test `747–789` |
| No automatic Git mutations | PASS | `repo_ci_workflow.py:675–688, 1120–1147`; AST regression `tests/test_repo_ci_workflow.py:604–621` |
| Headless core / lazy GUI imports | PASS | `tests/test_repo_ci_workflow.py:592–602`; `tests/test_startup_filesystem_safety.py:49–62` |
| Generation-safe repository lifecycle | FAIL | P1-03 / P1-04 |
| Cross-platform minimum geometry | FAIL | P1-02 |
| Full 12-job matrix | FAIL / incomplete | 8 pass, 1 fail, 3 in progress at audit time |

**Coverage qualifications:** The real-Tk CI-only test covers switching, editing CI settings and closing (both missing and existing store cases), not the full Install/Pause/Uninstall sequence. Extend coverage through those mocked/controlled mutation lifecycles with byte, mtime and lock assertions. The Git AST regression is evidence for known executable call sites, not a formal proof against every possible dynamically constructed command.

**Legacy contract exception:** `extract_raw_repo_fields()` excludes `repo_use_root` at `profiles.py:142`; normalization removes it again at line 265. `tests/test_riri_profiles.py:391` explicitly expects exclusion. Ordinary known/unknown `repo_*` values, including nested objects and unusual string values, are preserved by the GUI's opt-in lossless path. Default compatibility normalization deliberately remains coercive. Lead must decide whether `repo_use_root` is an expressly excluded transient field or must be preserved as inert historical data under the literal Issue #92 rule. Do not silently change existing CLI normalization semantics or rewrite prior tests to hide the contradiction.

## 5. Headless regression evidence

Requested command:

```sh
PYTHONPATH=src python -m unittest tests/test_repo_ci_workflow.py tests/test_riri_profiles.py tests/test_startup_filesystem_safety.py tests/test_packaging_and_docs.py -v
```

Independent local execution: **NOT RUN**. The sandbox has no checkout; a read-only `git ls-remote https://github.com/ImaterialC/Riri-the-splitter.git HEAD` attempt returned `Could not resolve host: github.com`.

Equivalent test-module results were counted from the completed [Ubuntu Python 3.12 job log](https://github.com/ImaterialC/Riri-the-splitter/actions/runs/49209535266/job/151385736100) for the pinned commit:

| Module | Passed |
|---|---:|
| `test_repo_ci_workflow.py` | 38/38 |
| `test_riri_profiles.py` | 18/18 |
| `test_startup_filesystem_safety.py` | 23/23 |
| `test_packaging_and_docs.py` | 9/9 |
| **Total** | **88/88** |

Full Ubuntu suite: 581 tests, 13 skipped, zero failures/errors, 38.161 seconds. These are verified remote CI results, not an independent sandbox run. In particular, the no-Git-mutations regression passed.

## 6. Recommended Lead decision and corrective-slice acceptance gates

Authorize a narrowly scoped **Slice 2C — macOS Compatibility & GUI Lifecycle Hardening**, on top of the audited head, with no merge until independent re-review.

1. Fix trusted macOS path alias handling without weakening filesystem safety; reuse the existing helper and test canonical containment.
2. Fix dynamic workspace geometry, preserve scrollability and DPI requirements, and add regression coverage for state changes.
3. Diagnose the three hangs with bounded, instrumented real-Tk execution; harden modal visibility/grab and timer/root teardown based on evidence. Do not presume a Tk version or disable macOS GUI tests.
4. Invalidate stale repository state at refresh start and make operation completion deterministic under cancellation.
5. Resolve the `repo_use_root` exception and authorize or reconcile the `bootstrap.py` allowlist discrepancy with the Lead before changing the locked contract.
6. Re-run the focused 88-test subset, full discovery suite, existing CLI/profile/doc-banner regressions, real-Tk tests and all 12 CI matrix jobs. Require zero unexpected failures/errors and no skips introduced to conceal real-Tk failures.
7. Verify diff allowlist, `git diff --check`, zero Git mutations and no protected engine/CLI/workflow/version changes. If CI instrumentation requires changing the workflow, obtain separate explicit authorization first (Issue #92 excludes workflow edits).

**Final recommendation:** retain Draft status and withhold merge authorization. The two-workspace design does not require a redesign on current evidence. Address confirmed defects atomically, establish the actual hang cause, and re-audit the corrected commit.

## 7. Evidence and limitations

- [PR #95 mirror map](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/00_MAP.md)
- [GUI slice index / Orig Lines](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/src__riri_splitter__gui/index.md)
- [GUI test slice index / Orig Lines](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/tests__test_riri_gui/index.md)
- [CI core slice index / Orig Lines](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/src__riri_splitter__repo_ci_workflow/index.md)
- [Pinned `profiles.py`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/src/riri_splitter/profiles.py)
- [Pinned `bootstrap.py`](https://github.com/ImaterialC/Riri-the-splitter/blob/13f6637e22017db26f1370386964c5560ac380e4/src/riri_splitter/bootstrap.py)

Source findings are based on targeted slice/range reads and CI logs, not an exhaustive executable reproduction of all runtime paths. No macOS runner or unfinished-job traceback was accessible during the audit. No independent local test run was possible. The report retains the audit-time CI snapshot and does not assert current job status at delivery. No repository files, branches, pull-request settings, CI jobs or Git history were modified. This Markdown file is a standalone local report for Lead review.
