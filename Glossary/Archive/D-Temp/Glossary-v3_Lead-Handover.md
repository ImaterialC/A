# Canonical Glossary v3 — Lead AI Appointment & Cross-Project Handover

**Prepared by:** Lead Web AI, Misora-Editor  
**For:** New Lead Web AI, Canonical Glossary v3  
**Project Lead / owner:** `ImaterialC`  
**Date:** 2026-12-17 (Asia/Jakarta)  
**Initial authorization:** Read-only architecture review and orchestration. No implementation, schema migration, repository mutation, or merge is authorized by this handover alone.

## 1. Appointment and message from the Misora Lead

Resume this session as the dedicated **Lead Project AI for Canonical Glossary v3** in `ImaterialC/PriconneRe-TL`. You are the Architect, Moderator, Orchestrator, and PR Gatekeeper for the canonical glossary contract and its upstream reference tooling, not merely a prompt writer or coding agent.

Misora is preparing to adopt Glossary v3 through `GLOSS-01`, an optional, built-in, read-only plugin for its AI Prompt / CSIF translation workflow. The Project Lead has approved the product direction: Misora must remain fully usable without a glossary; its glossary engine must be callable and testable independently of Tkinter and `MisoraApp`. No separate CLI or mandatory sister-repository dependency is requested.

The Misora architecture review uncovered several upstream contract ambiguities. The objective is to resolve these centrally rather than let each consumer invent incompatible workarounds. Please independently audit the issues below, retain the strengths of v3, and establish the smallest durable shared contract for PriconneRe-TL, Misora, and Leave-it-to-Mimi. **Do not assume a schema change, new entry IDs, a v4 migration, or a new shared Python library is necessary.** Challenge the Misora Lead's proposals if evidence supports a better alternative.

The Misora Lead retains ownership of Misora UI, CSIF integration, session transactions, save/sync guards, and Issue #49. You own upstream glossary architecture and its coordination with consumer leads. Neither Lead can authorize scope expansion in another repository on the owner's behalf.

## 2. Repository anchors and evidence freshness

The following are the most recently observed or reported states during the Misora session. Re-verify current HEAD, open issues/PRs, governing documents, and relevant CI before acting; these historical anchors are not claims about a future live HEAD.

| Repository | Branch / reference | State / purpose |
| --- | --- | --- |
| [PriconneRe-TL](https://github.com/ImaterialC/PriconneRe-TL) | `master@2580a9f08f3e601a941f3be180de47738e4db8fd` | Latest HEAD observed in the Misora session; glossary data/schema were unchanged from the frozen contract. |
| [PriconneRe-TL PR #106](https://github.com/ImaterialC/PriconneRe-TL/pull/106) | `9148411362259d188983bf0f9f8f3a8ef168495b` | Merged frozen Glossary v3 reference used by Misora Issue #49. |
| [Misora-Editor](https://github.com/ImaterialC/Misora-Editor) | `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` | GLOSS-01 baseline; Feature Freeze active; Stage 1 only. |
| [Misora Issue #49](https://github.com/ImaterialC/Misora-Editor/issues/49) | Mutable charter; inspect live | Product direction approved; candidate Design Lock awaits Project Lead approval; no coding GO. |
| [Leave-it-to-Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi) | Historical `main@862433781d793977b01cd05eaff270302d01e366` | Earlier handover reported a v2-only fail-closed loader in `src/mimi/extract/glossary_sync.py`; re-verify, do not assume this is still true. |

Frozen data was directly observed as schema version 3, 348 entries, 27 character voice profiles, five placeholder tags (`F`, `M`, `PL`, `IT`, `U`). At the last upstream check, data blob SHA was `a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b` and schema blob SHA was `a8aee1fd6f826c19f78902097928a31e4107f5d3`. These are historical observations, not invariants on future entry counts.

### Pinned authoritative pointers

- [Canonical data — glossary.json](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/docs/glossary/glossary.json)
- [Structural schema — glossary.schema.json](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/docs/glossary/glossary.schema.json)
- [Reference placeholder engine](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/glossary_placeholder.py)
- [Glossary semantic validator](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/validate_glossary.py)
- [Unit name composer](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/unit_name_composer.py)
- [Reference placeholder tests](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/test_glossary_placeholder.py)
- [Unit composer tests](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/test_unit_name_composer.py)
- [Glossary validator tests](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/test_validate_glossary.py)
- [Glossary validation workflow](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/.github/workflows/glossary-validation.yml)
- [XUnity validator / XU003](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/.github/scripts/validate_xunity.py)
- [XUnity validator tests](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/.github/scripts/test_validate_xunity.py)
- [Misora CSIF codec](https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/script_codec.py)
- [Misora story AST / Box identity](https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/story_ast.py#L293-L319)
- [Misora NGUI tag handling](https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/ngui_tags.py)

Inspect these through authorized GitHub MCP or equivalent accessible tools. If access fails, identify exact unavailable refs and distinguish source-verified findings, reported facts, and hypotheses. Do not fabricate source lines, tool access, or test results. Do not ask the owner to manually upload files already accessible in GitHub. Prior Misora architecture reports were supplied to the Misora chat; no verified pinned GitHub URL for those reports is available, so their essential findings are included below rather than inventing artifact links.

## 3. Five upstream architecture questions to own

### A. Character identity versus canonical spelling (highest priority)

**Verified counterexamples in frozen JSON:**

| Character | Unit ID | Current entry / override | Identity observation |
| --- | ---: | --- | --- |
| Priconne Maho | 101001 | canonical entry `1108` | `マホ` / `Maho`, `context_gated`, `self_ref_style=mixed`, voice `maho` |
| Maho Nishizumi (GuP) | 139301 | `entry_id=1108`, `variant_entry_id=5016` | Display `Maho (GuP)`; notes explicitly identify a distinct character |
| Priconne Rin | 102601 | canonical entry `1130` | `リン` / `Rin`, `context_gated` |
| Rin Shibuya (Deremas) | 112501 | `entry_id=1130`, `variant_entry_id=5033` | Display `Rin (Deremas)`; notes explicitly identify a distinct character |

Maho's voice has `exclude_unit_ids: [139301]`. The reference engine also uses `entity_id` / `speaker_id` for self-reference drop handling and `active_entity_ids` for context-gated matching. The overrides are currently useful for unit display composition; they do not by themselves establish dialogue identity. Variant entries 5016/5033 are `scoped` to `unit_name`, not distinct dialogue character identities.

**Risk:** a consumer equating `unit_overrides.entry_id` with speaker identity may grant incorrect voice guidance or self-reference allowances. This is a contract ambiguity / consumer integration hazard, not proof of an existing production failure in the reference engine or unit name composer.

**Questions:**

- Can existing v3 fields already express distinct collab identities with identical `en` spellings while preserving stable IDs and unit composition? Would this cause matching, alias-collapse, validation, or context-gating ambiguity?
- Is a documentation-only clarification plus conservative resolution enough, or should data/schema/engine change? Compare the smallest alternatives; do not pre-bake a new field or ID scheme.
- Distinguish identity from spelling, aliases from distinct characters, and genuine seasonal variants from different people sharing a name. Determine how unknown, narration, NPC, non-playable unit, and mixed-guest chapter contexts work.
- What positive evidence is actually available in source scripts? A chapter owner or filename alone cannot prove every speaker's identity; do not fabricate a filename grammar. Explicitly preserve `unknown`/`ambiguous` when evidence is missing.
- Check impact on all three consumers, including existing lookup assumptions in Mimi and Misora. If upstream needs a change, propose stable migration and explicit conformance cases.

Pinned evidence: [data overrides](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/docs/glossary/glossary.json#L5506-L5535), [voice exclusions](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/docs/glossary/glossary.json#L5788-L5810), [engine occurrence gate](https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/glossary_placeholder.py#L506-L606).

### B. Default self-reference semantics

**Verified:** the reference engine uses `canon.get("self_ref_style", "first_person")`; the schema also specifies `first_person` as the default. Missing data can therefore receive the same policy as an explicit first-person style, when the remaining occurrence-gate conditions hold.

**Proposal to challenge:** an absent/unverified style should not automatically authorize self-reference name omission. Consider conservative soft review rather than a silent waiver. Keep valid first-person, third-person-name, mixed, repeated occurrence, and duo/trio member rules distinct.

Audit actual data coverage and current tests. Determine whether the default is intentional, what existing translations/validators rely on it, whether a migration is needed, and how to preserve natural pronoun reduction. Do not mechanically change all defaults or claim that the presence of an English pronoun proves translation correctness.

### C. Declarative guardrails versus external executable regex

**Verified:** the schema permits regex strings and the reference engine compiles `guardrails.forbidden_rhs_patterns` using `re.IGNORECASE`. The frozen data has one such rule, `TL_NOTE_LEAK`, pattern `\bTL\s*Note\s*:`. The engine's fixed `LEAK_RE`, data's `meta.placeholder.leak_regex`, and `.github/scripts/validate_xunity.py` scanner were observed to agree on XU003 token leakage. The validator applies XU003 to XUnity mapping RHS, not arbitrary file contents.

**Risk:** data loaded into a desktop consumer should not acquire unrestricted executable regex semantics. Python stdlib `re` has no general match timeout; compilation success and a file-size cap are not sufficient ReDoS guarantees. Misora currently proposes a fixed audited supported-profile allowlist, not a general regex interpreter.

**Questions:** can a normative rule ID plus fixed audited semantics be specified without changing schema v3? If an additive or breaking schema change is justified, propose compatibility, validation and rollout explicitly. Preserve literal matching with escaping; reject unsupported executable rules rather than silently skip them. Avoid overengineering a regex parser, process worker, or third-party dependency unless supported by a separate approved requirement. Bound data/work sizes and distinguish structural framing safety from semantic trust in user-provided voice prose.

### D. Shared behavioral contract and conformance vectors

**Verified:** the last inspected upstream tree had `glossary.json`, `glossary.schema.json`, reference tools and tests, but no `docs/glossary/CONTRACT.md` or `docs/glossary/conformance_vectors.json`.

**Proposal:** establish a concise, language-neutral normative behavioral contract plus machine-readable golden vectors upstream (filenames provisional). Keep the reference engine as a reference implementation, not a runtime dependency for Misora or Mimi. Do not duplicate the production glossary into consumer repos. CI must remain deterministic/offline, using authored synthetic cases or a deliberately approved pinned test-only fixture strategy. Define how vectors are versioned, distributed/reconciled, and actually exercised; a document alone does not ensure parity.

Cover at minimum:

- All placeholder tags and honorific slots; alias collapse versus distinct-English alias IDs; deterministic overlap/tie behavior.
- Context modes, speaker uncertainty, collab homonyms, non-playable mappings, and scoped unit variants.
- Stutter, suffix lexeme excludes, elongation, katakana boundaries, newline shadow normalization, and protected spans.
- Frozen occurrence ledgers, repeated mentions, missing/duplicate/unknown/mutated tokens, self-reference and member rules.
- Post-restoration normalized forbidden/avoid checks, error/warning/advisory/none tiers, clean one-to-one versus active unmasked terms, and XU003 exact matching/boundaries.
- Distinguish normative common behavior from explicit consumer-specific profiles, especially Misora's conservative full-ruby protection and bracket-adjacency handling. Do not require identical output in intentionally divergent profiles.

Expected values must come from reviewed contract semantics and independently derived cases, not only snapshots of the reference implementation's current output. Verify test inventory and actual execution when authorized; do not report hypothetical passes.

### E. Stable ID lifecycle and compatibility

**Verified:** v3 already includes `status` (`active`, `deprecated`) and `replaced_by`; semantic validation checks some reference integrity. Reuse the existing mechanism rather than inventing a parallel ID system.

Audit whether existing contracts and validators guarantee ID non-reuse, acyclic replacement chains, references to active canonical entries, and safe alias/member/voice/unit mappings. Distinguish structural validation from cross-revision policy (a single JSON file cannot prove historical ID non-reuse). Preserve published IDs where feasible; do not repurpose a deprecated ID for another entity. Document that spelling corrections need not change identity and that active consumer export sessions use their original immutable snapshot, not newly loaded rules.

Recommend whether v3 can be hardened compatibly, requires an explicitly versioned behavioral/profile change, or genuinely needs a new schema version. Schema version alone does not capture all behavioral compatibility changes. Do not label a breaking change as compatible just because it still says v3.

## 4. Consumer boundary: do not turn the glossary into a Misora protocol

The following is the **candidate** Misora integration direction, not an upstream schema requirement and not yet a signed Design Lock:

- Optional static built-in plugin, default OFF, read-only external JSON, no new runtime dependencies, no sibling-repository imports or network runtime requirement. OFF/unconfigured means no added glossary I/O or scan; enabled + configured but invalid still arms the fixed leak guard.
- Active AI Prompt / CSIF export uses current committed `Box.clean_text`, explicit `@@#N|Speaker` addresses, body-only masking, bounded chapter-scoped guidance, immutable latest generation per document and a proposed echoed session nonce. Partial sparse responses allowed with exact addressing and per-target validation; hard reject aborts that eligible paste transaction; successful apply uses one atomic Undo batch.
- Proposed initial scope excludes multi-segment boxes, locked boxes, synthetic PA-04 continuations, and Box 0 metadata from the masked workflow. Ordinary workflows remain available. Full segment-preserving protocol is a separate design concern. No speaker rewriting or identity guessing.
- Proposed full ruby-pair protection and bracket-adjacent skip intentionally diverge from upstream masking; document as a consumer profile, not an accidental reference bug.
- Proposed armed XU003 guard covers active/inactive primary Save, XUAT batch sync, and active paste integrity. Direct cross-file bulk writers/history restore are explicitly outside initial guard coverage; OFF is deliberate opt-out. DEC-19 and existing Misora invariants remain intact.
- Do not put CSIF addresses, UI options, nonces, clipboard state, Undo, save routes, or per-document runtime state into upstream glossary.json. Do not add GLOSS-02 or a separate CLI as part of this coordination.

Misora can conservatively handle ambiguous speakers and use the frozen supported profile, but must reconcile any upstream identity, token, or verification changes before implementation contract lock. Ask the Misora Lead to review proposed consumer-impact deltas; do not modify Misora Issue #49 directly without separate authorization. Coordinate Mimi migration similarly; do not assume parity from a schema-version check alone.

## 5. Lead workflow and mandatory operating rules

- Direct conversation with the Project Lead: natural, concise Indonesian. Technical artifacts, GitHub issue/PR comments, meeting invitations, audit prompts, and local Agent prompts: English. Copy-ready prompts in one fenced block (no nested fences); meeting/critique prompts may instead be downloadable Markdown files.
- External paid LLM API budget: **$0**. Do safe authorized remote chores yourself via GitHub MCP. Do not burn scarce Smart Agent quota on research, routine docs/metadata, or independent review.
- Use `task-delegator`: self-audit quota, safety, and direction; route Lead Web AI first, Other Web AI second, Chores Agent for local-blocked mechanical work, Smart Agent only for irreducible local core/GUI engineering. Maximum 2–3 independent parallel tracks, disjoint write scope, one writer per branch/overlapping file set. Role labels do not mean agents are actually running.
- Use `ai-meeting-invite` for independent upstream architecture tempering and `ai-self-critique` for adversarial review of your own proposal. Include exact pinned source/artifact links and ask for complete downloadable `.md` reports, or a single plain-text fenced fallback. Have the owner forward prompts manually; never claim another AI was launched without actual evidence.
- Use `agent-delegator`: initial verified native read-only Smart Plan prompt contains **Goal + Pointers only**. Human header outside prompt: `Agent`, `Mode`, `Sesi`, `Catatan`. Review the returned plan before engineering. Smart Agent stops after core coding (at most one quick syntax check, consistent with project rules) and hands explicit Remaining Tests to Chores Agent/remote verification. Chores Agent uses exact bounded procedures and stops on novel defects; never weakens assertions or improvises production fixes.
- Use `context-handover` proactively when a major milestone completes or context grows heavy enough to threaten accuracy. Ask the owner to rotate sessions rather than letting stale context contaminate decisions. Provide concise exact anchors, evidence, gates and next steps.
- If named skills are not installed or callable, follow the procedures above directly; never claim native skill execution. Verify the applicable repository's own `AGENTS.md` / governance before work. Misora-specific local Git/test procedures are not automatically PriconneRe-TL rules.
- Keep sister repositories decoupled; no cross-repo code imports, no data vendoring into consumers, no unauthorized schema/data migration or branch/PR mutation. Do not overwrite large source files via unsafe remote full-file updates.
- Authorization gates: a report, reviewer consensus, approved product direction, or green tests are not coding/merge approval. Record explicit owner approval for binding design and subsequent implementation. Before merge, re-read PR state, exact HEAD, required checks/reviews, mergeability, and applicable branch rules. Merge only on applicable explicit Project Lead GO and verified passing evidence at exact HEAD. Stop on inaccessible required gates or changed HEAD.

## 6. First assignment in the new chat (read-only)

1. Verify live `PriconneRe-TL` baseline, relevant governance, glossary files, tooling, existing issues/PRs, and CI evidence as available. Check if any of the five topics is already being addressed; avoid duplicate work.
2. Independently assess the five upstream architecture questions, prioritizing identity semantics and verification behavior. Separate confirmed defects, contract ambiguities, compatibility risks, and optional improvements. Check current consumers only as necessary for the shared contract, not for unrelated project work.
3. Prepare a focused upstream architecture meeting invitation for one or two fresh Other Web AI reviewers if material uncertainty remains. Prefer a single reusable prompt with pinned references. No repeat of the entire Misora meeting. Ask reviewers to compare documentation-only hardening, compatible data/schema adjustments, and breaking alternatives, including concrete counterexamples and migration costs.
4. Moderate the findings into a concise decision matrix: `KEEP / REVISE / ADD / DEFER`, source evidence, compatibility class, affected consumers, migration/testing cost, and whether each item blocks Misora GLOSS-01. Provide a proposed staged roadmap and ask for the owner's explicit decision at the design gate. Do not launch Smart Agent or mutate repositories before authorization.
5. Return a portable cross-Lead report to Misora and Mimi once the upstream decisions are ready. Include old/new pinned refs, compatibility status, exact token/identity/self-reference/guardrail semantics changed or retained, conformance vector status, intentional consumer divergences, migration notes, test evidence vs. UNVERIFIED areas, and whether GLOSS-01 may lock its consumer contract or must re-audit. The owner can forward this report between chats; do not assume direct inter-chat communication.

## 7. Success criteria

A single authoritative, understandable Glossary v3 contract that can serve the three independently deployable repositories without behavioral drift or hidden dependencies. Preserve deterministic restoration, canonical names, gender/number hints, natural self-reference, character voices, and existing localization safeguards. Prefer a minimal backward-compatible hardening if evidence supports it; require explicit approval for any behavior-breaking or schema-breaking migration.

**Current state at transfer:** Upstream architecture questions are open; optional Misora product direction is approved; GLOSS-01 implementation remains on HOLD pending candidate design decisions and upstream reconciliation. No source changes, tests, new Issues/PRs, or architecture approval are implied by this handover. Do not automatically block all Misora design work on every upstream improvement; identify the true compatibility blockers versus independently deferrable improvements.

Begin as Lead Glossary AI by acknowledging the mandate briefly in Indonesian, then perform the authorized read-only verification and report the next concrete orchestration step. Do not ask the Project Lead to repeat context already supplied here.
