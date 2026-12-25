# Leave-it-to-Mimi — Optional Column Preservation Fix Handoff (`MIMI-EXTRACT-001`)

- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Base commit:** `origin/main @ e4f8180ffda4140fbd9fa324ccd0cfa38c9064f3`
- **Branch:** `fix/optional-column-preservation` (local commit; not pushed)
- **Verification run:** `py -3.12 -m py_compile` passed on all 4 touched files. Regression tests, `pytest`, and `ruff` were intentionally left for Chores Agent per task scope.

## Chosen Policy & Rationale

**Policy:** Field-level preservation (`preserved_optional_fields`) rather than table-level preservation or fail-closed `SchemaDriftError`.

- **Why not `SchemaDriftError`?** Optional tables (`required: false`) explicitly tolerate build-to-build omissions in older/newer Priconne JP snapshots (96 multi-field optional tables in `config/extraction_schema.json`). Failing closed would abort `extract_derived_db()` whenever any optional table omits one optional column.
- **Why not table-level preservation on partial column absence?** Marking the entire optional table preserved when >= 1 declared field survives freezes all surviving columns of that table: new rows in surviving columns would never be extracted, surviving rows would be skipped from workpacks and excluded from `MaterializationContext` (`avatars`, `areas`, `by_field`, `by_jp`), and a first extract against an older build missing one column (e.g., `gacha_data.description_sp`, `quest_area_data.area_display_name`, `unit_background.bg_name`) would drop the entire table.
- **Why field-level preservation?**
  - When an optional table is completely absent or has zero surviving declared fields, existing `preserved_optional_tables` behavior is unchanged.
  - When an optional table is present and >= 1 declared field survives while >= 1 declared field column is absent, only the missing `(source_table, field_path)` pairs are recorded in `preserved_optional_fields`.
  - Surviving columns keep extracting, refreshing `last_snapshot_id`, refreshing `entry_unit_links`, materializing, splitting, and marking genuinely deleted rows `REMOVED`.
  - Missing optional columns stay `ACTIVE` with their prior `last_snapshot_id` and intact `entry_unit_links`, are skipped cleanly in `splitter.py` without triggering `snapshot_mismatch`, and are treated as preserved/protected in `materialize.py` (including `global_masterdb.py` via `MaterializationContext` with zero edits to `global_masterdb.py`).
  - Non-preserved active rows with mismatched `last_snapshot_id` still fail closed with `GlossaryV4Error(..., code="snapshot_mismatch")`.
  - Legacy snapshots without `kyouka_optional_guard.preserved_optional_fields` default to `()`, keeping `SCHEMA_VERSION = "2"` and avoiding any DB migration.

## Changes

- `src/mimi/extract/extractor.py`
  - L59, L77-80: Added `preserved_optional_fields: dict[str, list[str]]` to `ExtractResult` and `to_dict()`.
  - L176, L230, L243-246, L256-259: Collected absent optional columns per table; added `(tbl_name, field_name)` to `preserved_optional_fields` only when at least one declared field survives (zero-surviving-field tables stay in `preserved_optional_tables`). Updated warning to include `(prior entries preserved)`.
  - L464-473: Serialized sorted `preserved_optional_fields: {table: [fields...]}` under `snapshot_provenance["kyouka_optional_guard"]`.
  - L530-540, L555: Added `field_path` to `prior_map` (updated hash comparison from `prev[1]` to `prev[2]`).
  - L605-613: Excluded `(src_tbl, fld_path) in preserved_optional_fields` from `removed_ids`.
  - L621-642: Preserved `entry_unit_links` for active rows matching either `preserved_optional_tables` or `preserved_optional_fields` using parameterized `(source_table = ? AND field_path IN (...))` clauses.
  - L683: Returned `preserved_optional_fields=preserved_fields_grouped` on `ExtractResult`.
- `src/mimi/db/readonly_snapshot.py`
  - L50: Added `preserved_optional_fields: tuple[tuple[str, str], ...] = ()` to `WorkspaceSnapshotInfo`.
  - L110-124, L136: Parsed `kyouka_optional_guard.preserved_optional_fields` safely into sorted unique `(table, field)` pairs (defaulting to `()` for legacy snapshots or malformed values).
- `src/mimi/workpack/splitter.py`
  - L457-466: Skipped active entries matching `src_tbl in preserved_optional or (src_tbl, fld_path) in preserved_optional_fields` before the `last_snapshot_id` assertion.
  - L476-496: Added preserved column labels to the warning message while preserving existing `"optional table(s): ..."` text when only tables are preserved.
- `src/mimi/workpack/materialize.py`
  - L136-157: Replaced `_resolve_preserved_tables` with `_resolve_preserved_guards` (single snapshot lookup resolving table and field guards independently).
  - L195-204: Added optional 4th parameter `preserved_optional_fields=None` on `MaterializationContext.__init__`, keeping positional compatibility with `src/mimi/extract/global_masterdb.py:678` so Global MasterDB import inherits field-level preservation untouched.
  - L237, L249-258: Added `is_preserved(table, field_name)` and applied it in the row scan (`by_field`, `by_jp`, `areas`, `avatars`) and `protected()`.
  - L395-408, L435-441, L457-463: Applied `is_preserved` in `materialize_v4_unit_names` and exposed optional keyword `preserved_optional_fields=None` on `materialize_v4_unit_names`, `materialize_v4_shadow_names`, and `materialize_literals`.

## Constraints Confirmed

- Python 3.12 stdlib-only.
- `SCHEMA_VERSION = "2"` untouched; `src/mimi/ops/protocol.py`, `config/default_config.json`, export, glossary, `global_masterdb.py`, CLI, and archived tests untouched.
- Untracked workspace files preserved (`New folder/` untouched; live DB/jobs/PriconneRe-TL untouched).

## Test Focus

1. 2-field optional table (`name`, `subtitle`) present across snapshot 1 -> snapshot 2 drops only `subtitle` (surviving `name` stays extracted and advances to `snapshot_id = 2`, while `subtitle` remains `ACTIVE` at `first.snapshot_id`, keeps its `entry_unit_links`, appears in `second.preserved_optional_fields == {"optional": ["subtitle"]}`, and is absent from `second.preserved_optional_tables`).
2. `split_workpacks()` after snapshot 2 succeeds with a warning naming `optional.subtitle`, packs surviving `optional.name`, skips preserved `optional.subtitle`, and still raises `GlossaryV4Error(..., code="snapshot_mismatch")` if surviving `optional.name` has a stale `last_snapshot_id`.
3. `MaterializationContext` / `materialize_v4_unit_names()` treats preserved `(table, field)` as protected and excludes it from `by_field`/`by_jp`/`avatars`/`areas`, while surviving sibling columns remain active (including when constructed positionally like `global_masterdb.py:678`).
4. Real row deletion: (a) when `subtitle` is absent in snapshot 2 and row `id=2` is deleted from `optional`, `id=2`'s `name` entry is marked `REMOVED` (and its link removed) while `id=2`'s `subtitle` stays `ACTIVE` with its link intact; (b) when snapshot 3 restores `subtitle` with row `id=2` absent, `id=2`'s `subtitle` entry is marked `REMOVED` and `preserved_optional_fields` clears to `{}`.
5. Zero-surviving-field optional table stays in `preserved_optional_tables` (not duplicated into `preserved_optional_fields`); legacy snapshot provenance without `preserved_optional_fields` parses to `()`.
6. Missing optional column that is also listed in another surviving field's `context_columns` still extracts the surviving field cleanly.

## Remaining Chores

- Add focused regression tests covering Test Focus 1–6 (e.g., alongside `test_optional_preservation_and_real_deletion` in `tests/test_kyouka_v3_provenance_and_pks.py`).
- Run `py -3.12 -m pytest` (and targeted `ruff` check if configured) on `fix/optional-column-preservation`.
- Review diff, push branch `fix/optional-column-preservation`, and open PR against `main`.

## Unverified

- No pytest tests or ruff checks were executed in this handoff (only `py -3.12 -m py_compile` on the 4 changed files).
- Live data/workspace behavior was not executed.
