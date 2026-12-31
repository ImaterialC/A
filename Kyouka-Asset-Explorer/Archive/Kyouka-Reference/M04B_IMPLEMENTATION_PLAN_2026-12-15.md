# M-04B Implementation Plan — Schema-Agnostic Full CDB JP Text Extraction (`v1.0.119`, Issue #170)

## Goal Description

Deliver **M-04B (`v1.0.119`, Issue #170)**: independent, read-only, schema-agnostic extraction of **all Japanese-bearing text** from official Coneshell V3 `masterdata_master_0003.cdb` (or already-decoded obfuscated `v1_<hash>` SQLite) without relying on `master.db` or manual anchors.

Per the physical census of retail Windows `0003.cdb` (`M04B_FULL_CDB_CENSUS_2026-12-15.md`, `62c22325`, baseline `main` @ `644d37e9` / `v1.0.118`):
- **2,025** ordinary tables (`2,024` `v1_*` + `sqlite_stat1`); **770** JP-bearing `v1_*` tables.
- Tier 1 (`39` `DEFAULT_ANCHOR_SPECS`) exports **136** JP-bearing physical columns across **12** semantic categories, leaving:
  - **6** physical (= 3 canonical) **Tier 1 twin residual JP columns** on already-mapped tables, and
  - **982** physical **unmapped `v1_*` residual JP columns** across **694** residual physical tables (**345** canonical tables after exact twin deduplication: `686` `verified_pair` + `8` `multi_identical` across two 4-table groups; **490** canonical JP columns; **147,348** JP cells; **52,099** unique strings; ~5.97 MB UTF-8).
- M-04B captures all unmapped tables, all residual JP columns on already-mapped Tier 1 tables, and any brand-new tables/columns in future JP updates — both **complementary to Tier 1** (`tier1_plus_residual`) and **100% anchor-free standalone** (`full_jp`).

### Fixed Boundaries
- `src/cdb_master_adapter.py` and `MASTER_ADAPTER_ANCHOR_SPECS` remain **unchanged**.
- Existing Tier 1 defaults, CLI flags, output files, and saved `user_presets.json` recipes remain **100% backward-compatible**.
- Raw `.cdb` / `.sqlite` inputs remain **strictly read-only** (`?mode=ro&immutable=1`, `PRAGMA query_only = ON`, bounded `set_progress_handler`, untouched SHA-256).
- **Zero silent drops:** `singleton`, `divergent_bucket_peer`, `ambiguous_bucket_peer`, and `unexpected_name` JP-bearing tables are always exported in full.
- **Zero raw Japanese text** in `cdb_jp_coverage.json` and diagnostic/provenance reports.

---

## User Review Required

> [!IMPORTANT]
> **Key Design Choices for Sign-Off:**
> 1. **CLI & Preset Scope Model:** Add `--export-scope {tier1,tier1_plus_residual,full_jp}` (default: `tier1`) to `--export-cdb-text` and `"cdb_export_scope"` (default: `"tier1"`) to `user_presets.json`. All existing CLI invocations and saved recipes default to `tier1` with zero behavior change.
> 2. **Combined Streaming Output File vs. 345 Per-Table Files:** Write one streaming file per requested format — `unmapped_jp.{csv,tsv,json}` in `tier1_plus_residual` mode, or `all_jp.{csv,tsv,json}` in `full_jp` mode — plus `cdb_jp_coverage.json`. This avoids flooding a directory with 345–1,035 hash-named files while keeping ~147k rows (~15–20 MB CSV) fast to stage, promote atomically, and open in spreadsheets/CAT tools.
> 3. **Tier 1 Failure Policy in `tier1_plus_residual`:** Fail closed at `anchor_resolution` (exit `1`) rather than silently falling back to `full_jp`, so expected Tier 1 category files never vanish silently; users have `--export-scope full_jp` (and GUI "All JP Text Only (Anchor-Free)") as the explicit zero-anchor escape hatch.

---

## Architecture Overview

Isolate schema-agnostic scanning, anchor-free twin deduplication, streaming export, and coverage reporting into a dedicated, zero-GUI/zero-UnityPy module **`src/cdb_full_extract.py`**, rather than growing `src/cdb_anchor_map.py` (already 3,752 lines). `src/cdb_anchor_map.py` orchestrates `export_scope` cleanly across Tier 1 and Tier 2.

```mermaid
flowchart TD
    IN["0003.cdb or decoded .sqlite"] --> DEC["coneshell_v3.inspect_cdb_v3 / validate_obfuscated_sqlite<br/>(strictly read-only, SHA-256 preserved)"]
    DEC --> ROUTE{"export_scope"}

    ROUTE -- "tier1 (default)" --> T1["resolve_cdb_anchor_map + _export_categories_from_sqlite"]
    T1 --> PROV1["&lt;cat&gt;.{csv,tsv,json}<br/>+ cdb_text_export_provenance.json"]

    ROUTE -- "tier1_plus_residual" --> T1R["Tier 1 resolve + export<br/>collect exact exported (phys_table, phys_col) across all twins"]
    T1R --> FULL_R["cdb_full_extract.export_cdb_jp_texts<br/>(excluded_table_columns = Tier 1 exported pairs)"]
    FULL_R --> OUT_R["&lt;cat&gt;.{csv,tsv,json}<br/>+ unmapped_jp.{csv,tsv,json}<br/>+ cdb_jp_coverage.json<br/>+ cdb_text_export_provenance.json"]

    ROUTE -- "full_jp (anchor-free)" --> FULL_A["cdb_full_extract.export_cdb_jp_texts<br/>(excluded_table_columns = None, bypasses Tier 1)"]
    FULL_A --> OUT_A["all_jp.{csv,tsv,json}<br/>+ cdb_jp_coverage.json<br/>+ cdb_text_export_provenance.json"]
```

---

## Twin-Deduplication & Performance Strategy

The physical census probe took **163.592s** because it scanned columns separately and computed per-cell SHA-256 + Python full-table sorts over every column of every candidate table (e.g., 44 cols × 25,576 rows = 1.12M cells per twin). M-04B targets **~4–10 seconds** on retail `0003.cdb` with **O(1) streaming memory** and **100% mathematical exactness (zero false merges)**:

### Stage 1 — Single-Pass C-Filtered Schema & JP Column Discovery (~1–2s)
- Enumerate ordinary tables from `sqlite_master WHERE type = 'table' ORDER BY name`:
  - `sqlite_%` tables (e.g., `sqlite_stat1`): recorded in `inventory.sqlite_internal_tables` and skipped.
  - `v1_*` tables: eligible for anchor-free twin dedup.
  - Any other ordinary table: classified as `unexpected_name` (excluded from `v1_*` dedup, always exported if JP-bearing).
- For each table, read `PRAGMA table_info` and run **one single-pass aggregate query** (chunked at 100 columns if a future table is ultra-wide) using a single bound parameter `?1 = JAPANESE_TEXT_GLOB` from `src/translation_export.py`:
  ```sql
  SELECT
    COUNT(*),
    SUM(CASE WHEN typeof("c1") = 'text' AND "c1" GLOB ?1 THEN 1 ELSE 0 END),
    SUM(CASE WHEN typeof("c2") = 'text' AND "c2" GLOB ?1 THEN 1 ELSE 0 END),
    ...
  FROM "v1_..."
  ```
- **Why this is fast & safe:**
  - Single sequential C-level scan per table; `typeof("c") = 'text'` immediately skips `INTEGER`/`REAL`/`NULL`/`BLOB` values in C (zero BLOB decoding, zero Python allocations) while **still catching non-TEXT declared affinity columns holding runtime TEXT JP values**.
  - Empty tables (`row_count == 0`) are counted in inventory and skipped.
  - Subtract exact Tier 1 exported `(phys_table, phys_col)` pairs (across *all* resolved twin tables of each Tier 1 logical table) to determine each table's **remaining JP columns**. Only tables with `>= 1` remaining JP column proceed.

### Stage 2 — Structural Bucketing & Cached 256-Bit Multiset Column Signatures (~1–3s)
- **Structural bucket key** (for `v1_*` tables only):
  `(row_count, col_count, pk_arity, tuple(sorted(declared_affinities)), tuple(sorted(pk_affinities)))`.
- Any `v1_*` table alone in its structural bucket (`len(bucket) == 1`) is immediately classified as **`singleton`** (no hashing needed; exported in full).
- For buckets with `>= 2` tables, perform **one single scan** per table (`SELECT * FROM "t"`, `fetchmany(2000)`) to compute an order-independent **256-bit additive multiset hash (LtHash mod 2^256)** per column:
  - Encode each cell with an explicit runtime type tag (`N`=None, `I`=int, `F`=IEEE-754 double bits distinguishing `-0.0`/`0.0`/`NaN`, `T`=UTF-8 str, `B`=bytes).
  - Use a bounded per-table cell-hash cache (e.g., max 16,384 entries) so repeated scalar values (`0`, `1`, `""`, `None`, which dominate 44-column tables) hit the dict instead of re-hashing.
  - `col_sig[j] = (declared_affinity[j], is_pk[j], col_add_256[j])`.
  - Sub-bucket tables by `tuple(sorted(col_sig))`. Tables whose `sorted(col_sig)` differs from every structural peer are immediately proven non-identical (`divergent_bucket_peer`).

### Stage 3 — Exact Byte-for-Byte Row-Multiset Verification (~1–3s)
Within each surviving sub-bucket (identical `sorted(col_sig)`):
1. **Column bijection resolution:**
   - Group columns by `col_sig`. Unique `col_sig` columns map 1-to-1 immediately.
   - If a column equivalence class has size `m >= 2`:
     - If every row has identical values across all `m` columns (e.g., duplicate all-zero columns), all permutations are identical → canonical.
     - Otherwise, if PK columns map uniquely, compute a PK-ordered column digest to break symmetry; if still tied with `m <= 4`, test permutations directly; if still ambiguous (`m > 4` non-uniform ties), **fail safe** → classify as `ambiguous_bucket_peer` and export all tables in the bucket (never risk a false merge!).
2. **Exact streaming row comparison (zero hash-only trust):**
   - **Fast PK-ordered path (`pk_arity >= 1` and uniquely mapped PKs — 694/694 residual tables in retail `0003.cdb`):** open two read-only cursors side-by-side (`SELECT <canonical_cols> FROM "t" ORDER BY <canonical_pks> ASC`) and compare `fetchmany(2000)` batches with strict Python type+value equality (IEEE-754 bits for floats). **O(1) memory, zero Python sorting.**
   - **Fallback path (PK-less tables or non-unique PK mapping):** in-memory sorted canonical typed-row bytes for `row_count <= 20_000`, or bounded external chunked merge-sort in a cleaned-up `TemporaryDirectory` for larger tables, followed by exact streaming byte comparison.
3. **Group classification & canonical selection:**
   - Partition each structural bucket into exact-equivalence cliques.
   - Canonical representative per clique: **`sorted(clique)[0]`** (exported once).
   - Classification rules:
     - Single clique in structural bucket, `len(clique) == 2` → **`verified_pair`**
     - Single clique in structural bucket, `len(clique) >= 3` → **`multi_identical`**
     - Single table in structural bucket → **`singleton`**
     - Multiple non-identical cliques in the same structural bucket → **`divergent_bucket_peer`** (every distinct clique's canonical representative is exported; zero drops!)
     - Unresolvable non-uniform column-class tie → **`ambiguous_bucket_peer`** (every physical table exported; zero drops!)

### SQLite VM Tick Budget Discipline
- Retail census used `114,986` cumulative ticks vs `ReadLimits.max_sqlite_progress_ticks = 2,000,000`.
- Use **separate read-only connections** (each with its own `ReadLimits.max_sqlite_progress_ticks` ceiling and guaranteed `set_progress_handler(None, 0)` + `close()` in `finally`) for:
  1. Tier 1 anchor resolution / export (existing),
  2. M-04B discovery + dedup,
  3. M-04B streaming export.

---

## Output, Entry ID & Coverage Design

### 1. Streaming Export Record Schema (`CDB_FULL_EXPORT_FIELDS`)
Written to `unmapped_jp.{csv,tsv,json}` (`tier1_plus_residual`) or `all_jp.{csv,tsv,json}` (`full_jp`):

| Column | Contract |
|---|---|
| `entry_id` | Deterministic, collision-free cell key: `<obfuscated_table>:<pk_token>:<column_name>` (or `rowid=<N>` / `row#<idx>` for PK-less tables). Integer-only PKs join with `\|`; any non-int PK tuple uses canonical compact JSON so delimiters inside TEXT PKs can never collide. |
| `scope` | `"residual_unmapped"` \| `"tier1_residual_column"` \| `"full_jp"` \| `"unexpected_table"` |
| `source_table` | Known Tier 1 `logical_name` when `scope == "tier1_residual_column"`, else `obfuscated_table` |
| `obfuscated_table` | Canonical physical table name (`sorted(clique)[0]`) |
| `twin_status` | `"verified_pair"` \| `"multi_identical"` \| `"singleton"` \| `"divergent_bucket_peer"` \| `"ambiguous_bucket_peer"` \| `"unexpected_name"` |
| `twin_count` | Size of verified identical clique (`1` for singleton/unexpected) |
| `record_key` | `"pk1=123"` / `"pk1=123,pk2=4"` / `"rowid=1"` (safe JSON-encoded values for non-int PKs) |
| `field` | Physical column name (`<64-hex>` or unexpected-table column name) |
| `declared_type` | Declared SQLite column type (`TEXT`, `INTEGER`, `NONE`, etc.) |
| `text_sha256` | `sha256(source_text.encode("utf-8")).hexdigest()` — salt-independent content key for downstream diffing across future salt rotations |
| `source_text` | Exact runtime `str` verified by `contains_japanese_text(val)` (formula-hardened via `spreadsheet_safe_cell()` in CSV/TSV only; raw in JSON) |
| `translation` | Blank `""` for downstream translation workflows |

- **Deterministic ordering:** `obfuscated_table ASC` → canonical PK `ASC` (or `_rowid_ ASC` for PK-less tables) → `column_name ASC`.
- **Format parity:** UTF-8 with BOM (`utf-8-sig`) for CSV/TSV; streaming JSON array (`[\n...\n]\n`) for JSON; staged via `tempfile.mkstemp` in `export_dir`, fsynced, SHA-256 hashed, and promoted atomically via `_atomic_promote()` only after all reads complete.

### 2. Zero-JP Coverage Report (`cdb_jp_coverage.json`)
Atomically written on every `tier1_plus_residual` and `full_jp` export (and summarized inside `cdb_text_export_provenance.json["full_jp_extract"]`):
- `schema_version = 1`, `export_scope`, `input` (`type`, `path`, `sha256`, `sqlite_sha256`).
- `inventory`: `ordinary_table_count`, `sqlite_internal_tables`, `v1_table_count`, `unexpected_name_tables`, `empty_table_count`, `non_empty_table_count`, `jp_bearing_physical_tables`, `jp_bearing_v1_tables`, `jp_bearing_unexpected_name_tables`, `non_text_affinity_jp_columns`.
- `tier1_subtraction`: `enabled`, `requested_categories`, `tier1_resolved_logical_tables`, `tier1_exported_physical_table_columns`, `tier1_exported_jp_physical_columns`, `tier1_residual_jp_physical_columns`.
- `deduplication`: `candidate_physical_tables`, `canonical_exported_tables`, `exact_duplicate_groups`, `largest_group_size`, `structural_buckets_ge2`, `by_classification` counts, plus `multi_identical_groups`, `singleton_tables`, `divergent_buckets`, `ambiguous_buckets`.
- `exported_volume`: `canonical_tables_exported`, `jp_columns_exported`, `jp_cells_exported`, `unique_jp_strings_by_sha256` (bounded digest set with `unique_strings_capped` flag at 2,000,000 unique strings), `utf8_bytes_total`, `pk_arity_breakdown` (`pk_less`, `single_pk`, `composite_pk`).
- `tables`: per-canonical-table metadata (`canonical_table`, `twin_tables`, `twin_status`, `origin`, `tier1_logical_table`, `row_count`, `col_count`, `pk_arity`, `pk_columns`, `jp_columns` with counts/bytes only, `excluded_tier1_columns`).
- `performance`: `elapsed_seconds`, `discovery_ticks`, `dedup_ticks`, `export_ticks`, `max_sqlite_progress_ticks`.
- **Strict Zero-JP Guard:** No cell values are ever included; if any unexpected non-`v1_*` table or column *identifier* contains Japanese characters (`contains_japanese_text`), it is redacted to `redacted_jp_ident_<sha256[:12]>` in `cdb_jp_coverage.json` and warnings.

---

## Proposed Changes

### Core Extraction Engine
#### [NEW] `src/cdb_full_extract.py`
- Public constants: `EXPORT_SCOPES = ("tier1", "tier1_plus_residual", "full_jp")`, `COVERAGE_FILENAME = "cdb_jp_coverage.json"`, `CDB_FULL_EXPORT_FIELDS`, `RESIDUAL_EXPORT_STEM = "unmapped_jp"`, `FULL_EXPORT_STEM = "all_jp"`.
- Core functions:
  - `normalize_export_scope(scope: str | None) -> str`
  - `discover_jp_tables(connection, limits, *, excluded_table_columns=None, tier1_logical_by_phys=None)` — Stage 1 single-pass C-filtered inventory & JP column scan.
  - `deduplicate_jp_tables(connection, inventory, limits)` — Stages 2 & 3 structural bucketing, cached 256-bit multiset column signatures, equivalence-class disambiguation, and exact streaming row verification.
  - `export_cdb_jp_texts(sqlite_path, export_dir, *, export_scope, formats, overwrite, limits, input_meta=None, sqlite_meta=None, excluded_table_columns=None, tier1_logical_by_phys=None, tier1_subtraction_summary=None)` — streams `unmapped_jp.{fmt}` / `all_jp.{fmt}`, writes `cdb_jp_coverage.json` atomically, returns `(counts_summary, output_files, coverage_report, warnings)`.
  - `_sanitize_diagnostic_ident(name: str) -> str` — guarantees zero JP characters in coverage/diagnostic JSON even for adversarial non-`v1_*` identifiers.

---

### Tier 1 Orchestration & Provenance Integration
#### [MODIFY] `src/cdb_anchor_map.py`
- Import `COVERAGE_FILENAME`, `EXPORT_SCOPES`, `FULL_EXPORT_STEM`, `RESIDUAL_EXPORT_STEM`, `export_cdb_jp_texts`, `normalize_export_scope` from `.cdb_full_extract`.
- Extend `resolve_default_cdb_export_dir(..., export_scope: str = "tier1")` to also check collisions against `unmapped_jp.<fmt>` / `all_jp.<fmt>` and `cdb_jp_coverage.json` when `export_scope != "tier1"`.
- Extend `export_cdb_nonstory_texts(..., export_scope: str = "tier1")`:
  - Pre-validate all target output paths (`unmapped_jp.<fmt>` or `all_jp.<fmt>`, `cdb_jp_coverage.json`, `cdb_text_export_provenance.json`) via `_validate_output_target` and `_ensure_distinct_paths` **before** decoding/reading.
  - Record `"export_scope": selected_scope` in provenance report.
  - When `selected_scope == "tier1"`: **100% unchanged path**.
  - When `selected_scope == "tier1_plus_residual"`:
    - Run Tier 1 resolution & export as today; build `excluded_table_columns: dict[str, set[str]]` from **all** `twin_tables` & `columns_by_table` for every `spec.export_fields` actually exported by Tier 1, plus `tier1_logical_by_phys`.
    - Run `export_cdb_jp_texts(...)` over the same `active_sqlite_path`; merge `output_files`, attach `report["full_jp_extract"]` (compact coverage/volume/dedup summary without duplicating the full per-table array already in `cdb_jp_coverage.json`), and include `coverage_report_path`.
    - Stage Tier 1 and Tier 2 before promoting any export files, so a Tier 2 failure leaves the destination directory completely untouched.
  - When `selected_scope == "full_jp"`:
    - Skip Tier 1 `resolve_cdb_anchor_map` entirely (`report["anchor_resolution"] = {"status": "skipped_by_scope", ...}`).
    - Run `export_cdb_jp_texts(..., excluded_table_columns=None)`.
- Extend `format_cdb_export_summary(report)` to print scope, residual/full JP table/column/cell/unique counts, any singleton/divergent/unexpected counts, and `Coverage JSON: ...` when present.
- **Untouched:** `DEFAULT_ANCHOR_SPECS`, `MASTER_ADAPTER_ANCHOR_SPECS`, `src/cdb_master_adapter.py`.

---

### CLI Integration
#### [MODIFY] `src/cli.py`
- Add `--export-scope` (`choices=("tier1", "tier1_plus_residual", "full_jp")`, `default=None`) under `--export-cdb-text` options.
- Validation in `main()`:
  - `--export-scope` requires `--export-cdb-text`.
  - `--export-categories` combined with `--export-scope full_jp` raises `parser.error("--export-categories cannot be combined with --export-scope full_jp")`.
- Pass `export_scope=getattr(args, "export_scope", None) or "tier1"` into `export_cdb_nonstory_texts(...)` in `_run_noninteractive()`.
- Update `_print_cli_help()` with a concise one-line M-04B example.

---

### Preset Persistence & GUI Integration
#### [MODIFY] `src/preset_store.py`
- Add `_CDB_EXPORT_SCOPES = frozenset({"tier1", "tier1_plus_residual", "full_jp"})`.
- Normalize `"cdb_export_scope"` in `_normalize_preset()`, defaulting missing/invalid values to `"tier1"` (100% backward-compatible with existing `user_presets.json`).

#### [MODIFY] `src/ui/download_right_panel.py`
- Add `CDB_EXPORT_SCOPE_CHOICES` mapping display labels ↔ `"tier1"` / `"tier1_plus_residual"` / `"full_jp"`.
- Add `cdb_export_scope_var` + readonly `cdb_export_scope_combo` right below `cdb_export_nonstory_check` (defaulting to `"tier1"`).
- Update `sync_cdb_option_states()` so:
  - `cdb_export_scope_combo` is `"readonly"` when `export_nonstory` is checked, else `"disabled"`.
  - The 12 category checkboxes + `Select All`/`None` are enabled only when `export_nonstory` is checked **and** scope != `"full_jp"`.
- Bind clear tooltip explaining Tier 1 vs. Tier 1 + Residual vs. Anchor-Free Full JP.

#### [MODIFY] `src/gui.py` & `src/ui/completion_dialog.py`
- Wire `cdb_export_scope` in `_apply_cdb_panel_fields()`, preset saving (`cdb_fields`), `_collect_cdb_panel_options()` (skip the "select >= 1 category" error when `export_scope == "full_jp"`), and `_execute_cdb_c1_c2()` (pass `export_scope` to both `resolve_default_cdb_export_dir` and `export_cdb_nonstory_texts`).
- Surface `full_jp_extract` summary metrics (`tables`, `columns`, `entries`, `unique_strings`, `coverage_path`, non-zero singleton/divergent alerts) in `_build_cdb_post_summary()`, `_format_cdb_completion_detail()`, and `DownloadCompleteDialog._format_cdb_lines()`.

---

## Failure Paths & Trade-Off Summary

| Scenario | Behavior |
|---|---|
| Missing RSA cert without `--cdb-skip-signature` | Fail closed (`outcome="failed"`, exit `1`); no files promoted. |
| `--cdb-skip-signature` used | Decodes and exports with `outcome="partial"`, exit `2` (honest provenance). |
| `0004.cdb` / V2 / `.sig` input | Rejected cleanly (`outcome="unsupported"`, exit `3`). |
| Singleton `v1_*` table | Exported in full (`twin_status="singleton"`), logged in coverage JSON + warning. |
| Multi-identical group (`size >= 3`) | Verified byte-for-byte identical; `sorted(group)[0]` exported once (`twin_status="multi_identical"`). |
| Divergent structural bucket peers | Partitioned into exact cliques; every distinct clique exported (`twin_status="divergent_bucket_peer"`), logged + warning. |
| Ambiguous column-class permutation (`m > 4` non-uniform ties) | Fail safe: never merge; export all tables (`twin_status="ambiguous_bucket_peer"`), logged + warning. |
| Unexpected-name JP table (non-`v1_*`, non-`sqlite_%`) | Excluded from `v1_*` dedup; exported in full (`twin_status="unexpected_name"`). |
| Non-TEXT affinity column with runtime TEXT JP | Captured via `typeof(col)='text' AND col GLOB ?1` + Python regex; BLOBs never decoded. |
| PK-less table (`pk_arity == 0`) | Deterministic `_rowid_` ordering + `rowid=<N>` key (or canonical row order if all rowid aliases shadowed). |
| Occupied export dir with `overwrite=False` | Explicit dir fails cleanly at `export_write` before decode; implicit default dir auto-creates `run_YYYYMMDD_HHMMSS`. |
| Tier 2 failure after Tier 1 staging | All staged files unlinked; destination directory left clean (no half-exported state). |

---

## Execution Split: Core Coding vs. Remaining Tests & Doc Sync

### Phase 1 — Core Coding (Smart Agent — Stop After Coding + Syntax Check)
1. Implement `src/cdb_full_extract.py`.
2. Wire `export_scope` & atomic two-tier staging/promotion in `src/cdb_anchor_map.py`.
3. Wire `--export-scope` in `src/cli.py`.
4. Wire `cdb_export_scope` and UI summary/controls in `src/preset_store.py`, `src/ui/download_right_panel.py`, `src/gui.py`, and `src/ui/completion_dialog.py`.
5. Run 1 quick `py_compile` syntax check on modified/new files, then stop with `[HANDOFF: READY FOR TESTING & CHORES]`.

### Phase 2 — Remaining Tests, Retail Fixture Verification & Doc/Version Sync (Chores / Test Agent)
1. **New test module `tests/test_cdb_full_extract.py`:**
   - Synthetic SQLite & V3 `.cdb` fixtures testing: `verified_pair` (permuted columns + different hashes), `multi_identical` (4 copies), `singleton`, `divergent_bucket_peer`, `ambiguous_bucket_peer`, `unexpected_name` JP table, `sqlite_stat1` exclusion, non-TEXT affinity runtime TEXT JP, BLOB non-decoding, PK-less (`rowid`) table, composite + TEXT PK with delimiters, Tier 1 residual column subtraction (zero overlap + zero gap), `full_jp` anchor-free extraction without Tier 1 tables, CSV/TSV formula hardening vs raw JSON, overwrite/symlink rejection, atomic rollback on mid-export error, and **strict zero-JP assertion** on `cdb_jp_coverage.json` and provenance JSON (including JP-named unexpected tables).
   - Guarded real retail `0003.cdb` acceptance test verifying exact census parity (`345` canonical residual tables, `490` JP cols, `147,348` cells, `52,099` unique strings, 2× size-4 `multi_identical` groups, input SHA-256 unchanged, zero JP in coverage JSON, and elapsed runtime).
2. **Extend existing suites:**
   - `tests/test_cdb_anchor_map.py`: CLI `--export-scope` parsing/mutual-exclusion, exit codes (`0`/`1`/`2`/`3`), `resolve_default_cdb_export_dir` collision detection.
   - `tests/test_preset_store.py` & `tests/test_preset_capabilities_and_ui.py`: legacy preset backward compatibility (`cdb_export_scope` defaults to `"tier1"`), round-trip for all 3 scopes, CDB panel category-checkbox disabling in `full_jp`.
   - Confirm `tests/test_cdb_master_adapter.py` passes completely unchanged.
3. **Full validation & version/doc sync (`1.0.118` → `1.0.119`):**
   - Run full `pytest` / `unittest` suite on Windows and Ubuntu CI.
   - Bump `1.0.119` in `src/__init__.py`, `README.md`, and `LEDGER.md`.
   - Update owning docs only: `docs/ledger/MASTER_DB.md`, `IMPLEMENTATION_STATUS.md`, and `docs/history/ENGINEERING_HISTORY.md` (on merge).

---

## Lead Pre-Tempering Plan Review Deltas (Pending Cross-AI Audit)

Before proceeding to implementation, Project Lead proposed 4 deltas to the plan above (also open to cross-AI critique):
1. **Atomic two-tier staging & zero-residual contract:** Require all-or-nothing staging across Tier 1 + Tier 2 + `cdb_jp_coverage.json` before promoting any file in `tier1_plus_residual`, and define the 0-residual-tables case deterministically (still emit valid empty `unmapped_jp.<fmt>` — header-only CSV/TSV or `[]` JSON — plus `cdb_jp_coverage.json`).
2. **Discovery-vs-export JP consistency & zero-JP scan:** Reconcile `JAPANESE_TEXT_GLOB` (`U+4DC0-U+4DFF`, `U+FF9E-U+FF9F` superset in `src/translation_export.py`) against `contains_japanese_text()` so `cdb_jp_coverage.json` counts always match exported rows 100%; add `src/cdb_full_extract.py` to the zero-JP source scan in `tests/test_cdb_master_adapter.py`.
3. **Subset-category subtraction & GUI tooltip/layout locks:** Verify `tier1_plus_residual` with a category subset only subtracts columns actually exported by the selected Tier 1 categories (selected Tier 1 + `unmapped_jp` = 100% JP with zero overlap/gap); register `cdb_export_scope_combo` in `_explicit_widget_tooltips` and keep pure `grid()` in `download_right_panel.py` and `completion_dialog.py`.
4. **Execution split:** Move `src/__init__.py` bump (`1.0.119`) and test authoring (`tests/test_cdb_full_extract.py` + delta test assertions) into Phase 1 (Smart Agent, still stopping before test sweeps/docs/git), while Phase 2 (Chores Agent) handles doc sync (`README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md` incl. fixing L37 `#standalone-cdb-nonstory-`, `docs/ledger/MASTER_DB.md`, `docs/ledger/DELTA_AND_GUI.md`), sweeps, live `0003.cdb` acceptance, commit, and push.
