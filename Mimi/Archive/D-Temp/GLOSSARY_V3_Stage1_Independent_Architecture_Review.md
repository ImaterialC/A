# Canonical Glossary v3 — Independent Upstream Architecture Review

**Invited role:** Fresh Other Web AI reviewer (independent adversarial architecture review)
**Owner:** ImaterialC
**Scope:** Read-only, $0 paid API budget. No repository mutations, PRs, migrations, implementation, CI reruns, or local agent dispatch. Do not repeat the Misora UI design review.

## Goal

Find the smallest durable, independently deployable Glossary v3 contract for PriconneRe-TL, Misora-Editor and Leave-it-to-Mimi. Challenge the upstream Lead's candidate decisions rather than ratifying them. Compare documentation-only hardening, compatible data/validator adjustments, explicitly versioned behavioral changes, and schema-breaking alternatives. Do not assume new IDs, v4, shared runtime libraries or a CLI are needed.

## Pinned evidence

Upstream master verified at `2580a9f08f3e601a941f3be180de47738e4db8fd`; frozen reference merge `9148411362259d188983bf0f9f8f3a8ef168495b` ([PR #106](https://github.com/ImaterialC/PriconneRe-TL/pull/106)).

- [Canonical data](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/docs/glossary/glossary.json)
- [Structural schema](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/docs/glossary/glossary.schema.json)
- [Placeholder engine](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/tools/glossary/glossary_placeholder.py)
- [Semantic validator](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/tools/glossary/validate_glossary.py)
- [Unit composer](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/tools/glossary/unit_name_composer.py)
- [Placeholder tests](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/tools/glossary/test_glossary_placeholder.py)
- [Validator tests](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/tools/glossary/test_validate_glossary.py)
- [Composer tests](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/tools/glossary/test_unit_name_composer.py)
- [XUnity scanner](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/.github/scripts/validate_xunity.py) and [tests](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/.github/scripts/test_validate_xunity.py)
- [Glossary validation workflow](https://github.com/ImaterialC/PriconneRe-TL/blob/2580a9f08f3e601a941f3be180de47738e4db8fd/.github/workflows/glossary-validation.yml)
- [Misora Issue #49 (mutable charter)](https://github.com/ImaterialC/Misora-Editor/issues/49), [AST](https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/story_ast.py), [CSIF codec](https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/script_codec.py), [NGUI tags](https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/ngui_tags.py)
- [Mimi v2 loader](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/862433781d793977b01cd05eaff270302d01e366/src/mimi/extract/glossary_sync.py)

Reverify HEAD and relevant governance, but use pinned refs for comparisons. Missing source access is a blocker to source-verified claims, not an invitation to guess. Root AGENTS.md and several likely governance locations returned 404 in Lead's audit; do not infer absence of all governance.

## Five disputed decisions

### A — Identity is not spelling (priority)

Frozen Maho 1108 / 101001 and GuP Maho 139301 share override entry_id 1108; Rin 1130 / 102601 and Deremas Rin 112501 share 1130. Scoped variant IDs 5016/5033 are not dialogue identities. Voice maho excludes 139301. Lead proposes documenting overrides as display composition only, preserving IDs, and conservative unknown/ambiguous resolution before considering distinct collab entries. Schema permits independent entries with equal English names; alias collapse uses explicit entity_id. Validator checks duplicate auto surfaces, but equal-priority context-gated or auto/gated candidates could tie in engine sort, leaving input order decisive. No exact duplicate active maskable surface was found in the current data. Determine whether ambiguity should abstain, require occurrence-level context, or use another minimal approach; don't arbitrarily choose lower ID as proof of identity. Consider mixed-guest chapters, non-playable/NPC/narration, seasonal variants, raw source speaker metadata, and unit composition. Derive concrete cases where chapter-level active IDs are insufficient. Identify what actually blocks Misora Stage 1.

### B — Self-reference and occurrence verification

Of 144 canonical character entries, 133 omit self_ref_style, 8 mixed, 3 third_person_name, zero explicit first_person. Schema and engine default to first_person; Kyaru test explicitly expects inherited waiver. Lead proposes KEEP legacy default until a versioned stricter policy has evidence; do not silently change 133 entries. Challenge this: compare soft-review-on-absence, explicit style backfill with verified evidence, and consumer-side conservative identity resolution. Inspect repeat reduction, all-dropped structured tokens, known duplicates, mixed pronoun heuristic, group-member waiver, unknown/mutated tokens. Test counterexamples for accidental bracket remnants and normalization; differentiate syntax integrity from semantic accuracy. No fabricated test execution.

### C — External regex trust boundary

Current single forbidden RHS rule TL_NOTE_LEAK uses `\bTL\s*Note\s*:` with IGNORECASE. Reference compiles arbitrary supplied patterns; validator checks compilation only. Fixed XU003 regex is shared with data and mapping RHS scanner. Lead proposes a named supported-profile allowlist with fixed local semantics, rejection of unknown or modified executable rules, escaped literal matching, bounded workload, and independent voice-prose trust policy. Evaluate compatibility, exact regex flags and ASCII/Unicode boundaries, normalized inputs and output preservation. Avoid generalized regex interpreters or new dependencies absent a demonstrated need.

### D — Normative contract and independently derived vectors

Lead proposes upstream CONTRACT.md + conformance_vectors.json + test runner; no production glossary vendoring or runtime cross-repo import. CI paths must include new artifacts. Define profile/version negotiation, pinned synthetic test-only distribution, offline deterministic consumer runs, and expected results independently of reference snapshots. Cover 5 tags, 10 slots, alias collapse/distinct-en, tie behavior, contexts, stutter, suffix exclusions, elongation, katakana, newline shadow, protected spans, occurrence ledger, all verification severities, avoid auditing, exact XU003 boundaries. Misora's full ruby and bracket-adjacency handling may be explicit profile differences. Note frozen LedgerItem stores spelling/slot but verifier reads live engine self_ref_style/members/avoid; propose immutable engine/data snapshot per session. Inspect whether this is sufficient and identify remaining policy drift. Distinguish common normative behavior vs consumer scope (no CSIF/nonce/Undo/UI fields upstream).

### E — Stable ID lifecycle

Existing status/replaced_by mechanism is preferred. Current data has no deprecated entries. Validator rejects many active references to deprecated entries, but no explicit replacement cycle or active terminal checks were observed. Review voice/entity consistency and alias/member/unit mapping integrity. Compare tombstone policy and trusted-base comparison for non-reuse (single snapshot cannot prove historical non-reuse). Determine what is compatible validator hardening versus behavioral/schema change; no migration without approval.

## Deliverable

Return one complete downloadable Markdown report (or one plain-text fenced block fallback). Include:

1. Executive verdict: KEEP / REVISE / ADD / DEFER per A–E, with severity and whether it blocks Misora contract lock.
2. Evidence ledger: exact pinned source paths/line anchors; label SOURCE-VERIFIED, REPORTED, STATIC INFERENCE, UNVERIFIED. Separate confirmed defects, latent defects, ambiguities and optional improvements. State any access gaps.
3. Concrete counterexamples and independent expected conformance outcomes. Identify legacy behavior vs proposed behavior; do not report unexecuted tests as passing.
4. Minimal alternatives matrix: compatibility class, consumer impact, migration/testing cost, and recommended sequencing. Explicitly address why no schema bump is needed, or demonstrate why one is unavoidable.
5. Cross-consumer impact: PriconneRe-TL, Misora (optional Stage 1 plugin only), Mimi (pinned v2-only fail-closed loader). Identify safe parallel work and actual blockers. No cross-repo mutations or direct runtime dependencies.
6. Strongest counterargument to the Lead proposal and any remaining uncertainty requiring owner decision. No consensus claims or coding authorization.

The Project Lead will forward this report manually. Do not launch agents or modify repositories. No external paid API calls.
