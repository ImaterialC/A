# M-SKILL-01 Slice 1A Implementation Plan — Deterministic Skill-Popup Inventory, Assembly & Empirical Verification

- **Date:** 2026-12-20
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`)
- **Recorded Baseline:** `main` @ `bfb2f7110eef8c5c7faec05551d867419d9bfd46` (see Pre-Slice-1A Prep `Mimi/Reports/2026-12-20_M-SKILL-01_Pre_Slice1A_Prep.md`)
- **Read-Only Data Baseline:** Kyouka `v1.0.124` (`56c68403`) derived DB `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`TruthVersion 10071810`, DB SHA-256 `19d7c6d4499610cb846cdf1de142fd32148706ae1ab8aabfe7230b6ca7c66b90`, Adapter Contract SHA-256 `4104ad832ce424604a163aa2e003e0ec51e158e80f94341cf86310ab16b244dc`)
- **Confirmed Reference Corpus (Read-Only):** `ImaterialC/PriconneRe-TL@4f1d8d28` (`KururuX.txt`, `DaringTact.txt`, `AlmondEye.txt`, `GoldenShip.txt`)
- **Governing Docs:** Master Plan (`0bad5c4c`), Peer Review Synthesis (`787cba84`), Peer Review 1 (`737e4d6c`), Technical Ledger (`docs/ledger/PLUGINS_AND_SKILL_HOOKS.md`)

---

## Goal Description

Design and implement **M-SKILL-01 Slice 1A** in `Leave-it-to-Mimi`: a strictly read-only, deterministic skill-popup ingestion, ordering, lookup assembly, corpus census, and empirical reference-verification layer over the freshly rebuilt 20-slot / 7-value Kyouka `v1.0.124` `master_cdb_derived.db`.

Slice 1A establishes verified ground truth **before** building the Slice 1B `.NET` regex compiler / metadata annotator or Slice 2 AI worker dispatch:

1. **Derived-DB & Provenance Gate:** Fail-closed validation of all 20 action slots, 20 dependency slots, 7 value fields, 9 newly mapped `unit_skill_data` slots, file SHA-256, `master_cdb_derived.db.meta.json`, and `cdb_master_provenance.json` (`unavailable_columns`, `unmapped_column_census`, `twin_tables`, `adapter_contract_sha256`, `decryption_outcome`). Reject stale 5-slot/3-value DBs with an actionable Kyouka rebuild message without disrupting ordinary translation commands. Never ingest `ref_master_db_path` (`master.db` `10071800`).
2. **Ordered Playable Ownership & Occurrence Extraction:** Reuse `collect_playable_evidence()` from `relations.py` on the native read-only DB alone; walk `unit_skill_data` slots in deterministic logical order and follow `unit_skill_data_rf` (`min_lv`, `max_lv`) with cycle protection; build a separate ordered occurrence stream directly from `skill_data.action_1..20` in strict numeric order `1..20` (preserving duplicates and gaps, keeping `depend_action_1..20` strictly as link metadata and `level_up_disp` separate).
3. **Whole-Popup Lookup Assembly & Normalization:** Implement verified plugin IL semantics (`SkillTextStorePatch.Prefix` plate concatenation with zero delimiter, `SkillPopupPatch.Postfix` `U+3000` stripping, CR preservation, and `SkillTranslationPatch.Prefix` dual-form `initial_lookup` vs conditional LF-stripped `retry_lookup` with `U+203B` / `[` retry-bail guards). Separate stable popup/occurrence IDs from content hashes (`lookup_sha256` + metadata-inclusive `content_sha256`) and compute global collision groups across all playable owners.
4. **Corpus Census:** Produce deterministic JSON + Markdown censuses across both playable skill popups and full `skill_action` / `skill_data` tables (slot depths, `depend_action` anomalies, RF intervals, character/retry-bail hazards, placeholder patterns, shared-lookup collisions, and F-01 static-clause counts).
5. **Empirical Reference Reconstruction Verification:** Prove 12/12 reconstruction against the confirmed post-revamp character rules (`KururuX`, `DaringTact`, `AlmondEye`, `GoldenShip`) plus Akari (Angel) (`1137001`, `1137002`, `1137003`, plus `1137012`/`1137212` RF and `1137013` duplicate-text slots) with non-circular capture-to-occurrence tracing.

**Explicit Non-Goals (Deferred to Slices 1B / 2 / 3):**
- No `.NET` regex compilation, metadata-to-English annotation, or English text emission (Slice 1B).
- No `ops/` workpack dispatch/collection or AI prompt changes (Slice 2).
- No XUAT `.txt` export, `mimi skill stage`, `managed_files` scope refactoring, or Merge/Split/Undo wrappers (Slice 3).
- No mutation of `data/mimi.db`, `config/extraction_schema.json`, `config/default_config.json`, `config/pattern_rules.json`, or `PriconneRe-TL`.

---

## User Review Required

> [!IMPORTANT]
> **1. Storage Boundary Decision (DB vs. Private JSON Manifests):**
> Peer Review Synthesis (`787cba84` §1.3) reopened storing skill-popup records in `mimi.db`'s `entries`/`translations` under a new `export_mode = 'skill_popup_regex'`. Code audit of `src/mimi/xuat/ownership.py:263`, `src/mimi/workpack/splitter.py:656`, `src/mimi/workpack/v3_batching.py:417`, and `src/mimi/extract/extractor.py:524-538` shows that **all existing pipelines use binary `export_mode == "skill_action_regex"` checks with a catch-all `else:` that treats everything else as a literal entry**, and ordinary `mimi extract` marks any `entries` row not emitted by `extraction_schema.json` as `REMOVED` while wiping `entry_unit_links`.
> **Proposed decision:** Keep Slice 1A (and Slice 1B) **100% DB-write-free on `data/mimi.db`**, storing private skill manifests atomically under `data/skill_effects/` (gitignored). Re-evaluate `mimi.db` vs. `data/skill_effects/translations.json` only in Slice 2 when worker collection lands.

> [!WARNING]
> **2. Working Tree State in `D:\Leave-it-to-Mimi`:**
> Although `HEAD` matches the recorded clean baseline (`bfb2f7110eef8c5c7faec05551d867419d9bfd46`), `git status` currently shows 3 uncommitted modifications (`docs/USAGE_GUIDE.md`, `src/mimi/ops/wizard.py`, `tests/test_m_ops_01_dispatch_collect.py`) alongside the 3 intentionally untracked local files (`Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `update_docs.py`). Before starting Slice 1A coding, confirm whether those 3 `M-OPS-01` edits should be committed/stashed first or kept separate on a dedicated branch.

> [!CAUTION]
> **3. F-01 Operational Guard on Ordinary `mimi extract`:**
> `config/default_config.json` already points `derived_db_path` at the freshly rebuilt 20-slot `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`. Empirical query on `10071810` confirms **245 newly reachable static (placeholder-free) `skill_action.description` rows** live in `action_6..20` (on top of 753 in `action_1..5`). Because `extractor.py:299-300` downgrades placeholder-free `skill_action_regex` to `literal` (tested by `tests/test_indexer_and_seeder.py:60`), Slice 1A proposes leaving `extractor.py` and `relations.py` untouched and maintaining the operational guard ("do not run ordinary `mimi extract` for production export against the 20-slot DB until Slice 3's column/export policy lands"). Confirm whether you instead want a targeted Slice 1A guard on `relations.py` / `extractor.py`.

---

## Open Questions

> [!IMPORTANT]
> 1. **Slice 1A Exit vs. Live-Game Popup Trace Gate:** Slice 1A's offline Python work (provenance gate, inventory, assembly, census, 12/12 + Akari reconstruction, unit tests) can be verified completely offline, whereas capturing a live BepInEx/XUAT popup trace (`SkillTextStorePatch` + `SkillPopupPatch` + `SkillTranslationPatch` Harmony re-entry) requires launching the PC client. Confirm splitting exit into **1A-Code Exit** (automated offline verification) followed by **Pre-1B Live-Trace Gate** (manual runtime trace recorded in `D:\A` before coding Slice 1B).
> 2. **EX Skills (`ex_skill_1`, `ex_skill_evolution_1`) Inclusion in Inventory:** All `714` playable EX skills have non-empty `skill_action.description` (e.g., `自分の物理攻撃力を{0}アップ`, shared across 337 / 224 skills). Proposed approach: **include EX skills in Slice 1A inventory** tagged with `slot_kind: "ex"` so global lookup sharing and full playable coverage are 100% accurate, while allowing Slice 1B/2/3 to filter or batch EX skills independently. Confirm this matches your expectation.
> 3. **Glossary Independence for Slice 1A:** Making `mimi skill inventory/preview/verify-refs` work strictly from `master_cdb_derived.db` (+ optional `unit_name_en` enrichment when `glossary.json` is readable) keeps Slice 1A independent of `mimi.db` and `v2`/`v3` workspace locks. Confirm you prefer glossary-optional enrichment over requiring a synced workspace DB.

---

## Design Critique, Empirical DB Observations & Recommendations

Direct read-only inspection of the rebuilt Kyouka `v1.0.124` `master_cdb_derived.db` (`TruthVersion 10071810`) against `PriconneRe-TL@4f1d8d28` surfaced **six concrete findings** that materially sharpen the Slice 1A and 1B design:

### 1. Empirical 12/12 Reconstruction Holds — With Two Subtle Reference Discrepancies
Walking `skill_data.action_1..20` in numeric order, concatenating non-empty `skill_action.description` with zero delimiter, stripping `U+3000`, and stripping `\n` reproduces **12/12** confirmed reference patterns verbatim once two empirical facts are accounted for:

- **`KururuX.txt` S1/S2 Section-Label Swap:** In `unit_skill_data` for `141901` (Kururu Christmas), `main_skill_1` is `1419002` (`かばばん君応援モード`, labeled `##S2##` at `KururuX.txt:L17`), while `main_skill_2` is `1419003` (`プレゼントどうぞどうぞ♪`, labeled `##S1##` at `KururuX.txt:L12`). **Consequence:** `verify-refs` must pin each reference explicitly by `(unit_id, slot_name, skill_id)` -> `(rel_path, line_no)`, never by assuming `##S1## == main_skill_1`.
- **Hand-Authored Constant Folding vs. Literal Capture:**
  - Across 7 of the 12 rules (**13 action occurrences**), `skill_action.description` contains `{0}`, `level_up_disp == ''`, and the level-scaling term is `0.0` (`action_type == 16` with `action_value_2 == 0.0`, or `action_type == 10` with `action_value_3 == 0.0`). The hand-authored reference regexes hardcoded those constant integers (`100`, `3`, `500`, `30`, `6`, `1`, `150`, `1000`) as literals instead of `(\d+)`.
  - Conversely, in **2 of the 12 rules** (`AlmondEye` S2 `1411003` slot 1 and `GoldenShip` S2 `1410003` slot 1), `skill_action.description` literally says `自分のスタミナを99回復する` (zero `{0}` placeholder), yet the hand-authored regexes wrote `(\d+)` over `99`.
  - **Consequence for Slice 1A:** `verify-refs` must check BOTH literal-skeleton parity AND concrete `fullmatch` by substituting verified DB constants for non-scaling `{0}` and two unequal synthetic values (`1001..`, `2001..`) for scaling `{0}`, recording every reference `(\d+)` capture's exact source (`placeholder:{0}` vs `db_literal:99`).
  - **Recommendation for Slice 1B:** Compile **every** DB `{0}` as a capture group (resilient to future Cygames constant balance tweaks, without reverse-engineering every `action_type`'s formula) and keep DB literals like `99` or `24％` as escaped literals.

| Unit (`unit_id`) | Slot | `skill_id` | Ref File : Line | Ref `(\d+)` Groups | DB `{0}` (Scaling / Const) | Verified Match |
|---|---|---:|---|---:|---:|---|
| KururuX (`141901`) | `union_burst` | `1419001` | `KururuX.txt:L7` | 4 | 4 (4 / 0) | PASS |
| KururuX (`141901`) | `main_skill_2` (`##S1##`) | `1419003` | `KururuX.txt:L12` | 3 | 4 (3 / 1: `100`) | PASS |
| KururuX (`141901`) | `main_skill_1` (`##S2##`) | `1419002` | `KururuX.txt:L17` | 2 | 5 (2 / 3: `100,3,500`) | PASS |
| DaringTact (`141301`) | `union_burst` | `1413001` | `DaringTact.txt:L7` | 3 | 4 (3 / 1: `3`) | PASS |
| DaringTact (`141301`) | `main_skill_1` | `1413002` | `DaringTact.txt:L12` | 3 | 4 (3 / 1: `30`) | PASS |
| DaringTact (`141301`) | `main_skill_2` | `1413003` | `DaringTact.txt:L17` | 4 | 4 (4 / 0) | PASS |
| AlmondEye (`141101`) | `union_burst` | `1411001` | `AlmondEye.txt:L13` | 2 | 5 (2 / 3: `6,1,150`) | PASS |
| AlmondEye (`141101`) | `main_skill_1` | `1411002` | `AlmondEye.txt:L18` | 4 | 5 (4 / 1: `100`) | PASS |
| AlmondEye (`141101`) | `main_skill_2` | `1411003` | `AlmondEye.txt:L23` | 2 (`99` + `{0}`) | 1 (1 / 0) | PASS |
| GoldenShip (`141001`) | `union_burst` | `1410001` | `GoldenShip.txt:L10` | 4 | 4 (4 / 0) | PASS |
| GoldenShip (`141001`) | `main_skill_1` | `1410002` | `GoldenShip.txt:L15` | 4 | 7 (4 / 3: `6,6,1000`) | PASS |
| GoldenShip (`141001`) | `main_skill_2` | `1410003` | `GoldenShip.txt:L20` | 2 (`99` + `{0}`) | 1 (1 / 0) | PASS |

### 2. Real-DB `depend_action_*` Anomalies Prove Strict Exclusion
Empirical census on `10071810` (`378` playable units, `2,471` owner paths, `2,462` unique playable `skill_id`s):
- **4 playable skills have depend-only slots (`action_i == 0` and `depend_action_i > 0`):** `1007002` (slot 3), `1036002` (slot 2), `1036012` (slot 2), `1095003` (slot 3).
- **3 playable skills (4 slots) have `depend_action_i` pointing to an `action_id` NOT in `action_1..20` that has a non-empty `description`:** `1007022` (slot 3 -> `100701202`), `1051022` (slot 2 -> `105101201`), `1053012` (slots 2 & 3 -> `105300201`) — stale pre-evolution references.
- **Consequence:** Never include `depend_action_*` as visible clauses; record them strictly as slot link metadata + explicit diagnostic lists (`depend_only_slots`, `external_depend_refs`).

### 3. Do NOT Reuse `text_utils.decode_db_text()` for Skill Popups (CR Preservation Bug)
`src/mimi/extract/text_utils.py:57-61` does `raw.replace("\r\n", "\n").replace("\r", "\n")`, which **destroys `\r` (CR)**. Verified IL for `PriconneSkillTLFixup.dll` strips `\n` only (`text.Replace("\n", "")`) and **preserves `\r`**. Slice 1A must use a dedicated CR-preserving decoder (`raw.replace("\\n", "\n")` only) so synthetic or future `\r\n` strings retain `\r` in `retry_lookup_template`.

### 4. Character-Hazard Census Surprise on `10071810`
Across all `6,641` non-empty playable `skill_action.description` rows (`2,449` skills with visible clauses; `13` playable skills have zero visible descriptions):
- **Zero** occurrences of `\n`, `\\n`, `\r`, `U+3000`, `※` (`U+203B`), `[`, `]`, `<`/`>`, `=`, `$`, or `{1+}`! Only `{0}` (`5,643` occurrences; `1,408` skills with cross-action repeated `{0}`), `％` (`473` skills), `%` (`29` skills), and `【】` (`12` skills) appear in playable actions.
- All `U+203B` (`1`), `[` (`192`), `{1+}` (`105`), `U+3000` (`81`), and `\n` (`8`) rows in `skill_action.description` currently belong to **non-playable (boss/enemy)** rows; `skill_data.description` has `52` `\n`, `2` `※`, and `1` `U+3000`.
- **Two important consequences:**
  1. Our corpus census should report **both** playable-only and full-table hazard counts so reviewers see why playable popups have 0 retry-bails on `10071810` while proving the scanner catches the real boss rows.
  2. Because playable CDB rows have zero `\n`, the **live-game popup trace** before Slice 1B is especially valuable to verify whether `Assembly-CSharp` / `PartsDialogUnitSkillDetail` injects `\n` or `U+3000` dynamically when building `_detailTextList`, and unit tests MUST exercise synthetic `CR`/`LF`/`U+3000`/`※`/`[`/`{1+}` fixtures.

### 5. Akari (Angel) `113701` Provides Two Extra Bonus Invariants Beyond `1137001`/`1137002`/`1137003`
Inspecting `113701` on `10071810` reveals:
- `1137001` (UB, `cast=0.0`) and `1137003` (`main_skill_2`, `cast=0.59`) both assemble to `敵単体に{0}の魔法ダメージ` — part of a **22-skill global collision group** (proving corpus-wide collision indexing is mandatory even during `--unit 113701` preview).
- `1137002` (`main_skill_1`, `cast=0.59`) has two independent `{0}` actions (`113700201` M.ATK, `113700202` M.CRIT) plus fixed `24％` (`113700203`).
- **Bonus 1 (RF interval):** `1137012` (`main_skill_evolution_1`) upgrades via `unit_skill_data_rf` (`min_lv=261, max_lv=-1`) to `1137212` with the same lookup string.
- **Bonus 2 (Repeated identical clause text):** `1137013` (`main_skill_evolution_2`, unlocked by Slice 0!) has **3 consecutive distinct actions (`113701302`, `113701303`, `113701304`) with identical `description = '敵単体に{0}の魔法ダメージ'`**, making it an ideal real-DB test for occurrence-ordinal capture allocation (`slot2 -> $1`, `slot3 -> $2`, `slot4 -> $3` — zero aliasing!).

### 6. CLI Architecture: No Stub `stage` Subcommand in Slice 1A
The master plan sketches `mimi skill inventory | preview | stage`. Rather than shipping a stub `stage` command in Slice 1A, register only `inventory`, `preview`, and `verify-refs` in Slice 1A; add `stage` in Slice 3 when export staging is built.

---

## Proposed Changes

```mermaid
flowchart TD
    DB["master_cdb_derived.db (RO immutable)"] --> PROV["mimi.skill.provenance<br/>20-slot/7-val + sidecar check"]
    META["master_cdb_derived.db.meta.json<br/>cdb_master_provenance.json"] --> PROV
    PROV --> INV["mimi.skill.inventory<br/>Playable evidence + RF intervals +<br/>numeric action_1..20 stream"]
    INV --> ASM["mimi.skill.assembly<br/>_detailTextList plate rule + U+3000/LF forms +<br/>capture map + global collision index"]
    ASM --> CEN["mimi.skill.census<br/>Playable & full-table hazard census"]
    ASM --> REC["mimi.skill.reconstruct<br/>12-ref + Akari (Angel) empirical verifier"]
    ASM --> STO["mimi.skill.storage<br/>Atomic JSON manifests (data/skill_effects/)"]
    CEN --> STO
    REC --> STO
    CLI["mimi.cli -> mimi skill<br/>inventory | preview | verify-refs"] --> PROV
```

### Read-Only Provenance Helper

#### [MODIFY] `src/mimi/extract/readonly.py`
Keep existing `load_kyouka_provenance()` unchanged (zero risk to existing snapshot tests) and add a companion helper `load_full_kyouka_provenance(db_path: Path) -> dict[str, Any]` that returns raw parsed `.meta.json` and full `cdb_master_provenance.json` (plus their file paths and any JSON parse error strings rather than silently swallowing them), so Slice 1A's provenance gate can strictly inspect `adapter_schema_version`, `adapter_contract_sha256`, `source_cdb_sha256`, `decoded_sqlite_sha256`, `derived_db_sha256`, `rsa_signature_status`, `aes_gcm_status`, `decryption_outcome`, and `resolved_tables`.

---

### Skill Package (`src/mimi/skill/`)

#### [NEW] `src/mimi/skill/__init__.py`
Package exports for Slice 1A public APIs (`SkillProvenanceError`, `validate_skill_derived_db`, `build_skill_inventory`, `build_skill_census`, `verify_reference_reconstructions`).

---

#### [NEW] `src/mimi/skill/provenance.py`
Strict read-only derived-DB schema & Kyouka provenance validation gate:

- **Required schema contract constants:**
  - `REQUIRED_SKILL_DATA_COLS`: `skill_id`, `name`, `description`, `skill_type`, `skill_cast_time`, `skill_area_width`, `action_1..20`, `depend_action_1..20`.
  - `REQUIRED_SKILL_ACTION_COLS`: `action_id`, `class_id`, `action_type`, `action_detail_1..3`, `action_value_1..7`, `target_assignment`, `target_area`, `target_range`, `target_type`, `target_number`, `target_count`, `description`, `level_up_disp`.
  - `REQUIRED_UNIT_SKILL_DATA_COLS`: `unit_id`, `union_burst`, `union_burst_evolution`, `sp_union_burst`, `main_skill_1..10`, `main_skill_evolution_1..2`, `main_skill_revolution_1`, `sp_skill_1..3`, `sp_skill_evolution_1`, `sp_skill_revolution_1`, `ex_skill_1`, `ex_skill_evolution_1`.
  - `REQUIRED_UNIT_SKILL_RF_COLS`: `id`, `skill_id`, `rf_skill_id`, `min_lv`, `max_lv`.
- **`SkillProvenanceError(DatabaseSafetyError)`**: Raised with an explicit, actionable rebuild message (naming missing columns, stale 5-slot/3-value signature if detected, or hash/sidecar mismatch and directing the user to rebuild via Kyouka `v1.0.124+`).
- **`SkillDbProvenance` dataclass** (serializable to JSON):
  - `derived_db_path`, `derived_db_sha256`, `truth_version`, `application_version`, `provider`, `adapter_schema_version`, `adapter_contract_sha256`, `source_cdb_sha256`, `decoded_sqlite_sha256`
  - `rsa_signature_status`, `aes_gcm_status`, `decryption_outcome` (preserved verbatim, e.g., `partial` when `skipped_by_config` + `authenticated`)
  - `table_column_counts`, `table_row_counts`, `twin_counts`, `unavailable_columns`, `unmapped_all_zero_counts`, `unmapped_other_columns`, `ref_master_ignored: bool`, `warnings: list[str]`
- **`validate_skill_derived_db(conn: sqlite3.Connection, db_path: Path, *, ref_master_db_path: Path | None = None) -> SkillDbProvenance`**:
  1. Verifies actual SQLite columns via `PRAGMA table_info` (never trusting sidecars alone). Any missing column from the 4 required sets raises `SkillProvenanceError` (explicitly flagging stale 5-slot/3-value DBs when `action_6` or `action_value_4` is absent).
  2. Computes `actual_sha = sha256_file(db_path)` and loads `cdb_master_provenance.json` + `.meta.json`.
  3. Fails closed if `cdb_master_provenance.json` is missing/corrupt, if `derived_db_sha256 != actual_sha`, if `.meta.json` exists with mismatched `sha256` or `adapter_contract_sha256` or `version != truth_version`, if `adapter_contract_sha256` is empty, if any of `skill_data`/`skill_action`/`unit_skill_data` has non-empty `unavailable_columns`, or if any `unmapped_column_census[*].other` is non-empty (newly populated unmapped column drift!).
  4. Checks `len(twin_tables) == 2` for the 4 skill tables (failing closed if `< 2` twin tables are recorded).
  5. Records `ref_master_ignored = (ref_master_db_path is not None)` with an informational warning if `ref_master_db_path` was configured so callers know `master.db` was deliberately excluded.

---

#### [NEW] `src/mimi/skill/assembly.py`
Pure, deterministic plugin-faithful popup assembly, normalization, and occurrence-to-capture allocation:

- **CR-preserving decoder:**
  ```python
  def decode_skill_action_text(raw: str | None) -> str:
      """Decode literal '\\n' into LF while strictly preserving '\\r' (CR)."""
      if not raw:
          return ""
      return raw.replace("\\n", "\n")
  ```
- **Verified `_detailTextList` plate rule (`SkillTextStorePatch.Prefix`):**
  ```python
  SKILL_EFFECT_HEADER_JP = "\u30b9\u30ad\u30eb\u52b9\u679c"

  def apply_skill_text_store_plate_rule(
      detail_text_list: Sequence[tuple[int, str]],
  ) -> list[dict[str, Any]]:
      """Exact Python port of PriconneTLFixup SkillTextStorePatch.Prefix."""
      ...
  ```
  Exposed directly so synthetic unit tests can verify header resets (`スキル効果` resets `counter = 1, groupFlag = 1`), `counter <= 2` plate retention, and `counter > 2` zero-delimiter `String.Concat` folding.
- **Dual-form lookup normalization (`SkillPopupPatch.Postfix` + `SkillTranslationPatch.Prefix`):**
  - `normalize_popup_lookup(raw_concat: str) -> NormalizedPopupLookup`:
    - `u3000_stripped = raw_concat.replace("\u3000", "")` (preserves `\r` and `\n`).
    - `initial_lookup_template = u3000_stripped`.
    - `retry_exclusion_reasons`: checks `"\u203b"` (`contains_u203b`) and `"["` (`contains_ascii_lbracket`).
    - `retry_excluded = bool(retry_exclusion_reasons)`.
    - `retry_lookup_template = None if retry_excluded else u3000_stripped.replace("\n", "")` (LF-only strip, CR preserved!).
    - `primary_lookup_template = initial_lookup_template if retry_excluded else retry_lookup_template`.
    - `has_lf_divergence = (retry_lookup_template is not None and retry_lookup_template != initial_lookup_template)`.
    - `hazards`: dict of detected chars/markers (`has_lf`, `has_cr`, `has_u3000`, `has_u203b`, `has_ascii_lbracket`, `has_fullwidth_brackets`, `has_angle_tag`, `has_equals`, `has_dollar`, `has_percent_ascii`, `has_percent_fw`, `has_non_digit_brace`).
- **Per-occurrence token & capture layout builder:**
  - Parses `{(\d+)}` in each visible occurrence's normalized text.
  - Allocates sequential global capture numbers `1..K` in source order keyed by `(occurrence_id, local_placeholder_key)`:
    - Repeat of the same `{k}` **within the same occurrence** -> `is_backref = True`, referencing that occurrence's allocated `capture_group`.
    - Same `{0}` across **different occurrences** -> always allocates a new `capture_group` (e.g., Akari `1137002` allocates `group 1` for `slot1:113700201:{0}` and `group 2` for `slot2:113700202:{0}`; Akari `1137013` allocates groups `1, 2, 3, 4` across slots `1..4`).
  - Records exact character spans `(start, end)` in `primary_lookup_template` for every visible occurrence and every token, plus `rich_tags` (via `extract_rich_tags`).
  - Computes `lookup_sha256` (SHA-256 of `primary_lookup_template`) and `capture_layout_signature` (e.g., `["new:0", "new:0", "backref:0"]` per occurrence) for global collision matching.

---

#### [NEW] `src/mimi/skill/inventory.py`
Playable unit skill-path traversal and strictly numeric `action_1..20` occurrence extraction:

- **Canonical `unit_skill_data` slot order** (explicit tuple — never `PRAGMA table_info` lexicographic order):
  - `("union_burst", "union_burst_evolution", "sp_union_burst", "main_skill_1", "main_skill_2", ..., "main_skill_10", "main_skill_evolution_1", "main_skill_evolution_2", "main_skill_revolution_1", "sp_skill_1", "sp_skill_2", "sp_skill_3", "sp_skill_evolution_1", "sp_skill_revolution_1", "ex_skill_1", "ex_skill_evolution_1")`.
- **Playable gating:** Calls `collect_playable_evidence(conn)` from `mimi.extract.relations` directly on the native RO connection (no `ref_master_conn`). Iterates `unit_data` ordered by `unit_id`, optionally attaching `unit_name_en` / `file_stem` when a glossary is provided.
- **RF traversal:** Loads `unit_skill_data_rf` (`id`, `skill_id`, `rf_skill_id`, `min_lv`, `max_lv` ordered by `id`). For each populated `(unit_id, slot_name, skill_id)`, emits the base owner path (`rf_chain = []`) and BFS-expands RF upgrades with per-path `visited_skills` cycle protection. Records explicit `rf_cycles` and `missing_skill_data` diagnostics.
- **Ordered action-occurrence stream (`extract_skill_occurrences`):**
  - Reads `skill_data` row by `skill_id`.
  - Loops `for slot_index in range(1, 21):` fetching `action_{slot_index}` and `depend_action_{slot_index}` by logical name.
  - Emits one `ActionOccurrenceRecord` per slot where `action_id > 0` or `depend_action_id > 0`:
    - `occurrence_id`: `f"{owner_path_id}:slot{slot_index}"`
    - `slot_index`: `1..20`
    - `action_id`: `int` (`0` if depend-only)
    - `depend_action_id`: `int` (`0` if none)
    - `depend_target_in_skill`: `bool | None` (flags cross-skill stale `depend_action` refs like `1007022`, `1051022`, `1053012`)
    - `visibility`: `"VISIBLE"` | `"HIDDEN_EMPTY_DESC"` | `"HIDDEN_DEPEND_ONLY"` | `"UNRESOLVED_MISSING_ACTION"`
    - `visibility_reason`: concise machine-readable reason
    - `raw_description`, `decoded_description`, `normalized_fragment`, `level_up_disp_raw` (kept strictly separate)
    - `action_params`: `{action_type, class_id, action_detail_1..3, action_value_1..7, target_assignment, target_area, target_range, target_type, target_number, target_count}`
    - `local_tokens`, `rich_tags`, `lookup_char_span`
- **Popup record (`SkillPopupRecord`):**
  - **Stable Identity:** `popup_id` (derived deterministically from `owner_path_id` + `display_variant`, where Slice 1A default variant is `"default"`).
  - **Content Hash (`content_sha256`):** Canonical JSON SHA-256 over `(skill_id, skill_cast_time, skill_area_width, skill_type, ordered occurrence tuples of (slot_index, action_id, depend_action_id, raw_description, level_up_disp_raw, action_params))` so numeric balance patches automatically invalidate downstream translations in Slices 1B–3.
  - **Lookup & Assembly Fields:** `initial_lookup_template`, `retry_lookup_template`, `primary_lookup_template`, `retry_excluded`, `retry_exclusion_reasons`, `has_lf_divergence`, `lookup_sha256`, `captures`, `assembly_status` (`"READY_FOR_1B"` | `"EMPTY_NO_VISIBLE_ACTIONS"` | `"HELD"`), `hold_reasons`.
- **Global Collision Index (ALWAYS computed across ALL playable popups, even when CLI filters `--unit` for display):**
  - Groups all non-empty popups by `lookup_sha256`.
  - Populates per-popup `collision_group`: `{group_size, unique_skill_ids, unique_unit_ids, capture_layouts_consistent, cast_times_distinct, is_shared}`.
  - Emits top-level `collision_groups` summary keyed by `lookup_sha256` (sorted deterministically by `(-group_size, lookup_sha256)`).
- **Diagnostics object:** `missing_skill_data_ids`, `missing_skill_action_ids`, `rf_cycles`, `duplicate_action_slot_skills`, `gap_action_slot_skills`, `depend_only_slots`, `external_depend_refs`, `multi_owner_skill_ids`, `held_popups`.

---

#### [NEW] `src/mimi/skill/census.py`
Deterministic corpus census generator (`build_skill_census(conn, inventory) -> dict[str, Any]` + Markdown renderer):

- **Playable corpus metrics:** playable unit count, owner-path count (direct vs RF), unique playable `skill_id`s, slot-usage distribution, `unit_skill_data_rf` `min_lv`/`max_lv`/chain/cycle distributions, max action-slot distribution (`1..20` and `>5` count), gap/duplicate counts, `depend_action` anomaly counts, `level_up_disp` non-empty count, static (0-placeholder) action count broken down by `action_1..5` vs `action_6..20` (F-01 visibility metric!), placeholder index distribution (`{0}` vs `{1+}`), same-action vs cross-action repeat counts, character/retry-bail hazard counts with bounded sample IDs, and global collision counts (total unique lookups, shared lookups, cast-time-divergent collision groups).
- **Full-table metrics (playable + non-playable):** character/retry-bail/placeholder hazards across all rows of `skill_action.description`, `skill_action.level_up_disp`, and `skill_data.description`, proving the scanner catches boss-only `[` / `※` / `U+3000` / `\n` / `{1+}` patterns.

---

#### [NEW] `src/mimi/skill/reconstruct.py`
Empirical reconstruction verifier against the 12 confirmed post-revamp rules + Akari (Angel) pilot cases:

- **Pinned 12-rule fixture manifest (`CONFIRMED_12_REFERENCES`):**
  Explicitly lists `(unit_id, unit_label, slot_name, skill_id, rel_path, line_no, notes)` for all 12 rules across `KururuX.txt` (documenting `main_skill_1=1419002` -> `##S2## L17` and `main_skill_2=1419003` -> `##S1## L12`), `DaringTact.txt`, `AlmondEye.txt`, and `GoldenShip.txt`.
- **Rule parsing:** Parses each reference line using `mimi.xuat.codec` (`parse_xuat_line` / regex extraction) strictly read-only from `priconne_tl_root`.
- **Non-circular reconstruction check per reference:**
  1. Looks up the assembled `SkillPopupRecord` from the live corpus-wide inventory (zero custom special-casing of the assembler!).
  2. Builds two unequal concrete sample strings (`set_a` using `1001, 1002, ...` and `set_b` using `2001, 2002, ...`) for scaling `{0}` occurrences, while substituting the verified DB constant for non-scaling `{0}` occurrences (`level_up_disp == ''` AND `(action_type == 16 and v2 == 0 -> v1)` OR `(action_type == 10 and v3 == 0 -> v2)`), recording every constant substitution explicitly as an auditable observation.
  3. Runs `re.fullmatch(ref_pattern, sample_a)` AND `re.fullmatch(ref_pattern, sample_b)`.
  4. Maps every reference capture group `1..G` back to its exact source `(occurrence_id, slot_index, action_id, source_kind)` (`"placeholder:{0}"` vs `"db_literal:99"`) and verifies scaling captures track `set_a` -> `set_b` independently with zero aliasing!
  5. Records reference observations (`ref_pattern`, `ref_capture_count`, `db_placeholder_count`, `const_folded_occurrences`, `literal_captured_occurrences`, `skill_cast_time`, `ref_has_cast_header`, `ref_double_break_count`).
- **Akari (Angel) `113701` verification checks:**
  - `1137001` (UB, `cast=0.0`) & `1137003` (`main_skill_2`, `cast=0.59`): verify identical `lookup_sha256`, shared global collision group membership, and distinct `skill_cast_time` flagged (`cast_times_distinct == [0.0, 0.59, ...]`).
  - `1137002` (`main_skill_1`, `cast=0.59`): verify 3 visible occurrences (`113700201`, `113700202`, `113700203`), 2 distinct non-aliased capture groups (`group 1 -> slot1`, `group 2 -> slot2`), and fixed literal `24％` in `slot3` with 0 captures.
  - `1137012` -> RF `1137212`: verify RF interval `(min_lv=261, max_lv=-1)` preserved on a distinct `popup_id`.
  - `1137013` (`main_skill_evolution_2`): verify 4 visible occurrences with 3 consecutive identical-text actions (`113701302..113701304`) mapped to 3 distinct capture groups (`2, 3, 4`) with unique `occurrence_id`s.

---

#### [NEW] `src/mimi/skill/storage.py`
Atomic private JSON manifest I/O under `cfg.workspace_db_path.parent / "skill_effects"` (default `data/skill_effects/`, gitignored, never under `PriconneRe-TL/Text/`):
- `MANIFEST_SCHEMA_VERSION = 1`
- `COMPILER_STAGE_REVISION = "slice1a-v1"`
- Atomic write helper (temp file in target directory -> `flush` + `os.fsync` -> `os.replace`) for:
  - `provenance.json`
  - `inventory.json`
  - `census.json`
  - `ref_reconstruction.json`
- Human-readable Markdown summary writer (`reports/skill_census.md` — aggregate statistics and non-secret diagnostics only).

---

### CLI Wiring

#### [NEW] `src/mimi/skill/cli.py`
Registers and executes the `mimi skill` subcommand group:
- `mimi skill inventory [--unit <csv>] [--copy-snapshot] [--out-dir <path>]`
  - Validates derived DB & provenance, builds full corpus-wide inventory + census, writes private manifests atomically, returns summary JSON (with filtered unit previews if `--unit` is passed, while preserving corpus-wide collision stats).
- `mimi skill preview --unit <id> [--skill-id <id>] [--copy-snapshot]`
  - Builds corpus-wide inventory (read-only, no DB writes) and emits a detailed trace for the selected unit/skill: ordered slots `1..20`, visibility status/reasons, `depend_action` links, `level_up_disp`, initial vs retry lookup forms, capture allocation table, RF intervals, and global collision siblings.
- `mimi skill verify-refs [--copy-snapshot] [--out-dir <path>]`
  - Runs the 12-reference + Akari (Angel) reconstruction verifier, writes `ref_reconstruction.json`, and returns exit code `0` iff 12/12 + all Akari invariants pass (exit `5` on verification mismatch, `3` on DB/provenance error).

#### [MODIFY] `src/mimi/cli.py`
- Call `register_skill(sub)` inside `build_parser()`.
- Dispatch `cmd == "skill"` in `main()` **before** `WorkspaceStore(cfg.workspace_db_path)` is opened (right next to `validate-glossary` and `dispatch`/`collect`), enforcing `assert_workspace_not_aliasing_sources()` so `mimi skill` is 100% DB-write-free on `data/mimi.db` and never blocked by `v2`/`v3` workspace snapshot profile locks.
- Handle `SkillProvenanceError` cleanly (subclasses `DatabaseSafetyError` -> exit code `3`).

---

## Verification Plan

### Automated Tests (`tests/test_m_skill_01_slice1a.py`)

Create a comprehensive synthetic + fixture-backed pytest suite (zero dependency on live `D:\Kyouka-Asset-Explorer-Beta` or `C:\[Gacha]\PriconneRe-TL` so CI runs offline anywhere):

1. **Provenance & Stale-DB Gate Tests:**
   - Reject stale 5-slot / 3-value derived DB (`action_6..20` or `action_value_4..7` missing) with actionable rebuild message (`SkillProvenanceError`, CLI exit `3`).
   - Reject missing `cdb_master_provenance.json`, mismatched `derived_db_sha256`, mismatched `.meta.json` `sha256` or `adapter_contract_sha256`, non-empty `unavailable_columns`, non-empty `unmapped_column_census[*].other` drift, and `< 2` twin tables.
   - Verify `decryption_outcome: "partial"` (`rsa_signature_status: "skipped_by_config"`, `aes_gcm_status: "authenticated"`) passes and is preserved verbatim.
   - Verify active `-wal`/`-shm`/`-journal` sidecars are refused (unless `--copy-snapshot` with 0-byte WAL).
   - Verify `ref_master_db_path` (`master.db`) is ignored even when configured, and never leaks skills/actions into the skill inventory.
2. **Ordered Extraction & Ownership Tests:**
   - Reordered physical SQLite columns (e.g., `CREATE TABLE skill_data (skill_id, action_10, action_2, action_1, ...)`) still extract in strict numeric `1..20` order (`slot 2` strictly before `slot 10`).
   - Duplicate `action_id` in two slots of the same skill preserves both occurrences with distinct `occurrence_id`s and distinct capture groups.
   - Sparse gaps (`action_1 > 0, action_2 = 0, action_3 > 0`) preserve exact `slot_index` `1` and `3` and log `gap_action_slot_skills`.
   - `depend_action_1..20` never emit visible clauses — including depend-only slots (`action_i == 0, depend_action_i > 0`) and external `depend_action` pointing to an action with non-empty description outside `action_1..20`.
   - `level_up_disp` is stored separately and never enters assembled popup lookup strings.
   - Missing `skill_action` row marks occurrence `UNRESOLVED_MISSING_ACTION` and puts popup in `HELD`.
   - `unit_skill_data_rf` preserves `min_lv`/`max_lv`, handles multi-interval and chained RF upgrades, and breaks RF cycles cleanly without infinite loops (recording cycle in diagnostics).
   - `content_sha256` changes when `skill_cast_time` or `action_value_4` changes even when JP text is unchanged; `popup_id` stays stable.
3. **Assembly, Normalization & Capture Allocation Tests:**
   - `apply_skill_text_store_plate_rule` tests `スキル効果` reset (`counter=1, groupFlag=1`), `counter <= 2` kept, `counter > 2` zero-delimiter `String.Concat`.
   - `U+3000` stripped, `\r` (CR) preserved in BOTH `initial_lookup_template` and `retry_lookup_template`, `\n` (LF) preserved in `initial_lookup_template` and stripped in `retry_lookup_template`.
   - Retry-bail exclusions: `U+203B` (`※`) and ASCII `[` set `retry_excluded = True` and `retry_lookup_template = None`; embedded LF + retry-bail places popup in `HELD`; fullwidth `【】` does NOT trigger retry-bail.
   - Akari-style cross-action `{0}` + `{0}` allocates capture groups `1` and `2` independently; same-action repeated `{0}...{0}` uses backreference to group `1`; 3 identical-text actions allocate groups `1, 2, 3`.
   - Global collision index sees all playable popups even when `mimi skill preview --unit <id>` or `mimi skill inventory --unit <id>` filters console output.
4. **CLI & Non-Regression Tests:**
   - `mimi skill inventory --json`, `mimi skill preview --unit ... --json`, `mimi skill verify-refs --json` execute with zero creation/mutation of `data/mimi.db` and work regardless of `glossary_profile` (`v2` or `v3-safe-external-1`).
   - Full existing test suite (`291` tests) + `ruff` remains green.

**Exact Automated Verification Commands:**
```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTEST_ADDOPTS = "-p no:cacheprovider"
py -3.12 -m ruff check --no-cache src tests
py -3.12 -m pytest -q
```

### Live Read-Only Empirical Verification (Against Rebuilt Kyouka `v1.0.124` DB)
Run against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` and `C:\[Gacha]\PriconneRe-TL` (strictly read-only):
```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
py -3.12 -m mimi --json skill inventory
py -3.12 -m mimi --json skill preview --unit 113701
py -3.12 -m mimi --json skill verify-refs
```
**Required Empirical Exit Evidence:**
- `skill inventory` succeeds against `master_cdb_derived.db` (`19d7c6d4...`), writes `data/skill_effects/{provenance,inventory,census}.json` + `reports/skill_census.md`, leaves `data/mimi.db` byte-unchanged, and confirms `0` missing `skill_data`/`skill_action` rows and `0` RF cycles.
- `skill verify-refs` exits `0` with **12/12 PASS** across `KururuX`, `DaringTact`, `AlmondEye`, `GoldenShip` (on two unequal scaling value sets) AND all Akari (Angel) `1137001`/`1137002`/`1137003`/`1137012`/`1137212`/`1137013` invariants passing.
- Negative check: pointing `--derived-db` at the old 5-slot backup (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db.bak`) exits `3` with an actionable stale-DB rebuild message.

### Manual Verification (Pre-Slice-1B Live-Game Trace Gate)
Before opening Slice 1B coding (`.NET` compiler), capture at least one live PC-client popup trace (with `PriconneTLFixup.dll` `1.7.0.0` + `PriconneSkillTLFixup.dll` `1.3.0.0` + XUAT `5.6.1.0`) across the 4 confirmed units and Akari (Angel) `113701`, logging:
1. Raw `_detailTextList` plate strings before `SkillTextStorePatch.Prefix` (confirming whether Unity injects `\n` or `U+3000` between action descriptions).
2. Post-`SkillPopupPatch.Postfix` text passed into XUAT `TranslateOrQueueWebJobImmediate`.
3. Whether `SkillTranslationPatch.Prefix` fires an LF-stripped retry and how Harmony re-entry behaves on both the initial and retried lookup strings.
4. Record the trace + game/plugin versions in `D:\A\Mimi\Reports\` as the final gate to unlock Slice 1B.
