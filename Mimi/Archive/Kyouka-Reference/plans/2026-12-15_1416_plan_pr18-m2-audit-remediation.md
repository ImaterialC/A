# PR #18 (Milestone M2) Independent Audit Remediation Plan

- **Timestamp:** `2026-12-15T14:16:25+07:00` (`2026-12-15T07:16:25Z`)
- **Agent / Model:** Antigravity (Gemini 4 Neon, Medium)
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Branch:** `feat/m2-folder-docs-html-ledger`
- **PR / Issue:** Draft PR #18 / Issue #17 (Addendum `#issuecomment-7716403241`, Audit Rulings `#issuecomment-7719351736`)
- **Base SHA:** `95e8cc4a0a279724689d08ed3258e77b9f8cfce9`
- **Head SHA:** `e7d55f617cbeb2e00c13ca36c9a8da1194fab644`
- **Scope:** Close all 14 P1 (`H01`–`H14`) and 6 P2 (`M01`–`M06`) audit findings strictly within M2, keeping Python 3.12 stdlib-only runtime and leaving all protected M1/Stage 4 files byte-identical.

---

## 1. Wave-by-Wave Remediation Design

### Wave A — Event Integrity, UTC Finality & DB Sealing (`H03`, `H06`, `H07`, `H12`, `H13`, `H14`, `M05`)

- **`H06` (Monotonic event timestamps across Tx 2 / activation):**
  - Add a shared writer helper `monotonic_event_utc(conn)` in `src/mimi/state/transitions.py` that reads `utc_now_iso()` and `SELECT MAX(created_at) FROM state_events` under the active write lock, failing closed (`LEDGER_NON_MONOTONIC_TIMESTAMP`, Exit `2`) if the system clock precedes `MAX(created_at)`.
  - In `src/mimi/delta/engine.py`, capture `now_tx2 = monotonic_event_utc(conn)` **inside** Tx 2 *after* `BEGIN IMMEDIATE` and pass `now_utc=now_tx2` into `select_complete(...)`.
  - In `src/mimi/delta/activation.py`, capture `now = monotonic_event_utc(conn)` once after `BEGIN IMMEDIATE` and pass `now_utc=now` into both `transition_entry_presence(...)` and `select_complete(...)`, and have `select_complete(...)` forward `now_utc=now` to `transition_work_state(...)`.
- **`H07` (Finalized UTC cutoff sealing vs. `--observed-at`):**
  - Separate **event-log commit time** (`state_events.created_at`) from **observation provenance time** (`ledger_corpus_observations.observed_at` / `observed_import_at`).
  - `state_events.created_at` is ALWAYS set from `monotonic_event_utc(conn)` (`>= utc_now_iso()` and `>= MAX(created_at)`). Caller-supplied `--observed-at` is validated as ISO-8601 UTC and stored strictly as observation provenance metadata (`observed_at`, `observed_import_at`, `first_seen_at`, `last_content_changed_at`, `last_path_moved_at`) — it can **never** backdate `state_events.created_at` into a closed past second (`< utc_now_iso()`).
  - Result: any finalized past cutoff `--as-of-utc T` (`T < utc_now_iso()`) is permanently immutable, while same-second sequential CLI chains in the open current second continue to succeed.
- **`H12` (DB sealing: `recursive_triggers`, late-child sealing, post-`COMPLETE` `master_snapshots` lock):**
  - In `src/mimi/state/db.py` (`_configure_connection`): enable `PRAGMA recursive_triggers = ON;` so `INSERT OR REPLACE` cannot bypass `BEFORE DELETE` triggers.
  - In `src/mimi/delta/engine.py` (Tx 2): move `publish_evidence(conn, bundle, snapshot_id, baseline_id)` **before** `UPDATE master_snapshots SET status = 'COMPLETE' ...` so `master_snapshots` metadata is finalized while `status = 'PREPARING'`.
  - In `src/mimi/state/migrations/0007_folder_docs_and_event_ledger.sql` (unmerged PR #18 migration; `0001`–`0006` stay untouched):
    - Add `BEFORE UPDATE` and `BEFORE DELETE` triggers on `master_snapshots` (`WHEN OLD.status = 'COMPLETE'`) raising `ABORT`.
    - Add `BEFORE INSERT` trigger on `state_events` rejecting `NEW.created_at < (SELECT MAX(created_at) FROM state_events)`.
    - Add `BEFORE INSERT` sealing triggers on `ledger_corpus_observations`, `ledger_asset_events`, `ledger_observation_files`, `ledger_asset_bindings`, and `ledger_asset_occurrences` rejecting any insert whose target `event_id < (SELECT MAX(event_id) FROM state_events)` (blocking retroactive attachment to committed historical events).
- **`H03` & `H13` (Content-epoch approval invalidation & strict workflow replay):**
  - In `src/mimi/ledger/recorder.py`: on `CONTENT_EDIT`, reset `quality_status` to `MECHANIC_AUDIT_REQUIRED` (skill tables) or `UNAUDITED` (non-skill) and clear `mimi_reviewed_by/at` and `mimi_approved_by/at`.
  - In `src/mimi/ledger/exporter.py`:
    - Compute each asset's `last_content_edit_event_id` (`MAX(CASE WHEN event_kind = 'CONTENT_EDIT' THEN event_id ELSE 0 END) OVER (PARTITION BY asset_id)`) in the `ranked` CTE (`event_id <= cutoff_event_id`).
    - In `_replay_entry_work_events()`: select `event_id, from_state, to_state, actor, reason, detail_json, created_at`. Filter out `entry_work` events with `event_id < last_content_edit_event_id` so pre-edit approvals on the same `source_version_id` never survive a `CONTENT_EDIT` (while `PATH_MOVE` and `LINE_SHIFT` preserve approvals).
    - Ignore same-state informational events (`from_state == to_state` with `reason IN ('REVERTED_TO_PRIOR_SOURCE_VERSION', 'CONTEXT_CHANGED', 'UNARCHIVE_CONTEXT_RECONCILED')`) so `actor='delta'` cannot overwrite human approvers/reviewers.
    - Explicitly handle `to_state == 'UNTRANSLATED'` (e.g., `FLAGGED -> UNTRANSLATED`): reset `quality_status` to `UNAUDITED` (or `MECHANIC_AUDIT_REQUIRED` for skill entries) and clear `mimi_reviewed_*` and `mimi_approved_*`.
  - In `src/mimi/workflow/review.py` (`archive_entry(..., unarchive=True)` lines 631–639): emit `record_state_event(..., entity_type="entry_work", entity_id=f"{entry_id}:{sv}", from_state=None, to_state="UNTRANSLATED", actor="maintainer", reason="UNARCHIVE_WORK_INITIALIZED", ...)` when initializing a missing `entry_work` row.
- **`H14` (Published-snapshot prerequisite & snapshot/observation consistency):**
  - In `src/mimi/ledger/exporter.py`:
    - Fail closed (`NO_SNAPSHOT_AT_CUTOFF`, Exit `2`) by default when `asset_kind in ("all", "text")` (or `--require-snapshot` is passed) and `snapshot_ref is None`. Exempt `asset_kind == "texture"` when `--require-snapshot` is not passed (`db_snapshot_ref: null`).
    - When `asset_kind in ("all", "text")` and a `ledger_corpus_observations` row exists at `event_id <= cutoff_event_id`, verify the latest observation's `snapshot_id == snapshot_ref["snapshot_id"]`; otherwise fail closed (`LEDGER_OBSERVATION_STALE_SNAPSHOT`, Exit `2`).
- **`M05` (Checkpoint postflight verification on exceptions & CLI contract sync):**
  - In `src/mimi/state/db.py` (`open_state_readonly_checkpoint()`): run postflight `before != _checkpoint_stamp(path)` in a `finally:` block so concurrent DB mutation during an exception raises `AUDIT_STATE_CHANGED`.
  - In `docs/CLI_CONTRACT.md:80`: update schema `0006` reference to `0007` and align `H07`/`H14` CLI behavior notes.

---

### Wave B — Corpus Reconciliation, Provenance & Schema Parity (`H04`, `H05`, `H08`, `H09`, `H10`, `H11`, `M01`, `M02`)

- **`H04` (Snapshot-only `ledger record` preserves prior corpus evidence):**
  - When `tl_root is None` (`scan is None`, `scan_complete = 0`): for existing `PRESENT` `text:entry:*` assets, carry forward prior corpus fields (`occurrences`, `folder_path`, `file_path`, `content_sha256`, `mapping_status`, `provenance_status`, `first_seen_*`, `last_content_*`, `last_path_move_*`) and refresh only DB-derived fields (`bindings`, `category`, `category_tier`, `unit_id`, `display_label_policy`, `source_table`, `field_path`). Skip unchanged assets; emit `STATUS_UPDATE` (never `CONTENT_EDIT`) when DB metadata/bindings change.
  - In `exporter.py`, resolve top-level `tl_commit` from the latest observation with `tl_commit IS NOT NULL` at `event_id <= cutoff_event_id` so snapshot-only records do not blank out `tl_commit`.
- **`H05` (Deleting final TL occurrence of a still-existing DB entry):**
  - When `scan_complete == 1`, a DB-backed `text:entry:*` asset previously had non-empty `occurrences` (`prior["content_sha256"] is not None`) and now has `occurrences == []`: emit `event_kind = 'REMOVED'`, `presence_state = 'REMOVED'`, preserve `bindings` (`DB_ENTRY` for current DB membership) and all prior content/move provenance (`content_sha256`, `last_content_change_commit`, `last_content_editor`, `last_content_changed_at`, `last_path_move_*`), set `folder_path = None`, `file_path = None`, `mapping_status = 'UNRESOLVED'`, and increment `stats["removals"]` (never `CONTENT_EDIT`).
- **`H08` (Strict `scan_complete` gating):**
  - Add nullable `configured_output TEXT` to `ledger_corpus_observations` in `0007`.
  - Set `scan_complete = 1` ONLY if: (1) `scan is not None` and `len(scan.files) > 0` and `(keys_indexed > 0 or regex_lines > 0)`, (2) `scan.summary.encoding_hazard_count == 0` and zero blocking decode/malformed anomalies (excluding informational `REGEX_DIRECTIVE`, `DUPLICATE_IDENTICAL`, `DUPLICATE_CONFLICT`, `PERCENT3D_HAZARD`), and (3) normalized `configured_output` matches the previous `scan_complete = 1` observation (if any).
  - Never emit `REMOVED` tombstones (neither `text:tl:*` nor `H05` `text:entry:*`) when `scan_complete == 0`.
- **`H09` (Per-location content & raw-byte proof for `PATH_MOVE` / `LINE_SHIFT` / `CONTENT_EDIT`):**
  - In `src/mimi/xuat/scanner.py`: add `raw_line_sha256` (SHA-256 of the exact raw line bytes + line ending) to each parsed entry dict (additive, backwards-compatible with all M1/Stage 3/4 callers).
  - In `0007`: add nullable `raw_line_sha256 TEXT CHECK (raw_line_sha256 IS NULL OR length(raw_line_sha256) = 64)` to `ledger_asset_occurrences`.
  - Compute `content_sha256` over the **sorted unique set** of `(key_sha256, value_sha256)` pairs so duplicate multiplicity changes of identical translations do not fabricate a `CONTENT_EDIT`.
  - Classification for non-empty `prior` -> `cur` occurrences:
    1. `content_sha != prior_content` OR (same `loc_set` and per-location `{(path, member): sorted_distinct(key_sha, value_sha)}` changed, catching cross-file value swaps) -> `CONTENT_EDIT`.
    2. `loc_set != prior_loc`: unambiguous `PATH_MOVE` ONLY when `len(prior_occs) == 1 == len(cur_occs)`, decoded `(key_sha, value_sha)` matches, AND `raw_line_sha256` is non-null and identical. Single-to-single move with differing `raw_line_sha256` (raw-byte/EOL mutation) -> `CONTENT_EDIT`. Multi-occurrence / multiplicity-changed location move -> `OBSERVED` with `move_attribution = "AMBIGUOUS"`.
    3. Same `loc_set` and same per-location content set: line-number-only change with equal per-location multiplicity -> `LINE_SHIFT`; multiplicity change only -> `OBSERVED` (no `last_content_change_commit` advance).
- **`H10` & `H11` (Frozen vocabularies, `SHARED`/`GLOBAL` scope, strict stdlib schema parity):**
  - Freeze enums across `0007` `CHECK` constraints, `schemas/html_ledger.v1.schema.json`, `schemas/texture_records.v1.schema.json`, and `recorder.py`:
    - `category`: `GENERAL | SKILL | MISSION | PROFILE | TEXTURE | UNCLASSIFIED`
    - `category_tier`: `SKILL_MECHANIC | SKILL_DISPLAY | HOMESCREEN_BIRTHDAY | BOND_ROOM_STORY | UNIT_PROFILE_CHARACTER | MENU_UI_GLOBAL | TEXTURES | OUT_OF_PROFILE`
  - Enforce `unit_id = None` and `display_label_policy = None` whenever `routing_scope != "SINGLE_UNIT"` OR `len(owners) != 1`.
  - In `import_texture_records()` / `_validate_texture_item()`:
    - Accept ONLY JSON `list` or `dict` with exact keys `{"textures"}` (reject `assets` wrapper and extra top-level keys).
    - Enforce `additionalProperties: false` on record, `status_axes`, `provenance`, and `kind_payload`.
    - Require lowercase 64-hex `file_sha256` (no `.lower()` coercion).
    - Require `"provenance"` when present to be a `dict` (never `item.get("provenance") or {}`); reject non-`str`/non-`None` values in `display_label_policy`, `variant`, `kyouka_asset_path`, `folder_path`, `file_path`, `original_translated_at`, `last_content_editor`.
    - Include `category`, `category_tier`, `unit_id`, `display_label_policy`, `original_author`, `original_translated_at`, and `last_content_editor` in texture unchanged detection; emit `STATUS_UPDATE` on metadata-only edits.
- **`M01` & `M02` (File-fingerprint reuse & Git cleanliness verification):**
  - `M01`: Load prior `(path, member) -> file_sha256` from the latest `scan_complete = 1` `ledger_observation_files` rows. When `tl_root` is scanned and a regular `.txt` file's raw SHA-256 matches the prior observation (and `snapshot_id` + `configured_output` are unchanged), skip per-line XUAT re-parsing for that file (or short-circuit the full manifest when 100% of file SHA-256s match), reusing prior occurrence tuples for unchanged files in `O(1)` per file.
  - `M02`: In `_resolve_git_head(tl_root)`, also run `git -C <tl_root> status --porcelain`. Only mark `provenance_status = "GIT_COMMIT_ATTRIBUTED"` when the checkout is a verified clean Git repo matching `resolved_commit`; if dirty or unverified, emit a warning, do not auto-attribute dirty edits to `HEAD`, and set `provenance_status = "UNVERIFIED_LEGACY"`.

---

### Wave C — Release Verifier, Folder Docs & CLI (`H01`, `H02`, `M03`, `M04`, `M06`)

- **`H01` (Statement-ordered PowerShell packaging parser in `src/mimi/docs/release_check.py`):**
  - Replace global regex scraping with a lightweight statement-ordered PowerShell scanner (strictly stdlib, no full interpreter):
    - Strip `#` comments outside quotes and join line-continuation backticks.
    - Split top-level and function-body statements on `;` and newlines outside quotes, `@(...)`, and `{ ... }`.
    - Parse `function <name> { ... }` bodies statement-by-statement: bind inline excludes and parameter splats (`@Excludes`/`$Excludes`) **only** to actual `7z a` statements inside the function, ignoring unrelated commands (`Write-Host`, etc.).
    - Walk top-level statements in execution order: update `var_arrays` only as `$var = @(...)` / `+=` statements execute (late assignments cannot rescue earlier leaking calls), and maintain a `location_stack` (`Push-Location` / `Set-Location` / `Pop-Location`) so every `7z a` / helper invocation captures its active `archive_root` and current `var_arrays` snapshot.
    - Tokenize each `7z a` statement strictly up to `;` / `|` / `&&` / `||` so semicolon-chained strings (`7z a game.zip '*' ; Write-Host '-xr!*.md'`) never count as excludes.
- **`H02` (Archive-root binding, full planned target coverage, non-recursive glob fix & repo-root guard):**
  - In `_rule_matches_path()`: for non-recursive `-x!`, compile glob with `*` -> `[^/]*` and `?` -> `[^/]` (never `fnmatch` where `*` crosses `/`).
  - Rebase each target path relative to each invocation's captured `archive_root` before matching excludes; fail closed (`RELEASE_WORKFLOW_UNVERIFIABLE`) if `archive_root` is unresolvable.
  - In `src/mimi/docs/folder_notes.py`: compute all planned output `.md` paths (repo-relative, including companion files) **before** calling `verify_release_md_exclusion()`, passing the full list as `target_paths`.
  - Resolve the containing repository root by walking up from `safe_tl_root` (`.git` or `.github/workflows/release.yml`, fallback `safe_tl_root`). Check `writing_inside_repo` against `repo_root` (not just `--tl-root`). For any in-repo write, forbid arbitrary external `--release-workflow` overrides (Exit `7`, `RELEASE_WORKFLOW_OVERRIDE_FORBIDDEN`) unless it resolves to the canonical `repo_root / ".github/workflows/release.yml"`.
- **`M03`, `M04`, `M06` (Folder notes replay, explicit missing DB, header tightening, exit codes):**
  - `M03`: In `folder_notes.py` (`_load_folder_status_counts`), reuse `exporter._replay_entry_work_events()` (with `H03`/`H13` epoch + genuine-transition rules) so `quality_status` counts match exported ledger state. When `--state-db` or `--as-of-event-id` is explicitly passed and the State DB is missing, fail closed (`AUDIT_STATE_MISSING`, Exit `2`) instead of silently returning `{}`.
  - `M04`: Tighten `_verify_generated_header()` to require the metadata blockquote at its exact structural position (line 3, `count == 1`) and reject malformed/case-variant `mimi:generated` marker candidates with `FOLDER_DOC_MARKER_MALFORMED` / `FOLDER_DOC_MARKER_AMBIGUOUS`.
  - `M06`: Keep missing CLI selectors (`tl_root is None and release_workflow is None`) at Exit `2` (`CliUsageError`). Map missing, non-regular, unreadable, or oversized `release.yml` evidence consistently to Exit `7` (`WorkflowValidationError`), catching `WorkflowValidationError` for non-enforced out-of-repo staging warnings in `folder_notes.py`.

---

## 2. Exact Impacted Files & Contract Adjustments

### Modified Source, Schema & Doc Files
| Wave | File | Change Summary |
| :--- | :--- | :--- |
| A | `src/mimi/state/db.py` | Enable `PRAGMA recursive_triggers = ON;` (`H12`); run checkpoint postflight stamp check in `finally:` (`M05`). |
| A | `src/mimi/state/transitions.py` | Add `monotonic_event_utc(conn)` helper and enforce non-decreasing `state_events.created_at` (`H06`, `H07`). |
| A | `src/mimi/delta/engine.py` | Capture `now_tx2` inside Tx 2 and forward to `select_complete()`; move `publish_evidence()` before `status = 'COMPLETE'` (`H06`, `H12`). |
| A | `src/mimi/delta/activation.py` | Single `now` inside `BEGIN IMMEDIATE` forwarded to `transition_entry_presence()` and `select_complete()` -> `transition_work_state()` (`H06`). |
| A | `src/mimi/workflow/review.py` | Emit `state_events` row on `unarchive` `entry_work` initialization (`H13`). |
| A, B | `src/mimi/state/migrations/0007_folder_docs_and_event_ledger.sql` | Add post-`COMPLETE` `master_snapshots` triggers, `state_events` monotonicity trigger, late-child `BEFORE INSERT` seal triggers (`H12`), `configured_output` on `ledger_corpus_observations` (`H08`), `raw_line_sha256` on `ledger_asset_occurrences` (`H09`), and frozen `category`/`category_tier` `CHECK` enums (`H11`). |
| A, B | `src/mimi/ledger/exporter.py` | Content-epoch `last_content_edit_event_id` replay cutoff (`H03`), genuine-transition + `UNTRANSLATED` replay (`H13`), default snapshot prerequisite + `texture`-only exemption + stale-observation check (`H14`), non-null `tl_commit` resolution (`H04`). |
| A, B | `src/mimi/ledger/recorder.py` | Clear approval/review on `CONTENT_EDIT` (`H03`), live commit clock vs `--observed-at` provenance (`H07`), snapshot-only preservation (`H04`), final-occurrence `REMOVED` (`H05`), strict `scan_complete` (`H08`), per-location + `raw_line_sha256` move/edit classification (`H09`), strict texture schema validator (`H10`), frozen enums + `SHARED`/`GLOBAL` scope + texture metadata diff (`H11`), unchanged-file fingerprint reuse (`M01`), clean Git check (`M02`). |
| B | `src/mimi/xuat/scanner.py` | Add `raw_line_sha256` per parsed entry (`H09`) and optional unchanged-file skip hook (`M01`). |
| B | `schemas/html_ledger.v1.schema.json` | Add frozen `enum` constraints on `category` and `category_tier` (`H11`). |
| B | `schemas/texture_records.v1.schema.json` | Add frozen `enum` constraints on `category` and `category_tier` (`H11`). |
| C | `src/mimi/docs/release_check.py` | Statement-ordered PowerShell parser (`H01`), archive-root rebasing + non-slash `-x!` glob (`H02`), Exit `7` evidence normalization (`M06`). |
| C | `src/mimi/docs/folder_notes.py` | Full planned target path verification + containing repo-root & `--release-workflow` override guard (`H02`), workflow replay + explicit missing DB fail-closed (`M03`), strict header/marker validation (`M04`), `WorkflowValidationError` staging warning alignment (`M06`). |
| C | `src/mimi/cli.py` | Pass explicit `--state-db` / `--as-of-event-id` presence flag to `generate_folder_docs()` (`M03`). |
| A | `docs/CLI_CONTRACT.md` | Update line 80 `0006` -> `0007` (`M05`) and sync `H07`/`H14` contract notes. |

### Protected Files (Must Remain Byte-Identical)
- `src/mimi/state/migrations/0001_init.sql` through `0006_recovery_steward_foundation.sql`
- `src/mimi/masterio/readonly.py`, `derived-v1` extract adapters, `src/mimi/xuat/regex_rules.py` (`F-04`), `src/mimi/workflow/glossary_matcher.py`, `pyproject.toml`

### Required Existing Test Contract Adjustments
- `tests/unit/test_ledger_as_of.py`:
  - `test_same_second_sequential_writes_and_backdated_observation_rules` & `test_event_id_and_finalized_utc_exports_conform_to_html_ledger_schema`: update to monkeypatch `mimi.state.transitions.utc_now_iso` (deterministic simulated clock) rather than using `--observed-at "2020-01-01T00:00:01Z"` to backdate `state_events.created_at`, and pass `asset_kind="texture"` (or ingest a snapshot) per `H14`.
- `tests/unit/test_folder_docs.py`:
  - Any test expecting Exit `2` (`CliUsageError`) for missing `release.yml` when `--tl-root` or `--release-workflow` *is* supplied must update to Exit `7` (`WorkflowValidationError`) per `M06`.

---

## 3. Key Trade-Offs & Failure Paths

1. **`H07` Finalized UTC Sealing vs. Historical Testability:**
   - Sealing `state_events.created_at` to live `utc_now_iso()` prevents any caller from mutating an already-finalized `--as-of-utc T` export, at the cost of no longer letting CLI tests forge past `state_events.created_at` via `--observed-at`. Routing all writer/exporter clock reads through `transitions.utc_now_iso` gives tests instant, zero-sleep deterministic clock stepping without weakening production sealing.
2. **`H14` Snapshot Prerequisite vs. `texture`-Only Workflows:**
   - Failing closed (`NO_SNAPSHOT_AT_CUTOFF`) by default for `all`/`text` satisfies the Issue #17 Addendum, while explicitly exempting `asset_kind="texture"` (unless `--require-snapshot` is passed) preserves independent texture-only ledger pipelines without breaking `db_snapshot_ref: null` schema compatibility.
3. **`0007` In-Place Additive Refinement vs. `0008`:**
   - Because PR #18 (`0007`) is still an unmerged Draft PR, tightening `0007` in place (triggers, `configured_output`, `raw_line_sha256`, `CHECK` enums) avoids shipping a half-sealed `0007` + immediate `0008` patch while keeping `0001`–`0006` 100% untouched.
4. **Release Verifier Scope (`H01`/`H02`):**
   - A statement-ordered PowerShell scanner handles all real `release.yml` idioms (`Push-Location`/`Pop-Location`, `@(...)` array splats, helper functions, `;` chaining) while failing closed on dynamic/unresolvable expressions (`RELEASE_WORKFLOW_UNVERIFIABLE` / `RELEASE_PACK_MISSING_EXCLUDES`), avoiding the complexity and maintenance surface of a full PowerShell AST interpreter.

---

## 4. Agent Execution Split (Smart Agent vs. Chores Agent)

### Smart Agent (Core Coding Only — Stop Immediately After Core Implementation)
1. **Wave A Core:** `db.py`, `transitions.py`, `delta/engine.py`, `delta/activation.py`, `workflow/review.py`, `0007_folder_docs_and_event_ledger.sql`, `ledger/exporter.py`.
2. **Wave B Core:** `xuat/scanner.py`, `ledger/recorder.py`, `schemas/html_ledger.v1.schema.json`, `schemas/texture_records.v1.schema.json`.
3. **Wave C Core:** `docs/release_check.py`, `docs/folder_notes.py`, `cli.py`, `docs/CLI_CONTRACT.md` (line 80 + M2 notes).
4. **Handoff:** Stop after core coding (max 1 quick syntax/import check if needed) and emit `[HANDOFF: READY FOR TESTING & CHORES]`.

### Chores Agent (Tests, Verification & Delivery — Wave D)
1. **Update existing tests** for `H07`/`H14`/`M06` contract rulings (`test_ledger_as_of.py`, `test_folder_docs.py`).
2. **Add the 4 previously queued ledger tests:**
   - `test_ledger_cli_end_to_end_record_import_export`
   - `test_ledger_upgrade_from_0001_to_0007` (with `PRAGMA integrity_check` + `PRAGMA foreign_key_check`)
   - `test_ledger_append_only_triggers_block_mutation_and_delete` (including `INSERT OR REPLACE` + late-child insert rejection)
   - `test_ledger_export_pre_0006_fallback_ignores_idempotent_noop`
3. **Add targeted regression tests** for all 14 P1 (`H01`–`H14`) and 6 P2 (`M01`–`M06`) findings (semicolon chaining, late `$excludeArgs`, non-recursive `-x!`, in-repo `--release-workflow` override rejection, `CONTENT_EDIT` approval invalidation, cross-file value swap, raw-byte move vs `PATH_MOVE`, duplicate multiplicity, snapshot-only preservation, final-occurrence removal, incomplete/changed-scope `scan_complete=0`, strict texture schema parity, `SHARED`/`GLOBAL` `unit_id`, dirty Git downgrade, folder notes replay & explicit missing DB, checkpoint postflight on exception).
4. **Run Standard Verification Gate & Protected-File Check:**
   - `py -3.12 scripts/check_repo_hygiene.py`
   - `py -3.12 -m ruff check src tests scripts`
   - `py -3.12 -m pytest -q`
   - Verify `git diff 95e8cc4a -- <protected files>` is empty.
   - Push to Draft PR #18 (`feat/m2-folder-docs-html-ledger`) and confirm both `ubuntu-latest` and `windows-latest` CI jobs pass.
