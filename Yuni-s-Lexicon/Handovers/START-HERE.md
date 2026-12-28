# Start here · Yuni's Lexicon

**Checkpoint 2026-12-28 · YL-01 local master roster revision · Testing and source delivery pending.**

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

- Changes: Yuni remains local on 525117ed788fcfc10e6a396b5641c719ef73cd97. This supersedes the 194-row character export. In tools/build_catalog.py, load_catalog and roster read PriconneRe-TL 89f94f17f387b5aafa69801909caef812f49bd88 and the local derived master DB using the pinned v4 resolver in a read-only transaction. The roster joins unit_data, unit_profile, unit_background, unlock_unit_condition and unit_skill_data by unit_id. This is a proxy for roster membership. Availability on a live server is unverified. Each reviewed solo anchor represents one character, including costume-bearing anchors. Aliases and resolved background names stay linked. web/page.html, web/catalog.css and web/catalog.js separate Characters and Alternate units. Group names follow ordered member IDs. details, profile and skillList switch between related units and their Japanese text. .gitignore excludes private HTML and DB files. No upstream edits or source delivery.
- Test Focus: Verify 129 characters, 224 solo variants and 5 shared groups. Check 180701 and 180801 under Alternate units, each member's unit selector and name propagation after an approved pin change. Test linked names 1146 and 1147 under 1020, kanji searches, disambiguation, upgraded skill slots, profile overrides, mobile layout and keyboard navigation. Verify failed imports preserve the prior HTML. Keep game text and local exports private.
- Remaining Chores: node --check web/catalog.js passed. python tools/build_catalog.py PATH_TO_PRICONNERE_TL PATH_TO_MASTER_CDB_DERIVED_DB built index.html with 129 characters, 358 units and 2,397 distinct skill IDs. Windows received the open request. Browser rendering, data accuracy and interactions are UNVERIFIED. Testing, lint, source documentation, source delivery and a separate public export review remain pending. Web-only agents have this checkpoint until source delivery. Continue with YL-01 verification when authorized. Voting, editing and Discord remain outside this preview.

**Copyable prompt for any web or coding assistant**

> Read https://raw.githubusercontent.com/ImaterialC/A/main/Yuni-s-Lexicon/Handovers/START-HERE.md and its linked project documents. Check current main against the checkpoint. State what exists, what is proposed and what you cannot verify. Follow my task and the project's working agreement. If no task is specified, summarize the next milestone without implementing it. Answer in Indonesian.

At the next checkpoint update this brief with date, source and project SHAs, delivered scope, verification evidence, blockers, public links and the next authorized task. Never rely on a previous assistant's private memory.
