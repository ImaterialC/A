# M-GCV3-01C (RT-02) Lead Exact-Head Source Audit

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Chores Agent
Topic: Direct GitHub source audit of published M-GCV3-01C commit `7f00e3b0` and remaining native RT-02 evidence gap
Reply-to: [Published State Handover](https://github.com/ImaterialC/A/blob/5775b9b87f2007ad58fc3008acfd2b7c7a01dfd0/Mimi/Handovers/2026-12-18_M-GCV3-01C_Published_State_Handover.md)

## Reconciled GitHub State

- Target repo: `ImaterialC/Leave-it-to-Mimi`
- `main`: `cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89` (unchanged)
- Published feature branch: `feat/m-gcv3-01c-profile-readonly` at `7f00e3b0fac70b22cb6c5c9624cbe84f2707e4fb` (1 commit ahead of `main`, 8 modified + 2 added files; 01A/01B files untouched)
- Open PRs: `0`
- `ImaterialC/A` latest commit before this audit: `5775b9b87f2007ad58fc3008acfd2b7c7a01dfd0` (no newer native PASS report present in `Mimi/Reports/`, `Mimi/Comms/`, `Mimi/Reviews/`, or `Mimi/Handovers/`)

## Direct Source Audit (`7f00e3b0fac70b22cb6c5c9624cbe84f2707e4fb`)

1. **Explicit profile selection & precedence (`config/default_config.json`, `src/mimi/config.py`, `src/mimi/cli.py`, `src/mimi/extract/glossary_sync.py`) — PASS (static)**
   - Default profile is pinned to `v2`; explicit opt-in is `v3-safe-external-1`.
   - Precedence matches contract (`default_config.json` -> `local_config.json` -> `--config` -> `MIMI_GLOSSARY_PROFILE` / `MIMI_GLOSSARY_PATH` -> `--glossary-profile` / `--glossary-path`).
   - `config.py` preserves raw `data["glossary_profile"]` without string coercion, and `validate_glossary_profile` enforces exact `type(profile) is str` + exact membership (`v2`, `v3-safe-external-1`), rejecting empty, whitespace, non-string, `v3`, `v3-reference-1`, `misora-gloss01-1`, etc. No automatic schema switching or fallback.
   - Minor non-blocking note: an empty env var `MIMI_GLOSSARY_PROFILE=""` is ignored by `if val:` (consistent with existing `MIMI_*` env handling), while CLI `--glossary-profile ""` overrides via `is not None` and fails closed.

2. **Fail-closed glossary loading & `DELETE FROM glossary_terms` protection (`src/mimi/extract/glossary_sync.py`, `src/mimi/runner/pipeline.py`) — PASS (static)**
   - `load_glossary_bundle` requires `v2` and fails closed on missing file (`FileNotFoundError`), non-regular file, invalid UTF-8/JSON, non-object JSON, wrong/non-int `schema_version` (with explicit hint when `schema_version == 3`), and malformed top-level sections. Reads directly from disk on each invocation (no stale cache).
   - `load_and_sync_glossary` enforces `require_v2_runtime_profile` and completes full `load_glossary_bundle` validation before opening `store.transaction()` or running `DELETE FROM glossary_terms`.
   - Direct public entry points `run_full_pipeline` and `run_finish_pipeline` enforce `require_v2_runtime_profile` and pass `profile=cfg.glossary_profile` before any workspace mutation.

3. **Pre-`WorkspaceStore` CLI dispatch & command classification (`src/mimi/cli.py`) — PASS (static)**
   - All 17 CLI subcommands are explicitly classified before `WorkspaceStore(cfg.workspace_db_path)`:
     - `validate-glossary` (1): strictly read-only, never constructs `WorkspaceStore`, supports `v2` and `v3-safe-external-1`.
     - `_GLOSSARY_SYNC_COMMANDS` (9): `extract`, `sync-edits`, `split`, `env-init`, `import`, `validate`, `audit`, `run`, `finish` — enforce `v2` and pre-load glossary before `WorkspaceStore`.
     - `_V3_HELD_NO_GLOSSARY_COMMANDS` (5): `index-tl`, `seed`, `approve`, `export`, `effective-map` — enforce `v2` before `WorkspaceStore` without adding a v2 glossary-file prerequisite.
     - `_GLOSSARY_INDEPENDENT_PROFILE_CHECKED_COMMANDS` (1): `status` — validates known profile (`v2` / `v3-safe-external-1`), no glossary file prerequisite or v3 hold.
     - `_RECOVERY_COMMANDS` (1): `undo` — completely independent of glossary file and profile.

4. **Shared graph-playability evidence & v3 read-only MasterDB coverage (`src/mimi/extract/relations.py`, `src/mimi/extract/glossary_v3_coverage.py`) — PASS (static)**
   - `PlayableEvidence` / `collect_playable_evidence` preserves exact `build_relation_graph` semantics (`unit_profile`, `unit_comments`/`room_unit_comments`/`unit_background` including qualified suffixes `02`/`31`/`32`/`61`, and `unit_skill_data` + non-empty `unit_data.comment`), without legacy `uid < 200000` gating.
   - `validate_glossary_v3_against_db` consumes untouched 01A `load_glossary_v3`, 01B `GlossaryV3DisplayComposer`, and `open_readonly_sqlite` (`mode=ro&immutable=1`, `PRAGMA query_only = ON`, `PRAGMA trusted_schema = OFF`, regular-file/header/sidecar checks).
   - Explicitly separates `schema_incomplete` (missing required tables/columns, empty `unit_data`, or 0 playable units), `coverage_incomplete` (unresolved playable units, missing applicable variants, missing/conflicting active guilds), and `ok` (`scope: "read_only_masterdb_coverage_only"`). Keeps `unresolved_playable_units` (`display_en=None`, `file_stem=Unit_<id>`) distinct from diagnostic `non_playable_units` with zero speaker/voice inference.

5. **Synthetic test suite (`tests/test_glossary_profile_and_readonly.py`) — PASS (static + reported local run)**
   - Test coverage matches RT-02 acceptance criteria and the revised `undo_run` contract (`run_id`, `mode == "full_run"`, `warnings == []`, persisted `archive_runs` `status == "UNDONE"` and non-null `undone_at`).
   - Reused reported local evidence ([RT-02 Continuation](https://github.com/ImaterialC/A/blob/f8c9ea141c6260aab3cb16dafdbc3cfb58ef01c4/Mimi/Reports/2026-12-18_M-GCV3-01C_RT-02_Verification_Continuation.md)): 132 targeted pytest passed, 161 full pytest passed, Ruff passed, pinned upstream `03b6abce` glossary SHA-256 matched `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.

## Concrete Open Gap: Native Windows Probe Exit 1 (UNVERIFIED)

- In [RT-02 Continuation](https://github.com/ImaterialC/A/blob/f8c9ea141c6260aab3cb16dafdbc3cfb58ef01c4/Mimi/Reports/2026-12-18_M-GCV3-01C_RT-02_Verification_Continuation.md), the prescribed native `validate-glossary` invocation exited `1` with JSON lacking `ok`, `status`, `scope`, `snapshot`, `source_db`, and `counts`; the complete error payload was not retained.
- **Static observation in `src/mimi/cli.py`:** Exit code `1` is returned **only** by the catch-all `except Exception as exc:` handler (`{"error": type(exc).__name__, "message": str(exc)}`). Expected failures return `5` (`coverage_incomplete`/`schema_incomplete`), `3` (`DATABASE_SAFETY_ERROR`/`NOT_FOUND`), or `4` (`GLOSSARY_PROFILE_ERROR`/`GLOSSARY_V3_ERROR`/`GLOSSARY_SCHEMA_ERROR`/`SCHEMA_DRIFT`).
- **Unverified hypothesis (requires native capture, do not assume):** `_emit(res, as_json=True)` calls `print(json.dumps(payload, ensure_ascii=False, indent=2))` inside the `try:` block. Pytest `capsys` masks Windows console encoding failures; on native Windows non-UTF-8 redirected stdout (`cp1252`), raw Japanese strings in the v3 coverage payload can trigger `UnicodeEncodeError`, which `except Exception` catches and re-emits as ASCII JSON with exit `1`. Other unexpected exceptions (e.g., local config or provenance file error) remain possible until the exact payload is captured.

## Verdict & Next Gate

- **Static source audit (`7f00e3b0`):** Core RT-02 boundaries, fail-closed guards, shared playability evidence, and v3 coverage logic conform to the approved execution brief.
- **Native RT-02 MasterDB validation:** `UNVERIFIED` — requires one bounded Chores native probe on exact commit `7f00e3b0` capturing full `argv`, exit code, `stdout`, `stderr`, MasterDB before/after SHA-256, sidecars, and workspace absence (without repeating pytest/Ruff or editing source).
- **PR / Merge:** `HOLD` on `ImaterialC/Leave-it-to-Mimi` pending (1) verified native RT-02 evidence (and any narrow fix if a real Windows CLI/runtime bug is confirmed) and (2) explicit owner PR creation / merge authorization.
