# Canonical Glossary v4 (Option B — Native Multi-File) — Owner Decision & Rollout Charter

> **Owner update.** Mimi and Misora will restart from scratch. The downstream migration steps and compatibility assumptions below are historical. Option B remains approved. See the [current Glossary v4 design](2026-12-22_Glossary_v4_OptionB_Architecture.md) for scope.

- **Date:** 2026-12-22
- **Decision Authority:** Project Owner (explicit approval of Option B over Option A)
- **Coordinator:** Lead Web AI (Tier 1)
- **Status:** `INITIATED — ROUTED TO TIER 4 (SMART AGENT PLAN MODE)`

## Pinned Cross-Repo Baselines (Verified via GitHub MCP)

- **Upstream Glossary Repo:** `ImaterialC/PriconneRe-TL` (`master` @ `4138fa240ba509d5d7ef4252053a40d3521afe84`; open rename PR `#128` `fix/rename-wurm-wyrm-riri-lily` @ `663d98c5`)
  - Current monolith: `docs/glossary/glossary.json` (`251,174 B`, `437` entries, `163` voices, `10` honorific slots, `schema_version = 3`)
  - Current contract & tools: `docs/glossary/glossary.schema.json`, `docs/glossary/CONTRACT.md`, `docs/glossary/conformance_vectors.json`, `tools/glossary/`
- **Downstream Consumer 1 (Mimi):** `ImaterialC/Leave-it-to-Mimi` (`main` @ `62b33dc5135a29876789a653679554215f7bcf72`, comment-voice commit `8379ff12`)
- **Downstream Consumer 2 (Misora):** `ImaterialC/Misora-Editor` (`main` @ `5ba37cd74ba579b66f415dd0230f4d36be6ed577`, Story CLI v2 PR `#64`, `core/glossary_plugin/` & `core/story_workflow.py`)
- **Authoritative Game DB:** `D:\A\Glossary\master_cdb_derived.db` (51 SQLite tables)

## Why Option B Was Chosen Over Option A

1. **Token & context efficiency per worker:** A single 251 KB+ monolithic `glossary.json` bloats token cost and context window as content grows. Workers/tools that only need locations/terms should not load 163 character voices or unit mappings; voice consumers should not load unrelated lore/location entries.
2. **Eliminate internal contradictions & manual derived-data drift:** Splitting unrelated domains (locations, terms, guilds, rules/honorifics, character identity+voice, DB unit/variant/exception mappings) removes cross-section duplication (e.g., `voice_id`/`entity_id` reciprocity drift, stale manual `db_ref.unit_ids` seasonal lists like Anna `113201` / Nephi Nela `138201`).
3. **Clean long-term foundation:** Better to pay the one-time v4 migration cost across `PriconneRe-TL`, `Leave-it-to-Mimi`, and `Misora-Editor` now while all three repos are actively coordinated, rather than maintaining a compiled monolith indefinitely.

## Rollout Sequence (3-Repo Coordination)

1. **Stage 1 — Architecture & Contract Plan (`Tier 4 / Smart Agent` in `Plan` mode):**
   - Design the native multi-file Glossary v4 layout, schema, DB-backed seasonal unit resolution (eliminating manual `db_ref.unit_ids` staleness), cross-file validation, and minimal consumer loader contract for `PriconneRe-TL`, `Leave-it-to-Mimi`, and `Misora-Editor`.
   - Durable spec to be committed inside `ImaterialC/PriconneRe-TL/docs/glossary/` once approved.
2. **Stage 2 — Upstream v4 Implementation (`ImaterialC/PriconneRe-TL`):**
   - Migrate `docs/glossary/` to native multi-file v4, update `tools/glossary/` validators & tests, and ensure PR `#128` (`Wyrm`/`Lily`) is cleanly reconciled.
3. **Stage 3 — Downstream Consumer Migration (Parallel after Stage 2 contract lock):**
   - **Mimi (`Leave-it-to-Mimi`):** Migrate `glossary_sync` / `manifest.py` to v4 native multi-file loader + DB-backed seasonal voice resolution (permanently closing the Anna `113201` / Nephi Nela `138201` backfill issue).
   - **Misora (`Misora-Editor`):** Migrate `core/glossary_plugin/` & `core/story_workflow.py` to v4 native multi-file loader with domain-selective slicing.
