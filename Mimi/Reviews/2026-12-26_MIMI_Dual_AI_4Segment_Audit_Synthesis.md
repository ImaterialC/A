# Leave-it-to-Mimi — Dual-AI 4-Segment Adversarial Audit Synthesis & Triage

**Date:** 2026-12-26  
**Baseline Audited:** `ImaterialC/Leave-it-to-Mimi` `main` @ `a19d4de507f65251ac5547268fae360da0a766d1` (and matching `ai-slices`)  
**Auditors:**
- **GPT Web** (Full repo archive + real `master_cdb_derived.db` + `docs/glossary/` + Linux sandbox):
  - S1: `ImaterialC/A@61f4dceb` (`Mimi/Reviews/2026-12-25_Audit_S1_Extract_Glossary_GPT.md`)
  - S2: `ImaterialC/A@050290d2` (`Mimi/Reviews/2026-12-25_Audit_S2_Ops_Hybrid_Health_GPT.md`)
  - S3: `ImaterialC/A@90a2f276` (`Mimi/Reviews/2026-12-25_Audit_S3_Skill_Clauses_GPT.md`)
  - S4: `ImaterialC/A@a3baae9a` (`Mimi/Reviews/2026-12-25_Audit_S4_Workpack_XUAT_Undo_GPT.md`)
- **Qwen** (`ai-slices` branch + Python 3.10 sandbox; S1/S3 full, S2/S4 partial due to sandbox/tool-budget cutoff):
  - S1 (`Qwen__20261226_jzp6o3ryd.txt`), S2 (`Qwen__20261226_nkr0jzget.txt`), S3 (`Qwen_text_20261226_c94ltigr7.txt`), S4 (`Qwen__20261226_h5iy6nkur.txt`)

---

## 1. Cross-Auditor Agreement Matrix (Anti-Bias Verification)

### A. Unanimously Confirmed High-Impact Defects (Found Independently by BOTH GPT & Qwen)

| ID | Segment | GPT Ref | Qwen Ref | File(s) | Confirmed Impact |
|---|---|---|---|---|---|
| **P0-1** | S1 | `S1-01` (High) | `DEFECT-1` (High) | `src/mimi/extract/global_masterdb.py` | Shared-key (`key_collapsed_sha`) propagation bypasses both `skip_semantic_drift` (GPT repro) and `check_global_quality_exclusion` / `missing_popup_newlines` (Qwen repro), persisting rejected Global EN as `REVIEWED`. |
| **P0-2** | S2 | `S2-01` (P2) | `F1` (High) + `H3` | `src/mimi/ops/collector.py`, `workpack/importer.py`, `ops/manifest.py`, `ops/health.py` | `include_partial=True` commits partial ordinary translations and marks `workpacks.status='IMPORTED'` without an ops receipt; any retry (or crash between SQL commit and dispatch close) permanently deadlocks `verify_pending()` with `linked target drift`. |
| **P0-3** | S3 | `S3-01` (High) | `C8` (Med) | `src/mimi/skill/state.py` | `sync_skill_state()` downgrades a `clause_v1` balance-patch candidate to `STALE` / `legacy_whole` and drops `clause_en` *before* `.NET` verification succeeds. Any transient verifier failure permanently destroys the 0-LLM retry path. |
| **P1-1** | S1 | `S1-03`, `S1-04` (Med) | `F-11`, `F-9` (Low) | `src/mimi/glossary/units.py`, `staged.py` | Resolved-unit cache accepts tampered payload without recomputing `snapshot_sha256`; `stage_and_activate_glossary()` reuses an existing revision directory without verifying its tree hash before switching `active.json`. |
| **P1-2** | S2 | `S2-02` (P2), `4.1` | `F5` (Low), `F2` (Med) | `src/mimi/ops/agent_job.py`, `protocol.py`, `collector.py` | `.collected_packs.json` host/worker asymmetry (`agent_job` fails OPEN and can wipe prior IDs on transient read error; `collector` downgrades sync errors to diagnostic; `protocol` trusts ghost IDs and loses `last_batch` idempotent replay when `.collected_packs.json` shrinks `total_saved` or a sibling segment writes to `results/`). |
| **P1-3** | S4 | `S4-01` (Med) | `C1` (Hyp) | `src/mimi/ops/protocol.py`, `glossary/placeholder.py` | `_PROTECTED_NORM_SPLIT_RE` omits `[url=...]`, `[rub:...]`, `<rub=...>`, `[size=...]`; `_apply_glossary_auto_swap` rewrites markup attributes (reproduced by GPT). |
| **P1-4** | S3 | `S3-04` (Med), `S3-05` (Low), `S3-06` (Hyp) | `M1` (Low), `C3` (Med), `C4` (Med) | `src/mimi/skill/compiler.py`, `src/mimi/ops/protocol.py` | Pre-escape `RAW_DOTNET_CAPTURE_RE` rejects literal `$5` and escaped `$$5`; `assemble_popup_v2` header normalization produces `?:`/`!:` and strips `...`; `_insert_metric_tags` substring guard duplicates partial `(18s)` or suppresses trailing tags. |

---

### B. Single-Auditor Confirmed High-Value Defects (Missed by the Other Due to Input/Budget Differences)

| ID | Segment | Auditor | Ref | File(s) | Confirmed Impact |
|---|---|---|---|---|---|
| **P0-4** | S3 | **GPT** *(had real DB)* | `S3-02` (High) | `src/mimi/skill/metadata.py` | **Real MasterDB proof:** `target_count > 1` admits sentinel `target_count = 99`. All 1,020 emitted visible range facts in the real DB have `target_count = 99`, including **374 single-target (`target_area = 1`)** actions such as `u107901` (`敵単体の物理防御力を{0}ダウン`) wrongly tagged `(480 range)`. |
| **P1-5** | S4 | **Qwen** | `A1` (High) | `src/mimi/ops/protocol.py` | **Reproduced crash:** `re.IGNORECASE` matches Turkish `İ`/`ı` (`İllya`/`ıllya`) whose `.casefold()` is missing from `active`, throwing unhandled `KeyError` out of unguarded `_mechanical_normalize` and crashing the entire `worker.py step` batch with cryptic stderr `'i̇llya'`. |
| **P1-6** | S2 | **GPT** | `S2-03` (P2) | `src/mimi/ops/dashboard.py` | **Reproduced:** Chained `.replace("SNAPSHOT", ...).replace("LIVE_CONFIG", ...)` corrupts snapshot JSON (and embeds live token JSON inside snapshot text) whenever an inbox filename or snapshot string contains `LIVE_CONFIG` (e.g. `LIVE_CONFIG.zip`). |
| **P1-7** | S4 | **GPT** | `S4-06` (High) | `src/mimi/xuat/archiver.py` | **Reproduced:** Full `undo_run()` is NOT crash-resumable — crashing after restoring file 1 of 2 leaves the run `ACTIVE` with file 1 already at pre-run hash, causing retry `undo` to fail on hash mismatch without safe recovery. |
| **P1-8** | S4 | **GPT** | `S4-05` (Med) | `src/mimi/xuat/exporter.py`, `archiver.py` | **Reproduced:** `--reconcile-missing` classifies a previously-managed deleted file as `created_managed_files`; undoing that run deletes the pre-existing `managed_files` row from `mimi.db`. |
| **P1-9** | S4 | **GPT** | `S4-04` (High) | `src/mimi/xuat/codec.py`, `exporter.py` | **Reproduced:** Literal uppercase `%3D` is unescaped to `=` on parse, `has_percent3d_hazard` is hardcoded `False`, and exporter emits lossy lines without round-trip verification. |
| **P1-10** | S4 | **GPT** | `S4-02`, `S4-03` (Med) | `src/mimi/workpack/importer.py`, `glossary/assignment.py` | Missing local per-workpack Assignment JSON silently skips `Assignment.finish()` token-count enforcement; `from_local_state()` trusts embedded hashes and mutable `en` values without validating against frozen run/glossary metadata. |
| **P1-11** | S1 | **GPT** | `S1-05` (Med) | `src/mimi/glossary/units.py` | `_open_readonly_db()` uses `mode=ro` without `immutable=1` / sidecar check, reading SQLite WAL frames while cache key hashes only the main `.db` file. |
| **P1-12** | S3 | **Qwen** *(verify vs live DB)* | `C1` (High) | `src/mimi/xuat/patterns.py`, `skill/compiler.py` | `SKILL_NUMBER_CAPTURE = r"(\d+)"` rejects decimal (`18.5`), negative (`-50`), or comma-grouped (`1,234`) dynamic `{0}` values at runtime while verification samples only test ASCII integers. Needs real-DB verification before widening. |
| **P1-13** | S3 | **GPT + Qwen** | `S3-03`, `C2`, `C5`, `C6`, `C7`, `C9`, `C10` | `src/mimi/skill/{workflow,state,metadata,compiler}.py`, `ops/protocol.py` | Exact duplicate cross-group regex skipped in `_check_global_skill_collisions()`; `:g` 6-sig-fig float truncation in `format_skill_number`/`format_const_number`; `inspect_jp_duration` mixed dynamic+literal contradiction blind spot; `audit_skill_state` `div10` FP (`every 1.8s`) & FN; LF-divergent cluster rep asymmetry leaving initial lookup uncovered; set-based placeholder validation ignoring repeated backref counts; `reset_bad_skill_groups` stale `assembly_version`. |
| **P2-1** | S1/S2/S4 | **GPT + Qwen** | `DEFECT-2`, `F-10`, `F3`, `F4`, `F6`, `S4-07`, `S4-08`, `B2` | Various | Incomplete `stale_global_eids_to_clear`; `pinned_revision` ignored on cache hit; `saved_by_eid` bare-eid key; `save`/`save-pack` bypassing `--segment`; `None | set` in `collector.observe`; `pattern_specificity_key` unescaped `.` wildcard; `audit_unmasked_avoid` swallowing `GlossaryV4Error`; `warning_review` unauthenticated display list. |

---

### C. Triaged Out / Deferred / Non-Blockers (Do NOT Churn Now)

| Item | Auditor Ref | Decision | Rationale |
|---|---|---|---|
| Composite/string PK delimiter serialization | GPT `S1-02`, Qwen `H-1` | **DEFER format migration** (add delimiter guard only) | 0 collisions across all 181,050 real MasterDB rows (all 19 composite PK tables use integer IDs). Changing `format_record_key()` would invalidate every `entry_id` in the user's live `data/mimi.db`. Only reject `, ` / `=` if a future string PK ever contains them. |
| v2 `approve` missing `contains_japanese` | Qwen `B1` | **Low defense-in-depth** (not a live bypass) | Legacy `v2` profile is retired (`v4-safe-external-1` only). Still worth a 3-line guard inside `_validate_glossary_free_row()`. |
| `ref_master_conn` cross-revision owner union | GPT `S1-06` | **P2 / Deferred** | Optional `ref_master_db_path` is empty by default; fix when convenient, not release-blocking. |
| `force_overwrite_protected` inert flag | GPT `S1-07`, Qwen `DEFECT-3` | **P3 / Minor** | Already safely fails closed (`allow_overwrite_protected=False`); emit deprecation warning or prune in cleanup. |
| `hidden_routed == 0` (488 hidden facts dropped) | GPT `S3-07` | **Keep conservative guard** | Intentional fail-closed safety against attaching hidden stat timers to unrelated visible damage clauses; requires separate domain study before loosening. |
| `prompt_sha256` unchecked | GPT `S4-09` | **P3 / Minor** | `auto-start` sets `write_prompts=False`; legacy `split` path only. |
| `MIMI-EXTRACT-001` optional-column preservation | GPT S1 §5.1, Qwen S1 §5 | **VERIFIED CLEAN** | Confirmed fixed across both audits. |
| `DashboardHealthServer`, ZIP, GitHub provenance, BossDesc Rev 4, Glossary v4 490/490 parity, Deterministic Materializer | GPT S1/S2/S4, Qwen S1/S4 | **VERIFIED CLEAN** | Strong positive confirmation across all core safety boundaries. |

---

## 2. Recommended 3-PR Hardening Execution Plan (Base: `main @ a19d4de5`)

1. **PR 8A (`fix/audit-p8a-global-glossary-skills`) — Data Integrity & Skill Pipeline (S1 + S3):**
   - `P0-1` + `DEFECT-2` (`global_masterdb.py`): Exclude drifted/quality-excluded rows from propagation targets + clean stale-global revert.
   - `P0-4` (`skill/metadata.py`): Fix `target_count = 99` sentinel false AoE `(N range)` emission (verified against real `master_cdb_derived.db`, incl. `u107901`).
   - `P0-3` (`skill/state.py`): Preserve retryable `clause_v1` + `clause_en` on transient `.NET` failure.
   - `P1-1` + `P1-11` + `F-10` (`glossary/units.py`, `glossary/staged.py`): Verify `snapshot_sha256` on cache hit, validate/self-heal existing revision dir before activating, enforce WAL/immutable DB-open parity, check `pinned_revision` on fast path.
   - `P1-4` + `P1-12` + `P1-13` (`skill/{workflow,state,metadata,compiler}.py`, `ops/protocol.py`, `xuat/patterns.py`): Verify real-DB dynamic decimal/comma/negative `{0}` values for `SKILL_NUMBER_CAPTURE`, fail closed on duplicate cross-group regexes, fix `$$N` escape scan, header `?:`/`!:`/`...`, `:g` float rounding, `_insert_metric_tags` suffix-aware guard, `inspect_jp_duration` mixed dynamic+literal contradiction, `audit_skill_state` div10 precision/recall, LF-divergent cluster initial coverage, placeholder `Counter` multiplicity, and `reset_bad_skill_groups` consistency.
2. **PR 8B (`fix/audit-p8b-ops-convergence-protocol`) — Ops Convergence, Worker Crash & Dashboard (S2 + Protocol):**
   - `P0-2` (`collector.py`, `importer.py`, `manifest.py`, `health.py`): Atomic partial ops receipt / partial-state support so `verify_pending()` and `health.py` never deadlock after partial commit or crash-before-close.
   - `P1-5` + `P1-3` (`ops/protocol.py`): Guard `_apply_glossary_auto_swap` against Unicode `İ`/`ı` `KeyError` + wrap `_mechanical_normalize` per-item + align protected-span grammar (`[url=...]`, `[rub:...]`, `<rub=...>`, `[size=...]`).
   - `P1-6` (`ops/dashboard.py`): Single-pass template replacement eliminating `LIVE_CONFIG` collision.
   - `P1-2` + `F3`/`F4`/`F6` (`agent_job.py`, `protocol.py`, `collector.py`): Fail-closed `.collected_packs.json` sync + `cleanup_pending`, validate marker IDs against frozen assignment, preserve `last_batch` replay across mid-window collection / sibling writes, key `saved_by_eid` by `(workpack_id, entry_id)`, guard `save`/`save-pack` on segmented jobs, fix `None | set` in `collector.observe()`.
3. **PR 8C (`fix/audit-p8c-xuat-assignment-undo`) — Workpack Ledger, XUAT `%3D` & Resumable Undo (S4):**
   - `P1-7` + `P1-8` (`xuat/archiver.py`, `exporter.py`): Write-ahead resumable undo (`UNDO_IN_PROGRESS` + per-file idempotent state recognition) and preserve prior `managed_files` row on `--reconcile-missing` + undo.
   - `P1-10` (`workpack/importer.py`, `glossary/assignment.py`): Fail closed when `assignments_dir` is provided and per-workpack Assignment JSON is absent; verify embedded digests and canonical glossary authority in `from_local_state()`.
   - `P1-9` (`xuat/codec.py`, `exporter.py`): Reject or reversibly handle literal uppercase `%3D` + export round-trip guard + accurate `has_percent3d_hazard`.
   - `S4-07`, `S4-08`, `B1`, `B2` (`xuat/patterns.py`, `workpack/warning_review.py`, `workpack/validator.py`, `glossary/placeholder.py`): Penalize unescaped `.` in `pattern_specificity_key`, digest-verify stored warning display list, add `contains_japanese` defense-in-depth to `_validate_glossary_free_row()`, and propagate `GlossaryV4Error` in `audit_unmasked_avoid()`.
