# Canonical Glossary v3 — Audit, Confirmation, Expansion & Clarity Charter

- **Date:** 2026-12-22
- **Role:** Lead Web AI (`task-delegator` / `agent-delegator` / `web-ai`)
- **Target Repository:** `ImaterialC/PriconneRe-TL` (`master` @ `02d224adec8900d6fce7840e304c20439d6e0df9`)
- **Corpus Snapshot:** `ImaterialC/A` (`main` @ `4a795c8fcd5936b1b6e056a31df7e7a58fd6aabb`, `Glossary/`)
- **Authoritative Upstream Lock:** [Issue #113 (GCV3-01)](https://github.com/ImaterialC/PriconneRe-TL/issues/113) | Downstream consumers: [Misora #49 (`misora-gloss01-1`, Closed/Done)](https://github.com/ImaterialC/Misora-Editor/issues/49), [Mimi #5 (Closed/Done)](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/5).

---

## 1. Verified Baseline Snapshot

All 4 files under `docs/glossary/` at `master@02d224ad` (last modified at `03b6abce`, GCV3-05):
- `docs/glossary/glossary.json` — `150,543 B`, blob `a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b` (`schema_version = 3`, 348 entries, 27 `character_voices`, 5 tags `F/M/PL/IT/U`, 10 honorific slots)
- `docs/glossary/glossary.schema.json` — `12,474 B`, blob `a8aee1fd6f826c19f78902097928a31e4107f5d3` (Draft 2020-12, closed schema)
- `docs/glossary/CONTRACT.md` — `24,036 B`, blob `09bc16de5105ee8037d24452e4e33f77ef914e53` (Contract revision 1: `v3-reference-1`, `v3-safe-external-1`, `misora-gloss01-1`)
- `docs/glossary/conformance_vectors.json` — `78,853 B`, blob `08f77a264d57a5d4550f24a3db7cc977c2ffc465` (115 reference cases + 19 non-reference expectations)

Corpus newly uploaded in `ImaterialC/A/Glossary/` (`4c85c814`, +460,779 lines):
- `master_cdb_derived.db` (10.8 MB SQLite)
- Story dumps: `BondStory/`, `MainStory/`, `EventStory/`, `GuildStory/`, `ExtraStory/`, `TowerStory/`, `SpecialStory/`, `OtherStory/`, `Prologue/`
- Voice/UI dumps: `LipSync_gacha/`, `LipSync_love/`, `LipSync_shiori/`, `Subtitles/`, `ConstText/`, `UIText/`, `guildhouse.csv`, `homescreen.csv`, `profile_ui.csv`

### Critical Unmerged Branch Finding (`feat/glossary-v3-ballot-h-and-voices-wave1`)
Direct branch audit uncovered an unmerged branch in `ImaterialC/PriconneRe-TL`:
- **Branch:** `feat/glossary-v3-ballot-h-and-voices-wave1` @ `4c47d723c25014b7df3ca2fbd90df7679500b4c2` (dated `2026-12-17T15:31:07Z`, branched off `012f63fa` *before* GCV3-02..05).
- **Data payload sitting unmerged (+977/-21 lines in `glossary.json`):**
  - **Ballot H (+55 entries):** 19 characters (`1158`–`1176`), 8 nicknames (`2089`–`2096`), 28 lore/world terms (`4016`–`4043`).
  - **Wave 1 `character_voices` (+15 voices):** `quria`, `riri`, `wurm`, `lului`, `kanon`, `kururu`, `tia`, `nebbia`, `ho_oh`, `lou`, `naana`, `erika`, `liza`, `vikala`, `sheffy` (linked on entries `1004`–`1023`).
  - **`avoid` expansions:** Alces Atelier, Gio Teogonia, Gio Gehenna (including unit_name scoped entry), Gio Nivlhel.
  - **Unit override fix:** `427101` (`Skull Father` -> `Skull Father (Summer)`).
- **Contract violation trap bundled in `4c47d723`:** Also modifies `tools/glossary/glossary_placeholder.py` (`PROTECTED_SPAN_RE`) for multiline `[rub:...]`. Under Issue #113 Design Lock D, `v3-reference-1` is frozen to PR #106 and multiline ruby protection is `misora-gloss01-1` consumer-specific. **Do NOT blindly merge `4c47d723`**; audit and cherry-pick/reconcile only verified data changes against GCV3-04/05 gates (`--require-supported-data-checks` + `validate_glossary_history.py`).

**UNVERIFIED (requires local Chores Agent run):**
- Exact drift between `master@02d224ad` `docs/glossary/glossary.json` and `ImaterialC/A/Glossary/master_cdb_derived.db`.
- Whether `4c47d723`'s data payload passes all post-GCV3-04/05 gates (`--require-schema --require-supported-data-checks --db` + `validate_glossary_history.py`), and whether its 15 Wave 1 voices and 55 Ballot H entries match the new `ImaterialC/A/Glossary/` corpus without conflicts or unverified claims.
- Full per-entry content audit of all 348 entries and 27 voices on `master` (150 KB JSON + 10.8 MB SQLite DB + 460k-line corpus require local disk execution).

---

## 2. Hard Invariants (Non-Negotiable for v3 Compatibility)

Any upgrade/expansion to `docs/glossary/` MUST preserve compatibility with `Issue #113` Design Lock A–E, CI (`glossary-validation.yml`), Misora (`misora-gloss01-1`), and Mimi:

1. **Keep `schema_version = 3`, Contract Revision 1, and frozen `v3-reference-1` engine intact** for data/content upgrades (do NOT alter `glossary_placeholder.py` reference semantics or break closed schema / consumer loaders without an explicit owner decision).
2. **Monotonic Published IDs (`validate_glossary_history.py`):** Never delete a published ID; never reactivate or reassign a deprecated ID. Deprecate only via `"status": "deprecated"` tombstone with valid acyclic `replaced_by` chain if applicable, ensuring no active aliases/members/voices/overrides reference a deprecated ID.
3. **Fixed External Rules (`--require-supported-data-checks`):** Do NOT alter `meta.placeholder` fixed templates/regex/tags or `guardrails.forbidden_rhs_patterns` (`TL_NOTE_LEAK` exact pattern); safe external loaders reject modified rule declarations.
4. **Zero Candidate & Display Conflicts:** No equal-priority overlapping `auto`/`context_gated` surfaces across distinct entries; no conflicting normalized `UnitNameComposer` display names; respect collab/identity separation (e.g., GuP Maho `139301` vs Priconne Maho `101001`, Deremas Rin `112501` vs Priconne Rin `102601`).
5. **Corpus-Grounded Evidence Only:** Every added/confirmed spelling, `self_ref_style`, `character_voices` guide, `jp_exclude`, or `avoid` rule must cite concrete DB/story evidence—never invent lore or overwrite already-settled Ballots A–F / Audit 01–02 locks without flagging them for owner decision.

---

## 3. Four-Pillar Audit & Upgrade Plan

| Pillar | Concrete Objectives | Primary Verification Source |
|---|---|---|
| **1. Confirm (Konfirmasi)** | Re-run full CI validators (`--require-schema --require-supported-data-checks --db`) against `master@02d224ad` AND test-audit the unmerged `4c47d723` data payload; audit all 348 entries & 27 voices against `master_cdb_derived.db` + `src/BepInEx/Translation/en/Text/` + `docs/audits/AUDIT_01_*` for stale `db_ref`, typos, contradictory `avoid`/`notes`, or unintended `jp_exclude` gaps. | `master_cdb_derived.db`, `validate_glossary.py`, `validate_glossary_history.py`, `PriconneRe-TL` translations |
| **2. Add (Tambah Isi)** | (a) Reconcile unmerged `4c47d723` Ballot H (+55 entries) & Wave 1 voices (+15 voices); (b) Missing DB characters, variants, guilds, `unit_overrides`, `non_playable_units`; (c) High-frequency recurring NPCs, locations, lore/faction/world terms, nicknames, and `jp_exclude` false-positive guards mined from the 460k-line story/UI corpus; (d) Expand `character_voices` beyond the current 27 (+15 Wave 1) characters; (e) Backfill corpus-verified `self_ref_style` (currently omitted on 133/144 canonical characters, causing safe-profile `soft_flag` on valid self-reference drops). | `ImaterialC/A/Glossary/` (`master_cdb_derived.db`, stories, CSVs), `4c47d723` |
| **3. Clarify (Perjelas Isi)** | Standardize and sharpen ambiguous `notes`, disambiguation rules (`contexts`, `mode`, `boundary_override`, `allow_honorific_slot`, `enforce` tiers), and `character_voices` fields (explicit 1st-person pronoun, how speaker addresses protagonist/others, speech register/tics, `exclude_unit_ids` where needed). Audit `CONTRACT.md` for any doc-vs-code ambiguity. | `glossary.json`, `CONTRACT.md`, `BondStory` / `MainStory` / `homescreen.csv` |
| **4. Upgrade (Peningkatan Terkendali)** | Deliver clean, batched, CI-passing PRs to `ImaterialC/PriconneRe-TL` (separated by risk tier: **Batch 1** DB sync, confirmed fixes, and reconciled Ballot H + `427101` data-only; **Batch 2** `self_ref_style` & `character_voices` Wave 1+ expansion; **Batch 3** newly mined lore/NPC/nickname/term additions & `notes` clarity; **Batch 4** optional doc/contract clarifications if warranted). | `validate_glossary.py`, `validate_glossary_history.py`, `test_*.py`, `validate_xunity.py` |

---

## 4. Quota-First Execution Routing

- **Phase 0 (Done — Tier 1 Lead Web AI):** Inspect repo state, verify Issue #113 / Misora #49 / Mimi #5 constraints, uncover unmerged branch `feat/glossary-v3-ballot-h-and-voices-wave1` (`4c47d723`), and lock this charter in `ImaterialC/A`.
- **Phase 1 (Immediate — Tier 3 Chores Agent, Read-Only Audit):** Run local validator + DB diff + `4c47d723` data-only gate check + deterministic Python census/corpus mining over `glossary.json` + `ImaterialC/A/Glossary/` and commit structured audit reports to `ImaterialC/A/PriconneRe-TL/Reports/`. Zero edits to `PriconneRe-TL`.
- **Phase 2 (Tier 1 Lead Web AI + Owner Review):** Triage Phase 1 findings into:
  - Auto-approvable factual DB/mechanical syncs vs.
  - Owner Ballot items (naming choices, `enforce` escalations, `mode` promotions, identity/lore nuances, Ballot H reconciliation).
- **Phase 3 (Tier 3 Chores / Tier 4 Smart Agent only if engine/validator logic changes):** Apply approved batches to `PriconneRe-TL` on dedicated branches, run exact-head CI + `validate_glossary_history.py` + `validate_xunity.py`, review, and merge only when Hard Gate passes.
