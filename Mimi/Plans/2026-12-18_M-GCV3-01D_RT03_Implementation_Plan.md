# M-GCV3-01D (RT-03) Implementation Plan — Extraction Graph, Lexical Override Applicability & Naming Candidate Reporting

Date: 2026-12-18
From: Smart Agent (Plan Mode)
To: Mimi Lead Project AI / Owner
Topic: M-GCV3-01D (RT-03) Implementation Plan — Revision 2 (Read-Only Plan Artifact)
Reply-to: f53d705c6f226801bdb75c4e6d314a78b2165586
Baseline: ImaterialC/Leave-it-to-Mimi main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb


## Goal Description

Implement **M-GCV3-01D (RT-03)** for `ImaterialC/Leave-it-to-Mimi` on top of the locked M-GCV3-01C baseline (`origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`) and pinned upstream contract (`ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`, `docs/glossary/CONTRACT.md` revision 1, `docs/glossary/glossary.json` schema 3, SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`).

RT-03 lifts **only** the extraction boundary for the explicit `v3-safe-external-1` profile (`mimi extract`, `extract_derived_db`, and `build_relation_graph`) while keeping all M-GCV3-02 downstream paths (`index-tl`, `seed`, `sync-edits`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`, and direct `run_full_pipeline` / `run_finish_pipeline`) strictly fail-closed.

Specifically, RT-03 delivers:
1. **Explicit `v3-safe-external-1` extraction graph integration** in `relations.py`, `extractor.py`, and `cli.py`, preserving exact graph-based playability (`collect_playable_evidence`), existing `#`-free ASCII-folded unit stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`), and strict separation between `v2` and `v3-safe-external-1` (no auto-switching, no fallback, no stale cache, no `glossary_terms` clearing, no `voice_summary` or speaker projection).
2. **Independent lexical resolution and lexical override applicability** for `unit_profile.unit_name` and `unit_background.unit_name`: unit ownership alone never authorizes `unit_overrides` or `non_playable_units` substitution; positive lexical evidence is required, and withheld overrides fall back to independent lexical resolution with explicit diagnostics.
3. **Deterministic naming candidate, discrepancy, and shared-key exposure reporting** (in-memory on `ExtractResult`, persisted in existing `entries.context_json` and `snapshots.provenance_json` with zero SQLite schema version changes, and emitted as deterministic JSON + Markdown reports under `reports_dir`) without auto-inserting `REVIEWED`/`APPROVED` translations or propagating candidates across shared keys.

### Verified Baseline & Read-Only MasterDB Grounding

- **Repository state**: Local `D:\Leave-it-to-Mimi` is currently on `feat/m-gcv3-01c-profile-readonly@566cf5ed8fad89ae048618a98953211ed9888858`, which is tree-identical to `origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` (squash-merged PR #8). Implementation will branch cleanly from `origin/main@8fddf2de` after `git fetch`.
- **Read-only MasterDB probe** (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, opened via `open_readonly_sqlite` with `mode=ro&immutable=1` + `PRAGMA query_only = ON`, against pinned `03b6abce` glossary):
  - `unit_data.unit_name`: `465` kept (`447` resolved: `378/378` graph-playable + `69` non-playable; `18` unresolved non-playable).
  - `unit_profile.unit_name`: `362` kept (`362/362` lexically resolved; `5` differ in raw JP from `unit_data`: 3 hiragana `ぺコリーヌ` alias rows `111801`/`121001`/`180401`, non-playable `427101` `ドクロ親父` vs `ドクロ親父（サマー）`, and orphan `928801` `レイ（アストラル）` with no `unit_data` row).
  - `unit_background.unit_name`: `356` kept (`304/356` resolved and agreeing with `unit_data`; `52/356` real-world full names such as `春咲 ひより`, `姫宮 真歩`, `氷川 鏡華` that remain lexically unresolved and require separate review).
  - Deterministic candidates total: `447 + 362 + 304 = 1,113` across `382` unique `key_collapsed_sha` keys (`0` candidate EN conflicts); `363` keys are shared with `6,468` non-name active field occurrences (`event_navi_comment.character_name`: `5,946`, `emblem_data.emblem_name`: `356`, `seven_navi_comment.character_name`: `85`, `caravan_navi_comment.character_name`: `47`, `unit_enemy_data.unit_name`: `31`, `dear_story_detail.sub_title`: `1`, `story_detail.sub_title`: `1`, `story_detail.title`: `1`).

---

## User Review Required

> [!IMPORTANT]
> **Hard Boundary & Non-Mutation Guarantees (Locked Revision 2)**
> 1. **Zero SQLite schema changes**: `SCHEMA_VERSION` remains `"2"`; `src/mimi/db/schema.sql` and `src/mimi/db/store.py` are **not modified**. All RT-03 metadata uses existing `snapshots.provenance_json` and `entries.context_json` columns.
> 2. **Zero modifications to M-GCV3-01A / 01B / 01C isolated modules**: `glossary_v3.py`, `glossary_v3_display.py`, and `glossary_v3_coverage.py` stay untouched; RT-03 candidate/applicability/reporting logic lives in a dedicated new module `src/mimi/extract/glossary_v3_candidates.py`.
> 3. **No `glossary_terms` mutation on v3 `extract`**: Under `v3-safe-external-1`, `extract` loads a fresh validated `GlossarySnapshot` via `load_glossary_v3` before opening `WorkspaceStore`, never invokes `load_and_sync_glossary`, and never deletes or overwrites `glossary_terms`.
> 4. **No auto-translations, no shared-key propagation, no voice projection**: Under `v3-safe-external-1`, `extract_derived_db` never inserts rows into `translations` or `translation_history`, never copies candidate ENs to shared keys, and never writes `voice_summary` or speaker/voice hints into `entries.context_json`.
> 5. **Remaining 13 downstream commands stay held for `v3-safe-external-1`**: Only `extract` joins `validate-glossary`, `status`, and `undo`. All M-GCV3-02 commands (`index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`) and `run_full_pipeline` / `run_finish_pipeline` still fail closed (`GlossaryProfileError`, exit code `4`, before `WorkspaceStore` creation).
> 6. **Deterministic name reservation metadata**: Each deterministic name entry (`unit_data.unit_name`, `unit_profile.unit_name`, `unit_background.unit_name`) records `context_json["glossary_v3_name"]` with `deterministic_name_field: true` and `reserved_from_llm_workpack: bool(resolved)`. Unresolved rows (such as the 52 real-world `unit_background.unit_name` rows) set `reserved_from_llm_workpack: false` and `requires_manual_review: true` so future M-GCV3-02 workpack splitting does not silently drop them as deterministic.

> [!NOTE]
> **Existing RT-02 test updates required**: `tests/test_glossary_profile_and_readonly.py` currently asserts `extract` returns exit code `4` under `v3-safe-external-1` in two places (lines 770 and 814). Those two assertions will be updated to reflect the RT-03 boundary lift (retaining all 13 remaining held commands and adding pre-workspace fail-closed checks for `v3-safe-external-1` `extract` with missing, malformed, and v2-schema glossary files).

> [!CAUTION]
> **Explicit Repo-Scoped Git Boundaries for Execution**
> - **`ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`)**: Create a dedicated local feature branch from `origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`, implement the approved plan, leave all source/test changes **uncommitted** (no `git commit`, `git push`, PR creation, or merge), and return exact changed file paths, SHA-256 digests, and the **Remaining Tests** handoff for Chores Agent.
> - **`ImaterialC/A` (`D:\A`)**: Authorized to publish the revised plan and execution report if clean (without disturbing unrelated local untracked files); otherwise return the report Markdown verbatim in chat.

---

## Architecture Overview

```mermaid
flowchart TD
    CLI["cli.py: mimi extract"] --> Prof{"glossary_profile"}
    Prof -->|"unknown / non-str"| ErrProf["GlossaryProfileError (exit 4, no DB)"]
    Prof -->|"v2"| LoadV2["load_glossary_bundle (fail-closed before DB)"]
    Prof -->|"v3-safe-external-1"| LoadV3["load_glossary_v3 (fresh snapshot before DB)"]

    LoadV2 --> OpenV2["WorkspaceStore -> load_and_sync_glossary"]
    OpenV2 --> ExtV2["extract_derived_db (v2 path unchanged)"]

    LoadV3 --> OpenV3["WorkspaceStore (glossary_terms untouched)"]
    OpenV3 --> ExtV3["extract_derived_db (v3-safe-external-1 path)"]

    ExtV3 --> Graph["relations.build_relation_graph(src_conn, snapshot)"]
    Graph --> Play["collect_playable_evidence + GlossaryV3DisplayComposer"]
    Play --> Rows["Extract rows (no voice_summary in context_json)"]
    Rows --> Cand["glossary_v3_candidates.analyze_v3_naming_candidates"]

    Cand --> Auth["unit_data.unit_name: authoritative resolve_unit"]
    Cand --> Sec["unit_profile / unit_background.unit_name: independent lexical + lexical override applicability"]
    Cand --> Disc["Discrepancy check: cross-field + existing translations + unscoped corpus + same-key conflicts"]
    Cand --> Shared["Shared-key exposure: active key_collapsed_sha grouping (shared != conflict)"]

    Auth & Sec & Disc & Shared --> Meta["Attach context_json.glossary_v3_name + provenance_json.glossary & naming_candidates"]
    Meta --> Commit["Atomic SQLite transaction (units, entries, delta STALE/REMOVED; zero auto translations)"]
    Commit --> Rep["Write v3_naming_candidates.json & .md (if reports_dir set)"]
```

---

## Proposed Changes

### Unchanged Files (Verified No Modification Needed)

- `src/mimi/extract/glossary_v3.py` (01A isolated strict loader)
- `src/mimi/extract/glossary_v3_display.py` (01B isolated display composer)
- `src/mimi/extract/glossary_v3_coverage.py` (01C read-only MasterDB coverage validator)
- `src/mimi/db/schema.sql` & `src/mimi/db/store.py` (`SCHEMA_VERSION = "2"` unchanged)
- `config/extraction_schema.json` (already extracts `unit_data.unit_name`, `unit_profile.unit_name`, `unit_background.unit_name`, and all shared-key tables)
- `src/mimi/runner/pipeline.py` (`run_full_pipeline` and `run_finish_pipeline` remain guarded by `require_v2_runtime_profile`)

---

### Component 1: Profile Guardrail Messaging

#### [MODIFY] [glossary_sync.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/glossary_sync.py))

Keep `load_glossary_bundle` and `load_and_sync_glossary` strictly v2-only (fail-closed before any `DELETE FROM glossary_terms`). Update `require_v2_runtime_profile` docstring and diagnostic message so it accurately describes the RT-03 boundary (only `validate-glossary` and `extract` are enabled for `v3-safe-external-1`; downstream M-GCV3-02 paths remain held):

```python
def require_v2_runtime_profile(profile: Any, *, operation: str) -> str:
    """Validate profile and enforce the hold blocking v3 downstream operations."""
    validated = validate_glossary_profile(profile)
    if validated != GLOSSARY_PROFILE_V2:
        raise GlossaryProfileError(
            f"Glossary profile {validated!r} is not enabled for {operation!r}; "
            "only read-only 'validate-glossary' and 'extract' (plus profile-checked 'status' "
            "and glossary-independent 'undo') are currently supported for v3-safe-external-1 "
            "(downstream indexing/seeding/workpack/approval/export/audit paths remain held pending M-GCV3-02)"
        )
    return validated
```

---

### Component 2: Extraction Relation Graph Integration

#### [MODIFY] [relations.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/relations.py))

Extend `UnitRecord` and `build_relation_graph` to accept `GlossaryBundle | GlossarySnapshot` explicitly while keeping v2 behavior identical:

1. Import `GlossarySnapshot` from `.glossary_v3` and `DisplayResolution`, `GlossaryV3DisplayComposer`, `split_display_name_jp` from `.glossary_v3_display`.
2. Add optional field `display_resolution: DisplayResolution | None = None` to `UnitRecord` (default `None`, so all v2 callers and tests remain compatible).
3. In `build_relation_graph(conn, glossary, *, ref_master_conn=None)`:
   - Validate `glossary` type explicitly:
     ```python
     if isinstance(glossary, GlossarySnapshot):
         composer: GlossaryV3DisplayComposer | None = GlossaryV3DisplayComposer(glossary)
     elif isinstance(glossary, GlossaryBundle):
         composer = None
     else:
         raise TypeError(
             f"glossary must be GlossaryBundle or GlossarySnapshot, got {type(glossary).__name__}"
         )
     ```
   - Keep `evidence = collect_playable_evidence(conn)` identical across both profiles (no `uid < 200000` gating).
   - Inside the `unit_data` loop:
     - When `composer is not None` (`v3-safe-external-1`):
       ```python
       base_jp, variant_jp, _has_parens = split_display_name_jp(raw_jp)
       resolution = composer.resolve_unit(raw_jp, unit_id=uid)
       en_name = resolution.display_en or ""
       raw_stem = resolution.file_stem or f"Unit_{uid}"
       ```
       - Guarantees unresolved units keep `unit_name_en == ""` (never `"Unit_<id>"` and never guessed `f"{base_en} ({uid})"`).
       - Preserves `#`-free ASCII-folded routing stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`), passed through existing `sanitize_filename` + casefolded `used_stems` collision guard.
       - Attaches `display_resolution=resolution` to `UnitRecord`.
     - When `composer is None` (`v2`): execute existing `split_unit_variant_jp` + `glossary.resolve_unit_name` path unchanged with `display_resolution=None`.
   - Steps 2–5 (enemy unit IDs, skill ownership, cycle-safe RF propagation, action ownership, story ownership) remain unchanged.

---

### Component 3: Independent Lexical Override Applicability & Naming Candidate / Discrepancy / Shared-Key Engine

#### [NEW] [glossary_v3_candidates.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/glossary_v3_candidates.py))

Create a self-contained, stdlib-only module operating strictly over a validated immutable `GlossarySnapshot`, `RelationGraph`, and the active extracted rows from `extract_derived_db`.

#### 3.1 Constants & Public Types

```python
DETERMINISTIC_UNIT_NAME_FIELDS: frozenset[tuple[str, str]] = frozenset(
    {
        ("unit_data", "unit_name"),
        ("unit_profile", "unit_name"),
        ("unit_background", "unit_name"),
    }
)

OverrideApplicability = Literal[
    "not_applicable",
    "authoritative_unit_override",
    "authoritative_non_playable_unit",
    "applied_lexical_match",
    "applied_surface_match",
    "applied_npc_surface_match",
    "not_needed_lexical_agrees",
    "withheld_no_lexical_evidence",
    "withheld_missing_variant_evidence",
    "withheld_variant_mismatch",
    "withheld_surface_mismatch",
    "withheld_no_unit_surface_evidence",
]

ExposureClass = Literal[
    "UNIQUE",
    "NAME_FIELDS_ONLY_SHARED",
    "SHARED_EXPOSED",
    "CONFLICT",
    "UNRESOLVED",
]
```

#### 3.2 Independent Lexical Resolution & Override Applicability (`resolve_secondary_unit_field_display`)

```python
@dataclass(frozen=True, slots=True)
class SecondaryFieldResolution:
    resolution: DisplayResolution
    lexical_resolution: DisplayResolution
    override_kind: Literal["unit_override", "non_playable_unit"] | None
    override_applicability: OverrideApplicability
    override_display_en: str | None = None
```

Exact decision algorithm for `unit_profile.unit_name` and `unit_background.unit_name`:
1. Always compute `lexical = resolve_lexical_display(snapshot, field_jp)` first (never consults `unit_overrides` or `non_playable_units`).
2. Split `field_jp` via `split_display_name_jp(field_jp)` -> `(field_base_jp, field_var_jp, field_has_parens)` and normalize both parts via `normalize_display_key`.
3. Helper `_matches_canonical_entry(snapshot, matched_ids, target_entry_id) -> bool`: returns `True` iff any `eid in matched_ids` has `eid == target_entry_id` or `snapshot.entries_by_id[eid].get("entity_id") == target_entry_id` (handles active aliases cleanly).
4. Look up override/NPC record by `lookup_uid` (`raw_unit_id` first, else suffix-resolved `owner_unit_id`):
   - **If `unit_overrides[str(lookup_uid)]` exists (`ov`)**:
     - `ov_entry_id = int(ov["entry_id"])`
     - `base_matched = _matches_canonical_entry(snapshot, lexical.matched_base_entry_ids, ov_entry_id)`
     - **Branch A (`"variant_entry_id" in ov`)**:
       - If not `base_matched`: withhold (`"withheld_no_lexical_evidence"`), return `lexical`.
       - If not `field_has_parens`: withhold (`"withheld_missing_variant_evidence"`), return `lexical`.
       - `var_matched = _matches_canonical_entry(snapshot, lexical.matched_variant_entry_ids, int(ov["variant_entry_id"]))`
       - If not `var_matched`: withhold (`"withheld_variant_mismatch"`), return `lexical`.
       - Else: **apply** (`"applied_lexical_match"`), return override `DisplayResolution` (`file_stem=None`, `source="unit_override"`, `display_en=str(ov["display_en"])`, `base_en=str(ov["base_en"]) if "base_en" in ov else None`, `variant_en=str(ov["variant_en"]) if "variant_en" in ov else None`, `matched_base_entry_ids=lexical.matched_base_entry_ids`, `matched_variant_entry_ids=lexical.matched_variant_entry_ids`, `display_ref_entry_id=ov_entry_id`, `display_ref_variant_entry_id=int(ov["variant_entry_id"])`). **Never invent missing optional `base_en`/`variant_en` components** (matching 01B `glossary_v3_display.py`).
     - **Branch B (`"variant_entry_id" not in ov` — custom display override without cataloged variant)**:
       - If `unit_data_name_jp` is present and non-empty:
         - Parse `ud_base, ud_var, ud_has_parens = split_display_name_jp(unit_data_name_jp)` and normalize.
         - Require lexical base agreement: `base_ok = base_matched or (norm_field_base == norm_ud_base)`.
         - If not `base_ok`: withhold (`"withheld_no_lexical_evidence"`), return `lexical`.
         - If `ud_has_parens`:
           - If not `field_has_parens`: withhold (`"withheld_missing_variant_evidence"`), return `lexical`.
           - If `norm_field_var != norm_ud_var`: withhold (`"withheld_variant_mismatch"`), return `lexical`.
           - Else: **apply** (`"applied_surface_match"`), return override `DisplayResolution` preserving `base_en=None` / `variant_en=None` whenever omitted from `ov`.
         - Else (bare `unit_data`):
           - If `field_has_parens`: withhold (`"withheld_variant_mismatch"`), return `lexical`.
           - Else: **apply** (`"applied_surface_match"`), return override `DisplayResolution` preserving `base_en=None` / `variant_en=None` whenever omitted from `ov`.
       - Else (`unit_data_name_jp` is absent):
         - If `lexical.resolved` and `lexical.display_en == ov["display_en"]` and `base_matched`: return `lexical` (`"not_needed_lexical_agrees"`).
         - Else: withhold (`"withheld_no_unit_surface_evidence"`), return `lexical`.
   - **Else if `non_playable_units[str(lookup_uid)]` exists (`npc`)**:
     - `npc_entry_id = int(npc["entry_id"]) if "entry_id" in npc else None`
     - `base_matched = _matches_canonical_entry(snapshot, lexical.matched_base_entry_ids, npc_entry_id)` if `npc_entry_id is not None` else `False`
     - Check exact normalized surface match with `unit_data_name_jp` (when present):
       - `surface_matches_ud = (unit_data_name_jp is not None and (base_matched or norm_field_base == norm_ud_base) and field_has_parens == ud_has_parens and norm_field_var == norm_ud_var)`
     - If `surface_matches_ud`: **apply** (`"applied_npc_surface_match"`), return NPC `DisplayResolution` (`file_stem=None`, `source="non_playable_unit"`, `display_en=npc["display_en"]`, `display_ref_entry_id=npc_entry_id`, `matched_base_entry_ids=lexical.matched_base_entry_ids`).
     - Else if `lexical.resolved` and `lexical.display_en == npc["display_en"]`: keep pure `lexical` (`"not_needed_lexical_agrees"` — e.g. `427101` `unit_profile` `ドクロ親父` -> `"Skull Father"`).
     - Else: withhold (`"withheld_no_lexical_evidence"` if (npc_entry_id is not None and not base_matched) else `"withheld_surface_mismatch"`), return `lexical`.
   - **Else**: return `lexical` with `override_kind=None`, `override_applicability="not_applicable"`.

#### 3.3 Candidate, Discrepancy & Shared-Key Exposure Analysis (`analyze_v3_naming_candidates`)

Inputs:
- `snapshot: GlossarySnapshot`
- `glossary_path: Path | None`
- `graph: RelationGraph`
- `extracted_rows: Sequence[Mapping[str, Any]]` (each row includes `raw_unit_id` for unit-name tables)
- `existing_translations: Mapping[str, Mapping[str, Any]]` (read-only snapshot of `translations` table: `entry_id -> {source_sha256, en_text, status, origin}`)
- `existing_corpus_by_ksha: Mapping[str, Sequence[Mapping[str, Any]]]` (read-only snapshot of unscoped `tl_corpus_entries`: `form_trim_collapsed_sha -> [{rel_path, line_no, en_value}]`)
- `source_db_meta: Mapping[str, Any]`

Deterministic evaluation steps:
1. **Per-entry name resolution**:
   - For `unit_data.unit_name`: use `graph.units[raw_uid].display_resolution` (or `composer.resolve_unit(decoded_jp, unit_id=raw_uid)` fallback). `override_applicability` is `"authoritative_unit_override"`, `"authoritative_non_playable_unit"`, or `"not_applicable"`.
   - For `unit_profile.unit_name` and `unit_background.unit_name`: resolve `owner_unit_id, owner_relation = graph.resolve_unit_id(raw_uid, playable_only=False)`, obtain `unit_data_record = graph.units.get(owner_unit_id)`, and call `resolve_secondary_unit_field_display(...)`.
2. **Cross-field discrepancy detection** (never mutates or propagates):
   - `unresolved_playable_unit_data` / `unresolved_non_playable_unit_data`: `unit_data.unit_name` unresolved (`candidate_en is None`).
   - `unresolved_secondary_field`: `unit_profile.unit_name` or `unit_background.unit_name` unresolved (e.g. 52 real-world names in `unit_background`).
   - `override_withheld`: `override_applicability.startswith("withheld_")`.
   - `missing_unit_data`: secondary field whose `owner_unit_id` has no `unit_data` row (e.g. orphan `928801`).
   - `en_mismatch_with_unit_data`: secondary field resolved EN differs from `unit_data` resolved EN (e.g. withheld override falling back to bare `"Maho"` vs `"Maho (GuP)"`).
   - `jp_diff_en_agree` (diagnostic/informational): secondary field `decoded_jp` differs from `unit_data.unit_name_jp` while both resolved to the exact same `candidate_en` (e.g. hiragana `ぺコリーヌ` aliases, `427101` `ドクロ親父`).
3. **Existing workspace translation & corpus discrepancy detection** (strictly read-only):
   - `existing_translation_mismatch`: resolved candidate entry already has a non-`UNTRANSLATED`, non-empty `translations` row with `en_text != candidate_en`. Each record explicitly includes `entry_id`, `source_table`, `field_path`, `record_key`, `decoded_jp`, `candidate_en`, `existing_en`, `existing_status`, `existing_origin`, and `source_sha_matches`.
   - `shared_key_existing_translation_mismatch`: another active entry sharing `key_collapsed_sha` with a resolved candidate already has a non-`UNTRANSLATED`, non-empty `translations` row with `en_text != candidate_en`. Each record explicitly includes `key_collapsed_sha`, `entry_id`, `source_table`, `field_path`, `record_key`, `decoded_jp`, `candidate_en`, `existing_en`, `existing_status`, `existing_origin`, and `source_sha_matches`.
   - `existing_corpus_mismatch`: unscoped `tl_corpus_entries` (when indexed in DB) has `en_value != candidate_en` for `form_trim_collapsed_sha == key_collapsed_sha`.
4. **Shared-key exposure grouping** (computed over ALL active extracted rows by `key_collapsed_sha` BEFORE any status/category/pattern/retirement filtering):
   - Group all active extracted rows by `key_collapsed_sha`.
   - For every `key_collapsed_sha` touched by at least one `DETERMINISTIC_UNIT_NAME_FIELDS` row:
     - Separate `name_entries` vs `other_entries`.
     - Collect sorted unique non-null `candidate_ens`.
     - Classify `exposure_class`:
       - `len(candidate_ens) > 1` -> `"CONFLICT"` (and emit `candidate_key_en_conflict` discrepancy with ALL involved name entries!).
       - `len(candidate_ens) == 0` -> `"UNRESOLVED"`.
       - `len(other_entries) > 0` -> `"SHARED_EXPOSED"` (potential exposure, **not** proven conflict).
       - `len(name_entries) > 1` -> `"NAME_FIELDS_ONLY_SHARED"`.
       - Else -> `"UNIQUE"`.
     - Flag `mixed_resolved_and_unresolved` discrepancy if a key has both resolved and unresolved name entries.
     - Build exact `other_fields_breakdown` (`{"<table>.<field>": count}`) and a deterministic sample (`<= 10` sorted entries) of `other_entries` (never truncating `CONFLICT` or discrepancy records).
5. **Per-entry `entries.context_json["glossary_v3_name"]` payload**:
   ```python
   {
       "deterministic_name_field": True,
       "reserved_from_llm_workpack": bool(resolved),
       "requires_manual_review": not bool(resolved) or has_review_discrepancy,
       "field_role": field_role,  # authoritative_unit_name | secondary_profile_name | secondary_background_name
       "resolved": bool(resolved),
       "candidate_en": candidate_en,
       "resolution_source": resolution.source,
       "unresolved_reason": resolution.unresolved_reason,
       "override_kind": override_kind,
       "override_applicability": override_applicability,
       "matched_base_entry_ids": list(resolution.matched_base_entry_ids),
       "matched_variant_entry_ids": list(resolution.matched_variant_entry_ids),
       "display_ref_entry_id": resolution.display_ref_entry_id,
       "display_ref_variant_entry_id": resolution.display_ref_variant_entry_id,
       "discrepancies": sorted(entry_discrepancy_kinds),
       "shared_key_exposure": {
           "exposure_class": exposure_class,
           "is_shared_outside_name_fields": other_occurrence_count > 0,
           "other_occurrence_count": other_occurrence_count,
           "has_candidate_en_conflict": exposure_class == "CONFLICT",
       },
   }
   ```
6. **Report writers (`write_v3_naming_reports`)**:
   - Writes `reports_dir / "v3_naming_candidates.json"` (canonical UTF-8 JSON, sorted collections, full `policy` block asserting `auto_inserted_translations: false`, `shared_key_propagation: false`, `voice_projection: false`, `sqlite_schema_version: "2"`).
   - Writes `reports_dir / "v3_naming_candidates.md"` (concise Markdown tables for counts by table/source/override applicability, discrepancy breakdown, unresolved entries, and shared-key exposure breakdown by `table.field`).

---

### Component 4: Extractor & Package Export Integration

#### [MODIFY] [extractor.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/extractor.py))

1. Update `ExtractResult`:
   - Add backward-compatible fields with defaults:
     ```python
     glossary_profile: str = GLOSSARY_PROFILE_V2
     glossary_sha256: str = ""
     naming_report_json_path: str = ""
     naming_report_md_path: str = ""
     naming_summary: dict[str, Any] | None = None
     ```
   - In `to_dict()`, always include existing fields plus `"glossary_profile"`, and include `"glossary_sha256"`, `"naming_report_json_path"`, `"naming_report_md_path"`, and `"naming_summary"` when `self.glossary_profile == GLOSSARY_PROFILE_V3` (or `self.naming_summary is not None`).
2. Update `extract_derived_db`:
   - Signature:
     ```python
     def extract_derived_db(
         *,
         store: WorkspaceStore,
         derived_db_path: Path,
         schema_path: Path,
         glossary: GlossaryBundle | GlossarySnapshot,
         ref_master_db_path: Path | None = None,
         reports_dir: Path | None = None,
         copy_snapshot: bool = False,
         glossary_path: Path | None = None,
     ) -> ExtractResult:
     ```
   - Validate `glossary` via explicit `isinstance(glossary, (GlossaryBundle, GlossarySnapshot))` at the **very start** of `extract_derived_db` — strictly **before** reading `schema_path`, calling `sha256_file`, calling `load_kyouka_provenance`, or opening SQLite:
     - `GlossarySnapshot` -> `is_v3 = True`, `active_profile = glossary.profile`.
     - `GlossaryBundle` -> `is_v3 = False`, `active_profile = GLOSSARY_PROFILE_V2`.
     - Otherwise -> raise `TypeError` immediately.
   - Inside the extraction loop:
     - When `primary_unit_id is not None and primary_unit_id in graph.units`:
       - Set `ctx["unit_name_jp"]` and (if non-empty) `ctx["unit_name_en"]`.
       - **Gate `voice_summary` strictly behind `if not is_v3:`** — under `v3-safe-external-1`, `ctx` never includes `voice_summary` or any speaker/voice field.
     - Retain temporary `_ctx` dict and `_raw_unit_id` on in-memory `extracted_rows` items until right before DB upsert so v3 candidate metadata can be merged into `ctx` cleanly before `json.dumps(ctx, ensure_ascii=False)`.
   - Inside `with store.transaction() as conn:`:
     - When `is_v3`:
       - Read existing `translations` (`SELECT entry_id, source_sha256, en_text, status, origin FROM translations`) and unscoped `tl_corpus_entries` joined with `tl_corpus_files` **read-only**:
         ```sql
         SELECT e.form_trim_collapsed_sha, e.en_value, e.line_no, f.rel_path
         FROM tl_corpus_entries e
         JOIN tl_corpus_files f ON f.file_id = e.file_id
         WHERE e.scope_json IS NULL OR TRIM(e.scope_json) = ''
         ORDER BY f.rel_path, e.line_no
         ```
       - Run `analysis = analyze_v3_naming_candidates(...)`.
       - Merge `analysis.entry_context_meta[eid]` into `ctx["glossary_v3_name"]` for every evaluated naming entry, then serialize `context_json`.
       - Merge `"glossary"` (profile, schema_version, contract_revision, sha256, updated_at, glossary_path) and `"naming_candidates"` (compact summary counts) into the snapshot's `provenance` dict written to `snapshots.provenance_json`.
     - Execute existing `snapshots`, `units`, `entries`, delta `STALE` / `REMOVED`, and `entry_unit_links` writes identically.
     - Never touch `glossary_terms`, never insert into `translations` or `translation_history`.
   - After commit:
     - When `is_v3` and `reports_dir is not None`: attach `snapshot_id` to report metadata and call `write_v3_naming_reports(reports_dir, analysis.report)`.

#### [MODIFY] [__init__.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/__init__.py))

Export `DETERMINISTIC_UNIT_NAME_FIELDS`, `SecondaryFieldResolution`, `analyze_v3_naming_candidates`, `resolve_secondary_unit_field_display`, and `write_v3_naming_reports` alongside existing exports.

---

### Component 5: CLI Dispatch & Pre-Workspace Fail-Closed Validation

#### [MODIFY] [cli.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/cli.py))

Update the explicit 17-command classification evaluated **before** `WorkspaceStore` construction:

1. `validate-glossary`: strictly read-only, never constructs `WorkspaceStore`, supports `v2` & `v3-safe-external-1` (unchanged).
2. `extract`: explicit dual-profile command evaluated before `WorkspaceStore`:
   - Call `validated_profile = validate_glossary_profile(cfg.glossary_profile)`.
   - If `validated_profile == GLOSSARY_PROFILE_V2`: `preloaded_v2 = load_glossary_bundle(glossary_path=cfg.resolved_glossary_path, profile=validated_profile)`.
   - If `validated_profile == GLOSSARY_PROFILE_V3`: `preloaded_v3 = load_glossary_v3(cfg.resolved_glossary_path)` (fresh immutable load; fails closed with `GlossaryV3Error` exit `4` before creating/touching `WorkspaceStore` on missing, malformed, or v2-schema file).
   - Inside `with WorkspaceStore(cfg.workspace_db_path) as store:`:
     - Under `v2`: call `load_and_sync_glossary(..., bundle=preloaded_v2)` then `extract_derived_db(..., glossary=glossary)`.
     - Under `v3-safe-external-1`: do **not** call `load_and_sync_glossary` (leaves `glossary_terms` untouched); call `extract_derived_db(..., glossary=preloaded_v3, glossary_path=cfg.resolved_glossary_path)`.
3. `_V2_ONLY_GLOSSARY_SYNC_COMMANDS`: `{"sync-edits", "split", "env-init", "import", "validate", "audit", "run", "finish"}` (8 commands — still require v2 via `require_v2_runtime_profile` + `load_glossary_bundle` before `WorkspaceStore`).
4. `_V3_HELD_NO_GLOSSARY_COMMANDS`: `{"index-tl", "seed", "approve", "export", "effective-map"}` (5 commands — still held via `require_v2_runtime_profile` before `WorkspaceStore`).
5. `_GLOSSARY_INDEPENDENT_PROFILE_CHECKED_COMMANDS`: `{"status"}` (unchanged).
6. `_RECOVERY_COMMANDS`: `{"undo"}` (unchanged).

---

### Component 6: Synthetic Test Coverage

#### [MODIFY] [test_glossary_profile_and_readonly.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/tests/test_glossary_profile_and_readonly.py))

- Update `test_existing_glossary_terms_and_workspace_bytes_unchanged_on_failure`:
  - Replace the RT-02 `["--glossary-profile", GLOSSARY_PROFILE_V3, "--glossary-path", str(v3_path), "extract"]` case with:
    - Still-held v3 command `["--glossary-profile", GLOSSARY_PROFILE_V3, "--glossary-path", str(v3_path), "split"]` (exit `4`, DB bytes untouched), AND
    - Failing v3 `extract` invocations (`missing_path`, `malformed_path`, and `v2_path` under `v3-safe-external-1`), verifying exit `4` (`GLOSSARY_V3_ERROR`), untouched workspace DB bytes, and intact `glossary_terms`.
- Update `test_blocked_v3_commands_reject_before_workspace_creation`:
  - Keep all 13 remaining held commands (`index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run --backend prepare`, `finish`) parameterized and strictly blocked before workspace creation.

#### [NEW] [test_glossary_v3_extract_and_candidates.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/tests/test_glossary_v3_extract_and_candidates.py))

Comprehensive offline synthetic test suite verifying every RT-03 invariant:
1. **Extraction graph & stem parity under `v3-safe-external-1`**:
   - Graph-based playability (`unit_profile`, `unit_comments`, `room_unit_comments` suffix `02`, `unit_background` suffix `31`, `unit_skill_data + comment`, collabs `> 200000`, excluding `< 200000` dummy with blank comment).
   - `#`-free ASCII-folded stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`), unresolved units have `unit_name_en == ""` (never `"Unit_<id>"` or guessed `"Base (<id>)"`), NPC exact label without suffix append.
   - Skill/RF/action/story ownership links identical to v2.
   - Zero `voice_summary` in `entries.context_json` even when `character_voices` is populated in the v3 glossary!
2. **Independent lexical override applicability for `unit_profile` & `unit_background`**:
   - Overridden unit (`139301` `Maho (GuP)`) with full lexical evidence (`マホ（ガルパン）`) -> `applied_lexical_match` -> `"Maho (GuP)"`.
   - Overridden unit with bare base (`マホ`) -> `withheld_missing_variant_evidence` -> independent lexical `"Maho"` + `en_mismatch_with_unit_data` + `override_withheld`.
   - Overridden unit with real-world/unrelated name (`西住 まほ`) -> `withheld_no_lexical_evidence` -> unresolved (`None`) + `unresolved_secondary_field` + `override_withheld`.
   - Overridden unit with mismatched variant (`マホ（ハロウィン）`) -> `withheld_variant_mismatch` -> independent lexical `"Maho (Halloween)"` + `en_mismatch_with_unit_data` + `override_withheld`.
   - Custom `unit_overrides` without `variant_entry_id` (`entry_id` + custom `display_en` only): applies on exact normalized `unit_data` surface match (`applied_surface_match`), withheld on bare base or unrelated text!
   - Non-playable NPC (`427101` `Skull Father`): exact `unit_data` surface match (`applied_npc_surface_match`), lexical base match (`not_needed_lexical_agrees`), unrelated text (`withheld_no_lexical_evidence` -> unresolved).
   - Real-world full name in `unit_background.unit_name` (`春咲 ひより` for `100101` `ヒヨリ`) -> stays unresolved (`reserved_from_llm_workpack: False`, `requires_manual_review: True`), never inherits `unit_data` display.
   - Alias variation (`ぺコリーヌ（ニューイヤー）` vs `ペコリーヌ（ニューイヤー）`) -> resolves cleanly to `"Pecorine (New Year)"` with informational `jp_diff_en_agree`.
   - Orphan `unit_profile` row (`928801`, absent from `unit_data`) -> resolves lexically with `missing_unit_data` discrepancy.
3. **Discrepancies & shared-key exposure reporting**:
   - Existing `translations` row differing from resolved candidate -> `existing_translation_mismatch` reported, existing translation **not** overwritten/promoted.
   - Existing `translations` row on a non-name entry sharing `key_collapsed_sha` -> `shared_key_existing_translation_mismatch` reported.
   - Existing unscoped `tl_corpus_entries` differing from candidate -> `existing_corpus_mismatch` reported.
   - Same `key_collapsed_sha` producing two distinct `candidate_en` values -> `exposure_class == "CONFLICT"` and `candidate_key_en_conflict` discrepancy with all entries listed.
   - Shared key exposed to non-name fields (`event_navi_comment.character_name`, `emblem_data.emblem_name`, `unit_enemy_data.unit_name`, `story_detail.title`) -> `exposure_class == "SHARED_EXPOSED"`, exact counts and breakdown, **not** marked conflict, **zero** propagation into `translations`.
4. **Hard non-mutation, delta & CLI guarantees**:
   - Fresh `v3-safe-external-1` CLI `extract` writes zero rows to `translations`, zero rows to `translation_history`, zero rows to `glossary_terms`, preserves `meta.schema_version == "2"`, writes `snapshots.provenance_json["glossary"]`, writes `v3_naming_candidates.json` & `.md`, and `mimi --glossary-profile v3-safe-external-1 status` succeeds.
   - Repeat `extract` on identical DB/glossary is idempotent (`new_entries == 0`, `unchanged_entries == total_extracted`, and the candidate/discrepancy/shared-key exposure payload is deterministically identical across runs, excluding per-run `snapshot_id`); modifying the v3 glossary file on disk immediately updates `glossary_sha256` (no stale cache).
   - Existing `glossary_terms` populated under v2 remain untouched when v3 `extract` runs.
   - Patch-delta `STALE` marking on changed `source_sha256` and `REMOVED` marking on dropped rows work identically under v3.
   - CLI `extract` under `v3-safe-external-1` with missing, malformed, or v2-schema glossary fails closed before creating `WorkspaceStore` (absent DB/parent dir).
   - CLI `--json` output of v3 `extract` remains lossless ASCII-safe on `cp1252` stdout.

---

### Component 7: Minimal Documentation Update

#### [MODIFY] [README.md]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/README.md))

Update line 65 (the RT-02 profile boundary sentence) to reflect the RT-03 boundary without altering any other section:

```markdown
In RT-03, `v3-safe-external-1` supports read-only `validate-glossary` and `extract` (plus profile-checked `status`); v3 `extract` emits deterministic naming candidate, discrepancy, and shared-key exposure reports without auto-inserting translations or modifying `glossary_terms`, while the remaining 13 M-GCV3-02 downstream commands (`index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`) still fail closed before opening `mimi.db`. Recovery (`undo`) remains independent of current glossary state.
```

---

## Verification Plan

### Smart Agent Post-Coding Gate (Strict Stop-After-Coding)

During implementation execution, **Smart Agent stops immediately after core coding, test authoring, and lightweight syntax/compile verification only**:
```powershell
py -3.12 -m py_compile src/mimi/extract/glossary_sync.py src/mimi/extract/relations.py src/mimi/extract/glossary_v3_candidates.py src/mimi/extract/extractor.py src/mimi/extract/__init__.py src/mimi/cli.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py
```
- **Do NOT run `pytest`, `ruff`, or native MasterDB probes during Smart Agent execution.**
- Leave `D:\Leave-it-to-Mimi` changes uncommitted on the dedicated local feature branch created from `origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`, and return exact changed paths, SHA-256 digests, and the **Remaining Tests** handoff below.

### Remaining Tests Handoff (Chores Agent Verification)

All automated test suites, linting, and native MasterDB probes execute under **Chores Agent**:

#### 1. Targeted & Full Automated Tests + Ruff
```powershell
py -3.12 -m pytest -q tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py tests/test_extract_and_delta.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v2.py
py -3.12 -m pytest -q
py -3.12 -m ruff check src tests
```

#### 2. Native Windows Read-Only MasterDB Verification (Disposable Temp Workspace)
Run against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (strictly read-only, never mutated) and the pinned upstream `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` extracted to a temp file, targeting a fresh disposable temp `--workspace-db <tmp_ws>` AND explicitly setting **`MIMI_REPORTS_DIR=<tmp_reports_dir>`** in the environment (since `cli.py` has no `--reports-dir` flag) so `D:\Leave-it-to-Mimi\reports\` is never written:
1. Record before/after SHA-256 of `master_cdb_derived.db` (must remain `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`) and confirm zero SQLite sidecars (`-wal`/`-shm`/`-journal`) and zero writes inside `D:\Leave-it-to-Mimi\reports\`.
2. With `MIMI_REPORTS_DIR=<tmp_reports_dir>`, run `py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_v3> --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_ws> extract` twice (and once under stripped non-UTF-8 stdout env):
   - Verify exit code `0`, `glossary_sha256 == 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`, `meta.schema_version == "2"`.
   - Verify exact census parity in `<tmp_reports_dir>\v3_naming_candidates.json`: `1,113` resolved naming candidates (`447` `unit_data` + `362` `unit_profile` + `304` `unit_background`), `52` unresolved `unit_background` rows, `18` unresolved non-playable `unit_data` rows, `382` unique candidate keys, `363` shared keys exposed to `6,468` other field occurrences, `0` candidate EN conflicts.
   - Verify `translations` count `== 0`, `translation_history` count `== 0`, `glossary_terms` count `== 0`, zero `voice_summary` keys in `entries.context_json`.
   - Verify second run has `new_entries == 0`, `unchanged_entries == total_extracted`, and byte-identical candidate/discrepancy/shared-key exposure payload (excluding per-run `snapshot_id`).
   - Verify `py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --workspace-db <tmp_ws> status` exits `0` and shows `snapshots.provenance_json` containing v3 glossary digest.
   - Verify still-held downstream command (e.g. `split` or `export --dry-run`) under `v3-safe-external-1` exits `4` (`GLOSSARY_PROFILE_ERROR`).
   - Clean up all disposable temp files/dirs (`<tmp_v3>`, `<tmp_ws>`, `<tmp_reports_dir>`) afterwards.
