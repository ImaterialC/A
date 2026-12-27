# Mimi Dual-AI 6-Segment Mass Audit Synthesis (Post-Slice 4 / PR #40)

- **Date:** 2026-12-27
- **Audited Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `e060246a12004d0da7104e2b89dec75d844b3c4d` / `0f453a8df6e50a754b4309f7f4c7b41fbdbfaa10` (`ai-slices` @ `ab62732a6c5fcce89ac5dd061881abb531882539`)
- **Audit Corpus Read:** All 14 reports committed at `ImaterialC/Leave-it-to-Mimi@e1289dc069de01d51cc991fc1fa251c481014b85` under `Audit/` (6 GPT-Web reports + 8 Qwen-Web reports; 3,409 lines total).
- **Overall Verdict:** **0 P0 bugs** — core Slice 1–4 architecture, fail-closed guarantees, and data-safety spine are sound. However, the mass audit uncovered **6 genuine P1 defects** and **17 actionable P2 defects** (many reproduced in sandboxes and independently confirmed by both GPT and Qwen) that should be closed before Slice 5 final A/B replay and release.

---

## 1. Confirmed P1 Defects (Fix Before Slice 5)

| ID | Severity | Source(s) | File / Symbol | Confirmed Defect & Impact |
|---|---|---|---|---|
| **M-P1-01** | **P1** | GPT `S4-01` + Qwen `S4 F-1.1` (**REPRODUCED** by both) | `src/mimi/workpack/validator.py` (`detect_wire_echo_leak`), `src/mimi/ops/protocol.py` (`detect_wire_echo_leak`) | Leading NGUI color tags (e.g. `[FF0000]["batch","x"][-]`) bypass `_WIRE_ECHO_RE` (which only strips quotes/fences). When JP carries the same NGUI tags, Gate 3 tag-parity passes and Gate 4 returns `None` -> protocol echo imported as clean `REVIEWED`. Also deduplicate `validator.py` to import from `protocol.py`. |
| **M-P1-02** | **P1** | Qwen `S5b F1` (**REPRODUCED**) | `src/mimi/xuat/archiver.py` (`_plan_undo_actions`, `_execute_undo_actions`) | On full-run `undo --force` or `recover --force`, a recreated `--reconcile-missing` metadata-only orphan (`prev_existed=False`) plans `action="unlink"` with `backup_path=None`, but `_execute_undo_actions` routes `removed_managed_files` to the `else:` backup-restore branch -> `Path("None").read_bytes()` -> `FileNotFoundError`. |
| **M-P1-03** | **P1** | GPT `S3-01` (**REPRODUCED**) | `src/mimi/ops/protocol.py` (`_step_v2`), `src/mimi/ops/agent_job.py` (`observe`), `src/mimi/workpack/importer.py` | Frozen-window duplicate-collapse isolation is dropped from the completed v2 receipt and omitted by `agent_job.observe()`. `importer.py` falls back to whole-pack collapse (diluting 3/5 per window to 3/20 -> 0 flags) and never reaches the truncated-attempt fail-closed branch. |
| **M-P1-04** | **P1** | GPT `S3-02` (**REPRODUCED**) | `src/mimi/ops/reset.py` (`_discover_dispatch_records`, `_is_verified_mimi_job_run_dir`, `_collect_agent_job_targets`) | `reset --scope jobs` trusts raw `agent_jobs_dir` from an unvalidated `manifest.json` and treats any same-named child dir under that external root as a verified Mimi run dir (skipping worker-marker checks) -> `shutil.rmtree()` can delete an unrelated external directory. |
| **M-P1-05** | **P1** | GPT `S6 A-01` (**VERIFIED**) | `src/mimi/ops/auto_flow.py` (`auto_start`) | `auto_start()` captures `manifest.current()` and runs `verify_generation()` BEFORE acquiring `manifest.operation_lock(cfg)`, then calls `manifest.freeze()` without revalidating identity/generation under the lock. Concurrent `auto_sync()` can make a newly published dispatch stale at birth. |
| **M-P1-06** | **P1** | Qwen `S5 F1` (**VERIFIED**) | `src/mimi/ops/reset.py` (`_clear_jobs_in_db`) vs `src/mimi/workpack/binding.py` | `reset --scope jobs` deletes `workpack_binding:v1:{wid}`, while `binding.py` writes `workpack_binding:{wid}` (`WORKPACK_BINDING_META_PREFIX`). Always deletes 0 rows and leaves orphaned binding metadata. |

---

## 2. Confirmed P2 Defects (Grouped by Fix Wave)

### Wave A — Fast, High-Confidence Remote-Safe / Mechanical Fixes
| ID | Source(s) | File / Symbol | Defect |
|---|---|---|---|
| **M-P2-01** | GPT `S1 V-01` (**REPRODUCED**) | `src/mimi/db/store.py` (`WorkspaceStore.transaction`) | Catches only `Exception`, not `BaseException` (`KeyboardInterrupt`/`SystemExit`), leaving an open transaction that a subsequent `set_meta()` can accidentally commit. |
| **M-P2-02** | GPT `S1 V-05` (**VERIFIED**) | `mimi.bat` (lines 7–10) | `%ERRORLEVEL%` inside parenthesized `if` block expands at parse time (returning stale `0` on failing argument-bearing CLI calls). |
| **M-P2-03** | Qwen `S5b F2` (**REPRODUCED**) | `src/mimi/audit/auditor.py` (`audit_priconnere_tl`) | `UNESCAPED_EQUALS_RHS` checks `"=" in parsed.raw_value` on parsed entries where `=` only exists via valid `\=`, causing guaranteed false positives and bogus audit-fix workpacks. |
| **M-P2-04** | Qwen `S1 F-02` (**REPRODUCED**) | `src/mimi/extract/global_masterdb.py` (`compute_global_import_fingerprint`) | Fingerprint omits `lhs_strip_fields` (and `enabled`), so LHS strip config changes do not invalidate `is_global_import_current`. |
| **M-P2-05** | GPT `S1 V-02` (**REPRODUCED**) | `src/mimi/extract/kyouka_sync.py` (`_parse_kyouka_json_strict`) | Only enforces 3 of 17 contract keys (`schema_version`, `status`, `updated`) and does not validate 64-hex SHA-256 fields; omitted `db_path`/`sha256` silently skips mismatch checks in `auto_flow.py`. |
| **M-P2-06** | Qwen `S5 F2` (**VERIFIED**) | `src/mimi/ops/protocol.py` (`check_answer`) vs `validator.py` Gate 3 | Worker enforces ordered tag equality (UNITY before NGUI), while host Gate 3 uses order-free `Counter` -> wastes retry turns on valid interleaved tags. |
| **M-P2-07** | Qwen `S5 F5` (**VERIFIED**) | `src/mimi/ops/capacity.py` (`_UNIT_ID_FROM_WP_RE`) | Regex `_(\d{6})_p\d+_` misses `skills_u100601_p01_` (`u` prefix) -> skill packs lose unit cohesion in bounded partitioning. |
| **M-P2-08** | GPT `S6 A-02` (**VERIFIED**) | `src/mimi/workpack/binding.py` (`supported_matcher_version`) | Globally accepts bare legacy `v4-assignment-1` instead of restricting it strictly to frozen legacy v1 dispatch loads. |
| **M-P2-09** | GPT `S1`/`S4-04`/`S6 A-04, A-05` (**REPRODUCED**) | `src/mimi/config.py` (`_parse_lexicon`), `tests/test_pr6a_worker_protocol.py` | `load_lexicon()` hashes raw file bytes (causing Windows CRLF vs Linux LF digest mismatch `5b714de2...` vs `39212227...`); `test_pr6a_worker_protocol.py` assumes `glob("*.json")[0]` ordering. |
| **M-P2-10** | GPT `S2-02` + Qwen `S2 F7` (**REPRODUCED**) | `src/mimi/skill/compiler.py` (`dotnet_replacement_to_en`) | Private in-band sentinel `\x00MIMI_DOLLAR\x00` silently turns literal occurrences into `$` on round-trip. |
| **M-P2-11** | GPT `S6 A-03` (**VERIFIED**) | `config/default_config.json`, `src/mimi/config.py` | `glossary_v4.require_clean_staged_validation` is parsed but has zero production consumers; wire or remove. |

### Wave B — Deeper Core-Logic & Durability Fixes (1 Focused Smart Agent Pass)
| ID | Source(s) | File / Symbol | Defect |
|---|---|---|---|
| **M-P2-12** | GPT `S4-02` (**REPRODUCED**) | `src/mimi/workpack/importer.py`, `src/mimi/ops/manifest.py`, `src/mimi/glossary/assignment.py` | Effective-key linked aliases with different raw JP (e.g. `unit_data.comment` `\n\n` linked with `item_data.description`) fail `Assignment.finish()` with `ASSIGNMENT_HOLD` because local Assignment only stores the representative's raw key. |
| **M-P2-13** | GPT `S5-02` + Qwen `S5b F3` (**VERIFIED**) | `src/mimi/xuat/indexer.py` (`sync_manual_edits`), `src/mimi/xuat/seeder.py` (`seed_from_corpus`) | Neither threads `newline_strip` nor indexes `effective_lhs`/`effective_ksha`, causing `UNKNOWN_MANAGED_KEY` blocks on manual edits to default LHS-stripped fields (`unit_data.comment`, etc.) and missed seeds. |
| **M-P2-14** | GPT `S2-01` (**REPRODUCED**) | `src/mimi/skill/collisions.py` (`probes`), `src/mimi/skill/workflow.py` (`_check_global_skill_collisions`) | Finite probe set misses genuine regex intersections (reproduced: `^敵(\d+)味方(\d+)2$` vs `^敵(\d+)2味方(\d+)$` both match `敵112味方112`, guard returned `{}`). |
| **M-P2-15** | Qwen `S2 F1, F2` (**VERIFIED**) | `src/mimi/skill/workflow.py`, `src/mimi/ops/collector.py` | Host `commit_skill_answers` does not catch `dotnet.run_batch` unavailability/timeout cleanly; v2 skill-failure early return (`return 5`) misreports already-committed ordinary packs (`committed=False`) and skips cleanup bookkeeping. |
| **M-P2-16** | GPT `S4-03` (**REPRODUCED**) | `src/mimi/workpack/splitter.py` (`split_workpacks`) | Commits DB `workpacks`/`workpack_items`/`workpack_latest_generation` BEFORE writing pack JSON/prompt/manifest files to disk; an I/O failure leaves orphaned OPEN DB rows pointing at missing files. |
| **M-P2-17** | GPT `S1 V-03, V-04` + Qwen `S1 F-05` (**VERIFIED**) | `src/mimi/extract/extractor.py`, `src/mimi/extract/global_masterdb.py` | Source DB hashed before open/copy and schema hashed after parse; Global MasterDB builds caches before fingerprinting live files. |
| **M-P2-18** | Qwen `S4 F-3.1` + GPT `S4` (**VERIFIED**) | `src/mimi/workpack/boss.py` (`_WITNESSES`, `verified_wording`) | Trailing-period exact equality (`"Deals physical damage to all enemies"` vs `"."`) + truthy-heading requirement explains `verified=0` across 587 aligned live donors. Address deliberately in Slice 5 (narrow single-trailing-period canonicalization or curated witnesses). |

---

## 3. False Alarms / Intended-by-Spec Dispositions (Do NOT "Fix")

1. **GPT `S5-01` ("Mixed-success isolation can orphan/delete a single-entry managed file"):** **INTENDED BY LOCKED OWNER DECISION #2.** Per `ImaterialC/A@dea2bb70` and the locked owner contract, mixed-success export intentionally omits unresolved/isolated effective keys even if previously published (including retiring verified single-entry managed files), while strictly protecting valid current-source `APPROVED`/human or `REVIEWED` rows from being overwritten or unpublished.
2. **Qwen Raw-Text Backslash Artifacts (`"n" in raw`, `_SHIELD`, `_QUOTED`, `_GLOSSARY_TOKEN_RE`):** Self-retired by Qwen via GitHub Contents API Base64 SHA-1 verification — crawler transport artifacts, NOT repo bugs.
3. **Linux Sandbox `NO_DOTNET_HOST` Failures:** Expected environment limit on Linux without PowerShell; Windows Python 3.12 CI is the authoritative `.NET` gate.
4. **Qwen `S5 F4` / `S6` "Delete `runner/`, `seeder.py`, `env_builder.py`, `github.py`":** Confirmed **NOT dead** (active CLI entry points & tests). Keep until an explicit deprecation window.

---

## 4. Recommended Remediation & Slice 5 Sequence

1. **Cleanup & Wave A (Remote PR via GitHub MCP + Windows CI — 0% local Agent quota):**
   - Fix **M-P1-01** (NGUI-aware `detect_wire_echo_leak` + single source of truth), **M-P1-02** (`archiver.py` metadata-only `unlink`), **M-P1-06** (`reset.py` `WORKPACK_BINDING_META_PREFIX`), **M-P2-01** (`BaseException` rollback), **M-P2-02** (`mimi.bat` exit code), **M-P2-03** (`auditor.py` `\=` false positive), **M-P2-04** (Global LHS fingerprint), **M-P2-06** (worker/host tag parity), **M-P2-07** (`capacity.py` `u`-prefix), **M-P2-09** (lexicon LF-normalized digest + `glob` test fix), **M-P2-10** (`compiler.py` sentinel), and remove the accidental 0-byte root files (`FETCH_HEAD`, `git`, `py`) + temporary `Audit/` folder from `Leave-it-to-Mimi` (archived here in `ImaterialC/A`).
2. **Wave B (1 Focused Smart Agent Pass + Devin Verification -> Merge to `main`):**
   - Fix **M-P1-03** (host-authoritative frozen-window collapse verification), **M-P1-04** (`reset.py` authenticated jobs root + worker-marker check), **M-P1-05** (`auto_start` under-lock revalidation), **M-P2-05** (Kyouka strict 17-key + 64-hex validation), **M-P2-08** (contextual legacy matcher compatibility), **M-P2-12** (effective-key linked alias Assignment proof), **M-P2-13** (`sync_manual_edits`/`seeder` `effective_ksha`), **M-P2-14** (exact skill collision check / fail-closed), **M-P2-15** (collector v2 skill-error bookkeeping + host `.NET` error wrapping), **M-P2-16** (splitter stage-before-commit), and **M-P2-17** (extractor/Global pinned-bytes hashing).
3. **Slice 5 (Final Overhaul Closeout):**
   - Comparative A/B replay vs Slice 1 frozen control (`201` windows / `1,169,692` B), evaluate **M-P2-18** (587 boss donor candidates), measure speaker/glossary wire bytes & cap tuning (`T1`, `T2`, `T5`, `T6`), add 1 compact end-to-end cross-slice integration test (`GPT A-07`), and finalize release gates (+ optional `#9` untrack `GlobalMasterData/`).
