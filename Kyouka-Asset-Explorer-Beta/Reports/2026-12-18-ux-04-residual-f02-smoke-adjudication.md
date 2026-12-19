# UX-04 residual F02 — Windows verification interruption and Lead adjudication

Date: 2026-12-18
Source: [PR #177](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/177), branch `codex/ux-04-fast-startup`, exact head `4235823149a7fa76a4f6642be8e23941589b4651`.

## Reported Chores execution (preserved evidence)

Result: **FAIL — verification stopped on smoke assertion**. This is the operator's reported result; Lead did not run the local Windows test.

- Windows, Python 3.12.10. Source working tree clean before and after. Both pinned fixture directories exist.
- `git diff --check` and `python -m py_compile src/gui.py tests/test_startup_probe.py`: PASS.
- Handoff case (`10068510`) initially passed real-Tk assertions for populated preview rows, valid summary, unconfirmed TruthVersion/settings pin and absent temporary `versions.json`.
- After real filter mutation, summary was `Preview: not generated for these filters  |  Content: All supported content`, whereas the scratch script asserted that it must contain `outdated`.
- Smoke exit 1; cold manual case, confirmed-version invalidation and remaining assertions not executed.
- Full unittest suite not run because stop condition triggered. No counts/results claimed.
- No source changes or live CDN downloads made.

Reported traceback:
```text
File "kyouka-ux04-real-tk-smoke-20261218.py", line 61, in <module>
    run_case(handoff)
File "kyouka-ux04-real-tk-smoke-20261218.py", line 48, in run_case
    stale()
File "kyouka-ux04-real-tk-smoke-20261218.py", line 41, in stale
    assert "outdated" in app.action_preview_summary_var.get().lower(), app.action_preview_summary_var.get()
AssertionError: Preview: not generated for these filters  |  Content: All supported content
```

### Report publication blocker (local)

`git pull --ff-only origin main` in `D:\A` failed because an existing untracked file would be overwritten:
`Mimi/Reports/2026-12-18_M-GCV3-01C_RT-02_Verification_Continuation.md`.

Both existing untracked files were preserved; local Chores did not write or push this report. Lead publishes this record remotely to A instead, without changing the local checkout or source project.

## Lead independent adjudication

**The observed failure is a smoke-oracle mismatch, not a demonstrated production regression.** Do not change production code or weaken required invalidation.

Exact-head source verification:
- [Manual filter edit dispatch](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/4235823149a7fa76a4f6642be8e23941589b4651/src/gui.py#L7055-L7065)
- [Real preview invalidation and event dispatch](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/4235823149a7fa76a4f6642be8e23941589b4651/src/gui.py#L7189-L7228)
- [Summary distinguishes discarded from retained-but-stale previews](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/4235823149a7fa76a4f6642be8e23941589b4651/src/gui.py#L8886-L8924)
- [Confirmed version invalidation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/4235823149a7fa76a4f6642be8e23941589b4651/src/gui.py#L6359-L6367)
- [Repair report](https://github.com/ImaterialC/A/blob/main/Kyouka-Asset-Explorer-Beta/Reports/2026-12-18-ux-04-residual-f02-repair.md)

Real manual filter edits clear the handoff version and call `_invalidate_download_preview()`, which clears last preview, key, and rows. The expected summary for that path is **not generated for these filters**. **Outdated** is the separate state where a retained preview key and the current key mismatch. Real confirmed version changes also invalidate and discard the current preview.

Lead directly confirmed PR head and all three CI jobs on the same head: [Windows and Ubuntu Validate](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50280294085), [publish / publish](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50280294652), all successful. PR remains draft/open/unmerged. Local full suite and remaining GUI cases still UNVERIFIED.

## Approved verification clarification, not source modification

Resume Chores at exact clean head, maintaining the strict invariant that invalidated preview data cannot be used:
1. Correct only the external scratch smoke assertion. For true filter-edit invalidation require no preview rows, `_last_preview is None`, `_last_preview_key is None` and cleared handoff for a manual edit; the real not-generated summary is valid. If testing a retained mismatched key separately, require outdated summary, rows cleared, and no valid matching preview. Do not accept either message without its matching state.
2. Complete handoff, cold manual and confirmed-version scenarios on the same head; verify non-promotion of builtin fallback. Do not modify source or committed tests based on this oracle mismatch.
3. If smoke passes, run `python -m unittest discover -s tests` using existing verified roots `D:\temp\ux04-story-fixtures-20261218-01` and `D:\Kyouka-Reference\sample` (explicit `KYOUKA_STORY_SAMPLE_DIR` and `KYOUKA_CDB_SAMPLE_DIR`). Stop on real failures, preserve fixture coverage.
4. Publish the continuation report to A through a separate clean checkout/worktree or GitHub connector. Do not reset, clean, move or delete existing untracked files in the user's primary D:\A checkout. Source restrictions do not apply to report publication.
5. No source changes required; no merge authorized. Return exact-head evidence for Lead final gate review.
