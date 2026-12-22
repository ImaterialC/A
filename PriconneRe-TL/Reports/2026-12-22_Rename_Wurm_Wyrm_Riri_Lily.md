# Wurm to Wyrm and Riri to Lily Rename Verification

**Status: BLOCKED.** The glossary validator and history check passed. The glossary unittest gate failed in two conformance cases. Per the task's mismatch rule, no source commit or push was made; the `.github/scripts` unittest suite and residual scan were not run.

## Attempted Changes

The isolated worktree was based at `4138fa240ba509d5d7ef4252053a40d3521afe84`. Precheck confirmed that `docs/glossary/glossary.json` had blob `848270fd6da894292dbfdbe37dd9132107e2986f` and `D:\A\Glossary\master_cdb_derived.db` existed. History validation code compares `en` as identity-sensitive, review-only data and does not lock `voice_id`; the attempted edits retained all `voice_id` values.

Before the failing test, the isolated worktree had 121 changed files. Translation-text replacements counted 408 `Wurm` to `Wyrm`, 597 `Riri` to `Lily`, and 1 `Lili` to `Lily`. The conformance vector edit changed the inline expected `en` value for one `リリ` entry from `Lili` to `Lily`; two expected substitution-ledger `en: Lili` values remained and caused the failure below. These counts describe the discarded worktree edits, not a pushed change.

## Verification Results

| Gate | Result | Output |
|---|---|---|
| `python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db` | PASS | `Validation PASSED: 437 entries, 163 voices, 10 honorific slots, DB checked (master_cdb_derived.db).` |
| `python tools/glossary/validate_glossary_history.py --base <base_json> --candidate docs/glossary/glossary.json` | PASS with review findings | IDs 1005, 1006, and 1152 each reported an `en` identity-sensitive change; summary: `Published ID continuity check passed (3 review finding(s)); not proof of identity equivalence or pre-baseline history.` |
| `python -m unittest discover -s tools/glossary -p "test_*.py" -v` | FAIL | `Ran 72 tests`; 1 skipped, 2 failures. `test_reference_vectors` failed for cases `mixed-pronoun` and `mixed-no-pronoun`, profile `v3-reference-1`. `test_conformance.py:82` compared the substitution ledger: actual `en: Lily`, expected `en: Lili`. |
| `python -m unittest discover -s .github/scripts -p "test_*.py" -v` | NOT RUN | Stopped after the first failing gate, as required. |
| Post-edit residual grep | NOT RUN | Stopped after the first failing gate. |

## Reviewed Edge Cases

| Case | Handling |
|---|---|
| `Ririel`, `Ritoriri`, `Kururirin` | Whole-word matching leaves these substrings unchanged. |
| `Item/Equipment.txt`: `覇王光龍剣=Supreme LightWurm Sword` and `緋竜の爪火輪=ScarletWurm's Flame Ring` | Left unchanged: the Japanese keys identify dragon-themed equipment, not character ヴルム. |
| `Item/Equipment.txt`: `聖光のリリープレート=Holy Light's Riri Plate` | Changed `Riri` to `Lily`; the key explicitly contains リリー. |
| `Event/76` `R-cha... Riri-chan` stutters | The partial `R-cha...` stutter was preserved; the complete `Riri-chan` reference was changed. |
| `Event/76/76_3.txt:78`, `extra riri dialogue from somewhere` | Left unchanged because this unkeyed note has no Japanese source line to verify. |
| `Story/3_/Arc 3 Chapter 12/Arc3Chapter12Part1.txt:39` | Left unchanged: its English adds `Riri-san`, but the Japanese key has no リリ/莉々. |
| Glossary `voice_id` | Existing IDs `riri` and `wurm` were retained. |

## Push and Cleanup

No source commit, source branch push, or PR was created. The temporary worktree and its local branch were removed after the test failure.

During cleanup, the main `PriconneRe-TL` checkout was observed with 133 tracked paths marked deleted; its initial state had shown one modified tracked file and two untracked files. No recovery operation was attempted because the task explicitly prohibited modifying the main checkout. The `.github/scripts` and residual gates therefore remain unverified. The main checkout requires owner review before more source work proceeds.

## Handoff

[HANDOFF: BLOCKED]
- Changes: Attempted glossary, translation, unit-name, birthday metadata, and conformance-vector updates in an isolated worktree; discarded after the failing glossary unittest gate.
- Test Focus: Reconcile both remaining `Lili` substitution-ledger expectations with canonical `Lily`, then rerun the required gates only after the main-checkout state is reviewed.
- Remaining Chores: `.github/scripts` tests and residual scan unrun; no source branch or commit pushed. Main checkout has an unexpected deletion state requiring owner review.
- Report: `PriconneRe-TL/Reports/2026-12-22_Rename_Wurm_Wyrm_Riri_Lily.md`
