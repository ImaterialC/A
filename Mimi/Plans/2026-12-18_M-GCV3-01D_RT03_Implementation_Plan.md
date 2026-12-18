# M-GCV3-01D (RT-03) Implementation Plan (Revision 3) — Extraction Graph, Lexical Override Applicability & Naming Candidate Reporting

Date: 2026-12-18
From: Smart Agent (Plan Mode)
To: Mimi Lead Project AI / Owner
Topic: M-GCV3-01D (RT-03) Implementation Plan — Revision 3 (Peer-Review Adjudicated)
Reply-to: ae23dd6f (Mimi/Reviews/2026-12-18_M-GCV3-01D_RT03_Plan_Rev2_Peer_Synthesis.md)
Baseline: ImaterialC/Leave-it-to-Mimi main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb


## Goal Description

Implement **M-GCV3-01D (RT-03)** for `ImaterialC/Leave-it-to-Mimi` on top of the locked M-GCV3-01C baseline (`origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`) and pinned upstream contract (`ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`, `docs/glossary/CONTRACT.md` revision 1, `docs/glossary/glossary.json` schema 3, SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`).

RT-03 lifts **only** the extraction boundary for the explicit `v3-safe-external-1` profile (`mimi extract`, `extract_derived_db`, and `build_relation_graph`) while keeping all M-GCV3-02 downstream paths (`index-tl`, `seed`, `sync-edits`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`, and direct `run_full_pipeline` / `run_finish_pipeline`) strictly fail-closed — including a **cross-profile workspace guard** preventing v2 downstream commands from consuming v3-extracted workspace snapshots.

Specifically, RT-03 delivers:
1. **Explicit `v3-safe-external-1` extraction graph integration** in `relations.py`, `extractor.py`, `cli.py`, and `pipeline.py`, preserving exact graph-based playability (`collect_playable_evidence`), existing `#`-free ASCII-folded unit stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`), and strict separation between `v2` and `v3-safe-external-1` (no auto-switching, no fallback, no stale cache, no `glossary_terms` clearing, no `voice_summary` or speaker projection, and cross-profile workspace protection).
2. **Independent secondary-field resolution and two-class override applicability policy** (a **Mimi consumer policy layered on 01B**, not an upstream contract mandate) for `unit_profile.unit_name` and `unit_background.unit_name`: unit ownership alone never authorizes `unit_overrides` or `non_playable_units` substitution; override applicability explicitly separates **(a) unambiguous canonical lexical evidence (`lexical_unique`)** from **(b) exact normalized `unit_data` surface match (`exact_unit_data_surface`)** (permitted only when lexical lookup is neither contradictory nor ambiguous), and withheld overrides fall back to independent lexical resolution with explicit diagnostics.
3. **Deterministic naming candidate, discrepancy, and orthogonal shared-key exposure reporting** (in-memory on `ExtractResult`, persisted in existing `entries.context_json` and `snapshots.provenance_json` with zero SQLite schema version changes, and emitted atomically as canonical JSON + Markdown reports under `reports_dir`) without auto-inserting `REVIEWED`/`APPROVED` translations or propagating candidates across shared keys.

### Verified Baseline & Read-Only MasterDB Grounding

- **Repository state**: Local `D:\Leave-it-to-Mimi` is currently on `feat/m-gcv3-01c-profile-readonly@566cf5ed8fad89ae048618a98953211ed9888858`, which is tree-identical to `origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` (squash-merged PR #8). Implementation will branch cleanly from `origin/main@8fddf2de` after `git fetch`.
- **Read-only MasterDB probe** (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, opened via `open_readonly_sqlite` with `mode=ro&immutable=1` + `PRAGMA query_only = ON`, against pinned `03b6abce` glossary):
  - `unit_data.unit_name`: `465` kept (`447` resolved: `378/378` graph-playable + `69` non-playable; `18` unresolved non-playable).
  - `unit_profile.unit_name`: `362` kept (`362/362` lexically resolved; `5` differ in raw JP from `unit_data`: 3 hiragana `ぺコリーヌ` rows `111801`/`121001`/`180401`, non-playable `427101` `ドクロ親父` vs `ドクロ親父（サマー）`, and orphan `928801` `レイ（アストラル）` with no `unit_data` row).
  - `unit_background.unit_name`: `356` kept (`304/356` resolved and agreeing with `unit_data`; `52/356` real-world full names such as `春咲 ひより`, `姫宮 真歩`, `氷川 鏡華` that remain lexically unresolved and require separate review).
  - Deterministic candidates total: `447 + 362 + 304 = 1,113` across `382` unique `key_collapsed_sha` keys (`0` candidate EN conflicts); `363` keys have `has_non_name_exposure == True` across `6,468` non-name active post-quarantine field occurrences (`event_navi_comment.character_name`: `5,946`, `emblem_data.emblem_name`: `356`, `seven_navi_comment.character_name`: `85`, `caravan_navi_comment.character_name`: `47`, `unit_enemy_data.unit_name`: `31`, `dear_story_detail.sub_title`: `1`, `story_detail.sub_title`: `1`, `story_detail.title`: `1`).

---

## User Review Required

> [!IMPORTANT]
> **Hard Boundary & Non-Mutation Guarantees (Locked Revision 2 + Peer Synthesis `ae23dd6f`)**
> 1. **Zero SQLite schema changes**: `SCHEMA_VERSION` remains `"2"`; `src/mimi/db/schema.sql` and `src/mimi/db/store.py` are **not modified**. All RT-03 metadata uses existing `snapshots.provenance_json` and `entries.context_json` columns.
> 2. **Zero modifications to M-GCV3-01A / 01B / 01C isolated modules**: `glossary_v3.py`, `glossary_v3_display.py`, and `glossary_v3_coverage.py` stay untouched; RT-03 candidate/applicability/reporting logic lives in a dedicated new module `src/mimi/extract/glossary_v3_candidates.py`.
> 3. **No `glossary_terms` mutation on v3 `extract`**: Under `v3-safe-external-1`, `extract` loads a fresh validated `GlossarySnapshot` via `load_glossary_v3` before opening `WorkspaceStore`, never invokes `load_and_sync_glossary`, never deletes or overwrites `glossary_terms`, and records `"glossary_terms_sync": "skipped"` and `"units_display_source": "v3_composer"` inside `snapshots.provenance_json["glossary"]`.
> 4. **No auto-translations, no shared-key propagation, no voice projection**: Under `v3-safe-external-1`, `extract_derived_db` never inserts rows into `translations` or `translation_history`, never copies candidate ENs to shared keys, and never writes `voice_summary` or speaker/voice hints into `entries.context_json` (while preserving MasterDB source columns `voice_id` and `unit_profile.voice`).
> 5. **Cross-profile workspace guard & 13 held downstream commands**: Only `extract` joins `validate-glossary`, `status`, and `undo` for `v3-safe-external-1`. All 13 M-GCV3-02 commands (`index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`) and `run_full_pipeline` / `run_finish_pipeline` fail closed (`GlossaryProfileError`, exit `4`) both when invoked under `v3-safe-external-1` AND when invoked under `v2` against a workspace whose `latest_snapshot()` declares `v3-safe-external-1`. Legacy snapshots without a profile marker are treated as `v2`; a fresh `v2 extract` records `glossary.profile = "v2"` and restores v2 downstream eligibility. `status` and `undo` stay independent.
> 6. **Frozen reservation & review policy (`entries.context_json["glossary_v3_name"]`)**:
>    - `reserved_from_llm_workpack = bool(resolved) and not has_review_discrepancy`
>    - `requires_manual_review = (not bool(resolved)) or has_review_discrepancy`
>    - `REVIEW_DISCREPANCY_KINDS` (`unresolved_playable_unit_data`, `unresolved_non_playable_unit_data`, `unresolved_secondary_field`, `override_withheld`, `missing_unit_data`, `en_mismatch_with_unit_data`, `candidate_key_en_conflict`, `mixed_resolved_and_unresolved`, `existing_translation_mismatch`) force `requires_manual_review = True` and `reserved_from_llm_workpack = False`.
>    - `INFORMATIONAL_DISCREPANCY_KINDS` (`jp_diff_en_agree`, `shared_key_translation_divergence`, `unscoped_corpus_disagreement`) are recorded in reports and entry metadata without forcing `requires_manual_review` or dropping reservation on their own.
>    - **Normative M-GCV3-02 consumption contract**: reservation is strictly per `entries.entry_id` (NEVER per `key_collapsed_sha`); `has_non_name_exposure` / `SHARED_EXPOSED` never reserves non-name rows; future v3 `splitter.py` must exclude reserved `entries.entry_id` values BEFORE deduplication, must never link them into `workpack_items.linked_entries_json` of an LLM item, and must omit `glossary_v3_name` from LLM prompts. `entries.context_json["glossary_v3_name"]` is valid only for the active snapshot (`entries.last_snapshot_id` -> `snapshots.provenance_json.glossary`).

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
    CLI["cli.py: mimi <cmd>"] --> Prof{"Command & glossary_profile"}
    Prof -->|"unknown / non-str"| ErrProf["GlossaryProfileError (exit 4, no DB)"]
    Prof -->|"13 v2-only cmds (v3 profile)"| ErrProf
    Prof -->|"13 v2-only cmds (v2 profile)"| OpenGuard["WorkspaceStore -> require_v2_workspace_snapshot"]
    OpenGuard -->|"latest snapshot is v3"| ErrCross["GlossaryProfileError (exit 4, no mutation)"]
    OpenGuard -->|"legacy or v2 snapshot"| RunV2["Existing v2 command"]

    Prof -->|"extract (v2)"| LoadV2["load_glossary_bundle (fail-closed before DB)"]
    LoadV2 --> OpenV2["WorkspaceStore -> load_and_sync_glossary"]
    OpenV2 --> ExtV2["extract_derived_db (v2 path + provenance.glossary.profile='v2')"]

    Prof -->|"extract (v3-safe-external-1)"| LoadV3["load_glossary_v3 (fresh snapshot before DB)"]
    LoadV3 --> OpenV3["WorkspaceStore (glossary_terms untouched)"]
    OpenV3 --> ExtV3["extract_derived_db (v3-safe-external-1 path)"]

    ExtV3 --> PreRead["Read existing translations + unscoped corpus (before write tx)"]
    ExtV3 --> Graph["relations.build_relation_graph(src_conn, snapshot)"]
    Graph --> Play["collect_playable_evidence + GlossaryV3DisplayComposer"]
    Play --> Rows["Extract rows (voices_by_jp gated behind v2; source voice cols preserved)"]
    Rows & PreRead --> Cand["glossary_v3_candidates.analyze_v3_naming_candidates"]

    Cand --> Auth["unit_data.unit_name: authoritative resolve_unit"]
    Cand --> Sec["unit_profile / unit_background.unit_name: lexical_unique | exact_unit_data_surface policy"]
    Cand --> Disc["Discrepancy check: review vs informational split + workspace_entry_id"]
    Cand --> Shared["Orthogonal shared-key analysis: has_non_name_exposure, has_candidate_en_conflict, has_identity_ambiguity"]

    Auth & Sec & Disc & Shared --> Meta["Assemble provenance_json + context_json.glossary_v3_name; strip _ctx/_raw_unit_id"]
    Meta --> Commit["Single atomic SQLite transaction (snapshots, units, entries, delta STALE/REMOVED; zero auto translations)"]
    Commit --> Rep["Atomic temp + os.replace() v3_naming_candidates.{json,md} (warning on post-commit I/O error)"]
```

---

## Proposed Changes

### Unchanged Files (Verified No Modification Needed)

- `src/mimi/extract/glossary_v3.py` (01A isolated strict loader)
- `src/mimi/extract/glossary_v3_display.py` (01B isolated display composer)
- `src/mimi/extract/glossary_v3_coverage.py` (01C read-only MasterDB coverage validator)
- `src/mimi/db/schema.sql` & `src/mimi/db/store.py` (`SCHEMA_VERSION = "2"` unchanged)
- `config/extraction_schema.json` (already extracts `unit_data.unit_name`, `unit_profile.unit_name`, `unit_background.unit_name`, and all shared-key tables)
- `src/mimi/workpack/splitter.py` (stays untouched in RT-03; M-GCV3-02 implements v3 workpack consumption)

---

### Component 1: Profile & Cross-Profile Workspace Guardrails

#### [MODIFY] [glossary_sync.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/glossary_sync.py))

1. Keep `load_glossary_bundle` and `load_and_sync_glossary` strictly v2-only (fail-closed before any `DELETE FROM glossary_terms`).
2. Update `require_v2_runtime_profile` docstring and diagnostic message to reflect RT-03 (`validate-glossary` and `extract` supported under `v3-safe-external-1`; downstream M-GCV3-02 paths held):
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
3. Add shared cross-profile workspace guard `require_v2_workspace_snapshot(store, *, operation: str) -> None`:
   ```python
   def require_v2_workspace_snapshot(store: WorkspaceStore, *, operation: str) -> None:
       """Fail closed if the workspace's latest snapshot was extracted under a non-v2 profile.

       Legacy snapshots without a ``provenance_json.glossary.profile`` marker are treated as ``v2``.
       A fresh ``v2`` ``extract`` records ``glossary.profile = 'v2'`` and restores v2 eligibility.
       """
       snap = store.latest_snapshot()
       if snap is None:
           return
       raw_prov = snap.get("provenance_json") or "{}"
       try:
           prov = json.loads(raw_prov) if isinstance(raw_prov, str) else {}
       except json.JSONDecodeError:
           prov = {}
       glossary_meta = prov.get("glossary") if isinstance(prov, dict) else None
       snap_profile = glossary_meta.get("profile") if isinstance(glossary_meta, dict) else None
       if snap_profile is None or snap_profile == GLOSSARY_PROFILE_V2:
           return
       raise GlossaryProfileError(
           f"Workspace latest snapshot (snapshot_id={snap.get('snapshot_id')}) was extracted "
           f"under glossary profile {snap_profile!r}; v2 downstream operation {operation!r} "
           "cannot consume v3-extracted workspace rows (run a fresh v2 'extract' to restore "
           "v2 downstream eligibility, or use a separate workspace)"
       )
   ```

#### [MODIFY] [pipeline.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/runner/pipeline.py))

Import `require_v2_workspace_snapshot` from `mimi.extract.glossary_sync` and invoke it immediately after `require_v2_runtime_profile` in both `run_full_pipeline` and `run_finish_pipeline` before any `load_and_sync_glossary`, extraction, indexing, splitting, import, or export work:
```python
require_v2_runtime_profile(cfg.glossary_profile, operation="run_full_pipeline")
require_v2_workspace_snapshot(store, operation="run_full_pipeline")
```
```python
require_v2_runtime_profile(cfg.glossary_profile, operation="run_finish_pipeline")
require_v2_workspace_snapshot(store, operation="run_finish_pipeline")
```

---

### Component 2: Extraction Relation Graph Integration

#### [MODIFY] [relations.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/relations.py))

Extend `UnitRecord` and `build_relation_graph` to accept `GlossaryBundle | GlossarySnapshot` explicitly while keeping v2 behavior identical:

1. Import `GlossarySnapshot` from `.glossary_v3` and `DisplayResolution`, `GlossaryV3DisplayComposer`, `split_display_name_jp` from `.glossary_v3_display`.
2. Append optional field `display_resolution: DisplayResolution | None = None` **at the end** of `UnitRecord` (preserving positional compatibility; remains `None` under `v2`).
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
       - Guard non-positive `unit_id` explicitly (`if uid <= 0: raise ValueError(f"Non-positive unit_data.unit_id: {uid}")`) before calling `composer.resolve_unit`.
       - Compute:
         ```python
         base_jp, variant_jp, _has_parens = split_display_name_jp(raw_jp)
         resolution = composer.resolve_unit(raw_jp, unit_id=uid)
         en_name = resolution.display_en or ""
         raw_stem = resolution.file_stem or f"Unit_{uid}"
         ```
       - Guarantees unresolved units keep `unit_name_en == ""` (never `"Unit_<id>"` and never guessed `f"{base_en} ({uid})"`).
       - Preserves `#`-free ASCII-folded routing stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`), passed through `sanitize_filename(raw_stem, fallback=f"Unit_{uid}")`.
       - On casefolded `used_stems` collision, avoid double-appending `_{uid}` when `stem` already ends with `_{uid}`:
         ```python
         if stem_key in used_stems:
             base_candidate = stem if stem.endswith(f"_{uid}") else f"{stem}_{uid}"
             candidate = base_candidate
             dup_idx = 2
             while candidate.casefold() in used_stems:
                 candidate = f"{base_candidate}_{dup_idx}"
                 dup_idx += 1
             stem = candidate
         used_stems[stem.casefold()] = uid
         ```
       - Attaches `display_resolution=resolution` to `UnitRecord`.
     - When `composer is None` (`v2`): execute existing `split_unit_variant_jp` + `glossary.resolve_unit_name` path unchanged with `display_resolution=None`.
   - Steps 2–5 (enemy unit IDs, skill ownership, cycle-safe RF propagation, action ownership, story ownership) remain unchanged.

---

### Component 3: Secondary-Field Applicability Policy & Naming Candidate / Discrepancy / Shared-Key Engine

#### [NEW] [glossary_v3_candidates.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/glossary_v3_candidates.py))

A self-contained, stdlib-only module operating strictly over a validated immutable `GlossarySnapshot`, `RelationGraph`, and the active post-quarantine extracted rows from `extract_derived_db`.

> [!NOTE]
> **Consumer Policy Boundary**: The secondary-field override applicability engine below is a **Mimi consumer policy layered on 01B (`glossary_v3_display.py`)**, not an upstream `CONTRACT.md` mandate. It never modifies `glossary_v3.py` or `glossary_v3_display.py` and never infers speakers, dialogue identity, or character voices.

#### 3.1 Constants & Public Types

```python
DETERMINISTIC_UNIT_NAME_FIELDS: frozenset[tuple[str, str]] = frozenset(
    {
        ("unit_data", "unit_name"),
        ("unit_profile", "unit_name"),
        ("unit_background", "unit_name"),
    }
)

REVIEW_DISCREPANCY_KINDS: frozenset[str] = frozenset(
    {
        "unresolved_playable_unit_data",
        "unresolved_non_playable_unit_data",
        "unresolved_secondary_field",
        "override_withheld",
        "missing_unit_data",
        "en_mismatch_with_unit_data",
        "candidate_key_en_conflict",
        "mixed_resolved_and_unresolved",
        "existing_translation_mismatch",
    }
)

INFORMATIONAL_DISCREPANCY_KINDS: frozenset[str] = frozenset(
    {
        "jp_diff_en_agree",
        "shared_key_translation_divergence",
        "unscoped_corpus_disagreement",
    }
)

EvidenceClass = Literal[
    "none",
    "authoritative_unit_data",
    "lexical_unique",
    "exact_unit_data_surface",
]

OverrideApplicability = Literal[
    "not_applicable",
    "authoritative_unit_override",
    "authoritative_non_playable_unit",
    "applied_lexical_match",
    "applied_surface_match",
    "applied_npc_surface_match",
    "not_needed_lexical_agrees",
    "withheld_no_lexical_evidence",
    "withheld_ambiguous_lexical_evidence",
    "withheld_distinct_alias_en",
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

#### 3.2 Secondary-Field Resolution & Two-Class Override Applicability (`resolve_secondary_unit_field_display`)

```python
@dataclass(frozen=True, slots=True)
class SecondaryFieldResolution:
    resolution: DisplayResolution
    lexical_resolution: DisplayResolution
    override_kind: Literal["unit_override", "non_playable_unit"] | None
    override_applicability: OverrideApplicability
    evidence_class: EvidenceClass = "none"
    matched_map_key: str | None = None
    matched_map_key_source: Literal["raw_unit_id", "owner_unit_id"] | None = None
    override_display_en: str | None = None
```

Exact algorithm for `resolve_secondary_unit_field_display(snapshot, field_jp, *, raw_unit_id=None, owner_unit_id=None, unit_data_name_jp=None)`:

1. **Independent lexical lookup first**:
   - Compute `lexical = resolve_lexical_display(snapshot, field_jp)` (never consults `unit_overrides` or `non_playable_units`).
   - Parse `field_base_jp, field_var_jp, field_has_parens = split_display_name_jp(field_jp)`.
   - Compute `norm_field_base = normalize_display_key(field_base_jp)` and `norm_field_var = normalize_display_key(field_var_jp) if field_has_parens else ""`.
2. **Hoisted `unit_data_name_jp` normalization (shared by both branches)**:
   ```python
   ud_present = bool(unit_data_name_jp and unit_data_name_jp.strip())
   if ud_present:
       ud_base_jp, ud_var_jp, ud_has_parens = split_display_name_jp(unit_data_name_jp)
       norm_ud_base = normalize_display_key(ud_base_jp)
       norm_ud_var = normalize_display_key(ud_var_jp) if ud_has_parens else ""
   else:
       norm_ud_base = norm_ud_var = ""
       ud_has_parens = False
   ```
3. **Record search across `unit_overrides` and `non_playable_units` (`raw_unit_id` first, then `owner_unit_id`)**:
   - Iterate candidate `(uid, source_label)` pairs in order `(raw_unit_id, "raw_unit_id")`, `(owner_unit_id, "owner_unit_id")` (skipping `None` and deduplicating when `owner_unit_id == raw_unit_id`):
     - If `str(uid)` is in `snapshot.data["unit_overrides"]`: select `record_kind = "unit_override"`, `record`, `matched_map_key = str(uid)`, `matched_map_key_source = source_label`; stop.
     - Else if `str(uid)` is in `snapshot.data.get("non_playable_units", {})`: select `record_kind = "non_playable_unit"`, `record`, `matched_map_key = str(uid)`, `matched_map_key_source = source_label`; stop.
   - If no record is found: return `SecondaryFieldResolution(resolution=lexical, lexical_resolution=lexical, override_kind=None, override_applicability="not_applicable", evidence_class="none")`.
4. **Canonical entity singleton & alias-EN helper**:
   - `_canonical_ids(snapshot, matched_ids) -> set[int]`: maps each `eid in matched_ids` to `int(entry["entity_id"]) if "entity_id" in entry else eid`.
   - `_check_canonical_target(snapshot, matched_ids, target_entry_id) -> Literal["unique_match", "empty", "ambiguous", "distinct_alias_en", "mismatch"]`:
     - If `not matched_ids`: return `"empty"`.
     - `canon_ids = _canonical_ids(snapshot, matched_ids)`.
     - If `len(canon_ids) > 1`: return `"ambiguous"` (multi-identity ambiguity).
     - If `next(iter(canon_ids)) != target_entry_id`: return `"mismatch"`.
     - `target_en = str(snapshot.entries_by_id[target_entry_id]["en"])`.
     - If any `str(snapshot.entries_by_id[eid]["en"]) != target_en` for `eid in matched_ids`: return `"distinct_alias_en"`.
     - Return `"unique_match"`.
   - Unambiguous lexical agreement predicate for `not_needed_lexical_agrees`:
     - `lexical_is_unambiguous_match(record_display_en)`: `lexical.resolved and lexical.display_en == record_display_en and len(_canonical_ids(snapshot, lexical.matched_base_entry_ids)) == 1 and (not lexical.matched_variant_entry_ids or len(_canonical_ids(snapshot, lexical.matched_variant_entry_ids)) == 1)`.
     - When firing `not_needed_lexical_agrees`, return **pure `lexical`** with `override_kind=None`, `evidence_class="none"`, `matched_map_key=matched_map_key`, `matched_map_key_source=matched_map_key_source`, `override_display_en=str(record["display_en"])` — and **never** copy `display_ref_entry_id` / `display_ref_variant_entry_id` onto `resolution` (display-only outcome, never identity confirmation).
5. **Empty/whitespace-only parenthetical guard (both branches)**:
   - If `field_has_parens and not norm_field_var`: immediately withhold as `"withheld_missing_variant_evidence"` and return `lexical` (never collapses to bare base).
6. **Branch A — `record_kind == "unit_override"` with `"variant_entry_id" in record` (requires `lexical_unique` on BOTH base and variant)**:
   - Check `base_status = _check_canonical_target(snapshot, lexical.matched_base_entry_ids, int(record["entry_id"]))`:
     - `"ambiguous"` -> withhold `"withheld_ambiguous_lexical_evidence"`, return `lexical`.
     - `"distinct_alias_en"` -> withhold `"withheld_distinct_alias_en"`, return `lexical`.
     - `"empty"` or `"mismatch"` -> withhold `"withheld_no_lexical_evidence"`, return `lexical`.
   - If not `field_has_parens` -> withhold `"withheld_missing_variant_evidence"`, return `lexical`.
   - Check `var_status = _check_canonical_target(snapshot, lexical.matched_variant_entry_ids, int(record["variant_entry_id"]))`:
     - `"ambiguous"` -> withhold `"withheld_ambiguous_lexical_evidence"`, return `lexical`.
     - `"distinct_alias_en"` -> withhold `"withheld_distinct_alias_en"`, return `lexical`.
     - `"empty"` or `"mismatch"` -> withhold `"withheld_variant_mismatch"`, return `lexical`.
   - Otherwise (`base_status == "unique_match"` and `var_status == "unique_match"`):
     - **Apply** (`override_applicability="applied_lexical_match"`, `evidence_class="lexical_unique"`), returning override `DisplayResolution`:
       - `display_en = str(record["display_en"])`
       - `base_en = str(record["base_en"]) if "base_en" in record else None` (never invented when omitted)
       - `variant_en = str(record["variant_en"]) if "variant_en" in record else None` (never invented when omitted)
       - `file_stem = None`, `source = "unit_override"`
       - `matched_base_entry_ids = lexical.matched_base_entry_ids`, `matched_variant_entry_ids = lexical.matched_variant_entry_ids`
       - `display_ref_entry_id = int(record["entry_id"])`, `display_ref_variant_entry_id = int(record["variant_entry_id"])`
7. **Branch B — `record_kind == "unit_override"` without `"variant_entry_id"` (custom override; uses `exact_unit_data_surface` only when lexical is non-contradictory & non-ambiguous)**:
   - Check `base_status = _check_canonical_target(snapshot, lexical.matched_base_entry_ids, int(record["entry_id"]))`:
     - `"ambiguous"` -> withhold `"withheld_ambiguous_lexical_evidence"`, return `lexical`.
     - `"distinct_alias_en"` -> withhold `"withheld_distinct_alias_en"`, return `lexical`.
     - `"mismatch"` -> withhold `"withheld_no_lexical_evidence"`, return `lexical` (surface equality NEVER overrides a contradictory lexical identity).
   - Check variant multi-identity ambiguity if `lexical.matched_variant_entry_ids`: if `len(_canonical_ids(snapshot, lexical.matched_variant_entry_ids)) > 1` -> withhold `"withheld_ambiguous_lexical_evidence"`, return `lexical`.
   - If `ud_present`:
     - Exact normalized surface predicate: `surface_exact = (norm_field_base == norm_ud_base and field_has_parens == ud_has_parens and norm_field_var == norm_ud_var)`.
     - If `surface_exact` (with `base_status in {"unique_match", "empty"}`):
       - **Apply** (`override_applicability="applied_surface_match"`, `evidence_class="exact_unit_data_surface"`), returning override `DisplayResolution` preserving `base_en=None` / `variant_en=None` whenever omitted from `record`.
     - Else if `ud_has_parens and not field_has_parens` -> withhold `"withheld_missing_variant_evidence"`, return `lexical`.
     - Else if `field_has_parens != ud_has_parens or norm_field_var != norm_ud_var` -> withhold `"withheld_variant_mismatch"`, return `lexical`.
     - Else -> withhold `"withheld_no_lexical_evidence"` (if `base_status != "unique_match"`) or `"withheld_surface_mismatch"`, return `lexical`.
   - Else (`not ud_present`):
     - If `lexical_is_unambiguous_match(str(record["display_en"]))` and `base_status == "unique_match"`: return pure `lexical` with `override_kind=None`, `override_applicability="not_needed_lexical_agrees"`.
     - Else -> withhold `"withheld_no_unit_surface_evidence"`, return `lexical`.
8. **Branch C — `record_kind == "non_playable_unit"` (uses `exact_unit_data_surface` only when lexical is non-contradictory & non-ambiguous, else pure `not_needed_lexical_agrees` if unambiguous)**:
   - `npc_entry_id = int(record["entry_id"]) if "entry_id" in record else None`
   - If `npc_entry_id is not None`:
     - `base_status = _check_canonical_target(snapshot, lexical.matched_base_entry_ids, npc_entry_id)`
     - `"ambiguous"` -> withhold `"withheld_ambiguous_lexical_evidence"`, return `lexical`.
     - `"distinct_alias_en"` -> withhold `"withheld_distinct_alias_en"`, return `lexical`.
     - `"mismatch"` -> withhold `"withheld_no_lexical_evidence"`, return `lexical` (surface equality NEVER overrides a contradictory lexical identity).
   - Else (`npc_entry_id is None`):
     - If `len(_canonical_ids(snapshot, lexical.matched_base_entry_ids)) > 1` -> withhold `"withheld_ambiguous_lexical_evidence"`, return `lexical`.
     - `base_status = "no_target"`.
   - If `lexical.matched_variant_entry_ids` and `len(_canonical_ids(snapshot, lexical.matched_variant_entry_ids)) > 1` -> withhold `"withheld_ambiguous_lexical_evidence"`, return `lexical`.
   - Check exact normalized surface predicate: `surface_exact = (ud_present and norm_field_base == norm_ud_base and field_has_parens == ud_has_parens and norm_field_var == norm_ud_var)`.
   - If `surface_exact`:
     - **Apply** (`override_applicability="applied_npc_surface_match"`, `evidence_class="exact_unit_data_surface"`), returning NPC `DisplayResolution` (`display_en=str(record["display_en"])`, `file_stem=None`, `source="non_playable_unit"`, `display_ref_entry_id=npc_entry_id`, `matched_base_entry_ids=lexical.matched_base_entry_ids`, `matched_variant_entry_ids=lexical.matched_variant_entry_ids`).
   - Else if `lexical_is_unambiguous_match(str(record["display_en"]))`:
     - Return pure `lexical` with `override_kind=None`, `override_applicability="not_needed_lexical_agrees"`, `evidence_class="none"` (e.g., `427101` `unit_profile="ドクロ親父"` -> `"Skull Father"` without copying `display_ref_*`; divergent-EN NPCs like `Akira`/`Labyrista` or `Protagonist`/`Yuuki` do NOT match unless lexical EN equals `record["display_en"]`).
   - Else:
     - Withhold `"withheld_no_lexical_evidence"` (if `npc_entry_id is not None and base_status != "unique_match"`) or `"withheld_surface_mismatch"`, return `lexical`.

#### Parenthetical Truth Table (Component 3.2)

| `field_jp` form | `split_display_name_jp` | `norm_field_var` | Secondary-field override/NPC behavior |
|---|---|---|---|
| `マホ` (bare) | `("マホ", "", False)` | `""` | Branch A: `withheld_missing_variant_evidence`; Branch B with parens in `unit_data`: `withheld_missing_variant_evidence`; NPC: `not_needed_lexical_agrees` only if pure unambiguous lexical EN == NPC `display_en`, else withheld |
| `マホ（）` or `マホ()` (empty parens) | `("マホ", "", True)` | `""` | **Always** `withheld_missing_variant_evidence` (never collapses to bare base) |
| `マホ（　）` or `マホ(   )` (whitespace-only parens) | `("マホ", "", True)` | `""` | **Always** `withheld_missing_variant_evidence` (never collapses to bare base) |
| `マホ(ガルパン)` / `マホ（ガルパン）` (ASCII or fullwidth parens) | `("マホ", "ガルパン", True)` | `"ガルパン"` | Normalized identically; eligible for `lexical_unique` (Branch A) or `exact_unit_data_surface` (Branch B/C) |
| `マホ（Ａ ＆ Ｂ）` vs `マホ(Ａ&Ｂ)` | `("マホ", "...", True)` | `"Ａ&Ｂ"` | Fullwidth `＆` and internal whitespace normalized identically via `normalize_display_key` |

#### 3.3 Candidate, Discrepancy & Orthogonal Shared-Key Exposure Analysis (`analyze_v3_naming_candidates`)

Namespace rule: every report and discrepancy record uses **`workspace_entry_id`** (and `other_workspace_entry_id` for sibling entries) to avoid collision with glossary `display_ref_entry_id` / `matched_base_entry_ids`.

Deterministic evaluation steps (over post-quarantine active `extracted_rows`):
1. **Per-entry name resolution**:
   - `unit_data.unit_name`: use `graph.units[raw_uid].display_resolution` (fallback `composer.resolve_unit(decoded_jp, unit_id=raw_uid)`). `override_applicability` is `"authoritative_unit_override"`, `"authoritative_non_playable_unit"`, or `"not_applicable"`, `evidence_class="authoritative_unit_data"` when override/NPC applies else `"none"`. Note: non-playable `unit_data` rows (such as `427101`) still have `primary_unit_id=None` and `owner_scope="SHARED"`, and are resolved via `raw_unit_id`.
   - `unit_profile.unit_name` and `unit_background.unit_name`: resolve `owner_unit_id, owner_relation = graph.resolve_unit_id(raw_uid, playable_only=False)`, obtain `unit_data_record = graph.units.get(owner_unit_id)`, and call `resolve_secondary_unit_field_display(snapshot, decoded_jp, raw_unit_id=raw_uid, owner_unit_id=owner_unit_id, unit_data_name_jp=unit_data_record.unit_name_jp if unit_data_record else None)`.
2. **Cross-field discrepancy detection** (never mutates or propagates):
   - `unresolved_playable_unit_data` / `unresolved_non_playable_unit_data` (review): `unit_data.unit_name` unresolved (`candidate_en is None`).
   - `unresolved_secondary_field` (review): `unit_profile.unit_name` or `unit_background.unit_name` unresolved (`candidate_en is None`).
   - `override_withheld` (review): `override_applicability.startswith("withheld_")`.
   - `missing_unit_data` (review): secondary field whose `owner_unit_id` has no `unit_data` row (e.g., orphan `928801`).
   - `en_mismatch_with_unit_data` (review): fires **ONLY when BOTH** secondary `candidate_en is not None` AND `unit_data` `candidate_en is not None`, and `secondary.candidate_en != unit_data.candidate_en`.
   - `jp_diff_en_agree` (informational): fires **ONLY when BOTH** secondary `candidate_en is not None` AND `unit_data` `candidate_en is not None`, `secondary.candidate_en == unit_data.candidate_en`, and `secondary.decoded_jp != unit_data.unit_name_jp`.
3. **Existing workspace translation & unscoped corpus observations** (strictly read-only):
   - `existing_translation_mismatch` (review): resolved candidate entry already has a non-`UNTRANSLATED`, non-empty `translations` row with `en_text != candidate_en`. Record fields: `kind`, `workspace_entry_id`, `source_table`, `field_path`, `record_key`, `decoded_jp`, `candidate_en`, `existing_en`, `existing_status`, `existing_origin`, `source_sha_matches`.
   - `shared_key_translation_divergence` (informational; neutral cross-entry observation): another active entry (`other_workspace_entry_id != workspace_entry_id`) sharing `key_collapsed_sha` with a resolved candidate already has a non-`UNTRANSLATED`, non-empty `translations` row with `en_text != candidate_en`. Record fields: `kind`, `key_collapsed_sha`, `workspace_entry_id`, `other_workspace_entry_id`, `other_source_table`, `other_field_path`, `other_record_key`, `decoded_jp`, `candidate_en`, `existing_en`, `existing_status`, `existing_origin`, `other_entry_source_sha_matches` (compared against the **other entry's own** `source_sha256`).
   - `unscoped_corpus_disagreement` (informational; unscoped literal entries only — scoped entries and `tl_corpus_regexes` are excluded): from `tl_corpus_entries` joined with `tl_corpus_files` where `scope_json IS NULL OR TRIM(scope_json) = ''`:
     - If `str(en_value).strip() == ""`: classify `corpus_finding_kind = "blank_mapping"` (never treated as a competing EN translation).
     - Else if `str(en_value) != candidate_en`: classify `corpus_finding_kind = "en_disagreement"`.
     - Record fields: `kind`, `corpus_finding_kind`, `key_collapsed_sha`, `workspace_entry_id`, `decoded_jp`, `candidate_en`, `corpus_en`, `rel_path`, `line_no`, `ownership`.
4. **Orthogonal shared-key exposure analysis** (over ALL post-quarantine active `extracted_rows` grouped by `key_collapsed_sha`, BEFORE any status/category/pattern/retirement filtering):
   - For every `key_collapsed_sha` touched by at least one `DETERMINISTIC_UNIT_NAME_FIELDS` row:
     - Separate `name_entries` vs `other_entries`.
     - Collect sorted unique non-null `candidate_ens`.
     - Compute three **orthogonal booleans**:
       - `has_non_name_exposure = len(other_entries) > 0` (exact anchor for the native `363` / `6,468` census oracle!)
       - `has_candidate_en_conflict = len(candidate_ens) > 1` (emits `candidate_key_en_conflict` review discrepancy attaching to all name entries on that key, with all involved name entries listed without truncation!)
       - `has_identity_ambiguity = any(entry.has_identity_ambiguity for entry in name_entries)` (True when any base/variant match spans multiple canonical entity IDs)
     - If both resolved and unresolved name entries exist on the same `key_collapsed_sha`, emit `mixed_resolved_and_unresolved` (review discrepancy) attaching to **all** name entries on that key.
     - Also compute summary `exposure_class` (`CONFLICT` if `has_candidate_en_conflict`, `UNRESOLVED` if `len(candidate_ens) == 0`, `SHARED_EXPOSED` if `has_non_name_exposure`, `NAME_FIELDS_ONLY_SHARED` if `len(name_entries) > 1`, else `UNIQUE`).
     - Compute exact `other_fields_breakdown` (`{"<table>.<field>": count}`) and a deterministic sample (`<= 10` sorted `{workspace_entry_id, source_table, field_path, record_key, owner_scope}`).
5. **Per-entry `entries.context_json["glossary_v3_name"]` payload**:
   ```python
   {
       "deterministic_name_field": True,
       "reserved_from_llm_workpack": bool(resolved) and not has_review_discrepancy,
       "requires_manual_review": (not bool(resolved)) or has_review_discrepancy,
       "field_role": field_role,
       "resolved": bool(resolved),
       "candidate_en": candidate_en,
       "resolution_source": resolution.source,
       "unresolved_reason": resolution.unresolved_reason,
       "override_kind": override_kind,
       "override_applicability": override_applicability,
       "evidence_class": evidence_class,
       "matched_map_key": matched_map_key,
       "matched_map_key_source": matched_map_key_source,
       "matched_base_entry_ids": list(resolution.matched_base_entry_ids),
       "matched_variant_entry_ids": list(resolution.matched_variant_entry_ids),
       "display_ref_entry_id": resolution.display_ref_entry_id,
       "display_ref_variant_entry_id": resolution.display_ref_variant_entry_id,
       "review_discrepancies": sorted(entry_discrepancy_kinds & REVIEW_DISCREPANCY_KINDS),
       "informational_discrepancies": sorted(entry_discrepancy_kinds & INFORMATIONAL_DISCREPANCY_KINDS),
       "shared_key_exposure": {
           "exposure_class": exposure_class,
           "has_non_name_exposure": has_non_name_exposure,
           "other_occurrence_count": other_occurrence_count,
           "has_candidate_en_conflict": has_candidate_en_conflict,
           "has_identity_ambiguity": has_identity_ambiguity,
       },
   }
   ```
6. **Atomic deterministic report writers (`write_v3_naming_reports`)**:
   - Report JSON structure separates `run_metadata` (`snapshot_id`, `glossary_path`, `derived_db_path`) from the canonical `payload` (`glossary_provenance` using `snapshot.sha256` without local paths, `source_db` using `db_sha256`/`game_version` without local paths, `policy`, `summary`, `candidates`, `unresolved`, `discrepancies`, `shared_key_exposure`) — no `generated_at` timestamps or local paths inside `payload`, so repeat runs on identical inputs produce **byte-identical `payload`** (excluding `run_metadata.snapshot_id`).
   - Serialized via `json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2) + "\n"`.
   - Both `v3_naming_candidates.json` and `v3_naming_candidates.md` are written **atomically** via a temporary file in `reports_dir` (`tempfile.NamedTemporaryFile(dir=reports_dir, delete=False, ...)`) + `os.replace()` (cleaning up temp file on error).

---

### Component 4: Extractor & Package Export Integration

#### [MODIFY] [extractor.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/extractor.py))

1. Update `ExtractResult` — append new optional fields **at the end** (after `warnings`) to preserve positional compatibility:
   ```python
   glossary_profile: str = GLOSSARY_PROFILE_V2
   glossary_sha256: str = ""
   naming_report_json_path: str = ""
   naming_report_md_path: str = ""
   naming_summary: dict[str, Any] | None = None
   ```
   - `to_dict()` always includes existing fields plus `"glossary_profile"` (single additive key on v2). Under `v3-safe-external-1`, it also includes `"glossary_sha256"`, `"naming_report_json_path"`, `"naming_report_md_path"`, and `"naming_summary"` (strictly counts/histograms-only, no unbounded lists or local paths).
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
   - **First line of `extract_derived_db`** — validate `isinstance(glossary, (GlossaryBundle, GlossarySnapshot))` strictly **before** reading `schema_path`, calling `sha256_file`, calling `load_kyouka_provenance`, or opening SQLite:
     ```python
     if isinstance(glossary, GlossarySnapshot):
         is_v3 = True
         active_profile = glossary.profile
     elif isinstance(glossary, GlossaryBundle):
         is_v3 = False
         active_profile = GLOSSARY_PROFILE_V2
     else:
         raise TypeError(
             f"glossary must be GlossaryBundle or GlossarySnapshot, got {type(glossary).__name__}"
         )
     ```
   - Inside the extraction loop:
     - When `primary_unit_id is not None and primary_unit_id in graph.units`:
       - Set `ctx["unit_name_jp"]` and (if non-empty) `ctx["unit_name_en"]`.
       - Move the entire `glossary.voices_by_jp` lookup strictly behind `if not is_v3:` (MasterDB source columns `voice_id` and `unit_profile.voice` in `context_columns` remain untouched).
     - Keep temporary `_ctx` dict and `_raw_unit_id` on in-memory `extracted_rows` items while extracting.
   - **Read existing `translations` and unscoped corpus BEFORE opening the write transaction** (when `is_v3`):
     ```python
     existing_translations = {
         str(r["entry_id"]): {
             "source_sha256": str(r["source_sha256"]),
             "en_text": str(r["en_text"]),
             "status": str(r["status"]),
             "origin": str(r["origin"]),
         }
         for r in store.conn.execute(
             "SELECT entry_id, source_sha256, en_text, status, origin FROM translations"
         ).fetchall()
     }
     existing_corpus_by_ksha: dict[str, list[dict[str, Any]]] = defaultdict(list)
     for r in store.conn.execute(
         """
         SELECT e.form_trim_collapsed_sha, e.en_value, e.line_no, f.rel_path, f.ownership
         FROM tl_corpus_entries e
         JOIN tl_corpus_files f ON f.file_id = e.file_id
         WHERE e.scope_json IS NULL OR TRIM(e.scope_json) = ''
         ORDER BY f.rel_path, e.line_no
         """
     ).fetchall():
         existing_corpus_by_ksha[str(r["form_trim_collapsed_sha"])].append(dict(r))
     ```
   - **Assemble complete provenance & entry `context_json` BEFORE `with store.transaction() as conn:`**:
     - Under `is_v3`:
       - Call `analysis = analyze_v3_naming_candidates(...)` (using `glossary.sha256` directly — never re-hashing disk).
       - Merge `analysis.entry_context_meta[eid]` into `row["_ctx"]["glossary_v3_name"]` for every evaluated naming entry.
       - Set `provenance["glossary"]` (`profile`, `schema_version`, `contract_revision`, `sha256=glossary.sha256`, `updated_at`, `glossary_path`, `glossary_terms_sync="skipped"`, `units_display_source="v3_composer"`) and `provenance["naming_candidates"] = analysis.summary` BEFORE the single `INSERT INTO snapshots`.
     - Under `not is_v3` (`v2`):
       - Set `provenance["glossary"] = {"profile": GLOSSARY_PROFILE_V2}` so a fresh `v2 extract` explicitly restores v2 downstream eligibility on a previously v3-extracted workspace.
     - Serialize `row["context_json"] = json.dumps(row.pop("_ctx"), ensure_ascii=False)` and `row.pop("_raw_unit_id", None)` on every row BEFORE SQLite `executemany`.
   - Execute the single atomic `with store.transaction() as conn:` (`snapshots`, `units`, `entries`, delta `STALE` / `REMOVED`, `entry_unit_links`) — never touching `glossary_terms` and never inserting into `translations` or `translation_history`.
   - **Post-commit report emission with structured warning fallback**:
     - When `is_v3` and `reports_dir is not None`:
       - Attach `snapshot_id` to `analysis.report["run_metadata"]["snapshot_id"]`.
       - Call `write_v3_naming_reports(reports_dir, analysis.report)` inside `try ... except OSError as exc:`: on failure, append a structured warning (`f"Failed to write v3 naming reports under {reports_dir}: {exc}"`) to `warnings`, leave report path fields empty, and return the committed `ExtractResult` with its committed `snapshot_id`.

#### [MODIFY] [__init__.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/extract/__init__.py))

Export `DETERMINISTIC_UNIT_NAME_FIELDS`, `INFORMATIONAL_DISCREPANCY_KINDS`, `REVIEW_DISCREPANCY_KINDS`, `SecondaryFieldResolution`, `analyze_v3_naming_candidates`, `require_v2_workspace_snapshot`, `resolve_secondary_unit_field_display`, and `write_v3_naming_reports`.

---

### Component 5: CLI Dispatch, Cross-Profile Guard & Pre-Workspace Validation

#### [MODIFY] [cli.py]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/src/mimi/cli.py))

Update the explicit 17-command classification evaluated **before** `WorkspaceStore` construction:

1. `validate-glossary`: strictly read-only, never constructs `WorkspaceStore`, supports `v2` & `v3-safe-external-1` (unchanged).
2. `extract`: explicit dual-profile command validated before `WorkspaceStore`:
   - `validated_profile = validate_glossary_profile(cfg.glossary_profile)`
   - If `validated_profile == GLOSSARY_PROFILE_V2`: `preloaded_v2 = load_glossary_bundle(glossary_path=cfg.resolved_glossary_path, profile=validated_profile)`.
   - If `validated_profile == GLOSSARY_PROFILE_V3`: `preloaded_v3 = load_glossary_v3(cfg.resolved_glossary_path)` (fresh immutable load; fails closed with `GlossaryV3Error` exit `4` before creating/touching `WorkspaceStore` on missing, malformed, or v2-schema file).
   - Inside `with WorkspaceStore(cfg.workspace_db_path) as store:`:
     - Under `v2`: call `load_and_sync_glossary(..., bundle=preloaded_v2)` then `extract_derived_db(...)`.
     - Under `v3-safe-external-1`: do **not** call `load_and_sync_glossary`; call `extract_derived_db` with full arguments:
       ```python
       res = extract_derived_db(
           store=store,
           derived_db_path=cfg.derived_db_path,
           schema_path=cfg.extraction_schema_path,
           glossary=preloaded_v3,
           ref_master_db_path=cfg.ref_master_db_path,
           reports_dir=cfg.reports_dir,
           copy_snapshot=args.copy_snapshot,
           glossary_path=cfg.resolved_glossary_path,
       )
       ```
3. `_V2_ONLY_GLOSSARY_SYNC_COMMANDS`: `{"sync-edits", "split", "env-init", "import", "validate", "audit", "run", "finish"}` (8 commands — require v2 profile & pre-validated v2 glossary before `WorkspaceStore`, AND call `require_v2_workspace_snapshot(store, operation=cmd)` immediately after opening `WorkspaceStore` before any `load_and_sync_glossary` or command work).
4. `_V3_HELD_NO_GLOSSARY_COMMANDS`: `{"index-tl", "seed", "approve", "export", "effective-map"}` (5 commands — require v2 profile before `WorkspaceStore`, AND call `require_v2_workspace_snapshot(store, operation=cmd)` immediately after opening `WorkspaceStore` before any command work).
5. `_GLOSSARY_INDEPENDENT_PROFILE_CHECKED_COMMANDS`: `{"status"}` (unchanged; independent of latest snapshot profile).
6. `_RECOVERY_COMMANDS`: `{"undo"}` (unchanged; independent of glossary state and snapshot profile).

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

Built by extending `tests.conftest.create_synthetic_derived_db` (which provides all required `unit_profile`, `unit_comments`, `room_unit_comments`, `skill_data`, `skill_action`, and optional tables) with `unit_background` and shared-key tables (`event_navi_comment`, `emblem_data`, `unit_enemy_data`), paired with a dedicated v3 synthetic glossary fixture containing populated `character_voices` with reciprocal `entry.voice_id`:

1. **Extraction graph, stems & non-voice guarantees**:
   - Graph-based playability (`unit_profile`, `unit_comments`, `room_unit_comments` suffix `02`, `unit_background` suffix `31`, `unit_skill_data + comment`, collabs `> 200000`, excluding `< 200000` dummy with blank comment).
   - `#`-free ASCII-folded stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`), non-positive `unit_id` guard on v3 branch, collision guard without double `_{uid}` suffixing, unresolved units keep `unit_name_en == ""`, non-playable authoritative `unit_data` rows (`427101`) have `primary_unit_id is None` and `owner_scope == "SHARED"`.
   - Zero `voice_summary` in `entries.context_json` even with populated `character_voices` + reciprocal `entry.voice_id`, while MasterDB source columns (`voice_id`, `unit_profile.voice`) are preserved.
2. **Secondary-field override applicability & evidence hierarchy**:
   - Branch A (`lexical_unique`): `139301` (`マホ（ガルパン）`) -> `applied_lexical_match`; bare `マホ` -> `withheld_missing_variant_evidence`; `西住 まほ` -> `withheld_no_lexical_evidence`; `マホ（ハロウィン）` -> `withheld_variant_mismatch`.
   - Multi-ID canonical ambiguity on base or variant -> `withheld_ambiguous_lexical_evidence`.
   - Distinct-EN alias pointing to target `entity_id` -> `withheld_distinct_alias_en`.
   - Branch B (custom `unit_overrides` without `variant_entry_id`): `exact_unit_data_surface` applies when lexical is non-contradictory/non-ambiguous and preserves `base_en=None`/`variant_en=None` when omitted; **withheld** when lexical matches a contradictory canonical entity or is ambiguous (even on exact surface equality!).
   - Branch C (`non_playable_units`): exact surface match (`applied_npc_surface_match`), unambiguous lexical agreement (`not_needed_lexical_agrees` returning pure lexical with `override_kind=None` and `display_ref_*=None`), divergent-EN NPCs (`Akira`/`Labyrista`, `Protagonist`/`Yuuki`), NPC without `entry_id`, and unrelated text (`withheld_no_lexical_evidence`).
   - Suffix `31`/`32`/`61` `unit_background` lookups finding both raw-keyed and base-keyed (`owner_unit_id`) records, verifying `matched_map_key` and `matched_map_key_source`.
   - Parenthetical truth table: bare, empty `()`/`（）`, whitespace-only `(   )`/`（　）` (always `withheld_missing_variant_evidence`), ASCII `(Variant)`, fullwidth `（Variant）`.
   - Real-world full name in `unit_background.unit_name` -> unresolved (`reserved_from_llm_workpack: False`, `requires_manual_review: True`).
   - Alias variation (`ぺコリーヌ（ニューイヤー）` vs `ペコリーヌ（ニューイヤー）`) -> informational `jp_diff_en_agree` (keeps `reserved_from_llm_workpack: True`); `None == None` / `None != "X"` guards on `jp_diff_en_agree` and `en_mismatch_with_unit_data`; orphan `unit_profile` row (`928801`) -> `missing_unit_data` review discrepancy (`reserved_from_llm_workpack: False`).
3. **Discrepancy, orthogonal shared-key & corpus checks**:
   - `existing_translation_mismatch` (review; includes `workspace_entry_id`, `existing_status`; sets `reserved_from_llm_workpack: False`; never overwrites `translations`).
   - `shared_key_translation_divergence` (informational; excludes self; includes `existing_status` and `other_entry_source_sha_matches` computed against the sibling's own `source_sha256`).
   - `unscoped_corpus_disagreement` (informational; selects `f.ownership`; classifies blank RHS as `blank_mapping` rather than `en_disagreement`; excludes scoped entries).
   - Orthogonal shared-key predicates (`has_non_name_exposure`, `has_candidate_en_conflict`, `has_identity_ambiguity`), `candidate_key_en_conflict`, `mixed_resolved_and_unresolved` attaching to all name entries on the key, and `SHARED_EXPOSED` zero propagation.
4. **Cross-profile workspace guard, operational & v2 non-regression checks**:
   - `v3-safe-external-1 extract` -> `v2` CLI `split`, `seed`, `export --dry-run`, `run --backend prepare`, `finish` (and direct `run_full_pipeline` / `run_finish_pipeline`) all fail closed (`GlossaryProfileError`, exit `4`); `status` and `undo` remain unaffected; fresh `v2 extract` writes `provenance.glossary.profile = "v2"` and restores v2 downstream eligibility; legacy snapshots without a profile marker stay v2-eligible.
   - Mixed `v2 -> v3` workspace preserves existing `glossary_terms` and compares existing `translations` without overwrite; `snapshots.provenance_json["glossary"]` records `glossary_terms_sync: "skipped"` and `units_display_source: "v3_composer"`.
   - Repeat `extract` on identical DB/glossary is idempotent (`new_entries == 0`, `unchanged_entries == total_extracted`, byte-identical canonical report `payload` excluding `run_metadata.snapshot_id`); editing the v3 glossary on disk immediately updates `glossary_sha256`.
   - Early `TypeError` in `extract_derived_db` for invalid `glossary` type before any file read or DB open.
   - Post-commit report write failure (`OSError`) records a structured warning in `ExtractResult.warnings` while preserving committed `snapshot_id`.
   - CLI `--json` output of v3 `extract` stays lossless ASCII-safe on `cp1252` stdout; exact v2 non-regression verifying `ExtractResult.to_dict()` gains only `glossary_profile`.

---

### Component 7: Minimal Documentation Update

#### [MODIFY] [README.md]((https://github.com/ImaterialC/Leave-it-to-Mimi/blob/8fddf2dec9794a7882fab08e02d0ba953b0dfaeb/file:///d:/Leave-it-to-Mimi/README.md))

Update line 65 (the RT-02 profile boundary sentence) to reflect the RT-03 boundary, cross-profile workspace guard, and single additive `glossary_profile` key on `v2` `extract --json` output without altering any other section:

```markdown
In RT-03, `v3-safe-external-1` supports read-only `validate-glossary` and `extract` (plus profile-checked `status`); v3 `extract` emits deterministic naming candidate, discrepancy, and shared-key exposure reports without auto-inserting translations or modifying `glossary_terms`, while the remaining 13 M-GCV3-02 downstream commands (`index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`) still fail closed before opening `mimi.db` and also reject `v2` execution against a workspace whose latest snapshot was extracted under `v3-safe-external-1` (run a fresh `v2` `extract` to restore `v2` downstream eligibility; `v2` `extract --json` adds only the `glossary_profile` key). Recovery (`undo`) remains independent of current glossary state and snapshot profile.
```

---

## Verification Plan

### Smart Agent Post-Coding Gate (Strict Stop-After-Coding)

During implementation execution, **Smart Agent stops immediately after core coding, test authoring, and lightweight syntax/compile verification only**:
```powershell
py -3.12 -m py_compile src/mimi/extract/glossary_sync.py src/mimi/runner/pipeline.py src/mimi/extract/relations.py src/mimi/extract/glossary_v3_candidates.py src/mimi/extract/extractor.py src/mimi/extract/__init__.py src/mimi/cli.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py
```
- **Do NOT run `pytest`, `ruff`, or native MasterDB probes during Smart Agent execution.**
- Leave `D:\Leave-it-to-Mimi` changes uncommitted on the dedicated local feature branch created from `origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`, and return exact changed paths, SHA-256 digests, and the **Remaining Tests** handoff below.

### Remaining Tests Handoff (Chores Agent Verification)

All automated test suites, linting, and native MasterDB probes execute under **Chores Agent**:

#### 1. Targeted & Full Automated Tests + Ruff
```powershell
py -3.12 -m pytest -q tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py tests/test_extract_and_delta.py tests/test_runner_pipeline.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v2.py
py -3.12 -m pytest -q
py -3.12 -m ruff check src tests
```

#### 2. Native Windows Read-Only MasterDB Verification (Disposable Temp Workspace)
Run against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (strictly read-only, never mutated) and the pinned upstream `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` extracted to a temp file, targeting a fresh disposable temp `--workspace-db <tmp_ws>` AND explicitly setting **`MIMI_REPORTS_DIR=<tmp_reports_dir>`** in the environment (since `cli.py` has no `--reports-dir` flag) so `D:\Leave-it-to-Mimi\reports\` is never written:
1. Record before/after SHA-256 of `master_cdb_derived.db` (must remain `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`), confirm zero SQLite sidecars (`-wal`/`-shm`/`-journal`) on **MasterDB** (scoped to MasterDB only, not the WAL-mode disposable workspace DB), and confirm zero writes inside `D:\Leave-it-to-Mimi\reports\`.
2. With `MIMI_REPORTS_DIR=<tmp_reports_dir>`, run `py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_v3> --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_ws> extract` twice (and once under stripped non-UTF-8 stdout env):
   - Verify exit code `0`, `glossary_sha256 == 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`, `meta.schema_version == "2"`. Note that `quarantined_non_jp.{json,md}` may also be emitted into `<tmp_reports_dir>`.
   - Verify exact census parity in `<tmp_reports_dir>\v3_naming_candidates.json`: `1,113` resolved naming candidates (`447` `unit_data` + `362` `unit_profile` + `304` `unit_background`), `52` unresolved `unit_background` rows, `18` unresolved non-playable `unit_data` rows, `382` unique candidate keys, `363` keys with `has_non_name_exposure == True` across `6,468` other field occurrences, `0` candidate EN conflicts.
   - Explicitly inspect actual `unit_profile.unit_name` JP strings for `111801`/`121001`/`180401` and glossary entry `1139` (`ドクロ親父`), and record exact `en_mismatch_with_unit_data` and `jp_diff_en_agree` counts. Note in the report that Branch B (custom `unit_overrides` without `variant_entry_id`) has zero native MasterDB coverage and is verified by synthetic tests.
   - Verify `translations` count `== 0`, `translation_history` count `== 0`, `glossary_terms` count `== 0`, zero `voice_summary` keys in `entries.context_json`, and `snapshots.provenance_json.glossary` records `glossary_terms_sync == "skipped"` and `units_display_source == "v3_composer"`.
   - Verify second run has `new_entries == 0`, `unchanged_entries == total_extracted`, and byte-identical canonical report `payload` (excluding `run_metadata.snapshot_id`).
   - Verify `py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --workspace-db <tmp_ws> status` exits `0`.
   - Verify both `v3-safe-external-1` and `v2` downstream commands (e.g. `split` or `export --dry-run`) against `<tmp_ws>` exit `4` (`GLOSSARY_PROFILE_ERROR`).
   - Clean up all disposable temp files/dirs (`<tmp_v3>`, `<tmp_ws>`, `<tmp_reports_dir>`) afterwards.
