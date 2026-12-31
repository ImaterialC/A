# Independent adversarial re-audit --- PR #16

**Repository:** `ImaterialC/Leave-it-to-Mimi`\
**Audited HEAD:** `e3ea85710f3a5a431ec54e038ae035c5063a07ad`\
**Target:** `main` at `824648a5ade83bef6ecf9849ec990bae1adbed7d`

## 1. Initial integrity verification

**HEAD VERIFIED** · **PR OPEN / DRAFT**

GitHub confirms:

  Check                  Result
  ---------------------- ---------------------------------------
  PR                     #16
  Head branch            `feat/m1-master-v1-steward-inventory`
  Exact HEAD SHA         Matches requested SHA
  Base SHA               Matches requested `main` SHA
  PR state               Open, draft
  Mergeable metadata     `true`
  Prior audited commit   `5b7b554e`
  Delta commits          Exactly 1
  Delta files            Exactly 9

The commit message is
`fix(m1): harden mechanics slot validation and strict UI budget typing`.

The nine changed files match the stated F-01, F-06 and F-02B scope. No
additional files appear in the one-commit delta.

**Important:** Mergeable metadata is not an audit approval. The
protected-file comparison, runtime behavior, regression analysis and
exact-head CI verification remain separate gates.

## 2. Protected-file integrity and CI

### Protected files

GitHub blob SHA comparisons against the branch parent establish byte
identity for:

  Protected file                                          Result
  ------------------------------------------------------- -----------
  `pyproject.toml`                                        IDENTICAL
  `src/mimi/masterio/readonly.py`                         IDENTICAL
  `src/mimi/masterio/profiles/adapters_derived_v1.json`   IDENTICAL
  `0001_init.sql`                                         IDENTICAL
  `0002_workflow.sql`                                     IDENTICAL
  `0003_xuat_collision.sql`                               IDENTICAL
  `0004_xuat_decode_hazards.sql`                          IDENTICAL
  `0005_stage4_workflow_compiler.sql`                     IDENTICAL

The additional duplicate `config/adapters_derived_v1.json` is also
byte-identical to the parent. The earlier `.gitignore` change is outside
the protected-file invariant.

### Exact-head GitHub Actions

**4/4 PLATFORM JOBS PASSED**

Both requested runs explicitly report the audited SHA.

  Run             Event          Platform   Conclusion
  --------------- -------------- ---------- ------------
  `49367383364`   push           Ubuntu     Success
  `49367383364`   push           Windows    Success
  `49367397040`   pull_request   Ubuntu     Success
  `49367397040`   pull_request   Windows    Success

All four jobs completed their Python 3.12 setup, dependency
installation, repository hygiene, Ruff lint and synthetic test-suite
steps successfully.

This establishes exact-head hosted CI success, not independent proof
that every adversarial input or runtime invariant is covered.

## 3. F-01 --- malformed mechanics slots (P1)

**Disposition: CLOSED**\
**Evidence: VERIFIED (executed)**

**Result: The fix is correct.**

Source inspection confirms all three important changes:

1.  `mechanics.py:119-120`: action references now require
    `type(v) is int and v > 0`. Malformed slot values cannot become
    accidental action references.
2.  `mechanics.py:120-135`: any non-exact-integer slot marks its skill
    `INCOMPLETE`.
3.  `mechanics.py:21-26`: `_json_safe()` converts non-finite floats and
    BLOBs into deterministic JSON-safe representations before canonical
    serialization and digest calculation.

Sources: - [Mechanics
implementation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/extract/mechanics.py#L21-L166)

### Adversarial input assessment

  -----------------------------------------------------------------------
  Input                   Treatment               Result
  ----------------------- ----------------------- -----------------------
  Fractional REAL         Excluded from           INCOMPLETE
                          references              

  `float('inf')`          Converted to tagged     INCOMPLETE
                          JSON representation     

  `float('-inf')`         Converted to tagged     INCOMPLETE
                          JSON representation     

  `float('nan')`          Converted to tagged     INCOMPLETE
                          JSON representation     

  TEXT                    Preserved as JSON       INCOMPLETE
                          string                  

  BLOB                    Converted to            INCOMPLETE
                          hexadecimal             
                          representation          

  `bool`                  Rejected as an integer  INCOMPLETE
                          reference               

  `None`                  Preserved as JSON null  INCOMPLETE

  `0`                     Preserved as sentinel   Not incomplete because
                                                  of this slot

  `-1`                    Preserved as sentinel   Not incomplete because
                                                  of this slot
  -----------------------------------------------------------------------

The important distinction is that zero and negative sentinel values are
not treated as action references, but they also do not automatically
invalidate an otherwise complete skill.

### Downstream propagation

The exact-head tests establish:

-   Malformed skill evidence propagates to dependent/shared
    `skill_action` records.
-   `create_batches` refuses automatic routing and emits
    `MECHANIC_AUDIT_REQUIRED`.
-   `transition_work_state` rejects an attempted `REVIEWED` transition.
-   `v_compiled` excludes a manually forced APPROVED/compiled row whose
    mechanics status is `INCOMPLETE`.

Evidence: - [Existing NULL/shared-action regression
test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/tests/unit/test_recovery.py#L397-L450) -
[New malformed-slot
tests](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/tests/unit/test_recovery.py#L490-L630) -
[Workflow transition
guard](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/state/transitions.py#L270-L292) -
[Compiler view
guard](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/state/migrations/0006_recovery_steward_foundation.sql#L106-L145)

**Adversarial conclusion:** No remaining F-01 defect identified. The
JSON/digest crash surface is addressed, and incomplete evidence cannot
be promoted through the tested downstream workflow.

## 4. F-06 --- positive integer coercion (P2)

**Disposition: CLOSED**\
**Evidence: VERIFIED (executed)**

**Result: The fix is correct.**

The new `_to_positive_int()` implementation in
`src/mimi/extract/relations.py:86-106` has the correct rejection order:

1.  Reject `None` and booleans.
2.  Accept only positive Python integers.
3.  For floats, reject non-finite and fractional values before
    conversion.
4.  For strings, require a complete signed-decimal-integer match.
5.  Reject all other types, including BLOBs.

Source:
[relations.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/extract/relations.py#L86-L106).

### Adversarial results

  Input                      Expected                   Implementation
  -------------------------- -------------------------- ----------------
  `0`, `-1`                  Reject                     PASS
  `True`, `False`            Reject                     PASS
  Fractional positive REAL   Reject                     PASS
  Fractional negative REAL   Reject                     PASS
  `+inf`, `-inf`             Reject without exception   PASS
  `nan`                      Reject without exception   PASS
  Non-numeric TEXT           Reject                     PASS
  Decimal-form TEXT          Reject                     PASS
  Underscore-form TEXT       Reject                     PASS
  BLOB                       Reject                     PASS
  Positive integer           Accept                     PASS
  Numeric integer TEXT       Accept                     PASS

The key safety improvement is checking `math.isfinite()` before calling
`int()`. This eliminates the previous infinity/NaN conversion crash.

### Caller verification

The same helper is used by:

-   `RelationGraph.from_connection()` for unit IDs, skill ownership, RF
    propagation and action ownership.
-   `Mechanics` for unit ownership and skill ownership.

The exact-head integration test creates malformed database records and
verifies that invalid identifiers do not acquire legitimate ownership
relationships.

[Integration
test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/tests/unit/test_recovery.py#L632-L701).

**Adversarial conclusion:** No remaining F-06 defect identified.
Integral REAL values are intentionally accepted when they represent an
exact integer; fractional and non-finite REAL values are rejected.

## 5. F-02B --- strict UI budget validation (P2)

**Disposition: PARTIAL**\
**Evidence: VERIFIED (executed) / DISPROVEN (static)**

**Result: The primary budget fix is correct, but the complete acceptance
criterion is not satisfied.**

### What is correctly fixed

The new shared helper:

``` python
def require_positive_int(value: Any, *, field_name: str) -> int:
    if type(value) is not int or value <= 0:
        raise CorruptConfigError(...)
    return value
```

correctly rejects booleans, floats, strings, zero, negative values and
`None`.

The implementation propagates this validation through:

  Entry point                   Finding
  ----------------------------- --------------------------
  `load_workflow_configs()`     Correct
  `routing_for()`               Correct
  `validator_policy_sha256()`   Correct
  `validate_candidate()`        Correct for route budget
  `render_batch_artifacts()`    Correct for route budget
  `create_batches()`            Correct for route budget

Relevant sources:

-   [Strict helper and config
    validation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/workflow/glossary_matcher.py#L32-L162)
-   [Policy
    hashing](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/workflow/glossary_matcher.py#L184-L245)
-   [Routing
    validation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/workflow/glossary_matcher.py#L284-L326)
-   [Candidate
    validation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/workflow/validator.py#L655-L686)
-   [Artifact
    rendering](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/workflow/batch_builder.py#L112-L134)
-   [Batch
    creation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/src/mimi/workflow/batch_builder.py#L327-L350)

The tests cover all three budget locations: default, table and rule.

### Remaining defect: `ui_evidence.limit` is not schema-validated

This is the outstanding gap.

`validate_routing_budgets()` currently validates:

-   `default_min_ui_char_budget`
-   Table-level `min_ui_char_budget`
-   Rule-level `min_ui_char_budget`

It does not validate `ui_evidence.limit`.

At lines 205-208, `validator_policy_sha256()` simply projects the
evidence fields, including `limit`, into the policy object.

At lines 668-684, `validate_candidate()` checks:

``` python
type(evidence.get("limit")) is int
and evidence["limit"] == budget
```

This is a useful fail-closed check when deciding whether UI evidence can
enforce a hard limit. Invalid evidence falls back to `BUDGET_NOT_TESTED`
and `LEGACY_HEURISTIC`.

However, that is not equivalent to strict config validation.

### Concrete counterexample

Consider:

``` python
rules["rules"][0]["ui_evidence"]["limit"] = None
```

The current implementation permits the following:

1.  `load_workflow_configs()` accepts the configuration.
2.  `routing_for()` returns the evidence without rejecting its limit.
3.  `validator_policy_sha256()` hashes the invalid value.
4.  `render_batch_artifacts()` validates the route budget, not the
    evidence limit.
5.  `create_batches()` likewise validates the route budget, not the
    evidence limit.
6.  `validate_candidate()` ignores the invalid evidence and emits
    `BUDGET_NOT_TESTED` / `LEGACY_HEURISTIC` rather than rejecting the
    configuration.

The same schema gap applies to `True`, `False`, `180.0`, `180.5`,
`"180"`, `0` and `-1`.

The current validator does not accidentally enforce these invalid values
as verified UI evidence. That is good. The problem is that malformed
evidence is silently accepted into the configuration and policy hash.

The new test at
[test_validator.py:462-505](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e3ea85710f3a5a431ec54e038ae035c5063a07ad/tests/unit/test_validator.py#L462-L505)
actually confirms the fallback-warning behavior. It does not prove
strict rejection at config loading or policy hashing.

### Required fix intent

Extend `validate_routing_budgets()` to validate `ui_evidence.limit`
whenever that field is present in a table or rule evidence object:

``` python
require_positive_int(
    evidence["limit"],
    field_name="ui_evidence.limit",
)
```

Apply the shared validation to both table-level and rule-level evidence.

Keep incomplete or absent UI evidence eligible for the existing
conservative `BUDGET_NOT_TESTED` behavior. Do not turn guessed UI
budgets into hard failures.

Add tests for all invalid values across configuration loading, routing,
policy hashing, candidate validation, artifact rendering and batch
creation.

**Severity: P2 --- non-blocking policy-schema integrity defect.**

## 6. Additional regression and contract audit

I found no additional P0/P1 regression in the nine-file delta.

  -----------------------------------------------------------------------
  Area                    Result                  Evidence
  ----------------------- ----------------------- -----------------------
  Python 3.12 runtime     PASS                    New runtime import is
                                                  standard-library
                                                  `math`;
                                                  `pyproject.toml`
                                                  unchanged

  Migration 0001--0005    PASS                    All five protected
                                                  blobs identical

  `readonly.py`           PASS                    Identical to parent

  `derived-v1` adapters   PASS                    Both configuration
                                                  copies identical to
                                                  parent

  Mechanics digest        PASS                    Covered by F-01 tests
  serialization                                   

  Shared action           PASS                    Covered by recovery
  propagation                                     tests

  Compiler exclusion      PASS                    Exact-head test and
                                                  migration view

  `tl audit`              Unchanged by delta      No changes to auditor
  implementation                                  or CLI audit
                                                  implementation

  PriconneRe-TL mutations None performed          Audit used read-only
                                                  GitHub operations
  -----------------------------------------------------------------------

The `.NET` parity boundary also remains intact. The delta does not
modify `regex_rules.py`, so the conservative `UNVERIFIED_RULE` behavior
for unsupported `sr:` semantics remains unchanged. This is consistent
with ADR-0014 and `CODEC_SPEC.md`: Python approximations must not claim
shipped-runtime parity without the M3/C3 oracle.

### Private reconciliation counts

**UNVERIFIED REMOTELY**

The following remain claims from the supplied local reconciliation, not
independently established by this remote audit:

-   76,954 exact pairs
-   0 `MISSING_JP`
-   10,563 `EMPTY_PAIR`
-   Mechanics `INCOMPLETE=9 / OBSERVED=19,194`
-   2,996 context changes
-   6,650 silent mechanics loss
-   19,203 `not_observed_in_d`
-   0 removals
-   Zero input SHA-256 drift

No private database was available for independent inspection. I am not
upgrading these figures to verified evidence.

## 7. Final disposition

### APPROVED_FOR_MERGE

**0 P0 · 0 P1 · 1 P2**

The explicit M1 merge gate requires clearing P0/P1 findings. Both P1 and
the other targeted P2 defect are closed. The remaining F-02B schema gap
is non-blocking under that gate.

  Finding        Disposition
  -------------- -------------
  F-01 (P1)      CLOSED
  F-06 (P2)      CLOSED
  F-02B (P2)     PARTIAL
  New P0         None
  New P1         None
  Remaining P2   1

**Recommendation:** The exact-head PR satisfies the stated P0/P1 merge
gate. Record the `ui_evidence.limit` validation gap as a P2 follow-up
rather than claiming complete F-02B closure.

The PR remains a draft. I have not changed its status, approved it on
GitHub, modified repository files, or merged anything.

-   [Open PR
    #16](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/16)
-   [Audited
    commit](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/e3ea85710f3a5a431ec54e038ae035c5063a07ad)
