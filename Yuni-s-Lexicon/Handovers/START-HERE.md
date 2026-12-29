# Start here · Yuni's Lexicon

**Checkpoint 2026-12-30 · [YL-01 profile correction and Global scope](../Reports/2026-12-29-yl01-completeness-audit.md#profile-correction-and-global-scope--2026-12-30) · Source published at c09a301. Public rollout pending.**

The audit supersedes the delivery and verification status below. Targeted Chrome checks covered the private snapshot and an in-memory expansion candidate. Upstream master now includes 2622d355. Yuni still pins 89f94f1. Story headers have full English coverage and all 47 distinct substantive self texts have translations. Global coverage is optional and evidence-based. Prioritize profile identity and portrait mapping before publishing a separate public build.

This brief is self-contained for a successor without chat history or local disk access. The owner works in Indonesian. Respond in Indonesian unless asked otherwise. Use English for the portal and project documents. The translation direction is Japanese to English only.

## Read in order

1. [Public project](https://github.com/ImaterialC/Yuni-s-Lexicon) · [raw README](https://raw.githubusercontent.com/ImaterialC/Yuni-s-Lexicon/main/README.md) · [raw working agreement](https://raw.githubusercontent.com/ImaterialC/Yuni-s-Lexicon/main/AGENTS.md)
2. [Raw community and Discord behavior](https://raw.githubusercontent.com/ImaterialC/Yuni-s-Lexicon/main/docs/COMMUNITY.md) · [raw data and audit contracts](https://raw.githubusercontent.com/ImaterialC/Yuni-s-Lexicon/main/docs/ECOSYSTEM.md)
3. [Delivery plan and provider trade-offs](../Plans/2026-12-28-foundation.md) · [raw plan](https://raw.githubusercontent.com/ImaterialC/A/main/Yuni-s-Lexicon/Plans/2026-12-28-foundation.md) · [owner workflow](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md)
4. [Pinned upstream guide](https://github.com/ImaterialC/PriconneRe-TL/blob/89f94f17f387b5aafa69801909caef812f49bd88/docs/glossary/README.md) · [raw manifest](https://raw.githubusercontent.com/ImaterialC/PriconneRe-TL/89f94f17f387b5aafa69801909caef812f49bd88/docs/glossary/manifest.json) · [raw contract](https://raw.githubusercontent.com/ImaterialC/PriconneRe-TL/89f94f17f387b5aafa69801909caef812f49bd88/docs/glossary/CONTRACT.md)

Compare the live main branch with [foundation commit 525117e](https://github.com/ImaterialC/Yuni-s-Lexicon/commit/525117ed788fcfc10e6a396b5641c719ef73cd97). Later commits and explicit owner decisions can supersede this checkpoint. The initial repository was empty. Foundation added README.md, AGENTS.md, docs/COMMUNITY.md and docs/ECOSYSTEM.md. The documentation commit passed Git whitespace checks and matched remote main at publication. No runtime checks, accounts, paid services, workflows, application files or infrastructure were part of the assignment.

## What must survive a handover

- PriconneRe-TL master owns glossary v4. Yuni is independent. Visitors read without login. Fans propose spellings in expandable rows and react per candidate. Never collapse feedback into a single yes/no question. Official Global is an evidence-backed label independent of avoid. Preserve canonical names and immutable Japanese keys.
- One Discord account should have the same candidate state on web and Discord. Support glossary lookup and calling a poll from Discord. A separate formal round with one choice is a design recommendation. Moderator policy, quorum and timing remain open. No automatic source edits.
- Keep $0 as a hard requirement. GitHub Pages, Worker Free, D1 Free and Discord OAuth are proposed. Google AI Studio was evaluated assuming that is the Google product meant. Provider choice has not been ratified or deployed. Recheck live limits before connecting accounts. Do not assume credentials.
- A public repo can hold aggregate evidence. Keep personal data, tokens, individual ballots and game text private. Check artwork permissions and Official Global evidence before publication. Local read-only TXT and Unity3D audit follows an accepted decision. The source folders may contain unrelated local edits. Re-inventory before use.
- Public metadata, design and release evidence are distinct. Explicitly label mock counts, live results, hypotheses and unverified behavior.

## YL-01 · Historical implementation handoff

- Changes: Local Yuni on 525117e extends the [previous comparison build](https://github.com/ImaterialC/A/blob/eb47564ce80f281d811aa80ededef3fe45a63c25/Yuni-s-Lexicon/Handovers/START-HERE.md). In tools/build_catalog.py, fan_translations reads 0_MasterDB first and uses unambiguous Character entries for missing profile fields. skill_effects links marked TXT rules to sibling Leave-it-to-Mimi/data/skill_effects/state.json (--skill-state) by DB digest, group marker, pattern and unit/slot/skill identity. web/catalog.js profile, skillChains, skillList and skillEffects, web/catalog.css and web/page.html show one card per slot family, selectable stages, bilingual search and in-battle placeholders. Inputs remain read-only.
- Test Focus: Hiyori (New Year) #108701, Hiyori Happy Stamp → Hiyori So Happy Stamp and Paw-Paw Charge → + → ++. Check stage-specific icons, descriptions and effects, search by #1087022 (digits only), language retention, JP fallback, real names, overrides, shared omissions, stale or absent Mimi state, narrow layouts and keyboard access.
- Remaining Chores: Combined JS syntax passed. Private HTML rebuilt and Windows open requested. Build matched 885/897 profile descriptions, 950/956 distinct Japanese profile strings (846 MasterDB and 104 Character), 2,374/2,391 skill names, 2,384/2,387 skill descriptions and 2,387/2,397 effect slots. Investigate unmatched entries. Battle values are not simulated. Browser rendering, interaction and translation accuracy UNVERIFIED. Tests, lint, source docs and delivery pending. Keep HTML private.

**Copyable prompt for any web or coding assistant**

> Read https://raw.githubusercontent.com/ImaterialC/A/main/Yuni-s-Lexicon/Handovers/START-HERE.md and its linked project documents. Check current main against the checkpoint. State what exists, what is proposed and what you cannot verify. Follow my task and the project's working agreement. If no task is specified, summarize the next milestone without implementing it. Answer in Indonesian.

At the next checkpoint update this brief with date, source and project SHAs, delivered scope, verification evidence, blockers, public links and the next authorized task. Never rely on a previous assistant's private memory.
