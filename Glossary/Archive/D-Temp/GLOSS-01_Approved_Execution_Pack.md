# GLOSS-01 — Approved Smart Agent Execution Pack

**Status:** READY / PROJECT-LEAD-GO received from owner in Lead conversation, 2026-12-18.  
**Agent:** Smart Agent · Execution/Coding · single writer · G1–G6 + G7 handoff.  
**Authority:** approved consumer design lock, binding Lead addendum below, and original implementation plan appended verbatim. This is authorization for local coding only, not merge, release, or unrelated work. No GitHub issue has been modified by the Lead to record this authorization.

## 1. Coding task

Implement GLOSS-01 in the existing local Misora-Editor workspace. Execute the approved plan, not a new planning exercise. The binding addendum below resolves open design decisions and supersedes any conflicting proposal in the appended plan. The current reconciled Issue #49 and pinned upstream contract remain authoritative; stop and report a material contradiction rather than silently redesigning or broadening scope.

### Pointers and preflight

- Workspace: `D:\Misora-Editor` (verify actual path).
- Consumer baseline: `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` — https://github.com/ImaterialC/Misora-Editor/commit/ef5d709f58e1c1b2cdff9a0296ccb3707942077b
- Consumer design lock: https://github.com/ImaterialC/Misora-Editor/issues/49
- Upstream coordination: https://github.com/ImaterialC/PriconneRe-TL/issues/113
- Accepted upstream pin: `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` — https://github.com/ImaterialC/PriconneRe-TL/tree/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary
- Pinned contract: https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/CONTRACT.md
- Pinned vectors: https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json
- Read `AGENTS.md`, applicable decisions/specs, and the exact source seams in the appended plan. Verify local HEAD/status and protect pre-existing changes, including the reported untracked `PA-05a_Walkthrough.md` if present. Do not reset, clean, stash or overwrite unrelated work. If the baseline or overlapping changes cannot be reconciled safely, stop with evidence.
- Lead live remote comparison: Misora main identical to the approved baseline; upstream master two commits ahead of accepted pin with only Event/81/81_Boss.txt and Event/82/82_Sub.txt changed. Use the accepted pin, not floating master. This is not local verification or test evidence.

### Execution boundaries

- Implement G1–G6 in the approved sequence, with one writer for overlapping host/core/GUI paths. Use the existing pure core boundary and narrow host adapter. No new architecture proposal unless a concrete blocking contradiction requires escalation.
- Local source edits in scope are authorized. Do not create a branch, commit, push, PR, change issues, merge, release, or edit sister repositories under this prompt. Preserve the existing workspace; return a local diff for Lead review. If a repository operation is necessary, report it as a remaining action.
- Preserve all hard invariants in Issue #49 and the plan, including default-OFF parity, version `1.4.15.38`, five Options categories, 55/26/13 mixin callable locks, DEC-17/19/25/26, single Tk root, legacy PNGs, no new requirements, no production catalogue vendoring, no cross-repo runtime imports, zero .pyc, N-4 and governance size caps. GLOSS-02 and parked slices remain out of scope. External paid API budget $0.
- DEC-27 may be documented during authorized implementation per the charter; do not claim implementation or acceptance evidence before it exists. Leave test completion, CI registration/count pins, generated symbol index after clean committed source, full regression execution, benchmarks and native QA to the subsequent Chores/remote verification stage. Note any pending documentation/index updates. Check existing packaging discovery if relevant; report a genuine blocker, do not expand unrelated build scope.
- Coding-local sanity checks only if needed to establish source integrity (e.g. in-memory compilation, `git diff --check`); do not run full suites, execute the full conformance campaign, or launch native GUI QA. No .pyc creation. Clearly distinguish performed checks from pending checks. G1–G6 exit conditions requiring tests remain provisional until G8.

## 2. Binding Lead addendum (approved)

### A. DL-02 — bounds and path policy

All numerical limits proposed in plan §4 are approved as initial consumer limits, not benchmark evidence. In particular: 2 MiB external file, 4,096 entries, 512 voices, 16,384 indexed surfaces, 1,024 targets, 1 MiB aggregate source and response each, 32 million character inspections per matching operation, 8,192-character micro-prompt, and 16 MiB aggregate retained session payload. Apply the other listed limits unchanged.

Bound validation, conflict checking, indexing, matching, restoration and verification work, not just name searches. Reject oversized input/work without silent candidate truncation or partial activation. Account for retained catalogue, index, ledger and snapshots in the session budget; never silently evict another document's active generation. Reject the new operation if necessary and preserve prior valid state. Optional guidance omission is allowed only as specified in the plan, with visible omission counts. Benchmark realistic chapters before final acceptance (Remaining Tests).

Approve local absolute paths and rejection of UNC/device paths, alternate streams, nonregular inputs and detectable symlink/reparse components. Use bounded reads, digest and detected-change checks, no stat-only freshness or polling. Do not claim hostile filesystem race immunity.

### B. DL-07 — recognized markup adjacency

Protect full valid ruby spans (including empty annotation and multiline); fail closed on malformed spans. Distinguish recognized markup delimiters from unexplained literal brackets: a name between valid recognized color/URL markup may be maskable; a literal bracket-adjacent candidate such as `[Name]` must abstain. Reject unexplained triple-bracket token drift and added/missing/mutated protected structures. Source-aware validation must distinguish structural markup and protected placeholders from legitimate layout newline changes introduced by wrapping. Never globally strip brackets or change the shared TagMasker or MeCab.

### C. DL-04 — no-op and consumption policy

A successful mutation consumes only the committed changed target entries after the single atomic Undo operation commits. Unchanged targets remain outstanding (including within mixed changed/no-op responses), explicitly reported as no-ops; wholly unchanged responses create no artificial Undo entry or dirty revision. Cancel, hard reject or failed transaction retains outstanding targets. Undo never revives consumed entries. Revalidate all requested targets including no-ops before commit; hard rejection aborts the entire requested transaction. Retention of a no-op is not permission to replay a consumed target.

### D. DL-03 — occurrence authority

No guessed filename/voice grammar, new IDs, or arithmetic-derived identity. Keep unknown/ambiguous identity and abstain on affected gated surfaces if positive referent evidence is absent. Voice guidance and waivers require positive speaker evidence. Continue unrelated unambiguous auto matches. Runtime equal-priority conflict must abstain on the affected span and diagnose; never select an arbitrary ID or fall back to a shorter overlapping name. Conservative initial voice coverage is accepted; do not reopen upstream architecture.

### E. Clipboard publication

`misora.py:992` returns Boolean from `safe_clipboard_set()` and calls `update_idletasks()`. Publish a new glossary generation only on explicit `True` plus successful post-publication revalidation of live document, configuration and generation state; failed publication must not overwrite a still-valid prior generation. If revalidation fails, do not publish an unusable new generation and provide a clear retry diagnostic; respect actual lifecycle invalidation. Preserve existing ordinary Copy's legacy mocked `None` success behavior; never use it as glossary success.

### F. Atomic Undo / rollback

`core/undo_journal.py:185` calls `end_batch()` in `finally`; exception handling alone cannot guarantee rollback. Stage all changes, validate strict UID/address, speaker/kind, source hash, eligibility and segment state before preview and immediately before commit. No positional fallback, speaker edits, or partial mutation. Ensure rollback covers document records, cache, modified indices/UIDs, dirty state, Undo/Redo, revision, saved revision, and batch bookkeeping. Do not silently join an existing active batch. Use existing journal ownership/locking safely; avoid a general undo redesign. Consume session targets only after successful commit. Soft flags require affirmative review even with headless/confirm=False calls; no confirm-through hard failures.

### G. Conformance accounting and tests (handoff)

The 134 manifest expectations comprise 115 reference cases and 19 non-reference expectations. Do not force all 134 to PASS when a profile overrides a reference result. Record each expectation as PASS, FAIL, SUPERSEDED, SKIPPED or UNSUPPORTED, with reason and most-specific applicable profile; distinguish actual execution from accounting and include verification substitution prerequisites. Required applicable expectations not executed or failing are blockers for final acceptance. Preserve pinned synthetic-only fixtures and independent test adapter. Exactly one new registered suite (36 -> 37) and four exact-count assertions across three existing files plus workflow registration; no weakening. Chores/verification owns completion and evidence.

### H. N-4 symbol index

Preserve current generator scope, which excludes nested `core/glossary_plugin/*.py`. Do not expand generator coverage in this milestone. Document package ownership and entry points in architecture documentation. After indexed Python source is committed and clean, the later authorized stage regenerates and checks the existing index. Do not claim N-4 passed until checked.

## 3. STOP after coding — required Remaining Tests handoff

Return a concise English report with:

1. Verdict: `CODING COMPLETE — REMAINING TESTS` or `BLOCKED` (include precise reason, evidence and scope). Never use PASS/implemented-and-verified for untested behavior.
2. Exact local baseline, branch, worktree status, changed/new paths and key symbols; identify pre-existing unrelated files separately. Summarize G1–G6 completion and any deviation with source pointers.
3. Core API and host seam map sufficient for a lower-cost agent to write tests without re-planning; include failure injection hooks and transaction boundaries.
4. Checks actually executed, commands, results, and unverified claims. List known risks and blockers, including packaging or native GUI uncertainties if found.
5. Remaining Tests: actionable checklist with paths, exact commands, fixture provenance, expected outcomes, four count pins and 37-suite registration, required profile accounting, dormant regression, failure injection, native Windows DPI/clipboard/teardown, production catalogue local smoke, resource benchmarks, docs and N-4, clean exact-head Windows/Ubuntu CI. Separate local-only and remote-capable work. Include any needed fix to implementation, not just tests.
6. Confirm no unauthorized branch/commit/push/PR/merge/release, sister-repo edits, or production-data vendoring. Stop and return control to Lead; do not proceed to G8.

---

## Appendix — Original approved Implementation Plan (verbatim)

The original plan's Stage 1/read-only status and proposed decisions are retained as provenance, superseded by the authorization and binding addendum above. Source upload SHA-256: `586af38df8a7ed6e44cd378cfa243a786c2777b0f3b545c945018500aef330e1`.

---

# GLOSS-01 — Implementation Plan

**Status: Ready for Project Lead review · Stage 1 · Read-only**

I recommend implementing GLOSS-01 as a statically built-in, independently testable glossary package with a narrow integration layer in `MisoraApp`. The plugin should own glossary interpretation, masking and verification. Misora should retain ownership of document identity, clipboard operations, CSIF, Undo, configuration and persistence.

The approved design is feasible without changing the existing translation engines, introducing dependencies or restructuring Misora's mixins.

I identified several integration hazards that the implementation must explicitly address, particularly sparse addressing, UID fallback, metadata paste, session replay, and secondary XUAT failure handling.

## 1. Verified baseline and authority

| Item | Verified baseline |
|---|---|
| Misora | `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` |
| Internal version | `1.4.15.38` |
| Upstream glossary | `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` |
| Schema | 3 |
| Contract revision | 1 |
| Consumer profile | `misora-gloss01-1` |
| Parent profile | `v3-safe-external-1` |
| Production data | 348 entries, 27 voices |
| Synthetic manifest | 115 reference cases, 19 additional expectations |
| Registered headless suites | 36 distinct modules |
| Local environment | Windows 11 Pro, Python 3.12.10 x64 |

The governing authorities are [Misora #49, DL-01 through DL-07](https://github.com/ImaterialC/Misora-Editor/issues/49), [upstream #113](https://github.com/ImaterialC/PriconneRe-TL/issues/113), the [pinned behavioral contract](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/CONTRACT.md), and the [pinned conformance vectors](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json).

I inspected the pinned upstream Git objects directly, including the schema, canonical data, reference engine, semantic validator, composer and XU003 scanner.

The amendment in #49 supersedes the historical charter wherever they conflict. **Feature Freeze remains active.**

---

## 2. Proposed architecture

```mermaid
flowchart TD
    A[Options and AI Prompt Panel] --> B[MisoraApp]
    B --> C{Committed configuration armed?}
    C -->|No| D[Existing Misora workflow]
    C -->|Yes| E[Glossary host adapter]

    F[External glossary.json] -->|Read-only bounded load| G[Validated immutable catalogue]
    E --> G
    G --> H[Context and matching engine]
    H --> I[Masked bodies and occurrence ledgers]
    I --> J[Micro-prompt builder]
    J --> K[Explicit sparse CSIF export]
    K --> L[Clipboard success]
    L --> M[Document session]

    N[Glossary response] --> O[Envelope and address validation]
    M --> O
    O --> P[Verify and restore]
    P --> Q[Review and final validation]
    Q --> R[Single atomic Undo operation]

    S[Ordinary CSIF and Save and XUAT] --> T[Independent armed XU003 scanner]
```

### Proposed file ownership

| Path | Responsibility |
|---|---|
| `core/glossary_plugin/__init__.py` | Minimal public API without eager runtime initialization |
| `core/glossary_plugin/config.py` | Immutable settings and activation predicate |
| `core/glossary_plugin/models.py` | Frozen catalogue, evidence, ledger and diagnostic types |
| `core/glossary_plugin/loader.py` | Bounded external-file acquisition, strict JSON and digest |
| `core/glossary_plugin/validation.py` | Supported schema, references, conflicts and fixed declarations |
| `core/glossary_plugin/context.py` | Display composition and independent identity decisions |
| `core/glossary_plugin/spans.py` | Protected spans, newline shadow and bracket safety |
| `core/glossary_plugin/engine.py` | Deterministic substitution and restoration |
| `core/glossary_plugin/guardrails.py` | Fixed XU003, TL_NOTE_LEAK and avoid rules |
| `core/glossary_plugin/prompt_builder.py` | Bounded guidance and response-envelope composition |
| `core/glossary_plugin/session.py` | Immutable generation and response validation |
| `ui/dialogs/glossary_preview.py` | Glossary-specific review dialog |
| [misora.py](D:/Misora-Editor/misora.py) | Host orchestration, transactions, lifecycle and persistence guards |
| [ui/ai_prompt_panel.py](D:/Misora-Editor/ui/ai_prompt_panel.py) | Operational controls and status |
| [ui/dialogs/options_modal.py](D:/Misora-Editor/ui/dialogs/options_modal.py) | Persistent configuration |
| [core/script_codec.py](D:/Misora-Editor/core/script_codec.py) | Additive explicit-sparse serialization support |

The package should use only the Python standard library and its own relative imports. Its APIs should accept strings, immutable records and evidence objects, with no dependency on Tk, `MisoraApp`, `StoryDocument`, an installed glossary, or a sibling repository.

I recommend testing package independence in an isolated interpreter with only the package available. The existing `core/__init__.py` eagerly imports other Misora modules, so a successful ordinary `core.glossary_plugin` import alone would provide insufficient isolation evidence.

**No generic plugin manager, CLI, subprocess, remote service, external Python execution or production glossary vendoring is needed.**

---

## 3. DL-01 — Configuration and dormant behavior

### Configuration

Add a dedicated top-level preference block.

```json
{
  "glossary": {
    "enabled": false,
    "glossary_path": ""
  }
}
```

Use a total, fail-closed `GlossaryConfig.from_dict()`.

- Accept only a real Boolean for `enabled`.
- Accept only a string for the path.
- Preserve the configured path when disabled.
- Reject malformed configuration without raising during startup.
- Keep the settings independent of `MTLConfig`, MeCab and AI Prompt presets.

### Runtime states

| State | Condition | Glossary Copy | XU003 |
|---|---|---|---|
| Dormant | Disabled or blank path | Existing behavior | OFF |
| Armed, unchecked | Enabled with nonblank path | Validate on demand | ON |
| Armed, ready | Successful validated load | Masked export | ON |
| Armed, unavailable | Missing, invalid, unsupported or changed input | Block new masked export | ON |

The important distinction is that **arming depends exclusively on committed configuration**. Catalogue validity must never determine whether the persistence guard operates.

Dormant operation creates no catalogue, index, session store, scanner instance, polling job or glossary worker. It performs no glossary filesystem probes.

### Settings transaction

The existing [preference writer](D:/Misora-Editor/misora.py#L1788) already supports candidate configuration overrides for MTL and MeCab and writes through a temporary file followed by `os.replace`.

Extend that pattern with `glossary_config_override`.

Both settings and the quick toggle should use one host transaction:

1. Construct an immutable candidate.
2. Warn when disabling or changing paths would invalidate outstanding sessions.
3. Persist the candidate through `_save_user_prefs`.
4. Publish the committed configuration only after successful persistence.
5. Invalidate affected sessions and update both UI surfaces.

Cancel, DPAPI failure or filesystem failure retains the previous configuration and sessions.

### UI placement

Use the existing scrollable [MTL & XUAT Settings body](D:/Misora-Editor/ui/dialogs/options_modal.py#L1004).

Proposed compact section:

```text
Glossary v3 Plugin — Read-Only

[ ] Enable Canonical Glossary
[ External glossary.json path          ] [Browse] [Clear]
Status: Dormant

[Save Glossary Settings]
```

The status should describe the last validated state. Opening Options while disabled must not read the file.

Inside `AIPromptPanel`, provide a compact enable toggle, status, and explicit actions for glossary responses and ordinary export.

Preserve the existing five categories, the single Tk root, shortcut isolation, theme behavior, and teardown handling.

Native Windows 125% DPI fit at 760×520 remains a verification requirement.

---

## 4. DL-02 — Supported external data

### Measured upstream fixtures

| Property | Production | Synthetic base |
|---|---:|---:|
| File or compact fixture size | 150,543 B | 3,957 B |
| Entries | 348 | 13 |
| Voices | 27 | 0 |
| Maximum nesting depth measured | 5 | 5 |
| Longest individual string | 601 | 103 |
| Maximum aliases per entry | 3 | 0 |
| Maximum JP exclusions per entry | 22 | 1 |
| Maximum avoid terms per entry | 7 | 2 |
| Maximum JP surface length | 20 | 5 |

Production includes 203 automatic entries, 15 context-gated entries, 62 scoped variants and 68 entries with omitted mode, which defaults to `prompt_only`.

### Proposed consumer limits

These are proposed implementation policies for Lead review. They are deliberately above the observed data sizes, with independent caps for expensive operations.

| Resource | Proposed maximum |
|---|---:|
| External JSON bytes | 2 MiB |
| JSON nesting depth | 16 |
| Aggregate JSON nodes | 100,000 |
| Entries | 4,096 |
| Voices | 512 |
| Unit display records | 4,096 combined |
| Individual prose string | 4,096 characters |
| JP/EN matching literal | 256 characters |
| Aliases per entry | 32 |
| Exclusions or avoid terms per entry | 64 each |
| Total indexed surfaces | 16,384 |
| Supported honorific slots | Exactly 10 |
| JP suffix spellings | 64 combined |
| One source body | 16,384 characters |
| One response body | 32,768 characters |
| Export targets | 1,024 |
| Aggregate source or response | 1 MiB UTF-8 each |
| Candidate occurrences | 4,096 per box, 65,536 per operation |
| Ledger occurrences | 512 per box, 16,384 per generation |
| Micro-prompt | 8,192 characters |
| Retained session payload | 16 MiB aggregate across documents |

Also impose an explicit aggregate matching-work budget, initially **32 million character inspections per operation**, using indexed candidate dispatch and measured work counters.

Reject operations exceeding matching, ledger or verification limits. Never silently discard a matching candidate or partially activate an oversized catalogue.

Optional guidance can omit complete lower-priority hints within its budget, with visible omission counts.

The limits require benchmarking against realistic chapter sizes before final acceptance. Production glossary size alone cannot establish suitable story-workload limits.

### File acquisition

On explicit armed Copy:

1. Require a trusted user-selected local absolute path.
2. Reject UNC/device paths, alternate streams, directories, special files and detectable symlink/reparse components.
3. Inspect path components before resolving them.
4. Open read-only and verify the opened file is regular.
5. Read at most the byte limit plus one.
6. Compare opened-file identity, size and timestamps before and after reading, and compare the resulting path identity where supported.
7. Calculate SHA-256 over the exact bytes.
8. Reject detected replacement or modification.
9. Strictly decode and validate a privately owned snapshot.

No background polling or freshness decisions based exclusively on `(mtime_ns, size)`.

Reusing an immutable validated catalogue is permitted after a fresh bounded read establishes the same digest. Paste never reloads the external file.

Filesystem checks reduce accidental races. They cannot establish immunity against hostile concurrent filesystem manipulation.

### Validation contract

Implement the complete supported shape of the [pinned schema](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/glossary.schema.json) with explicit standard-library validation.

Required checks include:

- Strict UTF-8, recursive duplicate-key rejection, nonfinite rejection, bounded integer parsing and Boolean-as-integer rejection.
- Required and optional fields, closed objects, permitted types, enums, uniqueness, array lengths and nonempty strings.
- Unique entry IDs, valid canonical/alias relationships, inherited identity restrictions and verified automatic identities.
- Active member references, reciprocal voice references and six-digit unit identifiers.
- Typed unit overrides, variant references and non-playable display references.
- Valid replacement chains, reserved tombstones, cycle detection and active terminals.
- No active reference to a deprecated identity.
- Equal-priority candidate conflicts across overlapping contexts, including automatic/gated and gated/gated combinations.
- Normalized display conflicts.
- Unique honorific slots and JP suffixes.
- Exact supported placeholder templates, tags, token expression and leak expression.
- Exactly one approved `TL_NOTE_LEAK` declaration.

Bind approved regex semantics to local constants. Never compile expressions supplied by the external catalogue.

Avoid terms must be escaped literals. Restoration substitutions should use callable replacements so glossary strings cannot acquire regex replacement semantics.

Repository history continuity and database coverage remain upstream responsibilities. A consumer reading one snapshot cannot prove historical ID continuity.

---

## 5. DL-03 — Identity and matching engine

### Identity architecture

Expose independent results for:

| Evidence | Permitted use |
|---|---|
| Lexical spelling | Display composition and matching |
| Verified occurrence referent | Identity-dependent masking |
| Verified speaker | Voice guidance and self-reference verification |
| Chapter roster or filename | Contextual hint |
| Voice exclusion | Negative evidence |
| Unit override | Display spelling |

[StoryDocument._rebuild_boxes](D:/Misora-Editor/core/story_ast.py#L348) captures speaker text and voice cues. I found no authoritative source mapping that establishes canonical identity from filename or voice cue alone.

The initial adapter should therefore:

- Preserve unknown identity for narration, blank labels, ambiguous speakers and unmapped NPCs.
- Withhold gated masking where occurrence authority is unavailable.
- Withhold speaker-dependent guidance and waivers without positive evidence.
- Continue matching unrelated eligible automatic terms.
- Permit verified evidence injection through the pure core API for independent testing.

The Maho and Rin collision cases must remain unresolved without additional evidence.

| Surface | Priconne unit | Collab unit | Canonical display reference |
|---|---:|---:|---:|
| Maho | 101001 | 139301 | 1108 |
| Rin | 102601 | 112501 | 1130 |

Both canonical entries are `context_gated` in the pinned production data.

The initial implementation must not invent a filename grammar, derive units through arithmetic, or treat variant IDs as speaker identities.

**Practical consequence:** automatic masking can ship with conservative identity handling. Real character-voice coverage may remain limited until authoritative source evidence is established.

### Substitution order

Implement the pinned matching algorithm in the following order:

1. Reject the raw placeholder sentinel and unsupported contexts.
2. Compute protected intervals.
3. Construct the newline-removing exclusion shadow with raw-offset mapping.
4. Enumerate overlapping literal matches.
5. Apply context, identity, exclusion and boundary rules.
6. Rank longest match, nickname priority, earliest offset.
7. Select non-overlapping winners.
8. Apply targeted stutter exclusion to winners.
9. Consume eligible honorific suffixes.
10. Emit masked text, immutable occurrence ledger, active unmasked terms and stutter records.

Preserve canonical tag derivation, same-English alias collapse, distinct-English alias IDs, nickname IDs, elongation, suffix exclusions and layered honorifics.

The implementation must preserve all five tags and ten slots.

### Restoration rules

| Verification outcome | Required result |
|---|---|
| Equal counts | Pass |
| Known duplication | Soft flag |
| Repeated occurrence reduced with at least one survivor | Pass, subject to guardrails |
| Complete structured-context drop | Hard reject |
| Verified self-reference, explicit first-person | Pass |
| Verified self-reference, missing style | Soft flag |
| Explicit third-person-name | Soft flag |
| Explicit mixed | Pass only with qualifying first-person evidence |
| Verified group member | Apply the inherited member waiver |
| Unknown speaker complete drop | Soft flag |
| Unknown, mutated or malformed token | Hard reject |

Perform exact-token accounting before restoration. Use the owning ledger's captured EN and slot values.

Retain the reference's global duplicate-suffix deduplication behavior, including its known possibility of affecting another matching occurrence.

Run TL_NOTE_LEAK and avoid enforcement against normalized inspection copies. Preserve the actual restored output.

Avoid auditing must include dropped/reduced source and token IDs, active unmasked entries and applicable stutter entries. Clean one-to-one ledger restoration must remain exempt unless another audit reason applies.

---

## 6. DL-07 — Protected spans and bracket handling

The existing [TagMasker expression](D:/Misora-Editor/core/ngui_tags.py#L123) and upstream protection expression have different coverage.

| Input | Required GLOSS-01 treatment |
|---|---|
| `[rub:reading]base[/rub]` | Protect complete pair |
| Empty ruby annotation | Protect complete pair |
| Multiline ruby | Protect complete pair |
| Malformed or unmatched ruby | Fail safely |
| NGUI color, gradient, size, URL and reset | Protect recognized syntax |
| Angle markup | Preserve reference coverage |
| `{playername}`, `{0}`, named braces | Protect |
| `%s`, `%d`, `%3D` | Protect |
| Literal and actual newline forms | Preserve according to contract |
| `[Name]` | Skip bracket-adjacent masking |
| `[[[G_F_1901]]]` | Hard reject unexplained drift |

Implement an independent protected-span tokenizer which unions the required semantics. Leave shared `TagMasker` and MeCab unchanged.

I recommend distinguishing recognized adjacent markup delimiters from unexplained literal brackets. The reference `protected` and `url` vectors expect names between recognized tags to remain maskable. Literal `[Name]` must abstain under the Misora profile.

This distinction should be explicitly approved during Plan review.

For every exported body, retain a source-aware protected-literal and markup signature covering ordered tag structure, complete ruby payloads, placeholder multiplicity and escaping.

Before Apply, reject added, missing or mutated protected structures and unexplained token-bracket adjacency. Do not globally strip brackets or normalize malformed tokens into valid ones.

---

## 7. DL-04 and DL-05 — Copy, eligibility and CSIF

### Source-derived hazards

| Existing behavior | Required treatment |
|---|---|
| [Copy AI Prompt](D:/Misora-Editor/misora.py#L13115) serializes the whole document | Add a separate armed branch |
| [CSIF serializer](D:/Misora-Editor/core/script_codec.py#L401) emits numberless contiguous headers | Force explicit sparse addresses for glossary exports |
| [CSIF parser](D:/Misora-Editor/core/script_codec.py#L186) tolerates leading content and indented headers | Enforce glossary framing before parsing |
| [Sparse application](D:/Misora-Editor/core/script_codec.py#L512) falls back to original position | Prohibit fallback in glossary Apply |
| [Host paste](D:/Misora-Editor/misora.py#L13389) also has positional recovery | Use strict UID resolution |
| [StoryDocument.inject_box](D:/Misora-Editor/core/story_ast.py#L671) can convert dialogue kind when given a speaker | Pass `new_speaker=None` |
| [Continuation markers](D:/Misora-Editor/core/continuation_box.py#L34) are ephemeral | Exclude every known marked target without claiming persistent detection |

### Eligibility

| Target | Glossary export |
|---|---|
| Unlocked, single-segment dialogue | Eligible |
| Unlocked, single-segment narration | Eligible |
| Locked box | Excluded |
| Known PA-04 continuation | Excluded |
| Multi-segment box | Excluded |
| Box 0 metadata | Ordinary workflow only |
| Missing or ambiguous UID | Reject unsafe target generation |

Use the current committed `box.clean_text`. Never silently substitute stored original JP.

Flush Quick Edit, relevant widget state, continuous edits and preset edits before capturing the generation. Block glossary operations while unapplied Raw Commands edits could create ambiguity.

Report excluded counts by reason. When no eligible targets exist, explain the result and offer ordinary export without creating a phantom session.

### Export framing

Add an explicit-sparse option to the serializer, defaulting to existing behavior. Feed it immutable projected body data, without temporarily changing the live document.

Require a round-trip preflight through the existing parser, including body escaping, Unicode speakers, narration, trailing blank lines and header-like body content.

The clipboard payload should be composed in this order:

```text
[Selected preset, unchanged]

[Transient glossary instructions]
[Bounded chapter-specific guidance]
[Response format requirements]
=========================

GLOSS-SESSION: <unpredictable-export-nonce>
@@#1|Speaker
Masked dialogue body
@@#4|_
Masked narration body
```

The transient instructions must explicitly resolve the built-in preset's whole-story and CSIF-only language for this response.

The response must begin with the matching `GLOSS-SESSION` line, followed by sparse CSIF only.

Generate at least 128 bits of randomness using `secrets`. Require canonical ASCII address spelling and exact exported normalized headers.

Keep the original preset text unchanged. Preserve [ordinary empty-header composition](D:/Misora-Editor/core/ai_prompt_presets.py#L175) byte-for-byte when dormant.

### Micro-prompt

Include only:

- Token preservation and slot instructions.
- Relevant pronoun/tag explanations.
- Positively authorized voice guidance.
- Active prompt-only terms and winning stutter guidance.
- Explicit response-envelope instructions.

Treat glossary prose as bounded, delimited data. Prevent catalogue strings from creating additional envelope or CSIF directive lines.

Guidance does not establish prompt-injection immunity or translation correctness.

---

## 8. Immutable document sessions

Maintain one latest successful generation per open document lifetime.

A session should contain:

```text
ExportGeneration
    document_lifetime_id
    generation_nonce
    configuration_epoch
    schema_version
    contract_revision
    profile
    catalogue_sha256
    immutable_catalogue
    exported_targets
    remaining_target_uids

ExportTarget
    sparse_address
    primary_record_uid
    source_sha256
    original_clean_text
    normalized_header
    original_speaker
    kind
    segment_signature
    eligibility
    speaker_evidence
    referent_evidence
    masked_text
    occurrence_ledger
    active_unmasked_terms
    stutter_skips
    protected_signature
```

Use privately owned immutable values throughout. Frozen dataclasses containing caller-owned mutable dictionaries would be insufficient.

### Publication and invalidation

| Event | Session behavior |
|---|---|
| Successful clipboard publication | Publish new generation |
| Clipboard failure | Retain previous valid generation |
| Invalid external file on subsequent Copy | Retain previous generation and block new Copy |
| Successful partial paste | Consume committed targets |
| Failed paste or Cancel | Retain outstanding targets |
| Undo | Never resurrect consumed targets |
| Successful new export | Supersede prior generation |
| Document switch | Retain independent open-document session |
| Close, reload, prune, whole-document replacement | Invalidate affected lifetime |
| Successful disable or path change | Clear affected sessions |
| Application teardown | Clear all sessions and pending work |

The [clipboard implementation](D:/Misora-Editor/misora.py#L992) calls `update_idletasks()`. Revalidate document and configuration identity following clipboard publication before associating a generation with the host.

Bind lifecycle cleanup to `_prune_document_caches`, `_teardown_app_resources`, successful Raw Commands replacement and any document replacement path that bypasses ordinary reopening.

A matching nonce establishes correlation. It does not authenticate a response or certify its meaning.

---

## 9. Paste preview and atomic application

### Explicit routes

Provide visibly separate operations:

- **Paste Glossary Response**
- **Paste Ordinary Script**
- **Copy Ordinary Script**

Existing ordinary Script Copy and file export remain available while armed.

When a glossary envelope is present, ordinary CSIF entry points must redirect to the glossary response workflow or reject it. They must never silently discard the envelope.

When an outstanding session exists and the response has no envelope, require an explicit route choice. Token-free ordinary text cannot reliably be distinguished from an envelope-stripped AI response.

### Ingress inventory

| Source | Required integration |
|---|---|
| [on_paste_cross_box](D:/Misora-Editor/misora.py#L13515) | Shared route selection and armed scanning |
| `on_apply_translation_clipboard` | Same behavior through its existing alias |
| [on_import_script](D:/Misora-Editor/misora.py#L13529) | File-input route and armed scanning |
| [_show_paste_preview_and_apply](D:/Misora-Editor/misora.py#L13166) | Central ordinary CSIF guard |
| [_handle_editor_csif_paste](D:/Misora-Editor/misora.py#L4296) | Guard before chooser and prevent envelope bypass |
| [on_box_paste](D:/Misora-Editor/misora.py#L6898) | Check parsed blocks and cached `BoxSnapshot` payloads |
| [_on_card_paste_caret](D:/Misora-Editor/misora.py#L7146) | Guard recognized CSIF before routing |
| Editor Ctrl+V detection | Preserve explicit classification |
| Native text editing | Remains available, subject to final Save protection |

The metadata-only early return at [line 13185](D:/Misora-Editor/misora.py#L13185) is particularly important. Ordinary scanning must execute before this branch and cover title, subtitle, summary, speaker and body fields.

Glossary responses containing metadata directives must be rejected outright.

### Glossary response algorithm

1. Require an armed configuration and matching live generation.
2. Validate and remove the envelope.
3. Require canonical sparse CSIF without unsolicited preamble.
4. Reject duplicate, foreign, consumed or out-of-generation addresses.
5. Compare exact normalized headers.
6. Revalidate document identity, UID, source digest, speaker, kind, segment signature, locks and eligibility.
7. Verify and restore every requested body against its immutable snapshot.
8. Validate protected markup.
9. Apply optional wrapping to restored text.
10. Rescan and validate final candidates.
11. Display the complete preview, including omissions and diagnostics.
12. Repeat live-state validation immediately before commit.

Any hard rejection aborts the entire requested paste.

A soft flag requires affirmative review even when `confirm=False`, under mocked message boxes or in a headless invocation. Advisory warnings remain visible.

Unrequested sparse targets remain available for later response subsets.

### Transaction strategy

I recommend a staged document transaction using the existing `DocumentRecordsDelta` with reversible modified-UID fields.

The ordinary `apply_to_document()` path contains UID fallback, lock skipping and speaker behavior that conflicts with the stricter glossary requirements.

For glossary Apply:

- Construct a private staged document from current records and removed-record state.
- Resolve each requested UID uniquely and verify its sparse address.
- Inject only restored text with `new_speaker=None`.
- Require the same target identities and single-segment structure afterward.
- Verify all untargeted records, metadata, locks and original JP mappings remain unchanged.
- Prepare one existing Undo operation containing the complete before/after state.
- Publish the staged changes under the host's transaction ownership.
- Update modified indices, modified UIDs, cached document state and dirty state.
- Consume successful session targets only after the Undo operation commits.
- Refresh the UI once.

Snapshot sufficient journal state to restore Undo, Redo, revision and saved revision if journal publication fails. The existing [journal batch context](D:/Misora-Editor/core/undo_journal.py#L185) calls `end_batch()` in `finally`, so exception handling alone does not guarantee rollback.

A wholly unchanged response should produce no artificial Undo entry or dirty revision. I recommend leaving those targets outstanding until a successful mutation or re-export.

Preserve DEC-17 flat redistribution in ordinary CSIF and the existing PA-04 continuation behavior.

---

## 10. DL-06 — Armed persistence protection

Implement the exact fixed XU003 scanner independently of catalogue validity.

```regex
\[\[[Gg]_[^\]]*\]\]|\[\[[Gg]_|(?<![A-Za-z0-9_])[Gg]_[A-Za-z]+_\d{4,}(?::[A-Za-z0-9_]+)?(?![A-Za-z0-9_])
```

Use default Python Unicode semantics. Do not add global `IGNORECASE` or `ASCII`.

Keep normalized verification inspection separate from raw persistence scanning.

### Writer inventory and proposed coverage

| Writer | Scope | Guard location |
|---|---|---|
| Active plain-text Save | Entire authoritative outgoing text | Before backup at [9511](D:/Misora-Editor/misora.py#L9511) |
| Active bundle Save | Persisted record arguments, metadata, speakers, segment and joined text | After widget reconciliation, before [9570](D:/Misora-Editor/misora.py#L9570) |
| Active V2 Save | Same document fields and final V2 serialization | Before [9609](D:/Misora-Editor/misora.py#L9609) |
| Inactive bundle Save | Cached authoritative document | Before [9789](D:/Misora-Editor/misora.py#L9789) |
| Inactive V2 Save | Cached document and serialized V2 | Before [9823](D:/Misora-Editor/misora.py#L9823) |
| Inactive plain-text Save | Cached outgoing text | Before [9836](D:/Misora-Editor/misora.py#L9836) |
| Modified-box XUAT sync | Complete outgoing replacement RHS batch | Before [batch_sync](D:/Misora-Editor/misora.py#L9004) |

### Primary Save

For ordinary plain-text documents, scan the complete outgoing text. This intentionally includes any apparent keys, comments or headings because Misora's ordinary text editor does not establish XUnity mapping semantics.

For story documents, inspect every nonremoved persisted record argument, including unmanaged arguments, plus projected and joined dialogue and metadata. This prevents coverage gaps from hidden metadata, skipped records or segment-boundary remnants.

Calculate final V2 text before creating backups.

Preserve DEC-18 and DEC-21 conflict precedence. Recheck after any overwrite confirmation that introduces a re-entrant opportunity.

An armed failure must:

- Return `False`.
- Create no backup or outgoing write for the rejected content.
- Preserve dirty and retry state.
- Preserve the saved checkpoint and journal state.
- Restore stale-divergence state where applicable.
- Provide actionable locations without a confirm-through option.

### Secondary XUAT synchronization

The host builds `BatchSyncTarget.new_english` from `box.clean_text` at [line 8924](D:/Misora-Editor/misora.py#L8924). The actual writer then calls [escape_xuat_value](D:/Misora-Editor/core/xunity_sync.py#L718).

Preflight every eligible proposed target, checking both the intended translation and the exact escaped outgoing RHS before invoking `batch_sync`.

Do not scan JP keys or rewrite existing dictionary lines outside the batch.

A separate raw mapping-line adapter should reproduce upstream XU003 line classification for conformance testing, including escaped equals and Unicode digits. Misora's `split_xuat_line()` has additional exclusions, so it should not be assumed equivalent to the upstream validator.

If any target fails preflight, abort the entire secondary batch.

Preserve the existing primary-success contract:

- Active and inactive primary Save retain `True`.
- Pending modified UIDs and indices remain available for retry.
- No XUAT file backup, conflict prompt or write occurs.
- Surface a secondary warning.
- Leave `_clearable_xuat_sets()` and `resolve_xuat_text_roots()` unchanged.

### Explicit exclusions

The following remain outside the GLOSS-01 persistence guarantee:

- Direct cross-file Replace All writes.
- `BulkFileDelta` history restoration and rollback.
- Direct script exports.
- XUAT cleanup/archive operations.
- Other independent writers and external editors.
- Operation after explicit plugin disablement.

Manual typing and in-memory Undo/Redo remain available. No generic filesystem interceptor or rollback blocker should be introduced.

---

## 11. Independent conformance and regression plan

### Pinned fixture integrity

| File | SHA-256 |
|---|---|
| `CONTRACT.md` | `1d3e7c918317a30fd2be5e02b1bfa2114810122ffa6ca37323030be129e05c19` |
| `glossary.schema.json` | `59b4e42a2a77870b26ff9a2af65154334a952c7f00d9a5dd157dc94fa0c368f2` |
| `glossary.json` | `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756` |
| `conformance_vectors.json` | `589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec` |

Only the synthetic manifest or its traceable synthetic test-only representation should enter Misora's test fixtures.

### Manifest accounting

The pinned manifest contains the following independently counted expectations.

| Profile | Expectations |
|---|---:|
| `v3-reference-1` | 115 |
| `v3-safe-external-1` | 13 |
| `misora-gloss01-1` | 5 |
| `lifecycle-policy` | 1 |
| **Total** | **134** |

The 115 reference operations consist of:

- 44 substitution cases.
- 56 verification cases.
- 12 XU003 scanner cases.
- 3 display-composition cases.

Seven reference cases carry explicit alternative profile expectations.

| Case | Consumer expectation |
|---|---|
| `ruby` | Protect entire pair |
| `ruby-empty` | Protect entire pair |
| `ruby-multiline` | Protect entire pair |
| `default-style` | Soft flag |
| `bracket-adjacency` | Review requirement strengthened to hard rejection under DL-07 |
| `gated-tie` | Reject catalogue |
| `gated-tie-reversed` | Reject catalogue |

The independent consumer adapter should select the most specific applicable expectation, retain the superseded reference result in its accounting, and report intentional divergences separately.

The `gated-active` test requires explicit synthetic occurrence authority. A chapter roster alone must not satisfy it.

Implement the replacement-cycle policy case as a supported loader rejection.

Each verification case must also check its supplied substitution expectations. All 56 verification cases include these prerequisites.

### New headless suite

Create exactly one registered module:

`tests/test_glossary_v3_headless_contract.py`

Use isolated test classes inside that module for:

1. Configuration totality and dormant behavior.
2. Independent package import.
3. Bounded external input and strict JSON.
4. Semantic references and replacement graphs.
5. Fixed declarations and external-regex rejection.
6. Pinned conformance vectors.
7. Identity evidence and collab abstention.
8. Protected spans and bracket drift.
9. Explicit sparse CSIF round trips.
10. Clipboard publication failures.
11. Immutable session drift, nonce mismatch and token-free responses.
12. Partial paste, replay and stale-state rejection.
13. Atomic rollback, Undo/Redo and modified-UID provenance.
14. Ordinary metadata and script ingress.
15. Active/inactive Save and secondary XUAT behavior.
16. Configuration cancellation, teardown and governance locks.

Include injected failure points for second-target mutation, journal recording, journal publication, clipboard failure, configuration persistence failure, reload during review and lock changes during review.

### Existing test dependency audit

I performed a targeted symbol grep across the 115 existing `test*.py` files.

**63 files matched direct integration symbols**, comprising 22 registered headless modules and 41 additional test modules. This is a dependency inventory, not a test execution result.

<details>
<summary>Exact dependency grep and matching test families</summary>

```powershell
rg -l -g 'test*.py' '\b(on_copy_ai_prompt|compose_ai_prompt_payload|AIPromptPanel|OptionsSettingsModal|_load_user_prefs|_save_user_prefs|_show_paste_preview_and_apply|on_paste_cross_box|on_apply_translation_clipboard|on_box_paste|_handle_editor_csif_paste|_on_card_paste_caret|on_import_script|ScriptPastePreviewDialog|on_save|_save_document_entry|_sync_modified_boxes_to_xuat|_prune_document_caches|_teardown_app_resources|script_codec|DocumentRecordsDelta|MasterUndoJournal|safe_clipboard_set|safe_clipboard_get)\b' tests
```

Registered headless matches:

- `test_bugfix_w1a_core_data_safety`
- `test_bugfix_w1b_replace_undo_save_kernel`
- `test_bugfix_w3a_ui_shell_codec`
- `test_mecab_ruby_headless_contract`
- `test_mod_03_ui_dialogs_common_extract`
- All `test_mod_06` through `test_mod_13` extraction suites
- `test_pa01_layout_contract`
- `test_pa02b_headless_contract`
- `test_pa03_headless_contract`
- `test_pa04_headless_contract`
- `test_pa05a_headless_contract`
- `test_pa05b_headless_contract`
- `test_script_codec`
- `test_stab_w1_10_batch_rawbytes_mock_deepcopy`
- `test_stab_w1_11_bundle_external_fingerprint`

Additional matches:

- `test_misora_core`, `test_misora_ui_integration`
- `test_p3_s04`, `s05`, `s06`, `s07`, `s09`, `s10`, `s12`, `s13`, `s18`, `s19`
- `test_pa03_live_tk`, `test_pa04_live_tk`
- `test_phase1_manual_verification`
- `test_phase2_required`
- `test_phase4_import_export_preview`
- `test_phase5_mtl_security_preview`
- `test_s1_open_file_safety`
- `test_s2_dirty_contract`
- `test_s3_document_close`
- `test_s4_view_model_sync`
- `test_s7_undo_speaker_safety`
- `test_s8a_dialog_grab_safety`
- `test_s9c_workspace_safety`
- `test_stab_w0_02_teardown_lifecycle`
- `test_stab_w1_01_multifile_replace_safety`
- `test_stab_w1_03_speaker_paste_undo`
- `test_stab_w1_08_state_undo_lifecycle_safety`
- `test_stab_w1_09_jpkey_provenance_xuat_clear`
- `test_stab_w2_02_t08a_geometry_win64`
- `test_stab_w2_04_t15_cross_file_clipboard_meta`
- `test_v15_s02_fonts_ruler_metrics`
- `test_v15_s03_all_script_preview_paste`
- `test_v15_s06_tools_word_wrap`
- `test_v15_s08_release_gate_stress`
- `test_v15_s09_core_fixes_54d`
- `test_v15_s11b_scanner_save_preview`
- `test_v15_s11b2_xuat_batch_sync`
- `test_v15_s11d_import_ux_productivity`
- `test_v15_s11e_polish_splash_menu_tooltips`

Indirect coverage should also include PA-02b live Options geometry, PA-05a live cache behavior, AST voice-span tests, explicit-segment tests, XUAT EOL/escaping tests and the full existing CI manifest.

</details>

Particularly important existing regressions include:

- [PA-03 Copy matrix](D:/Misora-Editor/tests/test_pa03_headless_contract.py#L302), including the legacy mocked clipboard `None` success behavior.
- [CSIF contiguous and sparse serialization](D:/Misora-Editor/tests/test_script_codec.py#L145).
- [Partial application and journal rollback](D:/Misora-Editor/tests/test_stab_w1_03_speaker_paste_undo.py#L432).
- [Inactive Save and per-document state](D:/Misora-Editor/tests/test_p3_s06_doc_state_save.py#L131).
- [XUAT secondary failure tolerance](D:/Misora-Editor/tests/test_v15_s11b2_xuat_batch_sync.py#L672).

### CI registration and exact count pins

I verified **four assertions across three existing test files** that require coordinated updates.

| File | Required change |
|---|---|
| [ci-headless.yml](D:/Misora-Editor/.github/workflows/ci-headless.yml#L158) | Append the 37th suite |
| [test_pa04_headless_contract.py:491](D:/Misora-Editor/tests/test_pa04_headless_contract.py#L491) | `len(registered), 36` → `37` |
| [test_pa05b_headless_contract.py:770](D:/Misora-Editor/tests/test_pa05b_headless_contract.py#L770) | Registered-line count `36` → `37` |
| [test_mecab_ruby_headless_contract.py:1228](D:/Misora-Editor/tests/test_mecab_ruby_headless_contract.py#L1228) | `len(ci_suites), 36` → `37` |
| [test_mecab_ruby_headless_contract.py:1233](D:/Misora-Editor/tests/test_mecab_ruby_headless_contract.py#L1233) | Literal PA-04 assertion-source check `36` → `37` |

Correct the stale PA-04 comment mentioning 35 suites at the same time.

Keep exact equality assertions. Do not weaken them to minimum counts.

The future total test count must be obtained from actual execution. The historical 370-test figure cannot establish the new total.

---

## 12. Implementation sequence and gates

| Slice | Deliverable | Exit condition |
|---|---|---|
| G1 | Config, frozen models, fixed scanner | Independent import and dormant contract |
| G2 | Loader, validation, display composition | Supported pinned data shape and rejection design |
| G3 | Matching, protection, restoration and guidance | Complete pure API for independent vectors |
| G4 | Sparse export and immutable sessions | Safe generation publication and lifecycle |
| G5 | Preview and transactional Apply | Strict addressing, review and rollback |
| G6 | Settings, ordinary ingress and persistence guards | Armed coverage and OFF parity |
| G7 | Remaining Tests handoff | Exact changed paths and outstanding checks |
| G8 | Chores, regression execution and hosted verification | Exact-head evidence and QA report |

Under the approved charter, the implementation agent stops after core/GUI coding with **Remaining Tests**. The subsequent Chores and verification stage owns test completion, CI registration and remote evidence.

### Future verification commands

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_glossary_v3_headless_contract
```

Run all 37 registered suites using the exact workflow manifest.

After the indexed Python source has been committed and is clean, run:

```powershell
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

The current generator requires clean indexed sources. Its existing selection includes `misora.py`, direct `core/*.py` and recursive UI Python files. Nested `core/glossary_plugin/*.py` files fall outside its current selection. Preserve the existing generator scope unless separately authorized to expand it.

Additional acceptance requirements:

- Windows and Ubuntu Python 3.12 headless CI.
- BOM-safe in-memory compilation.
- Zero `.pyc` before and after verification.
- Native Windows clipboard round trips, including Unicode.
- Light and Dark UI at native 100% and 125% DPI.
- Missing, deleted, replaced and malformed external catalogues.
- Multi-document lifecycle and teardown with `weakref.ref(app)() is None`.
- Real local production-catalogue compatibility smoke, without committing production data.
- Fresh exact-head CI evidence.

---

## 13. Governance and rollback

### Proposed DEC-27

I recommend recording a dedicated DEC-27 during authorized implementation.

The decision should establish the supported consumer profile, independent built-in ownership, default-OFF behavior, bounded external data trust, immutable session requirement, occurrence authority, and the precise persistence guarantee.

Update the corresponding technical contract, feature status, architecture ownership and manual QA records at their appropriate lifecycle stages.

Preserve:

- Internal version `1.4.15.38`.
- Five Options categories.
- `AllScriptViewMixin` — 55 callables.
- `MtlDrawerMixin` — 26 callables.
- `SideDrawerMixin` — 13 callables.
- Existing mixin order and single Tk root.
- DEC-17, DEC-19, DEC-25 and DEC-26.
- Existing translation engines and dependencies.
- Legacy PNG assets.
- GLOSS-02 and all parked slices outside this authorization.

### Rollback

Operational rollback is a successful configuration disable transaction after warning about outstanding generations. This restores ordinary workflows and turns off the XU003 guard.

Engineering rollback should revert the authorized feature commits and their coordinated test, documentation and index updates. The external glossary remains untouched. No document-format migration or persistent session database is introduced.

---

## 14. Current execution report

| Check | Result |
|---|---|
| Requested Misora baseline | Verified |
| Pinned upstream commit and four glossary files | Verified |
| Consumer and upstream design locks | Inspected |
| Source and writer inventory | Completed |
| Conformance manifest accounting | Completed |
| Test dependency grep | 63 matching files |
| CI manifest | 36 distinct suites |
| Suite-count assertions | 4 identified |
| `PROJECT_STATE.md` | 10,259 / 15,360 bytes |
| `AGENTS.md` | 5,093 / 6,144 bytes |
| Existing `.pyc` files | 0 |
| Consumer conformance execution | 0 executed, pending implementation |
| Regression tests and native QA | Not run during planning |

Read-only inspection used `git rev-parse`, `git status`, `git diff`, `git ls-tree`, `git show`, targeted `rg` searches and in-memory Python 3.12 analysis with `-B -W error::SyntaxWarning`.

**Repository delivery:** `main` remains at `ef5d709f58e1c1b2cdff9a0296ccb3707942077b`. No tracked changes, new files, branch, commit, PR or external issue updates were created. The pre-existing untracked `PA-05a_Walkthrough.md` remains untouched.

**Recommendation:** approve the architecture subject to review of the proposed numeric limits, recognized-markup adjacency distinction, and unchanged-response consumption policy. Real filename and voice-cue identity authority remains unverified, with conservative abstention available for the initial implementation.

The next authorization gate is explicit **`PROJECT-LEAD-GO`** following Plan review, as required by Issue #49.