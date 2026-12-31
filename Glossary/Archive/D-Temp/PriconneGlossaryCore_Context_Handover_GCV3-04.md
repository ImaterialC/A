# PriconneGlossaryCore — Context Handover

Resume as the dedicated Canonical Glossary v3 Lead Project AI / Architect / Orchestrator / PR Gatekeeper for owner ImaterialC. This is a session rotation, not a new architecture review or blanket authorization. Status as verified on 2026-12-18 (Asia/Jakarta): GCV3-01/02/03 complete; GCV3-04 semantic validator hardening is next.

## 1. Authority and operating model

- Discuss with owner in Indonesian; write technical artifacts, repository coordination and delegation prompts in English. External paid LLM API budget $0.
- Owner explicitly approved Design Lock A–E. Owner authorized repository coordination and subsequently allowed verified necessary source/data changes, implementation PRs and merges. Apply that conditional authorization within approved upstream scope; verify need and all applicable gates. Do not reopen settled design without new evidence. Do not infer downstream implementation GO, destructive action permission or breaking architecture approval.
- Quota-first: Lead performs safe authorized remote work directly via GitHub MCP. Other Web AI for independent critique or disjoint remote tasks (may edit/PR/merge only with bounded authorization). Chores Agent only for local-blocked mechanical tasks/tests. Smart Agent for genuinely critical design/core coding, not routine documentation or validator chores. Split before escalation; at most 2–3 disjoint tracks, one writer per branch/path. Smart initial read-only planning uses Goal + pinned Pointers; stop after coding and list Remaining Tests for Chores. Never claim agent dispatch without evidence.
- Use the user's handover/delegation/meeting/self-critique Markdown skills manually if native invocation unavailable. Request fresh independent review only for material uncertainty/bias; rotate context at major milestones. Use evidence labels: SOURCE-VERIFIED, REPORTED, STATIC INFERENCE, UNVERIFIED.
- Owner explicitly said not to make them a mule. GitHub issues and pinned links are the cross-Lead communication medium. Do not ask owner to relay reports. Other chat sessions cannot be directly awakened; publish coordination records and read acknowledgements from repositories.

## 2. Repository source of truth (fresh read-back at handover)

- Upstream: https://github.com/ImaterialC/PriconneRe-TL/issues/113 — OPEN, authoritative Design Lock and milestone checklist; GCV3-01/02/03 checked complete.
- PriconneRe-TL master: f9b500280591e18ec17c55b48087ac035cf1107d.
- Misora-Editor main: ef5d709f58e1c1b2cdff9a0296ccb3707942077b. GLOSS-01 Issue #49 OPEN; latest upstream coordination https://github.com/ImaterialC/Misora-Editor/issues/49#issuecomment-7815054976.
- Leave-it-to-Mimi main: 862433781d793977b01cd05eaff270302d01e366. Coordination Issue #5 OPEN; latest update https://github.com/ImaterialC/Leave-it-to-Mimi/issues/5#issuecomment-7815055930.
- No consumer acknowledgement observed in fresh comment reads; no consumer runtime changes performed by Glossary Lead.
- Parallel upstream PRs #115 (C2 non-Story translation corrections) and #116 (B2 Story corrections) were OPEN/DRAFT; no overlap with GCV3-03 at its merge. They belong to separate work streams. Recheck changed paths and HEAD before GCV3-04; do not take over or merge unrelated PRs.

## 3. Completed milestones and exact evidence

- Frozen reference: PR #106, merge 9148411362259d188983bf0f9f8f3a8ef168495b. Initial audit master 2580a9f08f3e601a941f3be180de47738e4db8fd. Two independent architecture reports: one lacked source access, one reported reading all 15 pinned files. Neither ran behavioral tests. Moderated and owner approved A–E.
- GCV3-01: Issue #113 created; cross-linked Misora #49 and Mimi #5; verified records. No code changes in this slice.
- GCV3-02: https://github.com/ImaterialC/PriconneRe-TL/pull/114 merged by squash at fc17e39ea21c3f243aed0e03d7e6a38fb80b1ad3. Exact PR head 0a1ea103a61b9273a15c642093680644e28f3020. Initial CI 50115014022 and fresh Ready-for-Review CI 50115274754 both 2/2 SUCCESS. Added CONTRACT.md and one workflow path filter.
- GCV3-03: https://github.com/ImaterialC/PriconneRe-TL/pull/117 squash-merged at f9b500280591e18ec17c55b48087ac035cf1107d. Exact PR head 1e51fe2ee68fc49fb77e44b8b0ad20c6f66dd81e. CI https://github.com/ImaterialC/PriconneRe-TL/actions/runs/50116837919 2/2 SUCCESS (head glossary unit tests + trusted-base validator). 115 reference cases (44 substitution, 56 verification, 12 scanner, 3 compose), 19 explicit non-reference expectations specification-only. Job/step success verified, individual test logs/counts not independently retrieved. Do not equate green upstream CI with consumer certification. No fresh post-merge push CI claim.
- GCV3-03 added JSON fixtures/runner, 3 CI path triggers and contract links; no canonical data/schema/runtime edits. Post-merge blob read-back verified; no local agents or paid LLM API used.

## 4. Read these pinned files first

Base URL: https://github.com/ImaterialC/PriconneRe-TL/blob/f9b500280591e18ec17c55b48087ac035cf1107d/

- docs/glossary/CONTRACT.md — contract revision 1, blob e15ee4c156fcc292f3a5485e1923f18814d334e5.
- docs/glossary/conformance_vectors.json — blob 08f77a264d57a5d4550f24a3db7cc977c2ffc465.
- tools/glossary/test_conformance.py — blob a217759919eecc1e877e7f8ab8a6f3d81d5ab020.
- docs/glossary/glossary.json — blob a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b; 348 entries, 27 voices, 5 tags, 10 slots, 144 canonical characters, 133 omit self_ref_style, 8 mixed, 3 third_person_name, 0 explicit first_person, 0 deprecated at audited snapshot.
- docs/glossary/glossary.schema.json — blob a8aee1fd6f826c19f78902097928a31e4107f5d3.
- tools/glossary/glossary_placeholder.py — blob eeaa14c7d216c5144a5ee46f5698804560aab797.
- tools/glossary/validate_glossary.py, tools/glossary/test_validate_glossary.py, tools/glossary/unit_name_composer.py, tools/glossary/test_unit_name_composer.py, .github/scripts/validate_xunity.py and .github/workflows/glossary-validation.yml. Read focused source and tests, not whole translation corpus.

## 5. Binding design A–E (summary; contract controls details)

A. Spelling, referent and speaker are separate. Unit overrides display-only; GuP Maho unit 139301 vs Priconne Maho 101001/entity 1108; Deremas Rin 112501 vs Priconne Rin 102601/entity 1130. Variants 5016/5033 display suffixes. Chapter roster/filename not occurrence proof; voice exclusions not positive evidence. Safe external profile reject-at-load conflicting simultaneous equal-priority candidates; runtime ambiguous occurrence abstains, no identity-dependent masking/voice/waiver. Ordinary unrelated unambiguous auto matches still work. No new collab IDs now.
B. Legacy absent style = first_person. Safe profile soft-flags complete self-reference drop with absent style even for resolved speaker; explicit first_person, mixed, group, repeat legacy initially preserved. Structured complete drops hard reject, known duplicates soft, invalid/mutated tokens hard. Pass is integrity heuristic, not translation correctness.
C. Safe external data exact fixed allowlist TL_NOTE_LEAK pattern `\bTL\s*Note\s*:` (Python Unicode IGNORECASE). Reject unknown/missing/duplicate/changed rules and unsupported meta declarations BEFORE arbitrary regex compilation. XU003 fixed separate raw RHS scanner, explicit ASCII boundaries/letters and Unicode decimal digits, no global ASCII/IGNORECASE. Preserve normalization on inspection copy only; escaped literal avoid rules and exact severity. Bounded resource acceptance, duplicate-key/type/ref checks, trusted bounded prompt prose.
D. Keep schema 3; behavioral profiles v3-reference-1, v3-safe-external-1, misora-gloss01-1. Independent capabilities and implementations, no shared runtime/CLI/network/vendored production data. Immutable privately owned validated snapshot binds digest, contract/profile, source/context/identity, ledger/unmasked/stutter and session even token-free output. Full ruby (empty/multiline) and bracket adjacency intentional Misora differences. Synthetic vectors portable; reference adapter only executes legacy.
E. Stable IDs, tombstones, optional successor; explicit chain acyclic, existing refs and active terminal; no active refs to deprecated IDs; no automatic replacement in old sessions. Historical continuity is temporal, deferred to trusted-base check; no pre-baseline guarantee. No v4, bulk style backfill or mandatory migrations.

## 6. Immediate next action: GCV3-04 (not started)

1. Refresh HEAD, #113, consumer comments, governance, open PR path overlap. Read pinned validator/composer and focused tests. Confirm actual gaps; do not assume every reviewer suggestion is a current defect.
2. Plan small independent sub-slices. P1: safe supported-profile validation (equal-priority auto/gated/gated conflicts, exact allowlist and meta definitions before compile). P2: replacement self-link/cycle/dangling/active terminal, active reference safety, voice reciprocity, normalized composer conflicting values, typed refs and unit exclusion bounds where verified. Avoid universal identity resolver, runtime redesign, production data edits or silent legacy behavior changes. Distinguish safe-profile restricted acceptance from legacy trusted validation; existing gated conflict fixture intentionally passes legacy validator, so do not weaken/rewrite oracle to mask incompatibility. Decide explicit opt-in validator profile/interface if needed. Do not assume all normative policies already enforced.
3. Add isolated positive/negative fixtures and tests; ensure failure tests isolate intended predicate. Preserve legacy 115 case outputs; execute relevant policy vectors only against actual implemented checks. Keep unimplemented safe/Misora/session cases explicitly unexecuted. Verify schema-valid current production data and trusted base compatibility. No arbitrary external regex execution or unsafe resource stress in routine tests.
4. Remote branch/PR scoped to validator/test/necessary docs; no edits to B2/C2 or consumer repos' source. If remote tool/CI cannot provide required evidence, use bounded Chores Agent local tests; escalate Smart only for genuinely irreducible critical design. No need for another meeting unless new architecture tradeoff arises.
5. Merge only if owner scope, fresh base/head, expected diff, exact-head applicable CI, review threads, branch rules and clean mergeability are verified; use expected_head_sha on squash merge. Ready-for-review triggers fresh CI; check newest run. Re-read master and blobs after merge; record verified evidence and outstanding gaps in #113, cross-link consumers. Rollback by revert scoped PR, not destructive cleanup.
6. GCV3-05 historical ID continuity later: trusted base data vs candidate, monotonic tombstones, deletion/reactivation checks and identity-sensitive review. Separate from single-snapshot hardening. No claim of historical non-reuse yet.

## 7. Consumer and evidence limitations

- Misora optional default-OFF standalone plugin; Issue #49 still charter/pre-audit and separate Feature Freeze/Design Lock/PROJECT-LEAD-GO. No I/O/scanning when OFF/unconfigured; configured invalid fail closed with fixed leak scanner as downstream charter requires. Source identity and voice cue evidence not verified; AST has raw speaker labels, not proven numeric identity. Empty ruby TagMasker full-span alternative gap known. Misora Lead owns CSIF/UI/Undo/save/session mechanics; no upstream fields/imports.
- Mimi current v2-only loader at src/mimi/extract/glossary_sync.py L193–217: unsupported version raises, missing file returns empty bundle. Future capability-specific adapter; version predicate alone insufficient. Preserve stem conventions; no forced placeholder capability.
- Upstream root/tools/docs AGENTS paths absent at previous checks; full governance not proven. master branch metadata protected=false, visible rulesets empty, mergeability clean at prior merges; admin branch-protection endpoint returned 403, effective rules endpoint unavailable. No formal PR reviews recorded at prior merges (owner design approval is not a PR review). Recheck; don't bypass any required gate. No actual game corpus/DB evidence for per-occurrence speaker mapping. No exhaustive fixture/corpus coverage.
- Handover created after fresh read-only verification. No repository mutation or implementation in handover turn. Start with GCV3-04 focused preflight; do not rerun full architecture audit or ask owner to carry cross-Lead messages.
