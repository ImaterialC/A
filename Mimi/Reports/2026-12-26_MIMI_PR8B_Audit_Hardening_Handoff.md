# PR 8B — Ops Convergence, Worker Protocol & Dashboard Hardening Handoff

**Date:** 2026-12-26  
**Repo / Branch:** `ImaterialC/Leave-it-to-Mimi` — `fix/audit-p8b-ops-convergence-protocol` (branched from `main` @ `30f26606c68d6110fad931fc4f992e0b88db98cd`)  
**Audit References:** `ImaterialC/A@6d43ba1e` (`P0-2`, `P1-2`, `P1-3`, `P1-5`, `P1-6`, `P2-1`), `ImaterialC/A@050290d2` (`S2-01`, `S2-02`, `S2-03`, §4.1), `ImaterialC/A@a3baae9a` (`S4-01`)

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes

1. **Atomic Partial Ops Receipts & Convergence (`P0-2` / `S2-01` / Qwen `F1`+`H3`)**
   - `src/mimi/ops/manifest.py`: Added `PARTIAL_RECEIPT_PREFIX` (`ops_partial_receipt:v1:`), `partial_receipt_key()`, `validate_partial_receipt()`, and optional `partial_target_states` support in `target_state(..., check_live=True)` so partially committed Mimi-owned targets are verified against their exact committed `(status, origin, en_sha256)` while un-imported targets still verify against frozen `prior_*` and genuine external edits still raise `linked target drift`.
   - `src/mimi/workpack/importer.py`: Added `ops_partial_receipts` support to `import_responses()` (mutually exclusive with `ops_receipts`, requires `require_complete_packs=False` and exact pack membership). Atomically persists `ops_partial_receipt:v1:{run_id}:{pid}` with per-target `target_states`, keeps `workpacks.status = 'OPEN'` for incomplete ops partial commits, recognizes prior partial receipts on subsequent partial or final complete imports, and atomically deletes `ops_partial_receipt` when superseded by a full `ops_receipt`.
   - `src/mimi/ops/collector.py`: Added `load_partial_receipts()`; updated `verify_pending()` and `collect()` to validate partial receipts, short-circuit idempotent retries of an identical partial payload (`partial_ordinary_committed=True` without redundant DB re-upserts), pass `ops_partial_receipts` for new/expanded partial ordinary imports, and pass `partial_key` when committing full `ops_receipts`.
   - `src/mimi/ops/health.py`: Updated `_inspect_db_readonly()` to load/validate `ops_partial_receipt:v1:{run_id}:*` and apply the same per-target `target_states` baseline check so active partial dispatches report healthy without disabling external-edit drift detection.
   - `src/mimi/ops/reset.py`: Extended `_clear_jobs_in_db()` to clear `ops_partial_receipt:v1:%` alongside `ops_receipt:v1:%`.

2. **Auto-Swap Unicode Crash & Protected-Span Parity (`P1-5` Qwen `A1` + `P1-3` GPT `S4-01`)**
   - `src/mimi/ops/protocol.py`:
     - Guarded `_apply_glossary_auto_swap()` with `active.get(matched.casefold())` (returning `matched` unchanged on Unicode `re.IGNORECASE` look-alikes like Turkish `İ`/`ı` instead of raising `KeyError`).
     - Wrapped `_mechanical_normalize()` in per-item `try/except (ValueError, KeyError, TypeError)` in both `_step_agent()` and `_merge_skill_clause_replies()` for clean slot-level error attribution.
     - Aligned `_PROTECTED_NORM_SPLIT_RE` with `glossary/placeholder.py` (`<rub...>`, `</rub>`, `[rub:...]`, `[/rub]`, `[url=...]`, `[/url]`, `[/?size(?:=...)?]`, `[/]`, `[RRGGBB-RRGGBB]` gradient, `\{[A-Za-z0-9_]+\}`, `\\n`, `%3D`) while keeping `protocol.py` 100% stdlib-only with zero `mimi.*` imports.

3. **Dashboard Single-Pass Template Substitution (`P1-6` / `S2-03`)**
   - `src/mimi/ops/dashboard.py`: Replaced chained `.replace("SNAPSHOT", ...).replace("LIVE_CONFIG", ...)` in `render_html()` with single-pass `_TEMPLATE_SENTINEL_RE.sub(...)` over the original `HTML` template so snapshot strings or inbox filenames containing `LIVE_CONFIG` / `SNAPSHOT` cannot corrupt embedded JSON.

4. **`.collected_packs.json` Parity, Idempotent `last_batch`, `saved_by_eid`, and Hybrid Edge Fixes (`P1-2` / `S2-02` / Qwen `F2`–`F6`)**
   - `src/mimi/ops/protocol.py`:
     - Exported strict fail-closed `read_collected_pack_ids(root, *, valid_pack_ids=None)` (rejecting symlinks/non-regular files, corrupt JSON, unexpected/missing keys, non-`1` version, non-list/non-string entries, duplicates, and pack IDs absent from the frozen assignment) and passed frozen assignment pack IDs from `agent()`.
     - Keyed `saved_by_eid` by `(workpack_id, entry_id)` across `_scan_agent_index`, `_build_turn_window`, `_step_agent`, `_save_agent`, and `agent()`.
     - Scoped `_results_dir_fingerprint(results, *, allowed_names=...)` to the segment's own `saved_items` so concurrent sibling segment writes into shared `results/` never thrash counts caches.
     - Decoupled `_step_agent()` `last_batch` idempotent replay from counts-cache `total_saved`/`names_sha` validity so mid-window `.collected_packs.json` updates or sibling writes never break identical-submission idempotency.
     - Added `--segment` support to `save` and `save-pack` CLI subcommands and wired `segment` through `_save_agent()` and its counts-cache persistence.
   - `src/mimi/ops/agent_job.py`: Switched `_read_collected_pack_ids()` to reuse `protocol.read_collected_pack_ids` (fail-closed) so `sync_collected_packs()` never silently wipes prior IDs on transient read/parse errors and `observe()` validates marker IDs against the frozen batch assignment.
   - `src/mimi/ops/health.py`: Aligned `_inspect_collected_file()` with the same strict schema + duplicate + assignment-membership checks.
   - `src/mimi/ops/collector.py`: Surfaced `agent_job.sync_collected_packs()` failures in `cleanup_pending` (returning exit code `5` with `next_action="Retry collection bookkeeping"`) alongside `diagnostics`; fixed `agent_filter` in `observe()` from `target_batches | target_segs` to `(target_batches or set()) | (target_segs or set())`.

### Design Rationale / Notes
- **Partial Receipt Representation (No Schema Bump):** `schema.sql` (`SCHEMA_VERSION = "2"`) constrains `workpacks.status` to `('OPEN', 'IMPORTED', 'VALIDATED')`. Storing `ops_partial_receipt:v1:{run_id}:{pid}` in `meta` with per-target `target_states` (`status`, `origin`, `en_sha256`) and keeping `workpacks.status = 'OPEN'` until completion preserves `SCHEMA_VERSION = "2"`, keeps `reset --scope jobs` semantics intact, and retains full external-edit drift detection on both imported and un-imported targets.
- **Ghost `.collected_packs.json` Boundary:** A standalone worker has no access to `mimi.db`, so it enforces strict schema + frozen-assignment membership (`valid_pack_ids`); DB-backed ghost detection (pack IDs in the batch without a committed DB receipt) remains enforced in `health.py` (`collected_sync_issues`) while host `sync_collected_packs()` fails closed and surfaces sync errors as `cleanup_pending`.

### Checks Run (Coding Phase Only)
- `py -3.12 -m py_compile` on all 8 touched files: **PASS**
- `PYTHONPATH=src py -3.12 -c` import check of all 8 modules + AST verification that `src/mimi/ops/protocol.py` has zero `mimi.*` or relative imports: **PASS** (`IMPORTS_OK_AND_ZERO_MIMI_AST_OK`)

### Unverified / Remaining Verification (For Chores Agent)
- **Test Focus:**
  1. **Partial-import convergence & crash recovery (`S2-01`):** Commit partial ordinary pack (`include_partial=True`), retry `collect(..., include_partial=True)` without closing dispatch (must succeed idempotently), verify `health.inspect_dispatch_health()` reports healthy (no false drift), add remaining entries and finalize full `collect()` (must supersede `ops_partial_receipt` with full `ops_receipt`), and verify external DB edit to either a partially-imported or un-imported target STILL raises `linked target drift`.
  2. **Auto-swap Unicode & protected spans (`P1-5` / `S4-01`):** Turkish `İllya`/`ıllya` no longer throws `KeyError` in `_apply_glossary_auto_swap` or `worker.py step`; `[url=Gio]`, `[rub:Gio]`, `<rub=Gio>`, `[size=Gio]`, `[/url]`, `[/rub]`, `[/size]`, `[/]` preserve attributes verbatim; `_mechanical_normalize` exceptions are attributed to the failing slot.
  3. **Dashboard template sentinel collision (`S2-03`):** `dashboard.render_html()` with `LIVE_CONFIG`, `SNAPSHOT`, and `LIVE_CONFIG.zip` in snapshot fields produces valid parseable JSON in both `<script id="snapshot">` and `<script id="mimi-live">`.
  4. **`.collected_packs.json` parity & `cleanup_pending` (`S2-02` / §4.1):** Malformed JSON, wrong version, duplicate IDs, and out-of-assignment pack IDs fail closed identically across `protocol.read_collected_pack_ids`, `agent_job.observe`, `agent_job.sync_collected_packs`, and `health._inspect_collected_file`; forced `sync_collected_packs` `OSError` populates `cleanup_pending` and returns exit code `5`.
  5. **`last_batch` replay, `saved_by_eid`, `--segment` on `save`/`save-pack`, `collector.observe` `None | set`:** Mid-window `.collected_packs.json` update shrinking `total_saved` and concurrent sibling segment writes to `results/` still allow identical `last_batch` replay without thrashing counts cache; `save`/`save-pack --segment w01` writes only `.worker.counts.w01.json`; `collector.observe` with `target_batches=None` and `target_segs={"w01"}` does not raise `TypeError`.
  6. **Isolated standalone worker check:** Copy `src/mimi/ops/protocol.py` to a temp `worker.py` and run `py -3.12 -I worker.py --help` with `PYTHONPATH` unset.
- **Remaining Chores:**
  - Add focused regression test suite `tests/test_pr8b_audit_hardening.py`.
  - Run `pytest` on `tests/test_pr8b_audit_hardening.py`, `tests/test_pr6a_worker_protocol.py`, `tests/test_pr7_multiworker_hybrid.py`, `tests/test_pr7b_live_health.py`, `tests/test_reset.py`, `tests/test_skill_receipt_target_ids.py`, and full test suite (verifying `ruff` / lint if configured).
  - Commit on `fix/audit-p8b-ops-convergence-protocol`, merge to `main`, push, and clean up the feature branch if all checks pass.
