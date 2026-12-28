# Start here · Yuni's Lexicon

**Checkpoint 2026-12-28 · YL-01 full glossary audit and base character suggestions · Testing and source delivery pending.**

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

- Changes: Local Yuni based on 525117ed788fcfc10e6a396b5641c719ef73cd97 reads PriconneRe-TL 89f94f17f387b5aafa69801909caef812f49bd88. [Prior roster and poll handoff](https://github.com/ImaterialC/A/blob/0abdc3ff136dc4f4d64fb5242d672322bf41af90/Yuni-s-Lexicon/Handovers/START-HERE.md). tools/build_catalog.py embeds all nine manifest files and the manifest in the private HTML. roster and local_icons match story names exactly to unit_data then unit_enemy_data, choosing the first available PNG by unit ID. web/audit.js createAudit adds field search, notes, translation guidance, Calls to Yuuki and source details. web/page.html, web/catalog.css and web/catalog.js renderEntry and seeCharacter route alternate units to each base character. Only Characters accepts local suggestions. Reactions remain per spelling. No source delivery, deployment, Discord, public votes or canonical edits.
- Test Focus: Compare all source fields, rules, unit exceptions, aliases, speaker hints and voice entries against the pin. Check individual, duo and trio links, form focus, voting and reset on reload. Review portrait identity, initial fallback, narrow layouts, escaping, keyboard navigation and artwork rights before public use.
- Remaining Chores: Combined JavaScript syntax check passed. The local build generated index.html and Windows received the open request. Counts were 129 base characters, 358/358 unit portraits, 14/45 NPC and story portraits, 38/38 skill icon types and 2,397 skills. All 4 locations and 56 terms in the pinned files are included. Keep HTML and game data private. Browser behavior, audit fidelity and artwork accuracy remain UNVERIFIED. Next authorized stage is YL-01 testing, lint, source docs and delivery. Web-only agents have this handoff until source delivery.

**Copyable prompt for any web or coding assistant**

> Read https://raw.githubusercontent.com/ImaterialC/A/main/Yuni-s-Lexicon/Handovers/START-HERE.md and its linked project documents. Check current main against the checkpoint. State what exists, what is proposed and what you cannot verify. Follow my task and the project's working agreement. If no task is specified, summarize the next milestone without implementing it. Answer in Indonesian.

At the next checkpoint update this brief with date, source and project SHAs, delivered scope, verification evidence, blockers, public links and the next authorized task. Never rely on a previous assistant's private memory.
