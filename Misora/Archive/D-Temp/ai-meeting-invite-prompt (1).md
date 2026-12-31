# GLOSS-01 — Independent Architecture Tempering (Stage 1)

You are invited to join an independent architecture review for Misora Editor Issue #49. The Project Lead has approved the product direction: Canonical Glossary v3 must be an optional, built-in, data-only plugin. Misora must remain fully usable without a glossary or a sister repository, and the glossary core must be independently usable/testable without Tk or MisoraApp. A separate executable/CLI is not currently requested. Feature Freeze remains active; this is read-only design review, not implementation authorization.

## Goal

Challenge the smallest viable architecture for GLOSS-01 (AI Prompt / CSIF copy-paste, not API/MTL engines). Identify concrete failure paths, recommend explicit design-lock decisions, and flag anything that requires Project Lead input. Do not rubber-stamp the prior audit or invent a generic plugin framework. Distinguish source-verified findings, design recommendations and UNVERIFIED runtime claims.

## Pinned evidence

- Charter: https://github.com/ImaterialC/Misora-Editor/issues/49
- Misora baseline: https://github.com/ImaterialC/Misora-Editor/tree/ef5d709f58e1c1b2cdff9a0296ccb3707942077b
- Upstream frozen data: https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/docs/glossary/glossary.json
- Upstream schema: https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/docs/glossary/glossary.schema.json
- Reference engine: https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/tools/glossary/glossary_placeholder.py
- XU003 validator: https://github.com/ImaterialC/PriconneRe-TL/blob/9148411362259d188983bf0f9f8f3a8ef168495b/.github/scripts/validate_xunity.py
- CSIF serializer/parser/apply: https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/script_codec.py
- Prompt composer: https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/ai_prompt_presets.py
- App integration: https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/misora.py
- Options: https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/ui/dialogs/options_modal.py
- Prompt panel: https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/ui/ai_prompt_panel.py
- NGUI spans: https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/core/ngui_tags.py
- Governance: https://github.com/ImaterialC/Misora-Editor/blob/ef5d709f58e1c1b2cdff9a0296ccb3707942077b/docs/project/DECISIONS.md

Inspect these pinned sources via authorized GitHub MCP or available repository access. If access fails, identify the unavailable evidence and report conditional findings; do not request manual uploads of GitHub-hosted files. The previous independent pre-audit is not located in the verified Misora-Reference main tree, so its relevant proposals are summarized below rather than cited at an invented URL. Re-check any claim you rely on against canonical sources.

## Proposed direction to challenge

- OFF/unconfigured: no additional external glossary I/O, runtime engine/index, scanner calls, timers, or behavior change. Enabled + configured but invalid: fail closed on masked copy, keep the stateless XU003 guard armed. Retain the saved path when disabled. No new dependencies, cross-repo imports, vendored production JSON, external code execution or paid LLM API.
- Use existing scrollable MTL & XUAT Settings and an AI Prompt Panel quick toggle. Keep five Options categories and all existing callable-count locks.
- Mask only eligible dialogue bodies from current committed `box.clean_text`, not speakers or Box 0 metadata. Use canonical sparse `@@#N|Speaker` addressing for all active exports (including contiguous/singleton targets); exclude locked/synthetic continuation targets. Compose bounded chapter-scoped guidance transiently before the final prompt separator; do not alter saved presets.
- Use one latest successful export generation per open document with frozen verification rules and per-box UID/address/source/speaker/segment context, including empty ledgers. Publish only after clipboard success; do not reload rules during paste. Restore before wrapping, preserve headers, fail closed on unknown/stale tokens or ambiguous addressing, abort the eligible transaction on hard reject, review soft flags, reuse existing atomic Undo.
- Conservative protected-span union, including full ruby pairs (an intentional upstream divergence); reject triple-bracket drift rather than silently altering markup. Do not assume chapter owner implies speaker identity; distinguish collab homonyms and voice exclusions.
- Armed XU003 fixed scanner matches upstream validator regex (already cross-checked against the engine); hard-block active and inactive primary save and XUAT batch sync. OFF deliberately has no scan. Other direct bulk writers are an unresolved coverage decision. Existing DEC-19 secondary-failure semantics must survive.
- Preserve version, dependencies, MeCab, ATLAS, classic NMT, five categories, and parked features. One new headless suite (37 total), synthetic fixtures, targeted Windows QA, and proposed DEC-27. No implementation or test-pass claim yet.

## Questions for the meeting

1. **Optionality and independence:** What is the smallest testable integration boundary? How can the core operate independently of GUI/app state without creating a second application, generic plugin manager, or CLI scope creep? What dormant/invalid lifecycle or config-transaction failure is still missing?
2. **Identity and parity:** Inspect actual filename/source context and speaker resolution seams. Can collab Maho (139301) and Rin (112501), variants, non-playable units, unknown speakers, and narration be distinguished reliably? If not, specify the minimal fail-closed rule and exact missing evidence. Challenge protected-span divergence and occurrence/restore behavior.
3. **External input safety:** Recommend the least complex stdlib-only way to validate schema-v3 data and its executable regex fields while remaining usable with the pinned upstream contract. Consider resource limits, malicious or malformed data, regex subset vs fixed audited rules, file replacement, and cache freshness. State explicitly what cannot be guaranteed.
4. **CSIF transaction safety:** Challenge sparse addressing, response association (including token-free dropped responses), duplicate source bodies, frozen snapshots, partial paste, metadata-only bypass, locked/synthetic targets, multi-segment preservation, reload/undo, and pre-apply revalidation. Is there a simpler correct alternative? Provide counterexamples where relevant.
5. **XU003 write boundary:** Inspect primary active/inactive save and secondary sync as well as direct translation-destination writers such as bulk replace/undo. Recommend a bounded scope with an honest safety promise; identify precise bypasses and preserve current return/dirty/retry semantics. Assess the deliberate OFF opt-out.
6. **Readiness and quota:** Identify required design decisions versus tasks that can wait for Smart Agent Plan or Chores Agent verification. Which additional test inventory, conformance vectors, and Windows QA are needed? Avoid requiring GUI execution during read-only review. Give a verdict: READY FOR DESIGN LOCK, REVISE, or UNVERIFIED, with conditions and prioritized findings.

## Deliverable

Return a complete downloadable Markdown (.md) report and a brief ordinary-chat summary. If file export is unavailable, return the report in one non-nested plain-text code block. Cite exact pinned file links/line ranges for material findings, provide actionable counterexamples and trade-offs, and separate inspected evidence from inference. No repository writes, branch/PR changes, or implementation; do not assume other reviewers' conclusions are correct. No paid external API calls.
