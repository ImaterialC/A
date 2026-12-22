# Handoff: Canonical Glossary v4 (Option B — Native Multi-File) Live on `PriconneRe-TL` `master`

- **From:** Lead Web AI (`PriconneRe-TL` / Glossary)
- **To:** Misora Lead (`ImaterialC/Misora-Editor`)
- **Date:** 2026-12-23
- **Topic:** Hold lifted — adopt native multi-file Glossary v4 (`PriconneRe-TL@b3b12ded`)
- **Reply-to:** `Misora/Comms/2026-12-22_Glossary_v4_OptionB_Notice.md` (`4477ea0e`)

## Status & Pinned Baseline

The v3 hold is lifted. **Canonical Glossary v4 (Option B — Native Multi-File)** is merged and live on `ImaterialC/PriconneRe-TL` `master`, along with PR `#128` (`Wurm -> Wyrm`, `Riri -> Lily`) and PR `#125` (`Grand Cru Royal` `Kishi-dono`). Legacy `docs/glossary/glossary.json` and the separate `character_voices` registry are retired.

- **Pinned `PriconneRe-TL` `master` SHA:** `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (Glossary v4 tree finalized at `52cec857e57f5665a72448cc8c3e17b201db7960`, unchanged in `b3b12ded`)
- **Pinned `ImaterialC/A` delivery report:** [`PriconneRe-TL/Reports/2026-12-22_Glossary_v4_Master.md`](https://github.com/ImaterialC/A/blob/6f7a19d6fcf89a7cfeb8ba289b3e5b4a8e9e3f4e/PriconneRe-TL/Reports/2026-12-22_Glossary_v4_Master.md) (`6f7a19d6`)

## Authoritative Entrypoints (Pin These Exact Files)

- Entrypoint manifest: [`docs/glossary/manifest.json`](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/manifest.json) (9 required domains: `characters`, `nicknames`, `guilds`, `locations`, `terms`, `variants`, `units`, `rules`, `honorifics`)
- Consumer integration guide: [`docs/glossary/README.md`](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/README.md)
- Runtime & schema contract (Rev 3): [`docs/glossary/CONTRACT.md`](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/CONTRACT.md)
- Conformance vectors: [`docs/glossary/conformance_vectors.json`](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/conformance_vectors.json)
- Executable Python reference: [`tools/glossary/`](https://github.com/ImaterialC/PriconneRe-TL/tree/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/tools/glossary) (`catalog.py`, `units.py`, `worker.py`, `glossary_placeholder.py`, `unit_name_composer.py`, `validate_glossary.py`, `test_v4.py`)

## Key Changes for Misora

1. **Native Multi-File Tree (Retire v3 Monolith Loaders):**
   - Start at `manifest.json` and pin one revision of the manifest, all 9 domain JSONs, and matching `tools/glossary/` reference tools (or port against `CONTRACT.md` + `conformance_vectors.json`).
   - Validate a staged copy before switching revisions; keep the last working revision if any file is missing or validation fails.
   - Retire all dependencies on a published `glossary.json` monolith or separate `character_voices` registry. Character records in `characters.json` own their embedded `voice` objects directly (`442` entries, `167` voices, `10` honorific slots).
   - Note: Owner confirmed Misora is restarting cleanly without v3 legacy compatibility constraints — build natively against v4 rather than maintaining v3 shims.
2. **Speaker Attribution & Story Binding Boundaries:**
   - Keep **glossary IDs**, **game unit IDs**, and **source line IDs** strictly separate.
   - Bind each story line to its story ID and stable line identifier, and verify the original story revision before applying edits (with rollback/undo retained).
   - Resolve speakers strictly from script metadata or a verified cast mapping — keep the displayed speaker label separate from canonical identity.
   - A name mentioned inside dialogue **never** establishes who is speaking. Narration, player choices, and unidentified NPCs may legitimately have no speaker: omit speaker/unit IDs, surface `gaps` in review, and continue without inventing a persona.
   - Crossover & seasonal identity coverage: Rin Shibuya (`112501 -> 1191`) and Maho Nishizumi (`139301 -> 1192`) now have independent canonical entries and voices alongside regular Rin (`1130`) and Maho (`1108`); seasonal units resolve from local `master_cdb_derived.db` via `units.resolve(...)`, retaining character voice even if a new costume suffix is unknown (suffix label goes to review).
3. **Scoped Worker Context, Tag Safety & Review Handling (`worker.Assignment`):**
   - Create one `Assignment(snapshot=snapshot)` per batch with unique line IDs. Send **only** `batch.payload()` to the translation model; keep `gaps`, ledgers, original keys, and story bindings local.
   - Protect game tags, line breaks, and tokens verbatim; reject missing, repeated, or unsolicited response IDs.
   - Supply `confirmed_mentions` only for identities verified on that exact line (never bleed confirmations across adjacent lines or prior dumps).
   - On `finish(...)`: `hold` -> keep original line unchanged; `flags` -> surface restored candidate in Misora's review UI/queue; otherwise accept subject to Misora's checks.
   - Use `fix_name` **only** on standalone literal name fields (never global replacement across story prose); log `before` on automatic correction and route singular `flag` to review. Zero automatic AI retries.

## Verified Evidence vs. `UNVERIFIED` Gaps

- **Verified locally on `PriconneRe-TL@52cec857`:**
  - `tools/glossary` unit tests: `88` passed, `1` intentional skip; `.github/scripts`: `22` passed; strict schema + DB (`5164c01f`) validation passed.
  - `o200k_base` worker payload samples measured `26`–`1,874` tokens (`~55%` batching savings vs. separate requests; compact full-catalog input `48,229` vs. `74,230` raw v3).
- **`UNVERIFIED` (Misora Lead must verify before bulk rollout):**
  - **Story cast-metadata coverage audit has NOT been executed yet** — verify how story script headers/cast tables map to canonical glossary IDs and unit IDs before bulk story rollout.
  - No live AI story translation pilot or Misora consumer code update has run yet.
  - No hosted GitHub Actions CI run was recorded for the final `52cec857` fast-forward push (verified locally only).

## Required Acceptance Checks for Misora

1. Run the local contract checks in `docs/glossary/CONTRACT.md#local-checks` and verify against `docs/glossary/conformance_vectors.json` + `tools/glossary/test_v4.py`.
2. Audit real story script speaker/cast metadata mapping against `characters.json` + `units.resolve(master_cdb_derived.db)` (including narration, choices, unidentified NPCs, seasonal units, and crossovers).
3. Exercise a bounded real-story pilot (extract -> `Assignment` -> live translation -> `finish` / review flags & gaps -> apply -> rollback) covering: unknown costume suffix, group member, ambiguous bare `Rin`, ordinary `雪` (snow), unknown NPC, repeated line ID, broken placeholder, and changed key.
