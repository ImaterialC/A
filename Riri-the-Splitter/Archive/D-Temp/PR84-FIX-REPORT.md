# PR84 Fix Report — Worker A

**Repository:** `ImaterialC/PriconneRe-TL`  
**Assignment:** PR #84 — translation validation infrastructure  
**Recommendation:** **READY FOR INTEGRATION** of the draft repair into the original PR #84 branch, subject to Project Lead approval. Implementation and remote submission are complete; local and exact-head hosted tests pass.  
**Report date:** 2026-12-15 (WIB)

## 1. Git provenance and execution authority

| Item | Verified value |
|---|---|
| Original PR | [PR #84](https://github.com/ImaterialC/PriconneRe-TL/pull/84) |
| Starting PR branch | `ci/translation-pr-validation` |
| Pinned starting commit | `ae8a376218176854414251f02fc65fc22074a4fc` |
| Master checkpoint | `9cfbb58886d76bad4371db5791b44ee0f202b1ba` |
| Repair branch | `ci/translation-pr-validation-repair` |
| Final remote commit | [`3a184b452c7ac3f4204c35030688e57702a8c9a7`](https://github.com/ImaterialC/PriconneRe-TL/commit/3a184b452c7ac3f4204c35030688e57702a8c9a7) |
| Draft repair PR | [PR #85](https://github.com/ImaterialC/PriconneRe-TL/pull/85), targeting `ci/translation-pr-validation` |
| Comparison | [Pinned head → repaired head](https://github.com/ImaterialC/PriconneRe-TL/compare/ae8a376218176854414251f02fc65fc22074a4fc...3a184b452c7ac3f4204c35030688e57702a8c9a7) |

The GitHub connector confirmed that the initial PR branch and `master` matched both supplied SHA pins. PR #84 was one commit ahead of the master checkpoint and not behind it. The designated repair branch did not exist. Original worker ownership was not established, so a separate branch was created from the exact pinned PR head. The original PR branch was rechecked immediately before creation of the draft repair PR and had not advanced.

Direct sandbox `git ls-remote` failed with `Could not resolve host: github.com` (exit 128). GitHub connector reads and branch-scoped commits succeeded instead. The original Python source and tests were reconstructed locally from the connector's pinned file content; `git hash-object` exactly matched the original GitHub blob IDs. Final executable and workflow blob hashes likewise match the remote head. No claim is made that the entire remote repository was cloned or that the complete live translation corpus was tested locally.

The remote comparison reports four commits ahead, zero behind, and exactly four CI files changed. No translation changes, master pushes, modifications of the original PR branch, destructive operations, or merges were performed.

## 2. Six-finding resolution matrix

| # | Finding and focused reproduction | Implemented repair | Disposition |
|---|---|---|---|
| 1 | XU001: baseline `A=\\xff` and `B=ok`; head `A=ok` and `B=\\xff`. The original comparison reported `(new=0, retained=1, resolved=0)`. Relocation between duplicate mapping keys also reproduced. | Fingerprint includes raw-line bytes, relative invalid-byte offset, mapping-key occurrence (including clean mappings) or raw-line occurrence. UTF-8 decoding remains strict and per-line; invalid sequences cannot span ASCII LF. | **Fixed / local PASS.** Both relocations now report one new and one resolved finding; unrelated insertions retain historical findings. |
| 2 | XU002: baseline `JP=first=bad` then `JP=second`; head `JP=first` then `JP=second=bad`. Original comparator reported `(0,1,0)`. | Fingerprint now includes source key, its ordinal among all mapping records for that key, and stable RHS suffix. Existing translation-prefix-edit tolerance is retained. | **Fixed / local PASS.** Reproduction now `(1,0,1)`; prior historical edit test passes. |
| 3 | A failed `git show` from a non-repository returned `b''` under the original `_read_blob`. The original missing-path regression fails. | Removed permissive Git failure handling. `git cat-file blob` requires a successful blob read and reports commit, path and Git error. Only diff status `A` gets an intentionally empty baseline; candidate reads always must succeed. CLI returns 2 on infrastructure errors. | **Fixed / local PASS.** Explicit missing path raises; injected candidate failure returns 2. Existing added-file and rename tests pass. |
| 4 | Original workflow `paths` only selected translation TXT files; validator, tests and workflow-only edits did not match. Also original workflow targeted only `master`. | Added exact validator, test and workflow paths, plus the original CI branch as an integration target. The translation TXT patterns remain. | **Fixed / local structural PASS; hosted run triggered for repair PR.** Local path-match checks cover root and nested translation TXT files and all three infrastructure paths. |
| 5 | Original regression step runs `validator/.github/scripts/test_validate_xunity.py` from the base checkout, which imports the base validator. Initial installation also lacks trusted base validator. | Separate ephemeral `head-tests` job checks out exact PR-head SHA and runs its tests with read-only declared permissions, no secret references and no persisted checkout credentials. Trusted gate still executes base-revision scripts, not head scripts. Initial installation permits code-only PRs when no translation TXT changes exist; translation changes or Git failures fail closed. Manual dispatch does not execute head scripts. | **Fixed / local PASS; hosted PASS.** Workflow-shell fixtures test bootstrap and trusted separation; both hosted jobs completed successfully. |
| 6 | Original workflow used two `fetch-depth: 0` checkouts, although the trusted script checkout requires no ancestry. | Trusted validator checkout and PR-head regression checkout use depth 1; only candidate-data checkout uses depth 0 for merge-base and historical blobs. | **Fixed / local structural PASS; hosted PASS.** One full-history checkout remains; both checkout strategies succeeded. |

Fingerprint caveat: source files provide no persistent record IDs. Same-key records that are indistinguishable or reordered can shift ordinal identity; editing a malformed raw line can conservatively make its UTF-8 finding new. This is documented in the README. The repairs target the reproduced cross-record conflations, not a claim of perfect identity across arbitrary record permutations.

## 3. Changed files and remote commits

| Commit | File | Summary |
|---|---|---|
| [`fdbdedc036528991bf036df2bb15a3798de1711c`](https://github.com/ImaterialC/PriconneRe-TL/commit/fdbdedc036528991bf036df2bb15a3798de1711c) | `.github/scripts/validate_xunity.py` | Occurrence-aware fingerprints; explicit Git errors and added-file handling |
| [`8151e6a816cc1a2303119aff54bc60ae63323860`](https://github.com/ImaterialC/PriconneRe-TL/commit/8151e6a816cc1a2303119aff54bc60ae63323860) | `.github/scripts/test_validate_xunity.py` | Six additional focused regressions |
| [`4ad3dfe0fb4fc2275cb75c53467d56e5d41a9c35`](https://github.com/ImaterialC/PriconneRe-TL/commit/4ad3dfe0fb4fc2275cb75c53467d56e5d41a9c35) | `.github/workflows/translation-validation.yml` | Trigger expansion, isolated head tests, bootstrap guard, reduced fetch depth |
| [`3a184b452c7ac3f4204c35030688e57702a8c9a7`](https://github.com/ImaterialC/PriconneRe-TL/commit/3a184b452c7ac3f4204c35030688e57702a8c9a7) | `.github/scripts/README.md` | CI trust model, triggers, fingerprint limitations and error behavior |

Remote comparison totals: four changed files, 151 additions and 58 deletions. The following hashes were retrieved again from the final commit; the first three also match `git hash-object` in the local test sandbox:

| File | Verified final blob SHA |
|---|---|
| `validate_xunity.py` | `058c0d1c82381c18f41f36c45056624b516b7431` |
| `test_validate_xunity.py` | `14a6f7418aebf4a0c22f5c11b88b5b2e16679b01` |
| `translation-validation.yml` | `35fce0e2820f1dac3821301440ba5c57aa1d9224` |
| `README.md` | `1e9cfa00a48bbe011c4a1ecb20093a21abe25bf6` (remote only) |

## 4. Local verification

Environment: Python 3.13.5, Git 2.47.3, PyYAML 6.0.3. Hosted workflow requests Python 3.12. Tests run against local copies with verified Git blob hashes and temporary real Git repositories.

### 4.1 Original regression suite

```sh
python .github/scripts/test_validate_xunity.py
```

Original blob IDs: `2b646774e0d4cd6b6578aca86cb64679cc80663d` (validator), `d9b4832c69f6507428d6be9f500ee693f47a9242` (tests). Original result: 13 tests, PASS, 1.506s.

### 4.2 Red/green targeted regressions

The modified test suite was first exercised against the original pinned validator in an isolated directory, using the original validator filename and the new test filename alongside it:

```sh
python /tmp/<isolated-red-test-directory>/test_validate_xunity.py
```

Actual result: 19 tests, four failures, exit 1. Failing tests:

- `test_blob_read_failure_is_explicit`
- `test_duplicate_key_rhs_relocation_is_new`
- `test_invalid_utf8_relocation_between_duplicate_keys_is_new`
- `test_invalid_utf8_relocation_between_records_is_new`

Then the repaired validator and new suite were exercised together:

```sh
python .github/scripts/test_validate_xunity.py
```

```text
Ran 19 tests in 0.443s
OK
```

Final result: **19/19 PASS**, exit 0. The six new test cases cover both UTF-8 relocations, duplicate-key RHS relocation, unrelated insertion stability, explicit missing blob, and CLI infrastructure failure. The retained tests exercise added translation files, rename handling, merge-base when master advances, syntax escapes, changed-file scoping and historical findings.

### 4.3 Workflow and Git fixture checks

Executed Python/PyYAML `BaseLoader` checks on the actual workflow, then used temporary Git repositories with the trusted job's literal YAML `run` script executed through `bash -c`. The test environment set `BASE_REF`, `HEAD_REF` and `EVENT_NAME`, with separate `repo` and `validator` directories. The candidate repo contained poison Python scripts that would raise if the trusted job executed them. The local checks are a workflow-shell simulation, not GitHub's scheduler or an actionlint run.

| Test | Observed result |
|---|---|
| YAML loads; integration/master branches; exact head ref; precisely one full-history checkout | PASS |
| Local path matches for root TXT, nested TXT, validator, test and workflow | 5/5 PASS |
| Bootstrap: validator/workflow-only changes | Exit 0, explicit no-translation message |
| Bootstrap: translation change, missing trusted validator | Exit 2 |
| Bootstrap: invalid ref | Exit 2 |
| Manual dispatch: missing trusted validator | Exit 2 |
| Trusted gate: infrastructure-only changes with candidate poison scripts | Exit 0; candidate scripts not executed |
| Trusted gate: translation-only malformed RHS | Exit 1; new finding detected |
| Trusted gate: translation-only valid edit | Exit 0 |

Seven shell integration scenarios passed. These checks were executed locally as an inline fixture harness, not added as a separate committed workflow-test file. Hosted trigger behavior for translation-only changes has not been independently demonstrated; the local fixture and configured globs establish the intended behavior. No actual translation file was edited in the remote repository.

## 5. Hosted GitHub Actions verification

**Hosted PASS — completed successfully.**

- Workflow: [Translation Validation run #1 (49387033388)](https://github.com/ImaterialC/PriconneRe-TL/actions/runs/49387033388)
- Event: `pull_request`; queried by exact head `3a184b452c7ac3f4204c35030688e57702a8c9a7`.
- Final workflow response: `status=completed`, `conclusion=success`.
- [PR-head regression job (152000758912)](https://github.com/ImaterialC/PriconneRe-TL/actions/runs/49387033388/job/152000758912): completed, success. Exact SHA checkout and all 19 tests independently confirmed in logs.
- [Trusted validation job (152000758191)](https://github.com/ImaterialC/PriconneRe-TL/actions/runs/49387033388/job/152000758191): completed, success. Exact base and candidate checkout, 13 trusted-base regression tests, zero changed translation files.
- Exact-head `push` run query returned no runs. This is expected because this workflow is configured for pull requests and manual dispatch, not push.

Extracted exact-head job log evidence (UTC):

```text
2026-12-14T20:38:17.6909782Z 3a184b452c7ac3f4204c35030688e57702a8c9a7
2026-12-14T20:38:21.5622451Z Ran 19 tests in 1.198s
2026-12-14T20:38:21.5622680Z OK
```

Trusted job log evidence (UTC):

```text
2026-12-14T20:39:08.9396696Z   BASE_REF: ae8a376218176854414251f02fc65fc22074a4fc
2026-12-14T20:39:08.9397108Z   HEAD_REF: 3a184b452c7ac3f4204c35030688e57702a8c9a7
2026-12-14T20:39:09.9637713Z Ran 13 tests in 0.141s
2026-12-14T20:39:10.0216010Z Changed translation text files: 0
2026-12-14T20:39:10.0216491Z Summary: checked=0, historical=0, resolved=0, new=0
2026-12-14T20:39:10.0217112Z PASS: no newly introduced XUnity translation findings.
```

The hosted infrastructure-only repair PR demonstrates that the expanded workflow triggers work and that the exact head code is tested. Its trusted validation is a zero-translation-change check, not a hosted full-corpus scan or a hosted translation-only regression. The translation-only cases were exercised locally as described above.

## 6. Remaining limitations, integration gates and decision

- The repair PR is open and draft. No merge was performed. GitHub initially reported `mergeable: false`, but the final fresh PR metadata reports `mergeable: true`, exact base `ae8a376218176854414251f02fc65fc22074a4fc` and exact head `3a184b452c7ac3f4204c35030688e57702a8c9a7`. Draft status and lead authorization remain the integration gate, not a known merge conflict.
- Hosted status and job logs are PASS at the exact final repair head. Local execution used Python 3.13.5 rather than hosted Python 3.12; the hosted PR-head job independently passed all 19 tests. Full remote-corpus verification was unavailable because direct Git networking failed; connector access allowed exact source verification and remote commits.
- A `pull_request` workflow can itself be modified by a PR. The implemented workflow declares minimal permissions, no secret references, and separates runners, but this does not independently enforce immutable workflow policy against malicious changes to YAML, particularly from same-repository contributors. Lead must review workflow changes and enforce branch protection/required checks as appropriate; repository policy was not modified. No `pull_request_target` or privileged execution was introduced.
- The initial-installation exception was necessary because the pinned master predates the validator; it only passes code-only PRs, and both jobs should be required for infrastructure integration. After installation, trusted validation will use the merged base revision. The repair PR's trusted gate necessarily still runs the original base validator; new tests execute the repaired head in the other job.
- GitHub path-filter scheduling limitations (including changed-file limits) and exact hosted fork-head checkout behavior were not independently tested. Do not interpret local glob matching as evidence of those scheduler behaviors.

**Final recommendation: READY FOR INTEGRATION** of draft repair PR #85 into PR #84's branch, subject to Project Lead review and authorization. No unresolved implementation blocker was found within the assigned scope. All six findings received implementation and local evidence; the exact-head hosted workflow passed both jobs. After integration of PR #85, re-run the updated PR #84 gate against master before considering a master merge. No automatic merge is authorized or performed.
