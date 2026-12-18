# GLOSS-01 — G8B focused host repair

**Lead disposition:** G8A FAIL; retain the conformance and QA evidence, repair two confirmed-by-reported-differential host regressions. This focused repair remains within the existing PROJECT-LEAD-GO local coding scope. No delivery authorization.

## Execution prompt

Goal: Restore the existing default-OFF host contract while preserving the implemented GLOSS-01 armed behavior. Fix only the two host regressions documented in the G8A resume report; no new design or replanning.

Pointers:
- Local dirty workspace `D:\Misora-Editor`, baseline `ef5d709f58e1c1b2cdff9a0296ccb3707942077b`. Reconcile HEAD/status and preserve G1–G8A changes, including the new test suite/CI count pins and unrelated `PA-05a_Walkthrough.md`.
- [G8A resume report, §2 (P0-1/P0-2), §4 and §7](https://github.com/ImaterialC/A/blob/d0c79845922a56fe382d51610a61dc7caa34604c/Misora/Reports/GLOSS-01_G8A_Resume_Verification_Report_2026-12-18.md)
- [Approved execution pack and binding addendum](https://github.com/ImaterialC/A/blob/c363629f5b003069a94d49b540e8ff4621701729/Misora/Plans/GLOSS-01_Approved_Execution_Pack_2026-12-18.md)
- `misora.py`: `_get_glossary_config`, `_new_doc_lifetime_id`, newly added glossary/lifecycle attribute accesses, `on_copy_ai_prompt`, `on_copy_ordinary_script`, and respective existing callers. Use current local symbols, not stale line numbers.
- `tests/test_bugfix_w1b_replace_undo_save_kernel.py` test_02 and test_06; `tests/test_pa03_headless_contract.py` Copy matrix (including legacy mocked clipboard None). Both existing modules reportedly pass on the exact detached baseline, fail in the dirty implementation.

Invariants:
- Production edit scope: `misora.py` only. Inspect the actual failure mechanisms and audit other newly introduced host-state lookups for the same Tk missing-attribute recursion hazard. Use safe instance-state access where appropriate; do not globally change Tk behavior or suppress unrelated exceptions.
- Preserve partially initialized host and existing SimpleNamespace unbound-call contracts, including ordinary Copy's legacy None behavior. The armed glossary path must still require explicit True and post-publication revalidation; do not silently fall back to ordinary export on armed failure or disable guards on valid live instances.
- Preserve generation ownership, document lifetime invalidation, strict safety/rollback, default-OFF behavior and all existing tests. Do not edit tests to make failures disappear; do not change the plugin core, UI layout, existing dependencies, version, or count locks. No unrelated MeCab clipping fix. If a material scope expansion is necessary, stop and report.
- No reset/stash/clean; no branch, commit, push, PR, merge, release or sister-repository changes.

Deliver: implement the bounded repair, stop after coding and return changed lines/files, root cause and concise rationale, source-integrity checks actually run, plus Remaining Tests for a separate Chores Agent. Do not run extended regression or repeat native QA during this coding assignment. Publish the report only to ImaterialC/A under Misora/Reports/ (or return Markdown if unavailable). Return the exact pinned link.

## Lead's next-gate checklist (not a Smart Agent test assignment)

After reviewing the repair diff, Chores verification must rerun:
- `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_pa03_headless_contract tests.test_glossary_v3_headless_contract`, then the exact 37-module CI manifest; require zero FAIL/ERROR, report actual counts and justified skips. Bound execution so an unexpected real modal does not hang indefinitely. Preserve pinned synthetic conformance accounting and current 37-suite equality assertions.
- Targeted G7 modules `tests.test_script_codec`, `tests.test_stab_w1_03_speaker_paste_undo`, `tests.test_p3_s06_doc_state_save`, `tests.test_v15_s11b2_xuat_batch_sync` plus PA-03 above; no missing targeted test evidence.
- Focused native checks of repaired paths: ordinary/armed Copy, explicit clipboard True and drift, save, multi-document Replace All/reload/lifetime, teardown. Prior successful untouched pure-core benchmarks/QA need not be repeated absent code impact.
- Native Windows OS DPI 125% remains UNVERIFIED: Tk scaling approximation is useful but does not meet the original native DPI gate. Also the reported 1,000-box chapter is a realistic stress sample, not the approved 1,024-target hard cap; verify the cap and cap+1 rejection in the suite, not by relabeling prior evidence. Record actual tested limits.
- BOM-safe in-memory compilation, git diff --check, zero .pyc; review exact local diff and evidence. Complete required DEC-27/spec/architecture/features/manual QA documentation before final acceptance; N-4 generation/check only after indexed source is committed and clean, followed by exact-head Windows/Ubuntu CI under separate authorized delivery.
- No waiver for the three observed failures. A platform skip is not a pass. G8A remains FAIL until new evidence is reviewed.

Lead evidence boundary: pinned report read directly; remote Misora main was compared and found identical to the approved baseline. Pinned original tests inspected directly, but dirty production/test diff and local execution are not accessible to Lead from GitHub. Reported test runs are not independent Lead reproductions.
