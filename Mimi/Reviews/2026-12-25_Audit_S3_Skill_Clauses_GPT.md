# Leave-it-to-Mimi — Segment 3 Adversarial Audit

**Scope:** Skill-effects clauses_v2 assembly, MasterDB metadata extraction, constant folding, action/dependency metadata, split fingerprints and balance-patch reassembly, global regex collision checking, .NET XUAT replacement compilation, and skill audit --reset-bad.

**Audit date:** 2026-12-25  
**Auditor:** GPT-6  
**Source:** User-provided Leave-It-To-mimi(2).zip archive and its bundled master_cdb_derived.db, docs/, glossary and tests.  
**Target code areas:** src/mimi/skill/{inventory,assembly,metadata,state,collisions,compiler,dotnet,provenance,reconstruct,workflow,cli}.py and the skill-specific functions in src/mimi/ops/protocol.py.

---

## 1. Executive assessment

Segment 3 is structurally well-factored and its principal happy path is supported by a substantial real-data corpus. The 20-slot inventory, RF traversal, shared-owner ordinal alignment, capture allocation, constant folding, and ordinary XUAT replacement generation did not show a broad correctness failure in this audit. I found **two confirmed behavior defects** that can affect production output or persistence:

1. **Balance-patch reassembly can irreversibly downgrade a clause_v1 group after a transient .NET verification failure.** The downgrade discards clause_en; the next forced sync cannot reconstruct the candidate, even after the .NET host is restored. This directly undermines the claimed 0-LLM balance-patch refresh path.
2. **The target_count > 1 range heuristic treats the real MasterDB value 99 as proof of an AoE/multi-target action.** On actual single-target rows, this emits false (N range) metadata. A concrete u107901 example has target_area=1, target_count=99, and JP text 敵単体..., yet gets (480 range).

I also confirmed two defensive/formatting defects:

3. **The global collision checker silently discards an identical regex pattern owned by a second group ID**, creating a false negative for exactly identical cross-group patterns. The current real inventory contains no such duplicate, so the defect is reachable in malformed/legacy/manual state rather than reproduced in today's generated corpus.
4. **Literal currency-like text such as $5 cannot be accepted even when escaped as $$5**, because the raw-.NET-capture validator scans the second dollar in the escaped pair as a $5 capture. The corresponding compiler correctly doubles literal dollars later, but validation blocks the input before that point.

A lower-severity assembly-formatting issue was reproduced: conditional headings ending in ? or ! receive an additional colon (When is this?:, Do not move!:). A possible metric-tag idempotency edge case is noted as unverified.

### Findings summary

| ID | Severity | Status | Area | Finding |
|---|---|---|---|---|
| S3-01 | **High** | Confirmed, reproduced | state.py balance-patch state machine | A failed .NET verification downgrades and strips clause_v1 source clauses; later forced sync cannot retry. |
| S3-02 | **High** | Confirmed on real MasterDB | metadata.py range inference | target_count=99 is treated as ordinary >1; single-target actions receive false range tags. |
| S3-03 | Medium | Confirmed by synthetic state repro; absent from current corpus | workflow.py global collisions | Exact pattern collision across group IDs is skipped rather than reported. |
| S3-04 | Medium | Confirmed by Python repro; no current skill text hit | compiler.py, protocol.py | Escaped literal $$5 is rejected as raw $5 backreference syntax. |
| S3-05 | Low | Confirmed by direct function repro | protocol.py assembly | Heading punctuation ? / ! is retained before appended :. |
| S3-06 | Low / review | Hypothesis, not established as a shipped defect | protocol.py metric insertion | Idempotency guard may suppress an appended tag if the same tag text appears earlier in a translation. |
| S3-07 | Review | Observed loss, semantics unverified | metadata.py hidden depend_slot routing | 488 hidden metric facts were dropped; fail-closed behavior is safe against misattribution but may under-report valid facts. |

**No confirmed defect found** in the current corpus for duration action-type mappings, radius mappings, constant-folding numeric values/overlap, shared-owner ordinal alignment, RF cycles, or existing-corpus compiled-pattern uniqueness. These are bounded findings, not a claim that every action type has been authoritatively documented.

---

## 2. Method, environment and reproducibility notes

### 2.1 Source and database integrity

The uploaded archive was extracted to an isolated audit workspace. All MasterDB probes below read the uploaded master_cdb_derived.db; the archived database itself was not modified.

**Important packaging limitation:** the archive did not contain the primary cdb_master_provenance.json sidecar required by validate_skill_derived_db(). The production inventory path rejects a missing sidecar at src/mimi/skill/provenance.py:301-312 (PROVENANCE_MISSING). To run inventory logic against the supplied DB, I made a separate copy of the DB and attached an explicitly synthetic, SHA-matched audit sidecar to that copy. The sidecar's provenance identity was marked AUDIT_PROBE_ONLY; it is not an authentic Kyouka provenance assertion. All DB examples and counts are from the real archived DB, but the resulting inventory census is **not a production provenance validation**. The original DB remains read-only and untouched.

This means that the archive as delivered is not independently runnable through the normal provenance gate without the missing sidecar. This is an audit-input/package completeness issue, not evidence that the production build normally omits the sidecar.

### 2.2 .NET host

The sandbox is Linux and has no pwsh / PowerShell host. dotnet.run_batch() therefore raises NO_DOTNET_HOST (src/mimi/skill/dotnet.py:29-32). Per the task instructions, this is an expected environmental limitation, **not** counted as a code defect. Python regex, pattern construction, string replacement conversion, synthetic state-machine behavior, and database-derived metadata were tested. I could not independently run the generated replacement cases through the actual .NET Regex.Match / Match.Result runtime in this environment.

### 2.3 Test run

Focused command:

~~~text
PYTHONPATH=src pytest -q \
  tests/test_pr6b_skill_clauses_v2.py \
  tests/test_skill_constant_folding.py \
  tests/test_skill_receipt_target_ids.py \
  tests/test_pr6a_worker_protocol.py \
  tests/test_m_skill_01_slice1b.py
~~~

Result: **51 passed, 3 failed**.

- test_live_worker_clause_persistence_and_commit: requires .NET batch verification; failed with expected NO_DOTNET_HOST.
- test_clause_balance_patch_refresh_reassembles_and_fails_closed: expects a VERIFIED state after a mocked callback delegates to the real .NET runner; it instead remained STALE because the real host is absent. The Linux failure itself is expected. The separate S3-01 reproduction below demonstrates the actual defect: the failed attempt destroys retryable clause_v1 state, and a later successful host does not get another chance.
- test_block_reply_fail_closed_and_bom_json: a KeyError: 'en' in the older generic PR6A protocol test. This is outside the requested Segment 3 scope and is not attributed to Segment 3.

---

## 3. Corpus census and high-confidence non-findings

The inventory was built from the isolated DB copy with the synthetic audit-only sidecar described above.

| Measure | Observed result |
|---|---:|
| Playable popup records | 2,487 |
| Direct / RF popup records | 2,417 / 70 |
| Playable units | 380 |
| Unique playable skill IDs | 2,478 |
| READY_FOR_1B / EMPTY_NO_VISIBLE_ACTIONS | 2,467 / 20 |
| Unique assembled groups | 1,385 |
| Groups with multiple owners | 78 |
| Extra owner memberships across shared groups | 157 |
| Visible clauses represented in grouped metadata | 5,259 |
| Action slots used | all 20 |
| Skills using slots 6–20 | 631 |
| RF cycles, missing actions, duplicate action IDs in dependency routing | 0 observed |

### 3.1 Shared-owner ordinal alignment

I compared visible decoded JP clauses by ordinal index for each multi-owner group. Across **78 shared groups / 157 additional owner memberships**, there were **zero JP-text mismatches at the same visible-clause ordinal**. No evidence was found of a shared-owner alignment shift in this corpus. This check validates metadata-to-source ordinal consistency; it does not independently validate the semantic correctness of any English translations already stored in state.

### 3.2 Constant folding

The corpus produced 5,712 raw capture groups before folding and 4,539 afterward: **1,173 captures folded** across 1,385 groups. The folding path is in src/mimi/skill/state.py:233-399; candidate value inference is in src/mimi/skill/metadata.py:75-115.

Observed folding was confined to the implementation's explicitly verified action types 10, 16, 38, 72, 96, with zero-scale, positive-integer constants. Slot-level overlap checks and collision probes were exercised; no wrong-number or capture-overlap regression was found in the current corpus. This is a positive result for the present DB snapshot, not proof that unlisted future action types should be folded.

### 3.3 Duration and radius mappings

metadata.py:9-55 defines 34 DURATION action types and five RADIUS action types. The map comments say these were cross-checked against the derived DB and existing character translation text. The real DB contains 109 action-type values overall; all mapped-field samples inspected were structurally plausible, and no contradictory duration mapping was proven from the supplied data.

The visible-clause duration scan found **6,739 visible facts with inspect_jp_duration() status none**; no explicit Japanese X秒間 / X秒の間 / dynamic {k}秒間 contradiction was observed in this scan. Because the uploaded archive contains no authoritative action-type reference/specification independent of the implementation, this audit cannot claim that every action_type -> action_value_N mapping is semantically correct. No verified mapping defect is reported.

---

## 4. Confirmed findings

## S3-01 — Balance-patch reassembly permanently loses the clause_v1 retry path after a .NET verification failure

**Severity: High**  
**Status: Confirmed; reproduced with a controlled state-machine harness.**  
**Location:** src/mimi/skill/state.py:763-817, 937-984, 1041-1064; fast-skip at 655-668.

### Code path

When a previously VERIFIED group is clause_v1, has a valid clause_en, and its JP hash is unchanged, a facts/assembly change triggers deterministic reassembly. The code correctly builds a candidate from the retained clause translations at lines 793-802. However, before .NET verification has succeeded, it immediately replaces the group's persistent record with:

~~~python
{
    **g,
    "status": "STALE",
    "assembly_mode": "legacy_whole",
    "en_text": "",
    "prior_en": prev_en,
    "compiled_rules": [],
    ...
}
~~~

The newly built g record does not carry forward clause_en, so the only per-clause translation source is discarded from the active record. If dotnet.run_batch() fails, the broad exception handler at lines 966-967 sets dotnet_reasm_passed to an empty set. The restoration branch at lines 969-984 only restores VERIFIED / clause_v1 / clause_en if every .NET case passes. A missing host, timeout, IO problem, or other verification exception therefore leaves the already-downgraded STALE / legacy_whole record in the saved state.

On the next forced sync, prev_status is now STALE, prev_mode is legacy_whole, and clause_en is absent. The eligibility predicate at lines 763-768 is no longer true, so the code does not create another reassembly_candidate. A normal non-forced sync may also fast-exit at lines 655-668 while the DB hash and version fields match. Restoring the .NET host does not restore the lost source clauses.

### Reproduction

A controlled harness used a previously verified clause_v1 state with stable JP hash and changed facts hash:

1. First forced sync: dotnet.run_batch raises ValueError("NO_DOTNET_HOST").
2. Resulting group: status=STALE, assembly_mode=legacy_whole, no clause_en, and original whole translation retained only as prior_en.
3. Then replace dotnet.run_batch with a passing host mock and run another forced sync.
4. Result: group remains STALE / legacy_whole; clause_en is still absent; the passing mock is **not called**, because no candidate is reconstructed.

This is a state-machine failure independent of the expected Linux host absence. The host absence triggers the first transition, but the one-way loss of retryable data is in Python persistence logic.

### Impact

A transient verification infrastructure failure converts an otherwise deterministic, no-LLM metadata refresh into a manual translation/recovery task. It can affect production hosts too, not just Linux, because the exception handler catches any verification exception. The failure also makes the state lie about the available migration path: it is recorded as legacy whole-text even though the prior translation originated from clause-level data.

### Recommendation

Do not persist the legacy downgrade or delete clause_en until the candidate has passed all collision and .NET verification checks. Persist a retryable state such as STALE / clause_v1 with the original clause_en, a reassembly_pending marker, and an explicit verification-failure reason. On the next sync, retry pending candidates even if the previous status is stale. Only clear clause data after a deliberate, explicit migration or successful replacement. Add a regression test that simulates: transient .NET failure → host recovery → forced sync → successful reassembly with zero LLM calls.

---

## S3-02 — target_count > 1 accepts the MasterDB value 99 and emits false range tags for single-target actions

**Severity: High**  
**Status: Confirmed on real MasterDB rows and reproduced through metadata formatting.**  
**Location:** src/mimi/skill/metadata.py:206-217; emitted by protocol.py:899-917.

### Code path

The code comment claims that local AoE range is emitted only for verified multi-target AoE. The actual gate is:

~~~python
trange is not None
and 0 < trange < _FULL_BATTLEFIELD_RANGE
and fact["type"] not in RADIUS
and tcount is not None
and tcount > 1
~~~

This assumes target_count is an ordinary count. On real skill-action rows, target_count=99 passes the comparison even when target_area=1 and the JP action description explicitly says one target. On those rows, 99 cannot safely be interpreted as proof of multiple targets.

### Real MasterDB reproduction

unit_id=107901, Union Burst skill 1079001, action slot 2:

| Field | Value |
|---|---|
| action_id | 107900102 |
| action_type | 10 |
| target_area | 1 |
| target_count | 99 |
| target_range | 480 |
| description | 敵単体の物理防御力を{0}ダウン |

The same action metadata pattern repeats in slots 2, 4, 6, and 8 of that skill. The extractor assigns range=480; the formatter emits (480 range) for the 敵単体... clause. The action is explicitly single-target in Japanese and is marked target_area=1 in the same row.

A broader real-data scan of all emitted visible range facts found **1,020** rows. Every one qualified with target_count=99; no ordinary 2, 3, etc. count was observed among the emitted range rows. Counts grouped by (target_area, target_count) were:

- (2, 99): 644
- (1, 99): 374
- (3, 99): 2

Additionally, 102 of the 1,020 emitted rows had no 範囲 in the JP description. The u107901 case is the stronger counterexample because it says 敵単体 rather than merely omitting the word 範囲.

### Contract mismatch

The implementation documentation describes this as a strict AoE-only gate:

- docs/PIPEWORK.md:139: “strict AoE target_range ... tcount > 1”
- docs/ledger/SYSTEM_LEDGER.md:83: “strict AoE target_range ... tcount > 1”

Thus the implementation is not satisfying its own stated contract. The problem is not simply that target_area is omitted; the predicate itself admits a sentinel-like 99 value for rows that are explicitly single target.

### Impact

False spatial metadata is appended to English popup descriptions, e.g. ► Lowers the target's P.DEF. (480 range). This misrepresents the effect's target behavior and may be repeated across several clauses of the same skill. It also pollutes downstream translation memory and output even if the translators never touch the tag.

### Recommendation

Do not treat every numeric target_count > 1 as cardinality evidence. Decode the actual domain semantics for target_count together with target_area, target_assignment, and action type. Add a deny rule for explicit single-target JP (敵単体 / other verified single-target forms) and require a positive, documented multi-target condition. If the intended semantics of range are actually target selection reach even for single-target actions, rename/document the metric accordingly; the current “strict AoE” contract and generic (N range) tag are misleading. Add regression fixtures for u107901 slots 2/4/6/8 and representative target_count=99 rows.

---

## S3-03 — Exact duplicate regexes across group IDs are silently dropped from global collision analysis

**Severity: Medium**  
**Status: Confirmed by synthetic state reproduction; not found in current generated inventory.**  
**Location:** src/mimi/skill/workflow.py:390-440, particularly 407-409.

### Code path

The checker builds pattern_to_gid, but when it sees the same pattern owned by a distinct group it executes:

~~~python
if pat in pattern_to_gid and pattern_to_gid[pat] != gid:
    # Identical pattern across distinct groups — should never occur after union-find
    continue
~~~

This discards the second owner instead of recording a collision. Since patterns are later stored in a set, an exact duplicate would otherwise appear only once in the bucket and would not be compared in the pairwise overlap loop. The special-case continue therefore guarantees the exact-collision case escapes detection.

### Minimal reproduction

Two state groups A and B were given the same compiled regex pattern and matching shape; B was included in candidate_rules_by_gid. _check_global_skill_collisions(state, {"B": [same_regex]}) returned {}. The function did not fail either owner.

### Current corpus check

Across all **1,385** grouped ready popups after folding, no identical compiled pattern across distinct group IDs was found. Therefore this issue is a real defensive correctness hole for inconsistent state, manual state edits, older state files, or future grouping regressions; it is not evidence that the present generated inventory already contains a duplicate.

### Recommendation

Treat a duplicate pattern with different owners as an immediate conflict. Record both group IDs as failed (or, at minimum, fail the candidate and explicitly flag the existing owner for reconciliation). Do not merge ownership implicitly: union-find should have established the invariant earlier, but the final safety gate must validate rather than assume it.

---

## S3-04 — Escaped literal $$5 is rejected as a raw .NET capture

**Severity: Medium**  
**Status: Confirmed by Python repro; no current MasterDB English skill text uses this case.**  
**Location:** src/mimi/skill/compiler.py:10,109-118,144-148; src/mimi/ops/protocol.py:33,991-1001,2433-2438; _merge_skill_clause_replies validates at lines 2433-2438.

### Code path

RAW_DOTNET_CAPTURE_RE is r"\$(?:\{\d+\}|\d+)". It rejects raw $1 / ${1} so translators use {1} placeholders. Later, en_to_dotnet_replacement() correctly escapes literal dollar signs using en_text.replace("$", "$$") at line 144 before converting {N} placeholders to .NET $N / ${N} references. The problem is that validation happens first and does not understand escaped dollar pairs.

For input $$5, the regex engine can start at the **second** dollar and match $5. Thus even the intended .NET escape for a literal dollar followed by a digit is rejected before the compiler's escaping logic is reached. The same validator appears in the skill answer path and the clause-reply merge path.

### Reproduction

~~~python
en_to_dotnet_replacement("Pay $5 using {1}.", 1)
# ValueError: raw $1 / ${1} syntax

en_to_dotnet_replacement("Pay $$5 using {1}.", 1)
# ValueError: raw $1 / ${1} syntax (false positive)

en_to_dotnet_replacement("Cost $ and {1}.", 1)
# "Cost $$ and $1."

dotnet_replacement_to_en("Cost $$ and $1.")
# "Cost $ and {1}."

en_to_dotnet_replacement("Pay {1}0 credits.", 1)
# "Pay ${1}0 credits." (correctly disambiguates a group followed by a digit)
~~~

No currency-like $N text was found in the current real skill data, so this is an input-domain limitation rather than a demonstrated currently corrupted popup.

### Recommendation

Replace the simple regex with a left-to-right scanner that distinguishes literal $$ pairs from unescaped $N / ${N} sequences (or explicitly allow a properly escaped pair before checking group references). Add positive tests for $5, $$5, $$, $ and $$ adjacent to {1}, plus rejection tests for raw $1 and ${1}. Keep the existing ${N} formatting when a placeholder is immediately followed by an ASCII digit; that part is correct and avoids ambiguity ({1}0 → ${1}0).

---

## S3-05 — Conditional header punctuation can produce ?: / !:

**Severity: Low**  
**Status: Confirmed by direct assemble_popup_v2() reproduction.**  
**Location:** src/mimi/ops/protocol.py:957-964.

For a header clause, the assembler only strips trailing periods before adding a colon:

~~~python
if kind == "header":
    if not en.endswith(":"):
        en = en.rstrip(".") + ":"
~~~

Direct examples:

- When active. → When active: (intended)
- When is this? → When is this?: (malformed)
- Do not move! → Do not move!: (malformed)

The current tests cover period-ending headers but not question/exclamation punctuation. The structural header may be intended to become a colon heading, but punctuation should be normalized rather than stacked. Recommended behavior: remove terminal ., ?, and ! before appending :, or explicitly preserve punctuation only where a colon is not needed.

---

## 5. Review items / hypotheses (not reported as confirmed defects)

## S3-06 — Metric-tag idempotency guard may suppress a required suffix when the same tag appears inside the translation

**Status: Unverified edge case.**  
**Location:** src/mimi/ops/protocol.py:920-928.

_insert_metric_tags() returns the original English clause whenever tag_str in en_clause. This is useful for idempotency when reprocessing an already-tagged clause. However, the test is substring-wide rather than suffix- or token-aware. For example, a translation such as The previous effect lasts (18s), then this effect applies. paired with current metadata (18s) would not receive a tag at the end of the current clause. I did not find this wording in the real data/translation state and cannot establish that this causes a production error. Consider restricting the idempotency check to a recognized trailing tag position, or separating translator text from generated metadata structurally.

## S3-07 — Hidden dependency metadata is dropped frequently; correctness of the fail-closed policy requires domain validation

**Status: Observed counts; semantic correctness unverified.**  
**Location:** src/mimi/skill/metadata.py:247-288.

For the 2,487 playable popups, the dependency-routing diagnostics were:

| Diagnostic | Count |
|---|---:|
| hidden_unattributable_dropped | 420 |
| hidden_type_mismatch_dropped | 68 |
| external_dep_dropped | 4 |
| hidden_routed | 0 |
| hidden_cycle_guard | 0 |
| duplicate_action_id_dep_dropped | 0 |

Thus no hidden duration/radius/range fact was successfully routed in this snapshot; 488 hidden facts were explicitly dropped for lack of a provable target or an action-type mismatch. This is not automatically a bug: routing only to a visible, non-header action with the same action type is deliberately conservative and avoids attaching a hidden stat effect's duration to an unrelated visible damage clause.

Example: Yui u100201:main_skill_revolution_1:s1002022, hidden slot 3 action 100202203 has action_type=10 and duration 18; its dependency targets visible slot 1 action 100202201, whose type is 1 and whose JP is 敵単体に{0}の魔法ダメージ. The type guard drops the metric. That may be exactly right, or the dependency may represent a broader logical effect relation not captured by strict type equality. The supplied archive does not contain an authoritative dependency semantic specification to settle this.

Recommendation: produce a reviewable sample of all dropped hidden facts grouped by (hidden action_type, visible ancestor action_type, depend_slot path) and validate representative groups against in-game behavior or a trusted action schema. Do not simply loosen the type guard; any future routing change needs an explicit compatibility matrix and regression fixtures.

---

## 6. assemble_popup_v2, duration parsing, formatting and idempotency review

### 6.1 Behavior that passed review

- classify_skill_clause_kind() uses structural JP header endings and a small action-type allowlist (protocol.py:859-868). No visible-clause ordinal alignment corruption was found in the corpus.
- inspect_jp_duration() recognizes explicit fixed spans (X秒間, X秒の間) and dynamic {k}秒間, while intentionally ignoring periodic/delay/battle-clock wording (protocol.py:871-896). No contradictory explicit duration was detected in the visible facts scanned.
- format_clause_metric_tags() emits metrics in deterministic duration → radius → range order, suppresses duration when JP contains a matching/dynamic/contradictory explicit duration, and skips header clauses (protocol.py:899-917). No ordering defect was observed.
- assemble_popup_v2() checks clause count equality, strips prior generated cast lines and bullet prefixes, prepends positive cast time, adds one bullet per effect, and inserts blank lines before a header after a bullet run (protocol.py:931-970). The basic formatting path is deterministic.
- format_dotnet_group_ref() correctly emits ${N} when the next character is an ASCII digit, otherwise $N (compiler.py:18-20). The tested {1}0 case becomes ${1}0, avoiding the ambiguity of $10.

### 6.2 Punctuation finding

The header normalization bug described as S3-05 is the only confirmed assembly-formatting defect from direct probes.

### 6.3 Tag insertion edge

The whole-string substring guard at protocol.py:924-925 is the only possible idempotency concern observed. It is not counted as confirmed because existing stored clause translations are normally raw translator text and the current corpus did not expose a case where natural prose coincides with a metadata tag.

---

## 7. XUAT regex compilation and global collision review

### 7.1 Replacement escaping

The core conversion path is coherent for tested ordinary cases:

- Translator placeholders {1}..{N} are validated.
- Literal $ is doubled for .NET replacement syntax.
- A capture directly followed by an ASCII digit uses ${N}; otherwise $N is emitted.
- Reverse conversion protects $$ before converting $N references back to {N} (compiler.py:151-159).

The confirmed gap is the pre-escape raw-capture validator false-positive for $$N (S3-04). This applies to all three validation points (compiler, check_skill_answer, and _merge_skill_clause_replies).

### 7.2 Pattern overlap

The collision utility and shape-level numeric probe approach did not produce a cross-group overlap among the current corpus. However, _check_global_skill_collisions() has the exact-duplicate ownership hole (S3-03). It should treat identity across owners as an error before the normal skeleton/probe stage.

### 7.3 .NET parity

The project documents offline .NET Regex.Match + Match.Result verification in docs/ledger/SYSTEM_LEDGER.md:81. The Linux environment prevented an independent runtime pass here. All successful test observations in this report about replacement strings are Python-level conversion results, not claims that .NET runtime execution was performed.

---

## 8. skill audit --reset-bad evaluation

The stored data/skill_effects/state.json contained 1,385 groups, including **357 active VERIFIED groups**. audit_skill_state() scanned those 357 and returned:

| Classification | Count |
|---|---:|
| CONFIRMED_BAD | 0 |
| SUSPECTED | 0 |
| UNVERIFIABLE | 41 |
| CLEAN | 316 |
| Confirmed div10_duration | 0 |
| Confirmed enum leak | 0 |

reset_bad_skill_groups() only backs up and resets CONFIRMED_BAD IDs (state.py:1663-1705). Since the current report had no confirmed-bad IDs, **--reset-bad made no state changes and created no backup** in the current data snapshot. No false positive reset was observed.

### Audit coverage limitation

The detector is intentionally narrow. It detects known enum leaks and a specific duration-divided-by-ten signature; it reports vague time/range language only when it matches its narrow regexes. It is **not** a semantic completeness audit for every duration/radius/range metric. In particular, an English translation that entirely omits a DB metric and contains no phrase matching the vague-time/range patterns may remain CLEAN (provided another visible metric makes the row verifiable). Therefore, CLEAN should be interpreted as “none of the implemented corruption signatures fired,” not “all DB metadata is present and semantically correct in English.”

This is a scope/label caveat, not a demonstrated false-negative on the archived 357 verified groups. The current archive produced zero SUSPECTED rows and zero CONFIRMED_BAD; no real false-negative or false-positive group could be established from available state. --reset-bad is conservative and does not auto-reset uncertain cases, which is the correct safety bias for a destructive operation.

---

## 9. File-by-file coverage notes

| File / area | Audit notes |
|---|---|
| skill/inventory.py | 20-slot action inventory, RF chain expansion, lookup collision index and playable gating exercised; missing provenance sidecar blocks the unmodified validator on the supplied archive. |
| skill/assembly.py | Text-store plate concatenation, lookup normalization, capture occurrence allocation and dual lookup forms reviewed; no confirmed Segment 3 issue found in current data. |
| skill/metadata.py | Duration/radius action maps, constants, action params, depend_slot paths and range inference reviewed; S3-02 confirmed; S3-07 review item. |
| skill/state.py | Constant folding, grouping, fingerprints, balance-patch transitions, audit and reset behavior reviewed; S3-01 confirmed. |
| skill/collisions.py | Collision indexing/probe construction reviewed; no present-corpus collision found. |
| skill/compiler.py | Placeholder checks, .NET replacement formatting and reverse conversion reviewed; S3-04 confirmed. |
| skill/dotnet.py | Runtime host path is unavailable in Linux by design for this task; no .NET execution claim made. |
| skill/provenance.py | Missing primary provenance sidecar in archive produces PROVENANCE_MISSING; audited DB data via isolated synthetic-sidecar copy only. |
| skill/reconstruct.py | Reviewed as part of the clauses/state reconstruction path; no additional independent defect confirmed. |
| skill/workflow.py | Candidate/verified rule collision gate and answer commit path reviewed; S3-03 confirmed. |
| skill/cli.py | skill audit --reset-bad behavior traced through audit_skill_state() / reset_bad_skill_groups(); no reset candidates in current state. |
| ops/protocol.py | Clause classifier, JP duration inspection, metric tag formatting, assembly, answer checks and clause reply merge reviewed; S3-04/S3-05 confirmed; S3-06 hypothesis. |

---

## 10. Recommended fix order and regression tests

1. **Fix S3-01 before relying on balance-patch automation.** Preserve source clause translations and retry state until validation succeeds; test failure → recovery → forced retry.
2. **Fix S3-02 before shipping new metadata output.** Establish target_count sentinel semantics and re-run metadata generation for all 1,020 range candidates. Explicitly assert single-target examples do not receive a spatial range tag.
3. **Fix S3-03 in the final collision gate.** Exact duplicate pattern across different group IDs must fail closed; test candidate-vs-verified and candidate-vs-candidate order permutations.
4. **Fix S3-04 before allowing currency/dollar-bearing EN clauses.** Add an escape-aware scan for raw .NET group references and tests for $$5 round-trip.
5. **Fix S3-05 as a small formatting cleanup.** Add heading tests ending with ., ?, !, and :.
6. **Validate S3-07 with an authoritative action/dependency reference.** Keep the current conservative guard until the semantics are understood; add counts and sample review output to the audit command/report.
7. **Clarify CLEAN semantics in CLI help/docs.** Explicitly state that it is bounded to implemented historical corruption signatures, not a completeness guarantee.

### Suggested minimal regression fixtures

~~~text
Balance patch:
  verified clause_v1 + JP-stable facts change
  .NET failure on first sync
  .NET success on second forced sync
  => VERIFIED clause_v1, original clause_en preserved, zero LLM calls

Range:
  action_type=10, target_area=1, target_count=99, target_range=480
  JP=敵単体の物理防御力を{0}ダウン
  => no AoE range tag under current documented contract

Global collision:
  two distinct group IDs, identical compiled pattern
  => both groups (or at least candidate) fail closed

Dollar escaping:
  "Pay $$5 using {1}." => accepted and round-trips to literal "$5"
  "Pay $1 using {1}." => rejected as raw backreference

Heading normalization:
  "When active." => "When active:"
  "When is this?" => no "?:"
  "Do not move!" => no "!:"
~~~

---

## 11. Final verdict

Segment 3's core assembly and constant-folding pipeline appears sound on the supplied corpus, with strong positive evidence for shared-owner alignment and deterministic folding. The highest-risk issue is not the unavailable Linux .NET host: it is the persistent downgrade path in sync_skill_state() after any failed verification. The second production-relevant issue is the false range metadata emitted from target_count=99, demonstrated directly by a real single-target MasterDB action.

Do not consider the balance-patch workflow robust until retryable clause_v1 data survives verifier outages. Do not consider target_count > 1 a validated AoE condition until the 99 sentinel semantics are explicitly decoded and the u107901 case is fixed. The remaining findings are defensiveness, validation, and output hygiene issues with narrower impact.

**End of audit.**