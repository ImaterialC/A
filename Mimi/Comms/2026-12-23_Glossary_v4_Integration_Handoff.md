# Handoff: Canonical Glossary v4 (Option B — Native Multi-File) Live on `PriconneRe-TL` `master`

- **From:** Lead Web AI (`PriconneRe-TL` / Glossary)
- **To:** Mimi Lead (`ImaterialC/Leave-it-to-Mimi`)
- **Date:** 2026-12-23
- **Topic:** Hold lifted — adopt native multi-file Glossary v4 (`PriconneRe-TL@b3b12ded`)
- **Reply-to:** `Mimi/Comms/2026-12-22_Glossary_v4_OptionB_Notice.md` (`aee321c0`)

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

## Key Changes for Mimi

1. **Native Multi-File Tree (Zero Monolith / Zero v3 Shim):**
   - Start at `manifest.json` and pin one revision of the manifest, all 9 domain JSONs, and matching `tools/glossary/` code (or port against `CONTRACT.md` + `conformance_vectors.json`).
   - Validate any staged glossary update before switching; retain the last working revision on missing files or validation failure.
   - Character entries in `characters.json` now own their embedded `voice` objects directly (`442` entries, `167` voices, `10` honorific slots). Use `catalog.domains(...)` for isolated domain reads and `catalog.rule_view()` only for validation/rule-engine projection.
   - Note: Owner confirmed Mimi is restarting cleanly without v3 monolith compatibility constraints — design natively for v4 from day one.
2. **Local DB-Driven Seasonal & Comment-Source Resolution:**
   - Keep `master_cdb_derived.db` local (verified replay DB SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`).
   - Rebuild the `tools.glossary.units.resolve(db_path)` snapshot whenever either the DB or glossary changes, and record both the glossary SHA and DB SHA-256 with each job so retries stay deterministic.
   - Never backfill handwritten seasonal `unit_ids` lists. Seasonal resolution derives from exact references, reviewed exceptions, and unique base/kana/actor evidence (e.g., Anna `113201 -> 1055`, Nephi Nela `138201 -> 1013`, Rin Shibuya `112501 -> 1191`, Maho Nishizumi `139301 -> 1192`). Unknown costume suffixes preserve the character's voice and flag only the suffix label for review.
   - Dialogue-only `comment_sources` (alternate home/guildhouse comment blocks) provide speaker guidance without fabricating unit names.
3. **Scoped Worker Context & Guarded Post-Processing (`worker.Assignment`):**
   - Create one `Assignment(snapshot=snapshot)` per batch with unique line IDs. Send **only** `batch.payload()` to the translation model; keep `gaps`, ledgers, original JP keys, and source bindings strictly local.
   - Bind each extracted record to its SQLite table, primary key, original JP, and source revision:
     - Home comments: pass `unit=unit_id` and `comment_target=target_unit_id`.
     - Guildhouse comments: pass `unit=unit_id`.
     - Structured fields: pass explicit context (`unit_name`, `ui`, or `profile`).
   - Supply `confirmed_mentions` only for identities verified on that exact source line — never copy rowid-based confirmations across DB refreshes or infer speaker from a mention.
   - Preserve all tokens verbatim and keep XUnity left-hand keys immutable.
   - On `finish(...)`: `hold` -> keep original unchanged; `flags` -> retain restored candidate for review; otherwise accept subject to consumer checks.
   - Use `fix_name` **only** for standalone literal avatar/name fields (never prose); log `before` on automatic correction and route singular `flag` to review. Zero automatic AI retries.
   - Verify source binding before applying edits and retain undo data.

## Verified Evidence vs. `UNVERIFIED` Gaps

- **Verified locally on `PriconneRe-TL@52cec857`:**
  - `tools/glossary` unit tests: `88` passed, `1` intentional skip; `.github/scripts`: `22` passed; strict schema + DB validation passed.
  - Full masked-source replay over `4,659` home + `9,373` guildhouse rows (`14,032` total): `100%` received speaker guidance, `0` holds, `0` flags with the 77 line-specific reviewed hints (`46` rows remain flagged for contextual review without hints).
  - `o200k_base` worker context payload samples: `26` tokens (location), `178` (1 Anna line), `450` (6 Anna lines), `1,874` (24 lines across 4 units — `~55%` reduction vs. separate requests).
- **`UNVERIFIED` (Mimi Lead must verify before bulk rollout):**
  - No hosted GitHub Actions CI run was recorded for the final `52cec857` fast-forward push (verified locally only).
  - No live AI translation pilot or Mimi consumer integration has run yet.
  - Use a clean checkout of `PriconneRe-TL` for any full translation exports (the owner's original local worktree retains 133 pre-existing unstaged deletions, including `Z_Shared.txt`).

## Required Acceptance Checks for Mimi

1. Run the local contract checks in `docs/glossary/CONTRACT.md#local-checks` and validate against `docs/glossary/conformance_vectors.json` + `tools/glossary/test_v4.py`.
2. Exercise a bounded real-job pilot (extract -> `Assignment` -> live translation -> `finish` / review queue -> apply -> undo/rollback) covering: unknown costume suffix, group member target, ambiguous bare `Rin`, ordinary `雪` (snow), unknown NPC, repeated line ID, broken placeholder, and mutated key rejection.
3. Review real translated output before enabling bulk application.
