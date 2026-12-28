# Start here · Yuni's Lexicon

**Checkpoint 2026-12-28 · YL-01 local polls, icons and glossary tabs · Testing and source delivery pending.**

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

## YL-01 · [HANDOFF: READY FOR TESTING & CHORES]

- Changes: Local Yuni based on 525117ed788fcfc10e6a396b5641c719ef73cd97 with pinned PriconneRe-TL 89f94f17f387b5aafa69801909caef812f49bd88. [Roster checkpoint](https://github.com/ImaterialC/A/blob/ebf71648a82c1bd90d62f151858549a72dc5af83/Yuni-s-Lexicon/Handovers/START-HERE.md) describes the read-only joins. tools/build_catalog.py adds local_icons and imports story identities, locations and terms. web/page.html, web/catalog.js and web/catalog.css add Real Name, aliases, NPCs & Story, Locations, Terms, CDN artwork and candidate-level reactions. pollFor, candidate and community keep reactions and suggestions in page memory until reload. No votes transmitted, identity integration, public deployment, canonical edits or source commit. Keep index.html private.
- Test Focus: Verify support, oppose, clear, separate candidates, duplicate suggestions, safe text rendering, filter and tab persistence, reload reset, keyboard and mobile use. Confirm group membership and name propagation, real-world names versus alternate names, explicit NPC filters, unit art tiers, skill icon_type mapping and missing PNG fallback. Review publication rights before any public artwork export.
- Remaining Chores: node --check web/catalog.js passed. python tools/build_catalog.py PATH_TO_PRICONNERE_TL MASTER_DB --cdn CDN_ROOT generated the private snapshot and Windows received the open request. Build counts were 129 characters, 358 units, 2,397 unique skills, 358/358 portraits, 38/38 skill icon types, 45 NPC and story entries, 4 locations and 56 terms. Browser behavior, mappings and visual accuracy remain UNVERIFIED. Testing, lint, source docs and delivery pending. Web-only agents can review this handoff until source delivery. Continue with YL-01 verification when authorized. Live reactions, moderation and Discord remain future phases.

**Copyable prompt for any web or coding assistant**

> Read https://raw.githubusercontent.com/ImaterialC/A/main/Yuni-s-Lexicon/Handovers/START-HERE.md and its linked project documents. Check current main against the checkpoint. State what exists, what is proposed and what you cannot verify. Follow my task and the project's working agreement. If no task is specified, summarize the next milestone without implementing it. Answer in Indonesian.

At the next checkpoint update this brief with date, source and project SHAs, delivered scope, verification evidence, blockers, public links and the next authorized task. Never rely on a previous assistant's private memory.
