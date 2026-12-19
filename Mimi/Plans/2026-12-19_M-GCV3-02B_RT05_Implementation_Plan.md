# M-GCV3-02B (RT-05) Implementation Plan — Snapshot-Bound Workpacks, Anti-Drift Import, Non-Partial Finish Gating & v3 Workpack/Env Wiring

Date: 2026-12-19
From: Antigravity (Plan Mode)
To: Mimi Lead Project AI / Owner
Topic: M-GCV3-02B (RT-05) Implementation Plan
Baseline: `ImaterialC/Leave-it-to-Mimi` `main@b019677323e2e5efa4d103ea4a2a92cf0f74c55f` (local checkout `feat/m-gcv3-02-pre-safety-hardening@719ddf2f224adc8d656e776ced7ed83a5a2733ee`, pre-fetch PR head)
Upstream Pin: `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/CONTRACT.md` §6–§7 revision 1, `docs/glossary/conformance_vectors.json`)
Triage Reference: `ImaterialC/A@9c66628d` (`Mimi/Reviews/2026-12-19_Sandbox_Review_Triage_And_PreHardening_Scope.md`), `ImaterialC/A@4f757e1e` (`Mimi/20261219_sandbox/`)

---

## Goal Description

Implement **M-GCV3-02B (RT-05)** for `ImaterialC/Leave-it-to-Mimi`: turning workpack generation, workspace initialization, response import, validation re-runs, and automated `run`/`finish` pipelines into a **snapshot-bound, generation-unique, drift-proof contract** across both `v2` (default) and `v3-safe-external-1` (explicit opt-in), while resolving all four deferred sandbox safety findings assigned to RT-05 (`P0 #2`, `P0 #3`, `P1 #8`, `P1 #10`):

1. **Snapshot-bound workpacks & fresh generation-specific identity (`src/mimi/workpack/binding.py`, `splitter.py`)**:
   - Replace mutable positional workpack IDs (`{cat}_{label}_p01` + `ON CONFLICT DO UPDATE` + `DELETE FROM workpack_items`) with **immutable, generation-specific IDs** (`{base}_p{batch:02d}_g{seq:04d}_{binding_sha256[:12]}`) backed by a monotonic sequence (`meta['workpack_generation_seq']`) and an immutable SQLite binding ledger (`meta['workpack_binding:<workpack_id>']`) — preserving `SCHEMA_VERSION = "2"` with **zero SQLite schema version bump**.
   - Compute a deterministic 64-hex `binding_sha256` over the full pack contract: profile, contract revision, active `snapshot_id`, `db_sha256`, `glossary_sha256`, matcher version, policy config digest, category/unit/scope/batch index, serialized `relevant_glossary`, `speaker_profile` (`None` for v3), representative entries, and every deduplicated linked occurrence (`entry_id`, `source_sha256`, `prior_en_sha256`, `prior_status`, `prior_origin`, `context_sha256`, `last_snapshot_id`, `glossary_context`, `reserved_from_llm_workpack`).
   - Retain historical manifests under `workpacks/generations/MANIFEST_{generation_id}.json` alongside the active `workpacks/MANIFEST.json` and track explicit `parent_workpack_ids` on repair splits.
2. **Consumption of RT-03 per-`entry_id` reservation & RT-04 pre-dedup matching / bounded re-batching (`splitter.py`, `glossary_sync.py`)**:
   - Always select `e.last_snapshot_id`, `t.origin`, and `t.source_sha256` in `splitter.py` (closing `P1 #10` where omitting `last_snapshot_id` silently disabled RT-03 reservation).
   - Add `inspect_latest_workspace_snapshot()` / `require_workspace_snapshot_profile()` in `glossary_sync.py` so `v3-safe-external-1` `split` and `import` require an active `v3-safe-external-1` snapshot whose `glossary.sha256` matches the loaded `GlossarySnapshot.sha256` and whose `last_snapshot_id` matches every eligible `ACTIVE` entry (fail-closed on drift/mismatch).
   - Wire `v3` `split_workpacks()` directly into RT-04's `prepare_v3_workpack_items()` (excluding RT-03 reserved `entry_id`s BEFORE dedup while keeping shared-key non-name rows eligible), `plan_v3_workpack_batches()` (zero silent 60-term truncation), `sanitize_v3_entry_context()` (stripping `glossary_v3_name`, `voice_summary`, `speaker_profile`), `serialize_v3_relevant_glossary()`, and `render_v3_glossary_prompt_block()` (dynamically fenced, backtick-escaped reference-data block per Contract §6).
3. **Strict response membership, zero writes on drift (including token-free replies) & protection of approved/human translations and history (`importer.py`, `store.py`, `validator.py`, `cli.py`)**:
   - Harden `extract_json_payload` and `_normalize_response_items`: reject duplicate JSON keys, loose prose slicing, multi-fence Markdown, non-string translations (e.g. `42`), duplicate `entry_id`s, ambiguous containers, and unpaired surrogates; require explicit `workpack_id` + `binding_sha256` + object root for `v3-safe-external-1` responses (and enforce exact match whenever `binding_sha256` is supplied on `v2` responses).
   - Run complete **pre-write preflight** inside `BEGIN IMMEDIATE` before ANY `upsert_translation` or `UPDATE workpacks`: verify workpack existence, non-`VALIDATED` status, snapshot/glossary/binding digest parity, exact membership in `workpack_items`, zero duplicate workpack responses or cross-pack target overlaps, non-corrupted `linked_entries_json`, and for **every linked target**: `presence_status == 'ACTIVE'`, exact `source_sha256`, exact `prior_en_sha256`/`prior_status`/`prior_origin`, exact `context_sha256`, `last_snapshot_id`, v3 non-reserved + context parity, and non-protected (`status != 'APPROVED'` and `origin != 'human'`) status — unconditionally including **token-free replies** (Contract §7 `snapshot-drift` & `token-free-session-mismatch`).
   - Add defense-in-depth `ProtectedTranslationError` in `WorkspaceStore.upsert_translation()` blocking non-human overwrites of `APPROVED`/`human` rows before `translation_history` or `translations` is touched.
   - Fix `cli.py` `cmd == "validate"` (`P0 #3`): select `t.source_sha256 AS tl_source_sha256`, pass `expected_source_sha=tl_source_sha256`, and never overwrite `translations.source_sha256` or auto-promote drifted rows.
4. **Safe non-partial `finish` / `run` / `import` gating (`importer.py`, `pipeline.py`, `backends.py`, `cli.py`)**:
   - Partial direct imports (`require_complete_packs=False`) mark workpacks `IMPORTED`, **never** `VALIDATED`.
   - `run_finish_pipeline` and `run_full_pipeline` enforce `expected_packs` (validated against `MANIFEST.json` and `meta['workpack_latest_generation']`) + `require_complete_packs=True` (whole-batch all-or-nothing preflight: any parse error, missing pack, partial pack, drift, or invalid file results in **zero DB writes**, **zero export/apply**, and a non-zero exit code).
   - `AgentCLIBackend` reports missing manifest targets and exposes `{binding_sha256}`.
5. **Non-full-glossary, non-voice `env-init` & prompt generation (`env_builder.py`, `splitter.py`)**:
   - For `v3-safe-external-1`, `build_translation_environment()` never copies full `glossary.json` (and cleans stale `glossary/glossary.json`, `glossary/character_voices.json`, and `rules/*voice*.md` such as `04-character-voices.md`), writes minimal `glossary/SNAPSHOT_META.json`, and generates non-voice, non-full-glossary `AGENTS.md`, `GEMINI.md`, and `prompts/` specifying the exact `workpack_id` + `binding_sha256` response contract and untrusted-data handling.

---

## User Review Required

> [!IMPORTANT]
> **Decision 1 — CLI v3 Profile Unlock Boundary for RT-05**
> - **Proposed (Recommended):** Move **`split`** and **`env-init`** from the 13 held v3 commands into explicit dual-profile (`v2` & `v3-safe-external-1`) CLI support — strictly gated by pre-validated `GlossarySnapshot`, existing `v3-safe-external-1` workspace snapshot matching `glossary.sha256` (zero DB creation on absent workspace), and zero `glossary_terms` mutation.
> - Keep the remaining **11 downstream CLI commands** (`index-tl`, `sync-edits`, `seed`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`) plus direct `run_full_pipeline` / `run_finish_pipeline` **strictly HELD (`rc == 4`, `GLOSSARY_PROFILE_ERROR`)** until **RT-06** (Gate 5 `AvoidRule` + receipt-bound warning review + raw RHS `XU003`) and **RT-07** (shared-key export planner safety) land.
> - **Python library support:** `import_responses()` and `validate_translation()` accept `GlossarySnapshot` in RT-05 (running full RT-05 anti-drift/membership preflight + Gates 1–4, 6–7 + fixed `TL_NOTE_LEAK` + Contract §5 `XU003` token-leak guard) so the full `extract -> split -> env-init -> import_responses` v3 anti-drift lifecycle is exhaustively tested offline without lifting the CLI `import` hold before RT-06.
> - *Alternative:* If the owner prefers keeping all 13 CLI commands (including `split` and `env-init`) held until RT-06/RT-07, only the 2 lines in `cli.py` command classification change while all library/v2 hardening stays identical.

> [!IMPORTANT]
> **Decision 2 — Response `binding_sha256` & Workpack ID Compatibility Policy (`v2` vs `v3-safe-external-1`)**
> 1. **Fresh generation-specific workpack IDs for both `v2` and `v3`:** `{base}_p{batch:02d}_g{seq:04d}_{binding_sha256[:12]}` (e.g. `items_Items_p01_g0001_a1b2c3d4e5f6`). Existing tests match by unit ID substring (`"103601" in wp_id`) or read IDs from `SplitResult`/`MANIFEST.json`/`workpack_items`, so all existing tests stay compatible while positional ID reuse (`P0 #3`) is eliminated for both profiles.
> 2. **Mandatory vs optional `binding_sha256` in response JSON:**
>    - **`v3-safe-external-1`**: Response JSON **MUST** be a JSON object containing `"workpack_id"`, `"binding_sha256"` (exact 64-hex match), and `"translations"` (fail-closed otherwise).
>    - **`v2`**: Prompts emit `"binding_sha256"` in Required Output Format; if present in a response it **MUST** match the stored 64-hex `binding_sha256` exactly; if omitted (backward compatibility with existing `v2` callers/tests), the generation-specific `workpack_id` + full stored `WorkpackBindingRecord` live-DB checks (`snapshot_id`, `db_sha256`, `glossary_sha256`, `source_sha256`, `prior_en_sha256`, `prior_status`, `prior_origin`, `context_sha256`, membership, protected guard) still run unconditionally.
> 3. **Legacy pre-RT-05 `v2` workpacks** (rows already in `workpacks` with no `meta['workpack_binding:<wp_id>']` entry): accepted ONLY for `v2` empty untranslated slots (or identical repeat text), with strict membership, `ACTIVE` + `source_sha256`, and `APPROVED`/`human` protection; **rejected** for `v3-safe-external-1` and rejected whenever an existing differing translation is present.

> [!WARNING]
> **Hard Scope & Isolation Boundary (RT-05 vs RT-06 / RT-07)**
> - **Not modified in RT-05:** `src/mimi/db/schema.sql` (`SCHEMA_VERSION = "2"` unchanged), M-GCV3-01A..01D modules (`glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_candidates.py`), RT-04 modules (`glossary_v3_matcher.py`, `v3_batching.py`), and `src/mimi/xuat/` (`exporter.py`, `archiver.py`, `ownership.py`, `simulator.py`, `indexer.py`, `seeder.py`, `codec.py`).
> - Full v3 Gate 5 (`AvoidRule` evaluation, receipt-bound warning review, raw XUnity file RHS `XU003`, tag nesting) stays strictly in **RT-06 (M-GCV3-02C)**.
> - Shared-key export planner safety, crash-recoverable apply (`IN_PROGRESS` manifest), and staged-delete simulator parity stay strictly in **RT-07 (M-GCV3-02D)**.

---

## Architecture Overview

```mermaid
flowchart TD
    Snap["snapshots (latest_snapshot)\nprofile + snapshot_id + db_sha256 + glossary.sha256"] --> Inspect["inspect_latest_workspace_snapshot\nrequire_workspace_snapshot_profile"]

    Inspect -->|"profile + digest verified"| Split["split_workpacks (v2 | v3-safe-external-1)"]
    Split -->|"1. Exclude APPROVED / origin='human'\nBEFORE dedup"| Elig["Eligible active rows\n(incl. last_snapshot_id, prior_origin, prior_en)"]
    Elig -->|"v3"| V3Prep["RT-04 prepare_v3_workpack_items\n(RT-03 per-entry_id reservation BEFORE dedup,\nper-occurrence unmasked match, union terms)"]
    V3Prep --> V3Plan["RT-04 plan_v3_workpack_batches\n(max_entries, max_jp_chars, max_terms_per_batch;\nZERO 60-term truncation)"]
    Elig -->|"v2"| V2Plan["v2 dedup + sibling bundle chunking"]

    V3Plan & V2Plan --> Bind["binding.py: WorkpackBindingRecord\n- allocate monotonic generation_id (g0001..)\n- compute 64-hex binding_sha256\n- workpack_id = base_pNN_gGGGG_hash12"]

    Bind --> Persist["Single BEGIN IMMEDIATE tx:\n- INSERT INTO workpacks (no overwrite)\n- INSERT INTO workpack_items (per-link baselines)\n- INSERT INTO meta['workpack_binding:<wp_id>']\n- Write .workpack.json, .prompt.md,\n  MANIFEST.json & generations/MANIFEST_gGGGG.json"]

    Resp["responses/*.json | *.md"] --> Parse["Strict extract_json_payload +\n_normalize_response_items\n(unique keys, single fence, typed strings,\nno duplicate IDs, binding_sha256)"]

    Parse --> Preflight["Whole-batch + per-pack preflight (BEGIN IMMEDIATE)\nBEFORE ANY DB WRITE:\n1. Duplicate wp_id / cross-pack target conflict check\n2. Snapshot profile/id/db_sha256/glossary_sha256 parity\n3. binding_sha256 + workpack status != VALIDATED\n4. Exact membership in workpack_items\n5. Per-linked-target: ACTIVE, source_sha256,\n   prior_en/status/origin/context_sha256,\n   last_snapshot_id, non-reserved (v3),\n   NOT APPROVED / NOT origin='human'\n   (runs unconditionally incl. token-free replies)"]

    Preflight -->|"ANY violation\n(or missing/partial pack when\nrequire_complete_packs=True)"| Reject["ZERO writes to translations,\ntranslation_history, workpacks;\nblock finish/run export"]
    Preflight -->|"ALL clean"| Validate["validate_translation (Gates 1-7)\n+ store.upsert_translation\n(ProtectedTranslationError defense-in-depth)"]
    Validate -->|"all clean & complete"| Valid["workpacks.status = 'VALIDATED'"]
    Validate -->|"partial or flagged"| Imp["workpacks.status = 'IMPORTED'\n(finish/run stops before export)"]
```

---

## Proposed Changes

### Unchanged Files (Verified No Modification in RT-05)

- `src/mimi/db/schema.sql` (`SCHEMA_VERSION = "2"` preserved; uses existing `meta`, `workpacks`, `workpack_items`, `snapshots`)
- `src/mimi/extract/glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_candidates.py`, `glossary_v3_matcher.py`
- `src/mimi/workpack/v3_batching.py` (consumed directly without modification)
- `src/mimi/xuat/*` (`exporter.py`, `archiver.py`, `ownership.py`, `simulator.py`, `indexer.py`, `seeder.py`, `codec.py`, `patterns.py`, `lookup_forms.py`)

---

### Component 1: Snapshot Provenance Verification & Store-Level Protected Translation Guard

#### [MODIFY] [glossary_sync.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/extract/glossary_sync.py)
#### [MODIFY] [__init__.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/extract/__init__.py)

1. Add immutable `WorkspaceSnapshotInfo` and centralized fail-closed snapshot inspection helpers:
   ```python
   _SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")

   @dataclass(frozen=True, slots=True)
   class WorkspaceSnapshotInfo:
       snapshot_id: int
       db_sha256: str
       game_version: str
       profile: str
       glossary_sha256: str
       contract_revision: int | None
       schema_version: int | None
       created_at: str


   def inspect_latest_workspace_snapshot(store: WorkspaceStore) -> WorkspaceSnapshotInfo | None:
       """Parse and validate the latest workspace snapshot's glossary provenance (fail-closed)."""
       snap = store.latest_snapshot()
       if snap is None:
           return None
       try:
           prov = json.loads(snap["provenance_json"])
       except (TypeError, ValueError, KeyError) as exc:
           raise GlossaryProfileError(
               f"Workspace latest snapshot (snapshot_id={snap.get('snapshot_id')}) has unreadable provenance_json"
           ) from exc
       if not isinstance(prov, dict):
           raise GlossaryProfileError(
               f"Workspace latest snapshot (snapshot_id={snap.get('snapshot_id')}) has non-object provenance_json"
           )
       if "glossary" not in prov:
           return WorkspaceSnapshotInfo(
               snapshot_id=int(snap["snapshot_id"]),
               db_sha256=str(snap["db_sha256"]),
               game_version=str(snap.get("game_version") or ""),
               profile=GLOSSARY_PROFILE_V2,
               glossary_sha256="",
               contract_revision=None,
               schema_version=2,
               created_at=str(snap["created_at"]),
           )
       glossary_meta = prov["glossary"]
       if not isinstance(glossary_meta, dict) or not isinstance(glossary_meta.get("profile"), str):
           raise GlossaryProfileError(
               f"Workspace latest snapshot (snapshot_id={snap.get('snapshot_id')}) has malformed glossary profile marker"
           )
       snap_profile = validate_glossary_profile(glossary_meta["profile"])
       if snap_profile == GLOSSARY_PROFILE_V3:
           sha = glossary_meta.get("sha256")
           crev = glossary_meta.get("contract_revision")
           sver = glossary_meta.get("schema_version")
           if (
               type(sha) is not str
               or not _SHA256_HEX_RE.match(sha)
               or type(crev) is not int
               or crev != 1
               or type(sver) is not int
               or sver != 3
           ):
               raise GlossaryProfileError(
                   f"Workspace latest v3 snapshot (snapshot_id={snap.get('snapshot_id')}) "
                   "has malformed glossary digest/version provenance"
               )
           return WorkspaceSnapshotInfo(
               snapshot_id=int(snap["snapshot_id"]),
               db_sha256=str(snap["db_sha256"]),
               game_version=str(snap.get("game_version") or ""),
               profile=snap_profile,
               glossary_sha256=sha,
               contract_revision=crev,
               schema_version=sver,
               created_at=str(snap["created_at"]),
           )
       return WorkspaceSnapshotInfo(
           snapshot_id=int(snap["snapshot_id"]),
           db_sha256=str(snap["db_sha256"]),
           game_version=str(snap.get("game_version") or ""),
           profile=snap_profile,
           glossary_sha256=str(glossary_meta.get("sha256") or ""),
           contract_revision=None,
           schema_version=2,
           created_at=str(snap["created_at"]),
       )


   def require_workspace_snapshot_profile(
       store: WorkspaceStore,
       *,
       expected_profile: str,
       operation: str,
       expected_glossary_sha256: str | None = None,
       require_snapshot: bool = False,
   ) -> WorkspaceSnapshotInfo | None:
       """Enforce bidirectional workspace snapshot profile & digest parity (fail-closed)."""
       validated = validate_glossary_profile(expected_profile)
       info = inspect_latest_workspace_snapshot(store)
       if info is None:
           if require_snapshot:
               raise GlossaryProfileError(
                   f"Operation {operation!r} under profile {validated!r} requires an extracted "
                   "workspace snapshot (run 'extract' with the matching glossary profile first)"
               )
           return None
       if info.profile != validated:
           raise GlossaryProfileError(
               f"Workspace latest snapshot (snapshot_id={info.snapshot_id}) was extracted under "
               f"glossary profile {info.profile!r}; operation {operation!r} requested {validated!r}"
           )
       if expected_glossary_sha256 is not None and info.glossary_sha256 != expected_glossary_sha256:
           raise GlossaryProfileError(
               f"Workspace latest snapshot (snapshot_id={info.snapshot_id}) is bound to glossary "
               f"sha256={info.glossary_sha256!r}, but loaded glossary has sha256={expected_glossary_sha256!r} "
               f"(re-run 'extract' under {validated!r} before {operation!r})"
           )
       return info
   ```
2. Keep `require_v2_workspace_snapshot(store, *, operation: str) -> None` delegating to `require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V2, operation=operation, require_snapshot=False)`.
3. Export `WorkspaceSnapshotInfo`, `inspect_latest_workspace_snapshot`, and `require_workspace_snapshot_profile` from `mimi.extract`.

#### [MODIFY] [store.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/db/store.py)
#### [MODIFY] [__init__.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/db/__init__.py)

1. Define `class ProtectedTranslationError(ValueError):` for defense-in-depth protection of `APPROVED` and `human`-origin rows.
2. Harden `WorkspaceStore.upsert_translation`:
   - Add keyword parameter `allow_overwrite_protected: bool = False`.
   - Before inserting into `translation_history` or mutating `translations`, check `existing`:
     ```python
     if (
         existing is not None
         and (existing["status"] == "APPROVED" or existing["origin"] == "human")
         and origin != "human"
         and not allow_overwrite_protected
     ):
         raise ProtectedTranslationError(
             f"Refusing non-human overwrite (origin={origin!r}) of protected translation "
             f"for entry_id={entry_id!r} (status={existing['status']!r}, origin={existing['origin']!r})"
         )
     ```
   - Preserve origin transitions in `translation_history` too (`or existing["origin"] != origin`), while ensuring a rejected overwrite writes **zero** rows to `translation_history` and **zero** updates to `translations`.
   - Keep `SCHEMA_VERSION = "2"` untouched.

---

### Component 2: Immutable Workpack Binding Contract

#### [NEW] [binding.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/workpack/binding.py)
#### [MODIFY] [__init__.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/workpack/__init__.py)

Shared stdlib-only contract module consumed by `splitter.py`, `importer.py`, and `pipeline.py`:

```python
BINDING_SCHEMA_VERSION = 1
WORKPACK_BINDING_META_PREFIX = "workpack_binding:"
WORKPACK_GENERATION_SEQ_KEY = "workpack_generation_seq"
WORKPACK_LATEST_GENERATION_KEY = "workpack_latest_generation"
MATCHER_VERSION_V2 = "v2-substring-1"
MATCHER_VERSION_V3 = "v3-rt04-1"
PROTECTED_STATUSES: frozenset[str] = frozenset({"APPROVED"})
PROTECTED_ORIGINS: frozenset[str] = frozenset({"human"})
```

1. **Data Models (`@dataclass(frozen=True, slots=True)`)**:
   - `LinkedTargetBinding`: `entry_id`, `source_sha256`, `prior_en_sha256`, `prior_status`, `prior_origin`, `context_sha256`, `last_snapshot_id`, `glossary_context: str | None = None`, `reserved_from_llm_workpack: bool = False`.
   - `WorkpackBindingRecord`: `binding_schema_version`, `workpack_id`, `generation_id`, `binding_sha256`, `prompt_sha256`, `profile`, `contract_revision`, `snapshot_id`, `db_sha256`, `glossary_sha256`, `matcher_version`, `policy_config_sha256`, `category`, `unit_id`, `owner_scope`, `batch_index`, `representative_entry_ids: tuple[str, ...]`, `linked_entry_count: int`, `parent_workpack_ids: tuple[str, ...]`, `created_at: str`.
2. **Canonical Hashing & ID Construction**:
   - `canonical_json_bytes(obj: Any) -> bytes` (`sort_keys=True, ensure_ascii=False, separators=(",", ":")`).
   - `compute_binding_sha256(payload: Mapping[str, Any]) -> str`: deterministic 64-hex SHA-256 over the full binding payload (excluding `workpack_id`, `created_at`, `prompt_sha256`).
   - `compute_v2_glossary_sha256(glossary: GlossaryBundle) -> str`: hashes raw bytes of `glossary.source_path` when `is_file()`, else canonical JSON of sorted characters/terms/variants/voices/forbidden_rhs_patterns so in-memory test bundles still get deterministic digests.
   - `format_workpack_id(base_prefix: str, *, batch_index: int, generation_id: str, binding_sha256: str) -> str`: truncates sanitized `base_prefix` to at most 64 chars so the immutable suffix `_p{batch_index:02d}_{generation_id}_{binding_sha256[:12]}` is always preserved intact and Windows path lengths stay compact.
3. **Transactional SQLite Persistence (Zero Schema Bump)**:
   - `allocate_generation_id(conn) -> str`: inside an active `BEGIN IMMEDIATE` transaction, atomically increments `meta['workpack_generation_seq']` and returns `f"g{seq:04d}"`.
   - `save_workpack_binding(conn, record: WorkpackBindingRecord) -> None`: strict `INSERT INTO meta(key, value)` (no `ON CONFLICT DO UPDATE` — guarantees immutability of issued workpack records).
   - `load_workpack_binding(conn, workpack_id: str) -> WorkpackBindingRecord | None`: parses with duplicate-key rejection (`object_pairs_hook`), validates exact types (`bool` rejected for `int`), verifies `record.workpack_id == workpack_id` and 64-hex `binding_sha256`; returns `None` only when key is absent (legacy pre-RT-05 v2 pack); raises `ValueError` on corrupted JSON.
   - `save_latest_generation_meta(conn, payload: Mapping[str, Any]) -> None` / `load_latest_generation_meta(conn) -> dict[str, Any] | None`: persists latest generation summary (`generation_id`, `profile`, `snapshot_id`, `glossary_sha256`, `workpack_ids`) in `meta['workpack_latest_generation']` so `run_finish_pipeline` can cross-check `MANIFEST.json` against trusted SQLite state.
   - `is_protected_translation(status: str | None, origin: str | None) -> bool`.

---

### Component 3: Snapshot-Bound Dual-Profile Workpack Splitter

#### [MODIFY] [splitter.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/workpack/splitter.py)

1. **Additive `SplitResult` fields**:
   - `generation_id: str = ""`
   - `glossary_profile: str = GLOSSARY_PROFILE_V2`
   - `snapshot_id: int | None = None`
   - `glossary_sha256: str = ""`
   - `skipped_reserved_name_entries: int = 0`
   - `skipped_protected_entries: int = 0`
   (All included in `to_dict()`, keeping existing keys unchanged.)
2. **Signature & Profile/Snapshot Validation**:
   - Accept `glossary: GlossaryBundle | GlossarySnapshot` and optional `parent_workpack_ids: Sequence[str] | None = None`.
   - For `GlossarySnapshot` (`v3-safe-external-1`):
     - Call `snap_info = require_workspace_snapshot_profile(store, expected_profile=glossary.profile, operation="split_workpacks", expected_glossary_sha256=glossary.sha256, require_snapshot=True)`.
     - Set `active_glossary_sha256 = glossary.sha256`.
   - For `GlossaryBundle` (`v2`):
     - Call `snap_info = require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V2, operation="split_workpacks", require_snapshot=False)`.
     - Set `active_glossary_sha256 = compute_v2_glossary_sha256(glossary)`.
3. **Complete SQL Selection (`P1 #10` fix + prior-state baselines)**:
   - Add `e.last_snapshot_id`, `COALESCE(t.origin, '') AS prior_origin`, and `COALESCE(t.source_sha256, '') AS prior_source_sha256` to the `SELECT` query.
4. **Pre-Dedup Filtering (Protected & RT-03 Reservation)**:
   - Exclude any row where `is_protected_translation(row["tl_status"], row["prior_origin"])` **before** deduplication (`skipped_protected_entries += 1`, adding a structured warning if `> 0`) so protected human/approved rows never enter any workpack or `linked_entries_json`.
   - For `v3`:
     - Verify every eligible active row has `type(row["last_snapshot_id"]) is int and row["last_snapshot_id"] == snap_info.snapshot_id`; fail closed with `GlossaryV3Error("snapshot_mismatch", ...)` on any stale/missing `last_snapshot_id`.
     - Call RT-04's `prepare_v3_workpack_items(eligible_rows, snapshot=glossary, active_snapshot_id=snap_info.snapshot_id, covered_ids=covered_ids, include_skill_action_regex=include_skill_action_regex)` — enforcing RT-03 per-`entry_id` reservation BEFORE dedup, keeping shared-key non-name rows eligible, and matching every occurrence individually with its resolved `GlossaryContext`.
     - Group `PreparedV3Item`s into atomic sibling bundles by `(category, uid, grp_label)` -> `record_group_key`, apply `--limit` at atomic bundle boundaries, and plan batches via `plan_v3_workpack_batches(bundles, split_config=split_config)` (zero silent 60-term truncation; append planner warnings).
     - Set `speaker_profile = None` (never call `resolve_voice`), sanitize each entry's context via `sanitize_v3_entry_context(ctx)` (stripping `glossary_v3_name`, `voice_summary`, `speaker_profile`), and attach read-only `sibling_en` when present.
   - For `v2`:
     - Retain existing v2 deduplication, sibling bundle chunking, `resolve_voice`, and `match_relevant_terms` while populating full per-linked-entry baselines (`entry_id`, `source_sha256`, `prior_en_sha256`, `prior_status`, `prior_origin`, `context_sha256`, `last_snapshot_id`) inside `linked_entries_json` (keeping `linked_entries_json` as a JSON `list[dict]` for full backward compatibility with `tests/test_phase6_regressions.py`).
5. **Fresh Generation ID, Binding Digest & Immutable Persistence**:
   - Inside `with store.transaction() as conn:`:
     - Allocate `generation_id = allocate_generation_id(conn)`.
     - For each batch:
       - Build canonical binding payload (`binding_schema_version`, `profile`, `contract_revision`, `snapshot_id`, `db_sha256`, `glossary_sha256`, `matcher_version`, `policy_config_sha256`, `category`, `unit_id`, `owner_scope`, `batch_index`, `speaker_profile`, `relevant_glossary`, `entries` with full per-linked-target fingerprints).
       - Compute `binding_sha256 = compute_binding_sha256(binding_payload)`.
       - Derive `wp_id = format_workpack_id(base_prefix, batch_index=batch_idx, generation_id=generation_id, binding_sha256=binding_sha256)`.
       - Render `.workpack.json` (including `"binding_sha256"`, `"generation_id"`, `"snapshot_binding": {...}`, `"parent_workpack_ids"`) and `.prompt.md` (for v3: `_render_v3_prompt_md` using `render_v3_glossary_prompt_block` + backtick-escaped dynamically fenced `Entries to Translate` + zero voice section + `workpack_id` & `binding_sha256` output schema; for v2: `_render_prompt_md` updated with `binding_sha256` header & output schema).
       - Compute `prompt_sha256 = sha256_text(prompt_text)`.
       - Execute strict `INSERT INTO workpacks(...)` (NO `ON CONFLICT DO UPDATE`!), strict `INSERT INTO workpack_items(...)` (NO `DELETE FROM workpack_items`!), and `save_workpack_binding(conn, binding_record)`.
     - Call `save_latest_generation_meta(conn, ...)` recording the new generation's ID, profile, snapshot, glossary digest, and ordered `workpack_ids`.
   - Write `workpacks/MANIFEST.json` AND archived immutable `workpacks/generations/MANIFEST_{generation_id}.json`.
   - When `clean_stale=True`, prune ONLY `.workpack.json` / `.prompt.md` files for `VALIDATED` packs (never delete DB history or `generations/MANIFEST_*.json`).

---

### Component 4: Non-Full-Glossary, Non-Voice Workspace Environment Builder

#### [MODIFY] [env_builder.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/workpack/env_builder.py)

1. Update signature: `glossary: GlossaryBundle | GlossarySnapshot`.
2. **When `isinstance(glossary, GlossarySnapshot)` (`v3-safe-external-1`)**:
   - **No full glossary copy**: Never copy `glossary.json`; actively remove stale `workspace/glossary/glossary.json` and `workspace/glossary/character_voices.json` if present.
   - Write minimal `workspace/glossary/SNAPSHOT_META.json` (`profile`, `schema_version`, `contract_revision`, `glossary_sha256`, `updated_at`, `full_glossary_omitted: true`, `voice_profiles_omitted: true`).
   - **No voice rules**: When copying `priconne_tl_root/.agent/rules/*.md`, skip any voice rule file (`"voice" in rule_file.name.lower()`, e.g. `04-character-voices.md`) and remove any stale `*voice*.md` from `workspace/rules/`.
   - Render dedicated non-voice, non-full-glossary `_v3_agents_md_content(glossary)`, `_v3_parallel_web_ai_guide()`, and `_v3_autonomous_agent_prompt()`:
     - Explicitly forbid emitting placeholder tokens (`[[G_...]]`), loading a full glossary, or inventing character voice tics / speaker identity from display names.
     - Explicitly state that every workpack embeds 100% of its batch-matched `relevant_glossary` (zero truncation) as non-instructional reference data only.
     - Document the exact required response JSON schema including both `"workpack_id"` and `"binding_sha256"`.
   - Return structured summary with `"profile": glossary.profile`, `"glossary_sha256": glossary.sha256`, `"full_glossary_copied": False`, `"voice_profiles": 0`, `"rules_copied"`, `"rules_excluded"`.
3. **When `isinstance(glossary, GlossaryBundle)` (`v2`)**:
   - Preserve full v2 `glossary/glossary.json` copy, `rules_copied`, and existing return keys (`glossary_characters`, `glossary_terms`, `voice_profiles`) for zero v2 regressions.
   - Remove stale `SNAPSHOT_META.json` if present from a prior v3 run.
   - Update v2 prompt templates to document `"binding_sha256"` and non-partial `finish` gating.

---

### Component 5: Strict Anti-Drift Response Importer & Validator Gate 1 / Interim v3 Support

#### [MODIFY] [validator.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/workpack/validator.py)

1. **Gate 1 fix**: Change `if expected_source_sha and expected_source_sha != source_sha:` to `if expected_source_sha is not None and expected_source_sha != source_sha:` so even blank/corrupted stored hashes cannot silently bypass `SOURCE_DRIFT`.
2. **Dual-profile signature (`glossary: GlossaryBundle | GlossarySnapshot`)**:
   - Keep `GlossaryBundle` (`v2`) Gate 5 logic 100% unchanged.
   - For `GlossarySnapshot` (`v3-safe-external-1`), execute Gates 1, 2, 3, 4, 6, 7 identically plus the fixed Contract §5 safety floor in Gate 5:
     - Fixed `TL_NOTE_LEAK`: `_TL_NOTE_RE = re.compile(r"\bTL\s*Note\s*:", re.IGNORECASE)` -> `ERROR`.
     - Fixed Contract §5 `XU003` placeholder leak regex (default flags, NO `IGNORECASE`/`ASCII`):
       ```python
       _V3_XU003_LEAK_RE = re.compile(
           r"\[\[[Gg]_[^\]]*\]\]|\[\[[Gg]_|"
           r"(?<![A-Za-z0-9_])[Gg]_[A-Za-z]+_\d{4,}(?::[A-Za-z0-9_]+)?(?![A-Za-z0-9_])"
       )
       ```
       Match -> `ValidationFinding(5, "XU003_TOKEN_LEAK", "ERROR", ...)`.
     - (Full per-entry `AvoidRule` evaluation, receipt-bound warning review, raw XUnity file RHS scanning, and tag nesting remain scoped to **RT-06**.)

#### [MODIFY] [importer.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/workpack/importer.py)

1. **Additive `ImportResult` fields**:
   - `partial_packs: int = 0`
   - `rejected_packs: int = 0`
   - `drift_rejections: list[str] = field(default_factory=list)`
2. **Strict Parsing (`extract_json_payload` & `_normalize_response_items`)**:
   - Reject files `> 16 MiB` or empty/whitespace-only files.
   - Parse with `object_pairs_hook=_unique_object` (reject duplicate JSON keys).
   - Accept raw JSON OR Markdown containing **exactly one** fenced JSON block (`len(blocks) == 1`); remove loose outer `{...}` / `[...]` prose slicing (`P0 #2`).
   - Require unique non-empty exact `str` `entry_id`s (`type(eid) is str`) and exact `str` translations (`type(en) is str`, UTF-8 encodable; rejects `42`, `None`, `bool`, lists/dicts).
   - Reject ambiguous `"translations"` + `"entries"` or `"en"` + `"translation"`.
   - Extract optional `"binding_sha256"` (if present must be 64-hex lowercase `str`).
   - For `v3` (`isinstance(glossary, GlossarySnapshot)`): require root JSON `dict` with explicit string `"workpack_id"`, explicit 64-hex `"binding_sha256"`, and `"translations"` list (no filename-stem fallback or shorthand mapping).
3. **Whole-Batch & Per-Response Preflight (`_preflight_response`, inside `BEGIN IMMEDIATE`)**:
   - Before processing files, verify workspace snapshot matches supplied glossary profile & digest (`require_workspace_snapshot_profile(..., require_snapshot=is_v3, expected_glossary_sha256=glossary.sha256 if is_v3 else None)`).
   - If `responses_dir` has no `.json`/`.md` files: if `expected_packs`, return `parse_errors=[f"Missing responses for {len(expected_packs)} expected workpack(s)"]` (fixing empty-dir gap!).
   - Phase 1 (parse & classify ALL files before writing anything):
     - Any parse/normalization error records in `parse_errors` (`rejected_packs += 1`).
     - If `expected_packs is not None` and `wp_id not in expected_packs`: skip cleanly (allows older responses in `responses/` without interfering with current-generation `finish`/`run`).
     - Detect duplicate responses targeting the same `wp_id` across files -> reject ALL files for that `wp_id` (`"Multiple responses for one workpack"`).
   - Phase 2 (preflight ALL parsed candidate packs against live DB inside `BEGIN IMMEDIATE` BEFORE any `upsert_translation` or `UPDATE workpacks`):
     - Verify `workpacks` row exists, `status != 'VALIDATED'`, and `workpack_items` is non-empty.
     - Load `binding = load_workpack_binding(conn, wp_id)`:
       - For `v3`: `binding` MUST exist, `binding.profile == glossary.profile`, `binding.contract_revision == glossary.contract_revision`, `binding.glossary_sha256 == glossary.sha256`, `response_binding_sha256 == binding.binding_sha256`, live `latest_snap` matches `(profile, snapshot_id, db_sha256, glossary_sha256)`, and `set(binding.representative_entry_ids) == set(meta.keys())`.
       - For `v2`: if `binding` exists, verify `binding.profile == "v2"`, optional `response_binding_sha256 == binding.binding_sha256`, `binding.glossary_sha256 == compute_v2_glossary_sha256(glossary)`, live `latest_snap` matches `(profile, snapshot_id, db_sha256)` when `binding.snapshot_id is not None`, and `set(binding.representative_entry_ids) == set(meta.keys())`; if `binding` is `None` (legacy pre-RT-05 v2), reject if `response_binding_sha256` was provided.
     - Strict response membership: every `eid` in `pairs` MUST be in `meta`; `complete = (len(pairs) == len(meta))`.
     - If `require_complete_packs` and not `complete`: reject with `"Partial response rejected (require_complete_packs=True)"` and increment `partial_packs`.
     - Per-item & per-linked-occurrence verification (runs unconditionally, including **token-free replies**):
       - Parse `linked_entries_json` strictly (`_unique_object`); non-list/malformed JSON/empty list on bound pack -> reject.
       - Verify representative `(eid, item["source_sha256"])` is present in `linked`.
       - For EVERY `link` in `linked`:
         - Unique `entry_id` within response AND across all packs in this import batch (`claimed_targets`).
         - Live row exists and `presence_status == 'ACTIVE'`.
         - Exact `source_sha256` match (`expected == row["source_sha256"]`).
         - Protected check: `not is_protected_translation(row["prior_status"], row["prior_origin"])` -> reject (`"Approved or human translation is protected"`).
         - Prior translation baseline check: if `"prior_en_sha256"` in `link`, exact match on `prior_en_sha256`, `prior_status`, and `prior_origin`; else (legacy v2) reject if `live_prior_en` is non-empty and differs from `en.strip()`.
         - Context & snapshot check: if `"context_sha256"` in `link`, exact match on `sha256_text(str(row["context_json"]))`; if `"last_snapshot_id"` in `link` and not `None`, exact match on `row["last_snapshot_id"]`.
         - v3 reservation & context check: `not is_entry_reserved_from_v3_llm(dict(row), active_snapshot_id=binding.snapshot_id)` AND `link.get("glossary_context") == resolve_v3_entry_context(...)`.
     - Check missing `expected_packs`: if `expected_packs is not None` and `missing := expected_packs - preflighted_ids`: append missing-pack error to `parse_errors`.
     - **All-or-nothing gate when `require_complete_packs=True`**: if `parse_errors` or `partial_packs > 0`, return immediately with **ZERO writes** across the entire DB!
   - Phase 3 (apply only preflight-passed packs):
     - Validate every linked target with `validate_translation(..., expected_source_sha=expected)` and write via `store.upsert_translation(..., allow_overwrite_protected=False)`.
     - Set `workpacks.status = 'VALIDATED'` **only** when `all_clean and complete`; otherwise `'IMPORTED'` (never `'VALIDATED'` on partial or flagged packs!).

---

### Component 6: Non-Partial Pipeline, Backend & CLI Gating

#### [MODIFY] [backends.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/runner/backends.py)

- Verify every explicitly requested `wp_id in workpack_ids` exists in `MANIFEST.json` (append explicit error for any missing ID rather than silently skipping).
- Pass `"binding_sha256": str(item.get("binding_sha256") or "")` into `_split_agent_cmd_template` replacements.

#### [MODIFY] [pipeline.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/runner/pipeline.py)

1. **`run_full_pipeline`** (v2-only hold preserved):
   - Fail closed immediately if `tr_res.errors` is non-empty.
   - When `split_res.workpacks_created > 0`, call `import_responses(..., expected_packs=set(split_res.workpack_ids), require_complete_packs=True)`.
   - Raise `RuntimeError` before repair/export if `imp_res.parse_errors` or `imp_res.partial_packs`.
   - On repair rounds: pass `parent_workpack_ids=prev_wp_ids` to `split_workpacks(..., statuses=["FLAGGED"], clean_stale=False)`, fail closed on `rep_tr.errors`, and import with `expected_packs=set(rep_split.workpack_ids), require_complete_packs=True`.
   - Before `export_translations`: fail closed if `imp_res.parse_errors`, `imp_res.partial_packs`, `imp_res.entries_flagged > 0`, or (workpacks existed and `imp_res.entries_imported == 0`).
2. **`run_finish_pipeline`** (v2-only hold preserved):
   - Read and validate `cfg.workpack_dir / "workpacks" / "MANIFEST.json"` strictly (must exist, valid JSON object, non-empty `workpacks` list with string `workpack_id`s).
   - Cross-check `manifest["generation_id"]` (when present) against `load_latest_generation_meta(store.conn)` so stale/mismatched `MANIFEST.json` files fail closed before import.
   - Call `import_responses(..., expected_packs=expected, require_complete_packs=True)`.
   - Stop BEFORE `export_translations` (raising `RuntimeError`) if `imp_res.parse_errors`, `imp_res.partial_packs`, `imp_res.entries_flagged > 0`, or `imp_res.entries_imported == 0`.

#### [MODIFY] [cli.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/src/mimi/cli.py)

1. **Command classification**:
   - Move `split` and `env-init` into explicit dual-profile (`_DUAL_PROFILE_WORKPACK_COMMANDS = frozenset({"split", "env-init"})`) alongside `extract`:
     - Under `v2`: pre-validate `GlossaryBundle`, check `require_v2_workspace_snapshot`, preserve exact v2 behavior.
     - Under `v3-safe-external-1`: pre-validate `GlossarySnapshot` via `load_glossary_v3(cfg.resolved_glossary_path)`, fail closed with exit `4` (`GlossaryProfileError`) BEFORE `WorkspaceStore` creation if `cfg.workspace_db_path` does not exist yet (zero side-effect DB creation!), then inside `WorkspaceStore` enforce `require_workspace_snapshot_profile(store, expected_profile=GLOSSARY_PROFILE_V3, operation=cmd, expected_glossary_sha256=preloaded_v3_snapshot.sha256, require_snapshot=True)` and dispatch to `split_workpacks(..., glossary=preloaded_v3_snapshot)` or `build_translation_environment(..., glossary=preloaded_v3_snapshot)` with zero `glossary_terms` mutation.
   - Keep the remaining **11 commands** strictly held for `v3-safe-external-1`:
     - `_V2_ONLY_GLOSSARY_SYNC_COMMANDS`: `sync-edits`, `import`, `validate`, `audit`, `run`, `finish`
     - `_V3_HELD_NO_GLOSSARY_COMMANDS`: `index-tl`, `seed`, `approve`, `export`, `effective-map`
2. **CLI flags (additive)**:
   - `split`: add `--max-terms` (`type=int, default=None`) wired into `overrides["split"]["max_terms_per_batch"]`.
   - `import`: add `--require-complete` (`action="store_true"`), returning exit `5` when `res.parse_errors` or (`args.require_complete` and `res.partial_packs > 0`).
3. **Fix `cmd == "validate"` (`P0 #3`)**:
   - Select `t.source_sha256 AS tl_source_sha256` alongside `e.*`.
   - Pass `expected_source_sha=str(r["tl_source_sha256"])` to `validate_translation(...)`.
   - On upsert, always keep `source_sha256=str(r["tl_source_sha256"])` (never overwrite with drifted `e.source_sha256`!) and never promote a row with `str(r["tl_source_sha256"]) != str(r["source_sha256"])` out of `FLAGGED`/`STALE`.

---

### Component 7: Automated Tests

#### [NEW] [test_workpack_rt05_snapshot_binding_and_antidrift.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/tests/test_workpack_rt05_snapshot_binding_and_antidrift.py)
#### [MODIFY] [test_glossary_profile_and_readonly.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/b019677323e2e5efa4d103ea4a2a92cf0f74c55f/tests/test_glossary_profile_and_readonly.py)

1. Update `test_blocked_v3_commands_reject_before_workspace_creation` in `tests/test_glossary_profile_and_readonly.py` to test the 11 held commands (and add explicit tests confirming `split` and `env-init` under `v3-safe-external-1` also fail closed with exit `4` and zero workspace creation when `mimi.db` is absent or v2-extracted!).
2. Add comprehensive offline synthetic test suite in `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py` covering:
   - **All 12 RT-05 sandbox safety guards** (`P0 #2`, `P0 #3`, `P1 #8`, `P1 #10`):
     - Approved & human-origin translations untouched under absent pack, valid pack, mixed pack, and direct `store.upsert_translation` non-human call (`ProtectedTranslationError`), with zero `translation_history` pollution.
     - Bad responses (absent pack, unknown ID, out-of-pack existing ID, non-string value `42`, duplicate `entry_id`, duplicate JSON keys, multi-fence Markdown, loose prose JSON, malformed `linked_entries_json`, duplicate workpack across two files, cross-pack overlapping target `entry_id`) -> zero writes, pack stays `OPEN`.
     - Partial manual import -> `workpacks.status == 'IMPORTED'` (never `VALIDATED`); unknown-only partial -> stays `OPEN`.
     - Re-split generates fresh generation-specific IDs (`g0001` -> `g0002`) without deleting/overwriting `g0001` in `workpacks`, `workpack_items`, or `meta['workpack_binding:*']`; historical `generations/MANIFEST_g0001.json` preserved.
     - Source drift cannot be imported (zero writes) AND pre-existing drifted `FLAGGED` rows cannot be revalidated into `REVIEWED` or rebound to new `source_sha256` via `mimi validate`.
     - Old pack cannot replace a newer `REVIEWED` translation (`prior_en_sha256` / `prior_status` drift -> zero writes).
     - `finish --apply` blocks with non-zero exit and zero writes/export on bad JSON, missing pack, empty `responses/`, partial response, or flagged entry.
   - **v3 Snapshot-Bound Workpacks & Contract §7 Conformance**:
     - Full v3 synthetic lifecycle: `extract (v3)` -> `split (v3)` -> `env-init (v3)` -> `import_responses (v3)`.
     - RT-03 per-`entry_id` reservation exclusion before dedup (reserved name `entry_id` never packed and never in `linked_entries_json`; shared-key non-name rows remain eligible; tampered `last_snapshot_id` fails closed).
     - RT-04 pre-dedup matching & bounded re-batching (`max_terms_per_batch` splits cleanly with zero silent 60-term truncation; `glossary_v3_name`, `voice_summary`, `speaker_profile` omitted from `.workpack.json` and `.prompt.md`; backtick-escaped dynamically fenced JSON blocks).
     - Non-full-glossary / non-voice `env-init`: zero `glossary/glossary.json`, zero `glossary/character_voices.json`, zero `rules/*voice*.md` (cleans pre-existing stale v2 copies too!), writes `glossary/SNAPSHOT_META.json`, zero `glossary_terms` writes.
     - **Contract §7 `snapshot-drift`**: modifying v3 glossary (`self_ref_style` or avoid entry -> new `sha256`) invalidates previously issued workpack -> zero writes!
     - **Contract §7 `token-free-session-mismatch`**: plain token-free reply (`"I left."`) with mismatched `workpack_id` or mismatched/missing `binding_sha256` -> rejected with zero writes and zero `translation_history` rows!
     - **Contract §5 `XU003` interim guard**: raw `[[G_F_1001]]` or `G_F_1001` in v3 reply is flagged by Gate 5 (`XU003_TOKEN_LEAK`).
     - Cross-profile isolation: v2 `split`/`env-init`/`import` rejected on v3 workspace; v3 `split`/`env-init`/`import` rejected on v2 workspace or mismatched `glossary.sha256`.

---

## Verification Plan

### Automated Tests (Chores Agent / Verification Pass after Smart Coding)

```powershell
# 1. Targeted RT-05 + workpack + runner + profile regression tests
py -3.12 -m pytest -q tests/test_workpack_rt05_snapshot_binding_and_antidrift.py tests/test_workpack_split_import_validate.py tests/test_runner_pipeline.py tests/test_workpack_v3_batching.py tests/test_glossary_profile_and_readonly.py tests/test_glossary_v3_extract_and_candidates.py tests/test_phase6_regressions.py tests/test_safety_hardening_pre.py

# 2. Full repository test suite
py -3.12 -m pytest -q -ra

# 3. Lint check (Windows-safe: --no-cache, never RUFF_NO_CACHE=1)
ruff check --no-cache src tests
```

### Native Read-Only MasterDB Smoke Check (Disposable Temp Workspace + Isolated `MIMI_REPORTS_DIR`)

- Verify `mimi --glossary-profile v3-safe-external-1 extract` -> `env-init` -> `split --category Character --limit 20` on `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` into a disposable temp workspace (`MIMI_REPORTS_DIR=<tmp>`):
  - Confirm MasterDB SHA-256 unchanged (`5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`) and zero MasterDB sidecars.
  - Confirm `skipped_reserved_name_entries > 0`, zero reserved `entry_id`s inside any generated `.workpack.json` or `workpack_items.linked_entries_json`, zero `glossary/glossary.json` or `voice` files under workspace, fresh `g0001` IDs and 64-hex `binding_sha256` present in `MANIFEST.json` and `.prompt.md`.
  - Confirm all 11 held CLI commands still return exit `4` (`GLOSSARY_PROFILE_ERROR`).

---

## Execution Repo-Scoped Boundaries

- **`ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`)**: After plan approval, fetch & branch cleanly from `origin/main@b019677323e2e5efa4d103ea4a2a92cf0f74c55f`, complete core coding + tests + `py_compile` only (stop-after-coding), leave source repo uncommitted pending Chores verification and separate commit/PR authorization.
- **`ImaterialC/A` (`D:\A`)**: Publish plan and execution report Markdown directly to `Mimi/Plans/` and `Mimi/Reports/`.
