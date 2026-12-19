# Lead Triage: Independent Sandbox Review (`4f757e1e`) & `M-GCV3-02-PRE` Scope

Date: 2026-12-19
From: Mimi Lead Project AI
To: Owner / Smart Agent
Topic: Triage of independent GPT/Astra sandbox review (`ImaterialC/A@4f757e1e`) on `Leave-it-to-Mimi@69968bdb` and bounded scope for `M-GCV3-02-PRE` (Core Pipeline Safety Hardening)
Reply-to: `Mimi/20261219_sandbox/README.md` (`4f757e1ec36b66657d2f4ee85b177321ffaa66ba`)

## Verification Summary of Sandbox Findings

- **RT-04 matcher & batching confirmed solid:** 205/205 existing tests (with portable config), Ruff clean, 55/55 executed conformance vectors PASS (`72` explicitly `UNVERIFIED`), and real MasterDB stress runs (`74,649` rows, caps `60` & `15`, `0` reserved ID leaks, `0` conflicts, unchanged MasterDB). The `1,111` vs `1,112` reserved count delta is explained by the sandbox's newer attached `glossary.json` (`a2974904...`, `403` active entries) vs pinned `03b6abce` (`86e14702...`, `348` entries).
- **All 12 P0/P1 findings confirmed real** (reproduced in `evidence/control-red.txt` and `evidence/observations.txt`). The prototype overlay (`Mimi/20261219_sandbox/modified/`) is used as reference evidence only—never blind-copied—because it bundles v2 workpack filename/parser changes alongside standalone safety fixes.

## Bounded Scope Split

### 1. `M-GCV3-02-PRE` (Immediate Hardening Slice — Standalone Foundation Safety)
1. **P0 #1 — Workspace/Source Alias Guard (`cli.py`, `readonly.py`):** Reject canonical-path / `os.path.samefile` collisions between `workspace_db_path` and `derived_db_path`, `ref_master_db_path`, or `resolved_glossary_path` BEFORE constructing `WorkspaceStore` (including `status`). Exit `3` (`DATABASE_SAFETY_ERROR`).
2. **P1 #7 — WAL Snapshot Safety (`readonly.py`):** In `open_readonly_sqlite(..., copy_snapshot=True)`, refuse non-empty active `-wal` / `-journal` sidecars with `DatabaseSafetyError` so live WAL rows are never silently dropped (permit 0-byte WAL if required for existing `test_extract_and_delta.py` compatibility).
3. **P1 #11 — Fail-Closed Malformed Provenance (`glossary_sync.py`):** In `require_v2_workspace_snapshot()`, raise `GlossaryProfileError` on malformed/non-object `provenance_json` instead of falling back to `v2` (preserve valid legacy JSON objects without a `glossary` key as `v2`).
4. **P0 #4 — Apply Untracked & Dirty-Orphan Protection (`exporter.py`):** Preflight the full write set (creates, replacements, orphan prunes) before mutating any file; without `--force`, refuse to overwrite an untracked destination or prune a dirty managed orphan.
5. **P0 #5 — Undo Safety (`archiver.py`):** Validate run state, target `Text` root containment, backup file existence/hashes, and expected absence of pruned orphans (do not overwrite a recreated orphan) before any write; keep run active on failure.
6. **P1 #12 — Non-UTF-8 Safe Retirement (`archiver.py`):** Stop decoding/re-encoding retirement targets with `errors="replace"`; skip undecodable non-UTF-8 files with a diagnostic warning and preserve exact bytes.
7. **P2 Portability (`config/default_config.json`, `codec.py`):** Use portable forward-slash relative paths in `config/default_config.json`; in `verify_dotnet_regex(..., use_powershell=True)`, do not silently return `(True, "")` when PowerShell is unavailable.

### 2. Deferred to Planned M-GCV3-02 Slices (Do NOT Touch in `M-GCV3-02-PRE`)
- **M-GCV3-02B (RT-05):** `P0 #2` (approved human overwrite / strict response membership), `P0 #3` (positional workpack ID reuse & drift revalidation), `P1 #8` (partial/invalid `finish --apply`), `P1 #10` (`splitter.py` `last_snapshot_id` & v3 workpack contract).
- **M-GCV3-02C (RT-06):** `P2` tag nesting (`validator.py`) alongside Gate 5 `AvoidRule` & raw RHS `XU003`.
- **M-GCV3-02D (RT-07):** `P1 #6` (interrupted multi-file apply `IN_PROGRESS` crash recovery), `P1 #9` (staged-delete & `still_shadowed_by_unmanaged` simulator parity), `P1 #10` (364 shared-key v3 export safety).
- **Parked Post-M-GCV3-02:** `doctor`, `review-keys`, `inbox`, standalone `recover`, and update impact report.
