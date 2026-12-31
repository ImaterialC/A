# CI / Scanner Integration Verification — Worker A

**Repository:** `ImaterialC/PriconneRe-TL`  
**Verification date:** 2026-12-15 (Asia/Jakarta)  
**Master checkpoint:** `9cfbb58886d76bad4371db5791b44ee0f202b1ba`  
**Disposition:** A1 PASS; A2 status established (integration BLOCKED by pending merge). Assignment completed within read-only scope.

## A1 — Scanner fixture verification: PASS

Tested PR #76 source at exact pinned commit `05eb6074f647545bbf39d46038436c59ca71a388` (`tools/audit-character-names-readonly`). Files were retrieved via the GitHub connector using the commit SHA, reconstructed in an isolated local directory, and checked against GitHub's reported blob hashes and byte lengths before execution.

| File | GitHub blob SHA = local `git hash-object` | Bytes | Result |
| --- | --- | ---: | --- |
| `tools/audit/scan_character_names.py` | `e735d522804c7a4b16862b6da5954a3ee70e1bf6` | 11637 | PASS |
| `tools/audit/test_scan_character_names.py` | `04d356f4a9649406fda4c4ced5e37c9545f119d1` | 5640 | PASS |

Runtime: Python 3.13.5; Git 2.47.3. Commands (from the isolated directory containing both files):

```sh
git hash-object scan_character_names.py test_scan_character_names.py
test "$(git hash-object scan_character_names.py)" = e735d522804c7a4b16862b6da5954a3ee70e1bf6 && \
test "$(git hash-object test_scan_character_names.py)" = 04d356f4a9649406fda4c4ced5e37c9545f119d1 && \
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_scan_character_names
```

Actual output:

```text
test_exact_and_unrecognized (test_scan_character_names.ScannerTests.test_exact_and_unrecognized) ... ok
test_extra_leads_and_name_scope (test_scan_character_names.ScannerTests.test_extra_leads_and_name_scope) ... ok
test_ordinary_words_and_notes (test_scan_character_names.ScannerTests.test_ordinary_words_and_notes) ... ok
test_pinned_git_integration_and_no_writes (test_scan_character_names.ScannerTests.test_pinned_git_integration_and_no_writes) ... ok
test_policy (test_scan_character_names.ScannerTests.test_policy) ... ok
test_record_types (test_scan_character_names.ScannerTests.test_record_types) ... ok
test_spans_and_repeated_names (test_scan_character_names.ScannerTests.test_spans_and_repeated_names) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.078s

OK
exit_code=0
```

**Result: 7/7 passed, zero failures or errors.** The existing fixture integration test used a temporary synthetic Git repository, not the translation corpus.

### Pinned policy accessibility: PASS

- Commit: `7045284068da7aa8f29987cdcafa8eddab2b7904` (PR #70).
- Path: `docs/glossary/VOLUME_I_CHARACTER_NAMES.md`.
- GitHub connector `fetch_file` with exact commit returned nonempty UTF-8 policy content and blob SHA `75e5b426487197eabdf026e6140c03cfe64bc01a`. The scanner's `POLICY` and `POLICY_PATH` constants match the requested pin.
- Policy was checked for accessibility, not reconstructed locally or audited; fixture tests use their supplied synthetic policy.

Evidence: [pinned scanner](https://github.com/ImaterialC/PriconneRe-TL/blob/05eb6074f647545bbf39d46038436c59ca71a388/tools/audit/scan_character_names.py), [pinned tests](https://github.com/ImaterialC/PriconneRe-TL/blob/05eb6074f647545bbf39d46038436c59ca71a388/tools/audit/test_scan_character_names.py), [pinned policy](https://github.com/ImaterialC/PriconneRe-TL/blob/7045284068da7aa8f29987cdcafa8eddab2b7904/docs/glossary/VOLUME_I_CHARACTER_NAMES.md).

## A2 — CI integration status: established; dependency pending

Live GitHub connector `get_pr_info` responses:

| Field | PR #85 | PR #84 |
| --- | --- | --- |
| State | Open, draft, unmerged | Open, draft, unmerged |
| Head branch | `ci/translation-pr-validation-repair` | `ci/translation-pr-validation` |
| Head SHA | `3a184b452c7ac3f4204c35030688e57702a8c9a7` | `ae8a376218176854414251f02fc65fc22074a4fc` |
| Base branch | `ci/translation-pr-validation` | `master` |
| Base SHA | `ae8a376218176854414251f02fc65fc22074a4fc` | `9cfbb58886d76bad4371db5791b44ee0f202b1ba` |
| GitHub mergeable flag | true | true |
| Merged at | null | null |

Both HEADs and master checkpoint match the assignment (PASS). The mergeable flag is not a merge or CI success indicator.

- **Hosted repair checks: PASS (established evidence supplied by Lead, not independently rerun/reverified).** Both jobs succeeded at pinned #85 HEAD; [hosted run 49387033388](https://github.com/ImaterialC/PriconneRe-TL/actions/runs/49387033388).
- **#85 → #84 integration: BLOCKED.** #85 remains unmerged, and #84 has not advanced beyond its previous HEAD.
- **Hosted checks of integrated #84 against master: NOT RUN / BLOCKED.** No new integrated #84 HEAD exists in the observed PR state. Prior repair checks are not evidence for the integrated #84 revision.
- No CI regressions were rerun and no prior defect audit was repeated.

Evidence: [PR #85](https://github.com/ImaterialC/PriconneRe-TL/pull/85), [PR #84](https://github.com/ImaterialC/PriconneRe-TL/pull/84).

## Handoff / blockers

A1 is complete. A2's pending dependency is confirmed. Lead must arrange authorized #85 integration into #84, then verify the resulting exact #84 HEAD, target master SHA and hosted checks. No action taken to merge or modify either PR.

Direct raw.githubusercontent.com retrieval from the execution sandbox failed DNS resolution (`curl: (6) Could not resolve host`). This was overcome using the authenticated GitHub connector and hash-verified reconstruction; it did not block fixture execution. No repository mutations, corpus scan, new scanner audit, or translation changes were performed. No observed fixture failures.
