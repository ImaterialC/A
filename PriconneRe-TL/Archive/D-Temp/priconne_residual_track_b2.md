# Residual Track B2 — Other Story continuation

## Goal and exclusive scope

Continue Batches 8C/8D/8E/9A/9B in Story TXT files, excluding `Story/3_/` and `Story/4_/`. Derive inventory of 543 files from the pinned tree. Exclude the 48 changed paths listed in https://github.com/ImaterialC/PriconneRe-TL/pull/111 (already verified repair scope); initial continuation set = 495. Prior receipt reported 67 screened, but the other 19 paths are not identified; do not invent them or exclude unidentified paths. If trustworthy exact additional manifests are recovered, reconcile them first. Prioritize remaining indexed candidates (118 reported historically, not a proven current count), then the entire remaining inventory. Do not modify baseline-only XU002 rows as a separate hygiene repair.

Lead preliminary literal JP/RHS presence screening found no missing expected string in six files: `Story/Alces Atelier/SynthesisDaily2.txt`, `Story/Alces Atelier/SynthesisMenuEvents.txt`, `Story/Character.txt`, `Story/Guild.txt`, `Story/StorySum_Card.txt`, `Story/TitleCards_MainStories.txt`. This was not full semantic or raw-byte verification; use as a hint, not an exclusion.

Suggested branch: `fix/glossary-residual-b2`. Track C2 owns all non-Story files. Do not cross into it.

## Shared contract and operating rules

Repository: https://github.com/ImaterialC/PriconneRe-TL
Pinned baseline: `1fbdd87638b8bf0df043e9c5b7b8cc415a020b75`
Canonical JSON: https://github.com/ImaterialC/PriconneRe-TL/blob/1fbdd87638b8bf0df043e9c5b7b8cc415a020b75/docs/glossary/glossary.json
Inventory: https://api.github.com/repos/ImaterialC/PriconneRe-TL/git/trees/1fbdd87638b8bf0df043e9c5b7b8cc415a020b75?recursive=1
Translation root: `src/BepInEx/Translation/en/Text/`.

Continue the previously authorized locked-term repair scope only. Audit, edit remotely, create a draft PR, validate, and squash-merge when all applicable gates pass. This is not authority to expand glossary locks or change tooling. Strict $0 paid API/hosting budget. No local-agent whole-corpus scan. Use an available authorized free hosted runtime or bounded GitHub MCP retrieval. Do not depend on indexed search for completeness. If runtime or permissions block execution, return exact blocked paths and reasons; do not claim coverage or merge readiness without evidence.

Read the actual eight entries: 3023 Gio Teogonia, 4003 Gio Gehenna, 4004 Gio Nivlhel, 3020 Alces Atelier, 3022 Bandy Sisters, 2042 Kishi-dono, 2048 Kishi-dono-san, 2088 Onii. Inspect JP and RHS together, including wrapped sources and aliases, and record contextual exclusions. Keep realm identities distinct; no global Geo replacement. Do not normalize shortened アルケス, beetle references, descriptive bandit sisters, or Bandy Shark vessels. Match longer Kishi-dono-san variants first; preserve double honorifics, plural companions, expressive speech, placeholders, and unrelated titles. Onii is Precia's bare protagonist-specific address, not generic kinship or longer honorifics. Do not modify ambiguous rows or recovery files; list them separately.

Reconcile live master and active PRs before writing. Derive exact pinned manifest (path and blob SHA; tree must be non-truncated); record successful and failed reads, screened clean files, confirmed corrections, and ambiguous rows. A path without a match is not proof of semantic cleanliness: check plausible RHS variants and JP context. Use a dedicated branch; one writer; no scope overlap. Only exact source-aligned RHS edits, no JP key, delimiter, line-ending, BOM, EOF, tag, placeholder, escape, or unrelated changes. Verify raw original and updated blobs, full diff and exact changed rows; no glossary/schema/tooling/workflow/legacy aliases edits. No mutation if new scope or authority is unclear.

Merge hard gates: applicable authorization, current master and exact final head, full byte/patch verification, non-overlap, all required reviews/rules and exact-head CI successful (including fresh CI after Mark Ready if triggered), mergeable clean status, no unresolved required gate. Use expected_head_sha with squash; reconcile merged state, resulting master and changed blobs. Never bypass protections. Coverage completeness is distinct from a clean scoped PR; incomplete coverage must be explicitly reported.

Return compact execution receipt: baseline/live master, branch/PR/head/merge SHA or blocked gate, exact screened manifest with SHA and status (prefer repository PR body or linked durable manifest), coverage denominator and exclusions, changes/row counts, ambiguous cases, CI links, verification limits, exact remaining paths. No cosmetic changes or redundant narrative.
