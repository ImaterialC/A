# Implementation Plan — Post-Slice 4 Audit Remediation Batch 1 (Guards, Undo/Reset Confinement, Transaction/CLI Fixes & Hygiene)

- **Date:** 2026-12-27
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi`
- **Target Branch:** `fix/audit-batch1-guards-undo-hygiene` (branched from `origin/main` @ `e1289dc069de01d51cc991fc1fa251c481014b85`)
- **Authoritative Audit Synthesis:** `ImaterialC/A@dfcb225071cb3151989d0ab2a5a86d5e60774715` (`Mimi/Reviews/2026-12-27_MIMI_Dual_AI_6Segment_Mass_Audit_Synthesis.md`)
- **Companion Batch:** Batch 2 (`Mimi/Plans/2026-12-27_MIMI_Audit_Batch2_Host_Worker_Consistency_Plan.md`) — runs immediately after Batch 1 merges to `main`.

---

## 1. Objective

Close **4 confirmed P1 defects** (`M-P1-01`, `M-P1-02`, `M-P1-04`, `M-P1-06`), **8 confirmed P2 defects** (`M-P2-01..04`, `M-P2-06`, `M-P2-07`, `M-P2-09..11`), and repository clutter (`FETCH_HEAD`, `git`, `py`, temporary `Audit/` folder) discovered during the Dual-AI 6-Segment Mass Audit, before proceeding to Batch 2 and Slice 5.

---

## 2. Scope & Verified Problems to Resolve

### A. Confirmed P1 Defects
1. **`M-P1-01` — NGUI color-tag bypass of `detect_wire_echo_leak()` + guard deduplication**
   - **Files:** `src/mimi/ops/protocol.py`, `src/mimi/workpack/validator.py`, `src/mimi/workpack/importer.py`
   - **Problem:** `_WIRE_ECHO_RE` is anchored at line start after stripping only quotes/code fences; leading NGUI tags such as `[FF0000]["batch","x"][-]` or `[-]["status","ok"]` evade both copies. When JP carries the same color tags, Gate 3 tag parity passes and Gate 4 returns `None`, allowing a protocol array to be imported as clean `REVIEWED`. Additionally, `validator.py` maintains a duplicate copy of `detect_wire_echo_leak()`.
   - **Required outcome:** Strip/step over leading valid NGUI/Unity markup tokens before testing the wire-array prefix (keeping the verbatim-JP exemption scoped to the actual candidate payload so legitimate JP brackets are not false-positived). Deduplicate so `validator.py` imports `detect_wire_echo_leak` from `protocol.py` (single source of truth; `protocol.py` keeps zero `mimi.*` imports).

2. **`M-P1-02` — Full-run `undo --force` / `recover --force` crash on recreated metadata-only orphan**
   - **Files:** `src/mimi/xuat/archiver.py` (`_plan_undo_actions`, `_execute_undo_actions`)
   - **Problem:** A `--reconcile-missing` metadata-only orphan (`prev_existed=False`) has `backup_path=None`. If the file is later recreated and the operator runs `undo --force` or `recover --force`, `_plan_undo_actions` emits `action="unlink"`, but `_execute_undo_actions` only handles `unlink` for created/recreated sections and falls into the generic `else:` backup-restore branch -> `Path("None").read_bytes()` -> `FileNotFoundError`.
   - **Required outcome:** Handle `action == "unlink"` uniformly in `_execute_undo_actions` (unlinking `dest` if present and pruning empty dirs) before section-specific backup restoration, matching the selective-file undo path.

3. **`M-P1-04` — `reset --scope jobs` external directory deletion via unvalidated manifest `agent_jobs_dir`**
   - **Files:** `src/mimi/ops/reset.py` (`_discover_dispatch_records`, `_is_verified_mimi_job_run_dir`, `_collect_agent_job_targets`)
   - **Problem:** `_discover_dispatch_records()` puts every dispatch child dir name into `known_run_ids` and trusts raw `agent_jobs_dir` from unvalidated `manifest.json` as an `extra_job_roots` entry. `_is_verified_mimi_job_run_dir()` returns `True` immediately on a `known_run_ids` name match without verifying worker/assignment markers -> `shutil.rmtree()` can delete an unrelated external directory sharing the same name.
   - **Required outcome:** Never trust an unvalidated manifest's `agent_jobs_dir` as an automatic deletion root (restrict automatic deletion to the configured jobs root or authenticated/validated manifests), and require genuine verified Mimi worker/assignment markers inside the target run directory rather than trusting a bare directory name match.

4. **`M-P1-06` — `reset --scope jobs` deletes wrong `workpack_binding` meta prefix**
   - **Files:** `src/mimi/ops/reset.py` (`_clear_jobs_in_db`), `src/mimi/workpack/binding.py`
   - **Problem:** `_clear_jobs_in_db()` deletes `workpack_binding:v1:{wid}` while `binding.py` writes `workpack_binding:{wid}` (`WORKPACK_BINDING_META_PREFIX`). Always deletes 0 rows and leaves orphaned binding meta rows.
   - **Required outcome:** Import and use `WORKPACK_BINDING_META_PREFIX` from `binding.py` (cleaning any legacy `v1:` key only as an optional secondary cleanup if desired, while ensuring real `workpack_binding:*` rows are deleted and counted accurately).

### B. Confirmed P2 Defects
5. **`M-P2-01` — `WorkspaceStore.transaction()` does not roll back on `BaseException`**
   - **File:** `src/mimi/db/store.py`
   - **Outcome:** Catch `BaseException` (not only `Exception`) in `WorkspaceStore.transaction()`, roll back cleanly, and re-raise so `KeyboardInterrupt`/`SystemExit` never leave an open transaction that a later `set_meta()` can commit.

6. **`M-P2-02` — `mimi.bat` stale `%ERRORLEVEL%` inside parenthesized `if` block**
   - **File:** `mimi.bat`
   - **Outcome:** Ensure argument-bearing `mimi.bat <args>` invocations propagate the actual exit code of `py -3.12 -P -m mimi %*` (avoid parse-time `%ERRORLEVEL%` expansion inside `if (...)`).

7. **`M-P2-03` — `auditor.py` `UNESCAPED_EQUALS_RHS` false positive on valid `\=` escapes**
   - **File:** `src/mimi/audit/auditor.py`
   - **Outcome:** Make the RHS `=` check escape-aware (ignoring valid `\=` escapes) so valid legacy `Key=ATK\=100` lines are not flagged as `ERROR` or emitted into audit-fix workpacks.

8. **`M-P2-04` — Global MasterDB fingerprint omits `lhs_strip_fields`**
   - **File:** `src/mimi/extract/global_masterdb.py` (`compute_global_import_fingerprint`)
   - **Outcome:** Include `lhs_strip_fields` (and `newline_strip.enabled`) in the Global import fingerprint alongside `rhs_strip_fields`.

9. **`M-P2-06` — Worker tag-order check stricter than host Gate 3**
   - **File:** `src/mimi/ops/protocol.py` (`check_answer`)
   - **Outcome:** Align worker tag validation with host Gate 3 (`Counter` multiset parity instead of ordered UNITY-before-NGUI list equality) so interleaved valid tags do not burn retry turns.

10. **`M-P2-07` — Skill pack cohort regex misses `u`-prefixed skill IDs**
    - **File:** `src/mimi/ops/capacity.py` (`_UNIT_ID_FROM_WP_RE` / `_pack_cohort_key`) and/or `src/mimi/skill/workflow.py`
    - **Outcome:** Ensure skill packs (`skills_u100601_p01_...`) resolve their unit cohort in bounded partitioning (e.g. `_u?(\d{6})_p\d+_` and/or emitting `unit_id` when single-owner).

11. **`M-P2-09` — Lexicon digest CRLF/LF portability + non-deterministic `glob` test**
    - **Files:** `src/mimi/config.py` (`_parse_lexicon` / `load_lexicon`), `tests/test_slice3_five_class_safety_and_lexicon.py`, `tests/test_pr6a_worker_protocol.py`
    - **Outcome:** Compute the lexicon digest over LF-normalized UTF-8 bytes (or canonical JSON bytes) so Windows CRLF and Linux LF checkouts always yield the exact same deterministic digest; update the pinned golden digest in `tests/test_slice3_five_class_safety_and_lexicon.py` accordingly, and fix `tests/test_pr6a_worker_protocol.py` to look up the `e1` checkpoint deterministically instead of `glob("*.json")[0]`.

12. **`M-P2-10` — `dotnet_replacement_to_en()` private in-band sentinel collision**
    - **File:** `src/mimi/skill/compiler.py`
    - **Outcome:** Replace the fixed `\x00MIMI_DOLLAR\x00` string sentinel with a single-pass regex/scanner parser (or reject NUL cleanly) so no accepted input is silently rewritten into `$`.

13. **`M-P2-11` — Inert `glossary_v4.require_clean_staged_validation` config flag**
    - **Files:** `config/default_config.json`, `src/mimi/config.py` (and `glossary/staged.py` if wired)
    - **Outcome:** Evaluate cleanly whether to remove the dead no-op flag (preserving backward-compatible ignore or strict cleanup in config/tests) or wire it with a clear non-bypassable contract; document the choice in the handoff.

14. **Repository Clutter Cleanup (Safe-to-Delete Verified Artifacts)**
    - Remove the 3 accidental 0-byte root files (`FETCH_HEAD`, `git`, `py`) and the temporary `Audit/` folder (all 14 audit reports are already synthesized and archived in `ImaterialC/A@dfcb2250`).

---

## 3. Hard Constraints & Invariants

- Python 3.12 stdlib-only runtime; `SCHEMA_VERSION = "2"` preserved.
- `src/mimi/ops/protocol.py` MUST retain **zero `mimi.*` imports**.
- Do NOT touch Batch 2 items (`M-P1-03`, `M-P1-05`, `M-P2-05`, `M-P2-08`, `M-P2-12..17`) or Slice 5 (`M-P2-18` boss witness relaxation / cap tuning).
- Do NOT "fix" GPT `S5-01` (mixed-success single-entry omission of defective candidates is locked owner decision #2).
- Never mutate live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, `D:\Leave-it-to-Mimi\data\mimi.db`, `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak`, `C:\[Gacha]\PriconneRe-TL`, or untracked local files (`local_config.json`, `GlobalMasterData/`, `D:\Mimi\jobs\...`). Never run `rm -rf`, `mktemp`, or `git clean`.

---

## 4. Handoff & Verification Contract

- **Smart Agent:** Implement Batch 1 production fixes cleanly, stop immediately after coding + `py -3.12 -m py_compile` + AST zero-`mimi.*` check on `protocol.py`, and publish `Mimi/Reports/2026-12-27_MIMI_Audit_Batch1_Handoff.md` to `ImaterialC/A`.
- **Chores Agent (Devin — dispatched ONLY after Smart Agent handoff):** Author lean focused regressions for all Batch 1 items, run disposable real-program CLI smoke + `mimi.bat` exit-code check + scoped `ruff` + full `pytest` + `git diff --check` + zero-mutation SHA-256 parity check, and on **100% GREEN** commit, merge into `main`, and push `origin/main`.
