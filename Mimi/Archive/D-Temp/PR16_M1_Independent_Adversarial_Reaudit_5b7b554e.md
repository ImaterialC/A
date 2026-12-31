# Independent Adversarial Re-Audit — Leave-it-to-Mimi PR \#16

**Audit date:** 2026-12-14  
**Mode:** Read-only independent adversarial re-audit  
**Repository:** `ImaterialC/Leave-it-to-Mimi`  
**PR:** [\#16 — M1: add master-v1 bootstrap, audited snapshot restore and read-only TL inventory](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/16)  
**Exact audited HEAD:** `5b7b554ecad9b916ee092ef2f81c48e65e46fe17`  
**Prior audited HEAD:** `df6058f0c26e984d3cb119ab16bb70a0ca412390`  
**Branch parent:** `7393a2f8099c5e0ff36628ba15a94ae41280c68f`  
**Main / PR base:** `824648a5ade83bef6ecf9849ec990bae1adbed7d`

# Final verdict: REVISE

There is one P1 blocker: malformed, non-null action-slot references can still be treated as complete mechanics evidence and pass the routing/review/compile eligibility chain. There are also P2 gaps in strict Gate 6 evidence/route-limit typing, splitter syntax coverage, and owner-slot coercion.

## 1. Executive summary

The exact requested SHA is the current PR \#16 head. The PR remains **open, draft, and unmerged**; its base SHA is the requested main baseline. The correction is exactly one commit after the prior audited SHA and changes the claimed ten files.

Exact-HEAD GitHub Actions run `49332665463` completed successfully on both Ubuntu and Windows with Python 3.12. Repository hygiene, Ruff, and the synthetic test-suite steps all passed on both platforms. CI success does not cover the malformed mechanics-reference, float owner-slot, or route-budget type counterexamples described below.

The correction closes the ordinary null/missing-reference mechanics cases, empty projection handling, output-path containment cases, archive ordering metadata, and per-rule regex worker isolation. It does **not** fully close F-01, F-02, F-04, or F-06.

### Disposition table

| Finding                                                | Disposition  | Evidence classification | Result                                                                                                                                                                                                                                                                 |
|--------------------------------------------------------|--------------|-------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| F-01 — incomplete skill propagation                    | **REOPENED** | **DISPROVEN**           | Ordinary null/missing cases propagate correctly, but a malformed non-null non-integer action slot is silently omitted from `refs` and does not mark the skill incomplete.                                                                                              |
| F-02 — Gate 6 evidence applicability                   | **PARTIAL**  | **DISPROVEN**           | Exact UI-context matching and wildcard/fallback isolation are correct, but Gate 6 compares `evidence.limit == budget` without exact type validation; bool/float evidence limits can pass. Route budgets are also coerced.                                              |
| F-03 — empty JP/display pair handling                  | **CLOSED**   | **VERIFIED (executed)** | Empty JP + empty display pairs do not create `MISSING_JP`, discard `complete_fields`, or emit a bogus provider status. Populated-display missing-JP rows remain represented.                                                                                           |
| F-04 — splitter regex compilation and worker isolation | **PARTIAL**  | **DISPROVEN**           | The worker’s per-rule `invalid` handling and deadline accounting are correct. A valid .NET global inline option such as `(?i)` becomes a Python compile failure after the textual anchor is prepended, so that rule is downgraded to unverified rather than evaluated. |
| F-05 — configured output path safety                   | **CLOSED**   | **VERIFIED (executed)** | Traversal, symlink/junction aliases, invalid parents, and unsafe output targets are rejected; safe relative, absolute-under-root, and nonexistent output paths are accepted in the tested cases.                                                                       |
| F-06 — owner sentinel exclusion                        | **REOPENED** | **DISPROVEN**           | Negative/zero values are excluded, but `_to_positive_int()` truncates fractional floats into valid positive IDs and does not catch `OverflowError` for infinity.                                                                                                       |
| F-07 — ordering metadata and runtime status            | **CLOSED**   | **VERIFIED (executed)** | Reported outer-source and archive-member order matches the scanner’s actual sort keys; `runtime_status` remains `NOT_TESTED`.                                                                                                                                          |

**Evidence classification meanings**

- **VERIFIED (executed):** exact-HEAD CI/test evidence exercises the relevant behavior.
- **SUPPORTED (static):** source inspection supports the behavior, but the exact edge is not covered by an executed project test.
- **DISPROVEN:** a concrete counterexample contradicts the claimed closure.
- **UNVERIFIED:** required private corpus, local database, or external runtime oracle was unavailable.

## 2. Exact-head integrity and CI

### 2.1 PR and commit identity

GitHub PR metadata confirms:

- PR \#16 `head_sha`: `5b7b554ecad9b916ee092ef2f81c48e65e46fe17`
- PR \#16 `base_sha`: `824648a5ade83bef6ecf9849ec990bae1adbed7d`
- Head branch: `feat/m1-master-v1-steward-inventory`
- State: `open`
- Draft: `true`
- Merged: `false`
- Mergeable: `true`

The comparison `df6058f0c26e984d3cb119ab16bb70a0ca412390...5b7b554ecad9b916ee092ef2f81c48e65e46fe17` reports exactly one commit ahead and exactly ten changed files:

| File                                    | Additions | Deletions |
|-----------------------------------------|----------:|----------:|
| `src/mimi/extract/catalog.py`           |         4 |         1 |
| `src/mimi/extract/mechanics.py`         |        25 |        16 |
| `src/mimi/workflow/glossary_matcher.py` |         9 |         2 |
| `src/mimi/workflow/validator.py`        |         7 |         1 |
| `src/mimi/xuat/auditor.py`              |         4 |         8 |
| `src/mimi/xuat/regex_rules.py`          |        26 |        11 |
| `src/mimi/xuat/scanner.py`              |        31 |         8 |
| `tests/unit/test_m1_inventory.py`       |       102 |         0 |
| `tests/unit/test_recovery.py`           |       109 |         3 |
| `tests/unit/test_validator.py`          |        23 |         0 |

References:

- [Exact HEAD commit](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/5b7b554ecad9b916ee092ef2f81c48e65e46fe17)
- [Correction delta](https://github.com/ImaterialC/Leave-it-to-Mimi/compare/df6058f0c26e984d3cb119ab16bb70a0ca412390...5b7b554ecad9b916ee092ef2f81c48e65e46fe17)
- [Full PR comparison against main](https://github.com/ImaterialC/Leave-it-to-Mimi/compare/824648a5ade83bef6ecf9849ec990bae1adbed7d...5b7b554ecad9b916ee092ef2f81c48e65e46fe17)

### 2.2 Exact-HEAD GitHub Actions

Workflow run: [49332665463](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/49332665463)

| Platform job                |         Job ID | Python  | Hygiene | Ruff | Synthetic tests    | Conclusion  |
|-----------------------------|---------------:|---------|---------|------|--------------------|-------------|
| `Validate (ubuntu-latest)`  | `151805806535` | 3.12.16 | PASS    | PASS | PASS, reached 100% | **success** |
| `Validate (windows-latest)` | `151805807130` | 3.12.10 | PASS    | PASS | PASS, reached 100% | **success** |

Both jobs completed all required steps. The retrieved `pytest -q --tb=short` logs show progress reaching 100% with no failure output. The logs did not expose a reliable explicit test-count summary, so this report does not independently assert the PR description’s claimed test count.

The Windows log includes a platform-specific skip marker. It does not indicate a failed job.

## 3. Protected-file and hard-invariant verification

### 3.1 Byte-identical protected files

Git blob IDs were fetched at both the exact HEAD and branch parent `7393a2f8099c5e0ff36628ba15a94ae41280c68f`.

| Protected file                                        | HEAD blob                                  | Parent blob                                | Result             |
|-------------------------------------------------------|--------------------------------------------|--------------------------------------------|--------------------|
| `pyproject.toml`                                      | `6f6dc07c14e24011e50990097e88439afc686518` | `6f6dc07c14e24011e50990097e88439afc686518` | **BYTE-IDENTICAL** |
| `src/mimi/masterio/readonly.py`                       | `c82e8c7f13c4de1a06e3a8c2f70f6091a8f5adc7` | `c82e8c7f13c4de1a06e3a8c2f70f6091a8f5adc7` | **BYTE-IDENTICAL** |
| `config/adapters_derived_v1.json`                     | `d917e10651e94a8dad7aeae8254dc9dd276e6224` | `d917e10651e94a8dad7aeae8254dc9dd276e6224` | **BYTE-IDENTICAL** |
| `src/mimi/masterio/profiles/adapters_derived_v1.json` | `d917e10651e94a8dad7aeae8254dc9dd276e6224` | `d917e10651e94a8dad7aeae8254dc9dd276e6224` | **BYTE-IDENTICAL** |

The branch-parent-to-HEAD Git comparison lists only `src/mimi/state/migrations/0006_recovery_steward_foundation.sql` as a migration change, with status `added`. No existing migration `0001`–`0005` is in the changed-file set. Their unchanged status is therefore supported by the Git comparison; individual blob IDs for those five files were not separately retrieved.

### 3.2 Python 3.12 and standard-library runtime

The exact-HEAD CI jobs both use Python 3.12. The protected `pyproject.toml` is byte-identical to the branch parent, and the new runtime code inspected in the correction uses Python standard-library modules and internal Mimi modules. No new runtime package dependency was introduced by the correction delta.

### 3.3 `tl audit` read-only behavior

Static call-path inspection supports the read-only invariant:

- `mimi.xuat.auditor.audit_connection()` checks DB/sidecar state, opens SQLite with `mode=ro&immutable=1`, enables `PRAGMA query_only=ON`, and starts a read transaction.
- `audit()` performs SELECT-only DB reads and calls `scan_tl_root()` for bounded read-only filesystem scanning.
- `scan_tl_root()` reads text and ZIP inputs; it does not create, replace, delete, or rewrite files.
- CLI `_cmd_audit()` dispatches to `audit()` and returns its summary; it does not dispatch to `index_tl_root()` or another writer.
- The recovery test checks `PRAGMA query_only`, verifies a DELETE attempt fails, and compares filesystem state before and after audit.

Executed evidence: `tests/unit/test_recovery.py:340-380`.

This supports zero State DB writes and zero TL-tree writes during `tl audit`. No actual private production database was available for a live end-to-end run.

No code path in the `tl audit` command mutates `PriconneRe-TL`; the command scans the supplied TL tree read-only. This audit itself made no repository, Git, PR, or external-repository changes.

## 4. Detailed findings

### F-01 — incomplete-skill propagation

**Disposition: REOPENED — DISPROVEN — P1**

What is now correct:

- `Mechanics` constructs `incomplete_skills` and a parent map for positive integer action references.
- A skill is marked incomplete for missing positive action references, SQL NULL action slots, incomplete RF windows, or NULL fields in referenced action rows.
- `skill_action` mechanics becomes incomplete when any known parent skill is incomplete.
- `create_batches()` skips `skill_data` and `skill_action` entries unless the current binding has `mechanics_status='OBSERVED'`.
- `transition_work_state()` rejects REVIEWED/APPROVED transitions unless mechanics are OBSERVED and the digest/review conditions pass.
- Migration `0006`’s `v_compiled` view requires an OBSERVED exact binding and matching reviewed mechanics digest for `skill_data` and `skill_action`.

Executed normal-path coverage:

`tests/unit/test_recovery.py:398-443` parametrizes three damage cases: a NULL skill action slot, a NULL RF window bound, and a NULL `skill_action.action_value_7`. It confirms the shared action retains both parents, receives `INCOMPLETE`, is skipped by automatic routing, and cannot transition to REVIEWED.

The `v_compiled` view guard is at `src/mimi/state/migrations/0006_recovery_steward_foundation.sql:140-145`; the workflow guard is at `src/mimi/state/transitions.py:270-300`.

**Remaining P1 bypass**

`src/mimi/extract/mechanics.py:109-127` constructs `refs` using only values satisfying `isinstance(v, int) and v > 0`. The incomplete predicate checks `missing_refs`, `None` values, RF NULLs, and NULL action-row values. It does not reject a populated action slot whose value is a non-integer or non-integral REAL.

Counterexample:

``` python
row = {"action_1": 900000101.5}
refs = sorted({v for v in row.values() if isinstance(v, int) and v > 0})
# refs == []
# None is not in row.values(), so the incomplete predicate is false.
```

SQLite INTEGER affinity does not prevent this input: an INTEGER-affinity column can store a fractional REAL. A local SQLite reproduction inserted `900000101.5` into an INTEGER-affinity column and read back `(900000101.5, 'real')`.

Consequences:

1.  The malformed slot is omitted from `refs` and from the parent map.
2.  `missing_refs` remains empty.
3.  The skill is not added to `incomplete_skills`.
4.  Its `skill_data` binding can be reported `OBSERVED`.
5.  If the malformed slot was intended to reference a shared action, that parent is absent from the action’s parent set; the shared `skill_action` may therefore also remain `OBSERVED`.
6.  Batch routing, the REVIEWED/APPROVED transition guard, and `v_compiled` all trust the false `OBSERVED` status.

A nonnumeric text slot such as `"not-an-action-id"` has the same omission behavior. This is not covered by the current three NULL-damage test cases.

**Fix intent:** distinguish documented sentinels (such as the schema’s intentional zero/negative values) from malformed populated values. Any populated action slot that is neither an allowed sentinel nor an exact positive integer must mark the owning skill `INCOMPLETE`, preserve the raw value in evidence, and propagate that status to all valid dependent/shared action rows. Add REAL and text counterexamples and assert routing, transition, and `v_compiled` exclusion.

Source links:

- [mechanics.py:109-153](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/extract/mechanics.py#L109-L153)
- [batch_builder.py:267-282](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/workflow/batch_builder.py#L267-L282)
- [transitions.py:270-300](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/state/transitions.py#L270-L300)
- [0006 migration v_compiled guard](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/state/migrations/0006_recovery_steward_foundation.sql#L140-L145)

### F-02 — Gate 6 applicability, limits, routing inheritance, and policy hash

**Disposition: PARTIAL — DISPROVEN (static counterexample) — P2 residual**

Verified correct:

- `UI_CONTEXT_FIELDS` contains the seven required applicability fields: `build`, `component`, `font`, `scale`, `resolution`, `resizer_state`, and `effective_version`.
- `UI_EVIDENCE_FIELDS` extends those fields with `evidence_ref`, `reviewer`, `verified`, and `limit`.
- Gate 6 requires `verified is True`.
- Every UI context field must exactly equal its evidence counterpart.
- All non-limit/non-verified evidence fields must be nonblank strings.
- `routing_for()` removes `ui_evidence` from global fallback and table-default data, and removes it from wildcard-field winners. Only the winning exact field rule can supply evidence for its own explicit budget.
- `validator_policy_sha256()` projects `UI_EVIDENCE_FIELDS` and the budget fields into the policy hash.

**Core limit-type gap**

Gate 6 does **not** check the exact type of `evidence["limit"]`. At `src/mimi/workflow/validator.py:662-668`, it checks `evidence.get("limit") == budget`. Python equality permits bool and float values to compare equal to integers:

``` python
True == 1       # True
180.0 == 180    # True
```

Thus, if the effective budget is `1`, `evidence.limit=True` can satisfy the equality check. Likewise, a float evidence limit such as `180.0` can match an integer budget of `180`. With `verified=True`, exact matching UI context, and all required evidence strings present, Gate 6 can emit a hard `G6_UI_BUDGET_EXCEEDED` error using a non-integer/bool evidence limit.

The policy hash includes the raw `limit` field, but hashing is not type validation. A bool/float can be hashed as its raw JSON type while the validator accepts it through numeric equality.

Executed test coverage: `tests/unit/test_validator.py:390-441` verifies mismatched context fields do not hard-fail, exact context does, table/wildcard evidence does not leak into the exact route, and incomplete evidence does not hard-fail. It uses an integer limit and does not test bool or float evidence limits.

**Additional route-budget coercion**

The route budget itself is also coerced:

- `src/mimi/workflow/validator.py:654`: `budget = int(route.get(...))`
- `src/mimi/workflow/batch_builder.py:329`: batch metadata also applies `int(...)`.
- `src/mimi/workflow/glossary_matcher.py:93-99`: the default budget is checked with `isinstance(value, int)`, which accepts `True` because `bool` subclasses `int`. Nested table/rule budgets are not type-validated there.

Counterexamples from Python’s actual conversion behavior:

``` python
int(True)     # 1
int(180.9)    # 180
int("180")    # 180
```

Therefore an invalid route threshold such as `min_ui_char_budget=True` can become an effective budget of `1`. This compounds the evidence-limit equality issue: even an integer `evidence.limit: 1` can authorize a hard Gate 6 failure against a bool route threshold. The hash records raw policy values but does not validate or canonicalize their effective integer semantics.

**Fix intent:** require `type(evidence.get("limit")) is int`; validate default, table, and rule `min_ui_char_budget` values with `type(value) is int` and a documented positive/range policy. Do not coerce bool, float, or string values. Reject invalid config or keep the gate untested; make the policy hash use the same validated effective values.

Source links:

- [glossary_matcher.py:104-180](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/workflow/glossary_matcher.py#L104-L180)
- [glossary_matcher.py:219-255](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/workflow/glossary_matcher.py#L219-L255)
- [validator.py:654-678](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/workflow/validator.py#L654-L678)
- [glossary_matcher.py config type validation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/workflow/glossary_matcher.py#L77-L99)

### F-03 — empty JP/display pairs and `MISSING_JP`

**Disposition: CLOSED — VERIFIED (executed)**

`catalog.py:209-230` now sanitizes the display projection with `is_extractable_text()` before deriving `display_status`. When the Japanese source projection is empty:

- An empty/blank display pair is treated as an empty slot.
- It does not discard the field from `complete_fields`.
- It does not emit `MISSING_JP`.
- It does not emit `OBSERVED_PROVIDER_UNAUTHENTICATED`.

A populated display value with a missing Japanese projection still discards that field from `complete_fields` and emits a `MISSING_JP` binding with the populated display and unauthenticated provider status.

Executed tests:

- `tests/unit/test_recovery.py:216-249` verifies populated-display missing-JP behavior, four provider projection fields, and the `MISSING_JP` row.
- `tests/unit/test_recovery.py:459-486` verifies empty JP/display pairs do not poison `complete_fields` and do not suppress the mass-removal circuit breaker.

No F-03 blocker found.

Source links:

- [catalog.py:209-230](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/extract/catalog.py#L209-L230)
- [crosswalk test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/tests/unit/test_recovery.py#L216-L249)
- [empty projection test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/tests/unit/test_recovery.py#L459-L486)

### F-04 — splitter anchoring, regex compilation order, worker isolation, and indeterminate reporting

**Disposition: PARTIAL — DISPROVEN (valid-syntax coverage gap)**

Verified correct:

- `SPLITTER_REGEX` textual anchors are now added before `translate_dotnet_regex()`.
- `re.compile()` is performed before `_has_nested_repeats()`, so malformed Python-translated syntax is rejected before the nested-repeat parser runs.
- The worker catches per-rule `re.error`, `OverflowError`, `RecursionError`, and `ValueError`, sends an `invalid` message, and continues to later rules.
- The parent records that rule in `unverifiable`, clears `current_rule`, and does not count it as a timeout.
- `auditor.py` adds `len(result.unverifiable)` to `RULE_EVALUATION_INDETERMINATE`.
- The new test simulates a stale rule marked verifiable but carrying an invalid pattern; the invalid rule becomes indeterminate while the following valid rule still evaluates. `evaluated_count == 1` and `timed_out_count == 0`.

**Valid .NET syntax coverage gap**

`tests/unit/test_m1_inventory.py:28-30` explicitly tests `sr:(?i)foo` and expects the pattern `^(?i)foo$` to be unverified. `(?i)` is a valid .NET global inline option. `translate_dotnet_regex()` passes this option syntax through, but prepending `^` moves the global option away from the start of the Python pattern. Python `re.compile()` rejects it with “global flags not at the start of the expression.”

The resulting status is conservative (`UNVERIFIED_RULE`), not a false match. The per-rule worker isolation is an improvement: this unsupported rule no longer poisons all remaining regex work. Nevertheless, a valid .NET splitter rule loses candidate coverage because of the anchor/translation interaction. The test currently codifies that loss rather than testing a flag-preserving translation.

There is also an intentional approximation visible in the test: `foo|bar` becomes `^foo|bar$`, and the test expects matches for `foobarX` and `Xbar`. That is not a full-string grouped expression such as `^(?:foo|bar)$`. The code labels results `sr_candidate`, and `runtime_status` remains `NOT_TESTED`, so these candidates do not establish runtime parity.

This matters because `docs/CODEC_SPEC.md` and ADR-0014 require an external .NET oracle for splitter-anchor semantics and require unsupported behavior to remain indeterminate. No runtime parity claim is made by the current output, but valid inline-option coverage remains incomplete.

**Fix intent:** preserve .NET inline-option semantics when applying anchors (for example, move leading global options before anchors or translate them to scoped groups where semantics are equivalent). Keep unsupported patterns explicitly indeterminate. Add tests for global and scoped inline options, alternation behavior, and one invalid rule followed by multiple valid rules under the deadline.

Source links:

- [regex_rules.py:510-568](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/xuat/regex_rules.py#L510-L568)
- [regex_rules.py:604-753](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/xuat/regex_rules.py#L604-L753)
- [regex_rules.py:775-820](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46/src/mimi/xuat/regex_rules.py#L775-L820)
- [splitter and worker test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/tests/unit/test_m1_inventory.py#L16-L42)
- [CODEC_SPEC.md](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/824648a5ade83bef6ecf9849ec990bae1adbed7d/docs/CODEC_SPEC.md#L15-L23)
- [ADR-0014](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/824648a5ade83bef6ecf9849ec990bae1adbed7d/docs/adr/ADR-0014-shipped-xuat-parity-and-cutover-contracts.md)

### F-05 — `_output_relative_path()` containment and false rejection

**Disposition: CLOSED — VERIFIED (executed)**

`scanner.py:800-825` validates the configured output before resolution, rejects traversal and unsafe path components, resolves through `ensure_within_root()`, rejects file-as-parent and directory targets, and returns a root-relative POSIX path.

`_resolve_tl_scan_root()` rejects symlink/reparse components along the root and canonical subpath. `ensure_within_root()` rejects link components and verifies resolved containment. On Windows, `Path.relative_to()` uses Windows path comparison semantics; a `PureWindowsPath` reproduction confirms drive-letter casing differences do not prevent a valid relative path.

Executed tests:

- `test_output_containment_and_canonical_exclusion` checks traversal variants, outside absolute paths, invalid parent/file cases, valid relative paths with both separators, absolute paths under root, and safe nonexistent output paths without creating directories.
- `test_output_alias_rejected_before_discovery` uses a symlink on POSIX and a directory junction on Windows, and verifies rejection before source discovery.

No containment bypass was found in the requested cases.

The validator deliberately rejects colon-containing components, Windows-reserved names, and trailing dots/spaces even on POSIX. That is a conservative cross-platform portability restriction, not a containment bypass. If arbitrary POSIX-only filenames are intended to be supported, that policy should be documented or narrowed.

Source links:

- [scanner.py:132-192](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/xuat/scanner.py#L132-L192)
- [scanner.py:800-842](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/xuat/scanner.py#L800-L842)
- [config.py:56-85](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/config.py#L56-L85)
- [output path tests](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/tests/unit/test_m1_inventory.py#L45-L86)

### F-06 — negative/zero/non-integer owner sentinels and raw evidence

**Disposition: REOPENED — DISPROVEN — P2**

The new mechanics owner construction correctly uses `_to_positive_int()` instead of raw truthiness, so `None`, bool, zero, negative values, and nonnumeric strings are excluded. The test `test_negative_slot_is_not_an_owner` verifies a negative slot is not added to `owners` and that the `skill_data.action_1` raw slot remains in `evidence["slots"]`.

However, `_to_positive_int()` at `src/mimi/extract/relations.py:85-92` does this:

``` python
parsed = int(value)
return parsed if parsed > 0 else None
```

That is not an exact-integer validator.

Executed counterexamples using the source helper logic:

``` python
_to_positive_int(900000101.75)  # 900000101
_to_positive_int(float("inf"))  # raises OverflowError
```

SQLite INTEGER affinity can retain a fractional REAL, so this is not limited to an artificial Python-only input. A fractional `unit_skill_data` owner slot can be truncated into a different positive skill ID and falsely assigned to that skill. The same helper is used for `unit_id`, skill IDs, RF IDs, and action IDs in the relation graph. `OverflowError` is not caught and can abort extraction on an infinite REAL value.

The current test covers only `-1`; it does not test zero, fractional REAL, infinity, or a nonnumeric text value.

**Raw evidence qualification:** `Mechanics` retains the `skill_data` action-slot values in `evidence["slots"]`, as the test confirms. It does not serialize the raw `unit_skill_data` owner-slot values separately; it retains only the accepted owner associations. If “preserving raw slot evidence” includes the rejected owner-slot sentinel itself, that part is not currently demonstrated or retained.

**Fix intent:** require an exact positive integer value (excluding bool) for owner and identity IDs, or explicitly validate integral finite numeric values if the source contract permits them. Do not silently truncate fractional REAL values. Catch overflow if coercion remains. Preserve raw owner-slot values separately from normalized owner associations. Add tests for negative, zero, bool, fractional REAL, nonnumeric text, infinity, and the raw-evidence payload.

Source links:

- [relations.py:85-92](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/extract/relations.py#L85-L92)
- [mechanics.py owner construction](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/extract/mechanics.py#L84-L108)
- [negative sentinel test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/tests/unit/test_recovery.py#L446-L456)

### F-07 — structured ordering and `runtime_status`

**Disposition: CLOSED — VERIFIED (executed)**

The scanner’s actual ordering is:

- Outer sources: `sources.sort()` with key `(p.suffix.lower() == ".zip", relative_path.upper(), p.as_posix())`, `reverse=True`. This is ZIP before TXT, descending uppercase relative path, with a deterministic path tie-breaker.
- Archive members: `sorted(infos, key=lambda item: (item.filename, item.header_offset))`, ascending filename then ascending header offset.

The auditor reports:

``` json
{
  "outer_sources": "ZIP before TXT, descending uppercase path approximation",
  "archive_members": "ascending filename, then ascending header offset"
}
```

and keeps `runtime_status` equal to `NOT_TESTED`.

The metadata accurately describes the scanner’s Python approximation and does not claim .NET `OrdinalIgnoreCase` parity. That distinction is required by ADR-0014 and `CODEC_SPEC.md`.

Executed tests:

- `tests/unit/test_m1_inventory.py:89-102` verifies ZIP-before-TXT and sorted archive-member output independently of ZIP insertion order.
- `tests/unit/test_recovery.py:361-375` verifies `runtime_status == "NOT_TESTED"` and exact ordering metadata.

No F-07 issue found.

Source links:

- [scanner archive-member sort](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/xuat/scanner.py#L403-L480)
- [scanner outer-source sort](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/xuat/scanner.py#L828-L842)
- [auditor ordering/runtime fields](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/src/mimi/xuat/auditor.py#L212-L216)
- [archive order test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5b7b554ecad9b916ee092ef2f81c48e65e46fe17/tests/unit/test_m1_inventory.py#L89-L102)

## 5. Ranked findings and fix priorities

### P1 — blocking residual: malformed action references can pass mechanics as OBSERVED

**Path/lines:** `src/mimi/extract/mechanics.py:109-127`, with downstream enforcement at `batch_builder.py:267-282`, `transitions.py:270-300`, and migration `0006:140-145`.

**Failure mechanism:** populated non-integer/non-integral action-slot values are filtered out of `refs`, but are not classified as missing or incomplete. A malformed parent reference is absent from the shared-action parent set and does not poison the parent’s mechanics status.

**Counterexample:** `skill_data.action_1 = 900000101.5` (REAL in SQLite INTEGER-affinity storage) or `"not-an-action-id"` yields no positive integer ref and no NULL predicate. The skill remains OBSERVED.

**Fix intent:** strict action-slot validation, explicit sentinel handling, raw-value preservation, and propagation tests covering routing, REVIEWED/APPROVED transitions, and `v_compiled`.

**Delta classification:** residual gap in the new M1 mechanics propagation implementation; not a private-corpus finding.

### P2 — correction-delta owner mapping regression: fractional owner slots truncate

**Path/lines:** new use in `src/mimi/extract/mechanics.py:92,96`; coercion in `src/mimi/extract/relations.py:85-92`.

**Failure mechanism:** the new Mechanics owner map passes owner-slot values through a helper that converts with `int()`. A fractional REAL is truncated and can become a different positive skill ID, creating a false owner association. The previous raw-key owner mapping would not have matched a fractional float to the integer skill key.

**Counterexample:** owner slot `900000101.75` becomes `900000101`; `float("inf")` raises uncaught `OverflowError`.

**Fix intent:** exact integer validation or explicitly validated integral finite values; preserve raw owner-slot evidence; catch overflow; add the complete sentinel/type matrix.

**Delta classification:** newly exposed by the correction’s new Mechanics owner-map use of the permissive helper.

### P2 — Gate 6 accepts bool/float evidence limits and coerces route budgets

**Path/lines:** `src/mimi/workflow/validator.py:654,662-668`, `src/mimi/workflow/batch_builder.py:329`, `src/mimi/workflow/glossary_matcher.py:93-99,127-152`.

**Failure mechanism:** Gate 6 uses `evidence.get("limit") == budget` without exact type validation. Python permits `True == 1` and `180.0 == 180`, so bool/float evidence limits can pass. The route budget is separately coerced with `int()`, and the default config check accepts bool.

**Counterexample:** with budget `1`, `evidence.limit=True` compares equal and can authorize the hard-fail path if the other evidence fields and UI context match. `min_ui_char_budget=True` also becomes `1`.

**Fix intent:** require exact integer types for both evidence limit and route budget, validate nested/default config values, avoid coercion, and hash only validated effective policy.

**Delta classification:** the missing evidence-limit type check and route-budget coercion remain unclosed; the route coercion predates this correction.

### P2 — valid .NET inline-option splitter becomes unverified

**Path/lines:** `src/mimi/xuat/regex_rules.py:775-781`; test at `tests/unit/test_m1_inventory.py:28-30`.

**Failure mechanism:** adding `^` before a valid .NET global inline option such as `(?i)` yields `^(?i)foo$`, which Python `re.compile()` rejects because the global flag is no longer at the beginning. The rule is conservatively reported as `UNVERIFIED_RULE`, so this is a candidate-coverage false negative, not a false runtime match.

**Fix intent:** preserve valid inline-option semantics when applying anchors, or explicitly classify this syntax as unsupported/indeterminate with a reason that distinguishes valid .NET syntax from malformed source. Keep the worker’s per-rule invalid isolation.

**Delta classification:** remaining splitter-translation limitation; per-rule worker isolation itself is verified.

## 6. Private companion report — explicitly UNVERIFIED

The private `ImaterialC/Kyouka-Reference` companion report at `e87ab89b` on `codex/m1-steward-delivery` was not independently accessible for this remote audit. No local private Master DB or companion corpus was available. Every private count below therefore remains **UNVERIFIED** and must not be treated as remotely reproduced:

| Companion report claim                                                           | Remote status  |
|----------------------------------------------------------------------------------|----------------|
| `MISSING_JP = 0`                                                                 | **UNVERIFIED** |
| `EMPTY_PAIR = 10,563` (`5,257 skill_data.description` + `5,306 skill_data.name`) | **UNVERIFIED** |
| `76,954` exact pairs                                                             | **UNVERIFIED** |
| `2,996` context changes                                                          | **UNVERIFIED** |
| `6,650` silent mechanics loss                                                    | **UNVERIFIED** |
| `19,203` `not_observed_in_d`                                                     | **UNVERIFIED** |
| `0` removals                                                                     | **UNVERIFIED** |
| Master mechanics `INCOMPLETE=9 / OBSERVED=19,194`                                | **UNVERIFIED** |
| Zero input SHA-256 drift                                                         | **UNVERIFIED** |

The source-level and synthetic-test results in this report do not validate these private corpus counts.

## 7. Contract references

The audit used the pinned authoritative documents on main at `824648a5ade83bef6ecf9849ec990bae1adbed7d`:

- [Issue \#14 — Milestone M1](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/14)
- [ADR-0011 — Steward Mission and Canonical Repository](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/824648a5ade83bef6ecf9849ec990bae1adbed7d/docs/adr/ADR-0011-steward-mission-and-canonical-repo.md)
- [ADR-0012 — Master-v1 Bootstrap and Crosswalk](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/824648a5ade83bef6ecf9849ec990bae1adbed7d/docs/adr/ADR-0012-master-v1-bootstrap-and-crosswalk.md)
- [ADR-0013 — Orthogonal Statuses and Category Policy](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/824648a5ade83bef6ecf9849ec990bae1adbed7d/docs/adr/ADR-0013-orthogonal-statuses-and-category-policy.md)
- [ADR-0014 — Shipped XUAT Parity and Cutover Contracts](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/824648a5ade83bef6ecf9849ec990bae1adbed7d/docs/adr/ADR-0014-shipped-xuat-parity-and-cutover-contracts.md)
- [CODEC_SPEC.md](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/824648a5ade83bef6ecf9849ec990bae1adbed7d/docs/CODEC_SPEC.md)

Relevant contract implications:

- ADR-0012 requires version-pinned master-v1 capability/mechanics evidence and fail-closed handling of missing capability data.
- ADR-0013 keeps unobserved UI budgets as `BUDGET_NOT_TESTED` / `LEGACY_HEURISTIC` until evidence matches the relevant client and UI conditions.
- ADR-0014 and `CODEC_SPEC.md` require unproven .NET/runtime behavior to remain indeterminate and keep runtime parity separate from Python approximations.
- The Python 3.12 standard-library runtime and read-only Master DB constraints remain in force.

## 8. Final decision

**REVISE — do not approve for merge yet.**

The correction is materially better: exact-head CI is green, protected files are unchanged, the common incomplete-parent cases now block routing/review/compile eligibility, catalog projection handling is correct, scanner path containment is well tested, and ordering metadata accurately preserves `runtime_status=NOT_TESTED`.

However, **F-01 remains a P1 hard-gate bypass**: malformed populated action references can still be treated as OBSERVED and can reach automatic routing and the approval/compile eligibility chain. F-06 also needs strict non-integer handling to avoid false owner associations. F-02 and F-04 retain P2 correctness/coverage gaps.

A new independent audit should be run after the P1 correction, with at minimum: 1. fractional REAL and nonnumeric text action-slot tests that assert `INCOMPLETE` propagation to shared actions, batch routing, transitions, and `v_compiled`; 2. strict owner-slot type tests for zero, negative, bool, REAL, text, infinity, and raw evidence preservation; 3. route-budget bool/float rejection tests; 4. valid .NET inline-option splitter tests and explicit indeterminate behavior where Python translation cannot preserve semantics.

No repository, Git state, branch, or PR status was modified during this audit.
