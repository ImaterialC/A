# Mimi Whole-Repository Audit, Cleanup Plan & Misora Option B Adoption Blueprint

- **Date:** 2026-12-21 (WIB)
- **Audited Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `57cbaf0173da383c95fcb6145ca3f85e92ed127b` (45,214 LOC: 31,248 `src/mimi/`, 13,060 `tests/`, 906 `config/`)
- **Reference Audit Triaged:** `ImaterialC/A` @ `0df8689b` (`Mimi/Reports/2026-12-21_MIMI_Whole_Repository_Audit.md`)
- **Downstream Adopter:** `ImaterialC/Misora-Editor` (post-Option A: PR #56 `GLOSS-02` + PR #57 `STORY-BATCH-01` merged -> Option B autonomous story orchestrator)
- **Live Read-Only Verification on `57cbaf0` (zero workspace mutations):**
  - `py -3.12 -m ruff check --no-cache src tests` -> **`All checks passed!`**
  - `PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 py -3.12 -m pytest -q -ra -p no:cacheprovider` -> **`358 passed in 46.14s`** (0 failures, 0 skips; `git status` clean)

---

## Goal Description

Audit `ImaterialC/Leave-it-to-Mimi` at `57cbaf0` end-to-end before its operational framework is adopted by `ImaterialC/Misora-Editor` Option B, delivering:
1. A code-grounded critique of the Batch 1 Web AI audit (`0df8689b`) plus deeper defects it missed.
2. A concrete audit of remaining LLM token/turn waste and operator friction in Worker Protocol v2.
3. A safe dead/obsolete code trimming plan for Mimi that preserves all real data-integrity contracts.
4. A **Keep / Simplify / Drop** architectural blueprint showing the exact lean subset Misora Option B should adopt for sequential story/script translation on top of its already-merged `core/story_batch/` and `core/glossary_plugin/`.

---

## User Review Required

> [!IMPORTANT]
> **Five decisions need Owner sign-off before executing any Mimi cleanup edits or kicking off Misora Option B:**
> 1. **Mimi Cleanup Scope (Phase 1 vs. Phase 2):** Approve executing **Phase 1 (Bug & Efficiency Fixes)** first — fixing the **P1 dead worker glossary-avoid self-audit**, self-cancelling skill tail absorption, `auto-collect-apply` exit/export guards, `manifest.py` `unit_id` emission, 15-line crash-intent idempotency, missing `--config` fail-closed, Turn-0 `PROMPT.txt` self-containment, and launcher UTF-8/`-P` parity — before touching any optional deprecations.
> 2. **Retire `mimi skill verify-pilot` (`~800 LOC`)?** `pilot.py` + `pilot_specs.py` + Slice 1B pilot-only helpers in `metadata.py`/`collisions.py`/`compiler.py` are permanently in `HOLD` since `SKILL_NUMBER_CAPTURE` reverted to `r"(\d+)"`. Recommend **Delete** (migrating the 4 useful unit tests in `test_m_skill_01_slice1b.py` to test `compiler`/`dotnet`/`workflow` directly, while keeping `mimi skill verify-refs`).
> 3. **Legacy `mimi run` / `mimi finish` (`runner/` + `env_builder.py`, `~919 LOC`):** Keep for now (deprecated in docs) or formally delete once confirmed unused? Note: 4 existing test files import `run_full_pipeline`/`run_finish_pipeline` for integration coverage, so retiring `runner/` requires re-homing those test assertions first.
> 4. **Legacy Worker v1 CLI (`next`/`save`/`next-pack`/`save-pack`) & ZIP/GitHub Transports in Mimi:** Keep intact in Mimi for now (per Worker v2 Final Plan), and **explicitly DO NOT port them to Misora Option B** (Misora Option B should start clean with Agent v2 JSONL + optional ZIP only if Web AI tabs are needed).
> 5. **Misora Option B Wire Format:** Confirm Misora Option B should adopt Mimi's **Worker Protocol v2 pattern** (`batch` + `step`, slot numbering `1..N`, 8-hex batch token, atomic per-entry/per-part checkpoints, single-file standalone `worker.py`) **adapted natively to Misora's sequential story boxes** (preserving speaker/cast briefing + narrative order + Box 0 metadata via `core.story_batch`), rather than porting Mimi's SQLite `mimi.db`, MasterDB extractor, XUAT exporter, or `skill/` stack.

---

## Deliverable 1: Critical Triage of Batch 1 Audit (`0df8689b`) & Newly Discovered Bugs

### 1A. Triage of All 10 Batch 1 Findings

| Batch 1 ID | Finding | Verdict | Code-Grounded Assessment & Remedy Critique |
|---|---|---|---|
| **P2-1** | Worker `step` not crash-idempotent across whole batch (`protocol.py:1166-1315`) | **CONFIRMED — REMEDY OVERENGINEERED** | Real gap: checkpoints write atomically (`protocol.py:1281-1284`) before `_write_cache_doc(..., last_batch=...)` (`protocol.py:1289-1297`). A crash mid-loop changes `results/` without updating `last_batch`, so replaying `_out.json` fails as stale. **Pushback:** Batch 1's proposal (a staged uncommitted/committed scanner or commit journal) contradicts the Worker v2 Final Plan's anti-overengineering rule. **Lean fix (~15 lines):** Write a `pending_batch` intent (`token`, `payload_sha`, `confirmed`, `held`) into `.worker.counts.json` *before* the checkpoint loop; on retry with matching `token` + `payload_sha`, verify/write missing checkpoints and promote `pending_batch` -> `last_batch` (conflicting `payload_sha` still fails closed). |
| **P2-2** | Explicit missing `--config` silently falls back (`config.py:177-178`) | **CONFIRMED — HIGH VALUE** | `if config_path is not None and config_path.is_file():` silently ignores typos, missing paths, or directories and loads default/local config instead. Fail closed immediately (`FileNotFoundError` / `ValueError`) whenever `config_path is not None` and not a regular file; keep silent skip only for implicit `local_config.json`. |
| **P2-3** | Managed-tree drift hard to recover (`exporter.py:855-890`) | **CONFIRMED — PLUS MISSED BIGGER BUG; REMEDY OVERENGINEERED** | Real friction, AND Batch 1 missed two concrete defects in the exact code: (1) `exporter.py:875-876` lumps **missing** managed files into `dirty` and misleadingly reports `"Manual edits detected ... Run 'mimi sync-edits' first"`, even though `sync-edits` cannot recover deleted files; (2) `cli.py:971-991` (`mimi export --apply --force`) does **not** pass `skill_state_path` or `defer_manual_review_names=True`, so following the LiveRun fallback instruction **silently drops all compiled skill effects from `0_MasterDB/`!** **Pushback:** Don't build a multi-command interactive reconciliation wizard. Instead: separate `missing` vs. `modified` in `exporter.py`, pass `skill_state_path` in `mimi export` (or add `--reconcile-missing` on `auto-collect-apply`), and surface `missing`/`modified` counts in `export --dry-run`. |
| **P2-4** | No raw final full-suite run at `57cbaf0` | **CONFIRMED — RESOLVED LIVE** | Closed right now via read-only execution at `57cbaf0`: `ruff` **0 errors**, `pytest` **`358 passed in 46.14s`** (0 failures, 0 skips). |
| **P2-5** | `mimi skill verify-pilot` permanently in `HOLD` (`pilot.py`, `pilot_specs.py`) | **CONFIRMED — MISSED MODULE COUPLING** | Confirmed dead since `SKILL_NUMBER_CAPTURE` reverted to `r"(\d+)"`. **Crucial nuance Batch 1 missed:** `skill/metadata.py:2` imports `CLAUSES, OWNERS` from `pilot_specs.py` (used only by pilot-only `metadata.review()`), and `skill/collisions.py:7` imports `pilot_specs` (used only by pilot-only `collisions.resolve()`). Retiring `verify-pilot` cleanly untangles and deletes **~800 LOC** across 5 files while preserving all production skill modules (`state.py`, `workflow.py`, `compiler.py`, `collisions.probes/NUM`, `reconstruct.py` / `verify-refs`). |
| **P3-1** | Context dedup misses >240-char siblings (`protocol.py:896-925, 988-994`) | **FALSE ALARM (PROPOSED FIX BREAKS DEDUP!)** | Batch 1 read `protocol.py` without checking `manifest.py:233`! `manifest.py:233` **already truncates** `context_only` to `{"field_path": sibling["field_path"], "jp": sibling["jp"][:240]}`. Therefore `protocol.py:989`'s `str(e["jp"])[:240]` is **intentional and exact**. Implementing Batch 1's recommendation (comparing full `str(e["jp"])`) would actively **break** deduplication for every sibling >240 chars! |
| **P3-2** | Linear `results/` scanning (`protocol.py:712-799`) | **CONFIRMED MINOR — MISSED FINAL-STEP BUG** | Negligible at 250–300 entry jobs (~2ms), agree with "measure before optimizing" for 20k jobs. **Missed bug:** `_step_agent` (`protocol.py:1308`) triggers a redundant full-disk read+JSON-decode of ALL saved checkpoints on the final batch (see Missed Bug #6 below). |
| **P3-3** | Oversized singleton exceeds 12 KB wire ceiling (`protocol.py:1026-1040`) | **CONFIRMED MINOR** | Admitting `first_pending_entries[0]` unconditionally is required to prevent deadlock. Add `"wire_bytes"` (and `"oversized": True` when `> 12000`) to `batch --json` only; do **not** error/stop on oversized singletons. |
| **P3-4** | `mimi.bat` vs `mimi.ps1` UTF-8 & CWD import inconsistency | **CONFIRMED REAL** | `mimi.ps1:9-12` invokes `py -3.12 -m mimi @MimiArgs` without `PYTHONUTF8=1` or UTF-8 console encoding, and neither script uses Python 3.12 `-P` (verified live: `PYTHONPATH=... py -3.12 -P` keeps `src` at `sys.path[0]` and drops hostile CWD). |
| **P3-5** | Machine-specific paths in `config/default_config.json` | **CONFIRMED LOW PRIORITY** | True (`D:\Kyouka-Asset-Explorer-Beta\...`, `C:\[Gacha]\PriconneRe-TL`). Acceptable for single-owner workstation while `local_config.json` overrides exist; definitely do **not** copy hardcoded paths into Misora. |

---

### 1B. Six Code-Proven Bugs Batch 1 Completely Missed

#### 1. **P1 (DATA QUALITY) — Worker Glossary-Avoid Self-Audit (`_check_glossary_avoid`) is 100% DEAD in Production!**
- **Code proof across 5 files:**
  - `src/mimi/extract/glossary_sync.py:25,294,449`: `_VALID_ENFORCE = frozenset({"error", "warning", "advisory"})` — `term.enforce` is **always a string** (`"error"`, `"warning"`, `"advisory"`), never `"hard"` and never `bool`.
  - `src/mimi/workpack/splitter.py:863` (v2) & `src/mimi/workpack/v3_batching.py:696` (v3): serialize `"enforce": term.enforce` (a **string**).
  - `src/mimi/ops/manifest.py:211-212`:
    ```python
    if type(item.get("enforce")) is bool:
        projection["enforce"] = item["enforce"]
    ```
    **Silently drops `"enforce"` on 100% of ordinary packets (both v2 and v3)!**
  - `src/mimi/skill/workflow.py:106-107`:
    ```python
    if term.enforce == "hard":
        item["enforce"] = True
    ```
    **Never matches `"error"`, silently dropping `"enforce"` on 100% of v2 skill packets (the default profile)!**
  - `src/mimi/ops/protocol.py:360`: `if term.get("enforce") is not True: continue` -> **zero avoid terms are ever enforced during `worker.py step` on any real v2 job or any real v3 ordinary job!**
- **Why tests missed it:** `tests/test_worker_protocol_v2.py:176,186` and `tests/test_unified_click_and_apply.py:508` hand-crafted mock packets with `"enforce": True`, never exercising `splitter -> manifest.project_glossary -> protocol.step` or `skill.workflow._match_skill_glossary(v2)`.
- **Impact:** Official/Global leaks (e.g. `Karyl`, `Knight-kun`, `Saren`'s avoid terms) pass `worker.py step` with exit `0`, only fail later in `import_responses()` Gate 5 as `FLAGGED`, and force a costly repair dispatch.
- **Fix:** Normalize `item.get("enforce") in (True, "error")` in both `manifest.py:211` and `skill/workflow.py:106` (and accept `in (True, "error")` defensively in `protocol.py:360`).

#### 2. **P2 — Self-Cancelling Skill Tail Absorption Wastes Full LLM Turns (`skill/workflow.py:282-299` vs `protocol.py:1014`)**
- **Code proof:** Worker Protocol v2 explicitly added `AGENT_SKILL_PACK_SIZE = 12` + `absorb_tail=True` in `skill/workflow.py:282-299`, merging a `<= 2`-skill tail onto the preceding chunk to build a 13- or 14-skill pack.
- However, `protocol.py:137,1014,1030` hardcodes `WINDOW_SKILL_MAX_ENTRIES = 12`. When `_build_turn_window()` serves that 13- or 14-skill pack, it **immediately re-slices it back into a 12-skill turn + a 1- or 2-skill tail turn**, wasting an entire LLM turn, re-sending the glossary, and spawning an extra PowerShell `.NET` verifier subprocess!
- **Fix:** Raise `WINDOW_SKILL_MAX_ENTRIES` to `14` (still bounded by `WINDOW_MAX_WIRE_BYTES = 12000` and `WINDOW_SKILL_MAX_JP_CHARS = 2500`—or allow `max_e + 2` tail slack when `len(first_pending_entries) <= max_e + 2`).

#### 3. **P2 — `auto-collect-apply` Always Exits `0` and Applies Even on Hard Import Errors (`cli.py:476-484`, `auto_flow.py:606-694`)**
- **Code proof:**
  - `cli.py:482-484` unconditionally returns `0`, discarding `collect_summary["exit_code"]` (`5` on parse errors, hard flags, soft flags, skill errors, or holds).
  - `auto_flow.py:631-690`: even if `collector.collect()` returns `code == 5` with `col_res["errors"]` (strict parse errors, nothing committed), `auto_collect_apply` does **not** abort—it still executes `export_translations(..., apply_to_tl=True)`.
  - Additionally, `cli.py:971-991` (`mimi export --apply --force`) omits `skill_state_path` and `defer_manual_review_names=True`, so an operator using `--force` to recover from a missing `0_MasterDB/` directory silently strips all compiled skill rules!
- **Fix:** (a) Abort before `export_translations` if `col_res["errors"]` is non-empty; (b) return exit `5` from `cli.py` `auto-collect-apply` when `collect_summary["exit_code"] != 0` (or when `errors`/`skill_errors`/`hard_flags` exist); (c) wire `skill_state_path` into `mimi export` (opt-out flag if ever needed) so `export --apply` and `auto-collect-apply` produce identical `0_MasterDB/` trees.

#### 4. **P2 — Agent Entry-Budget Scheduling Clips Characters Mid-Unit & Leaves Orphan `OPEN` Packs (`auto_flow.py:386-423`, `splitter.py:768-788`)**
- **Code proof:** `auto_flow.py:395` calls `split_workpacks(..., limit=AGENT_AUTO_HARD_ENTRIES)` (`limit=300`). Inside `splitter.py:768-788`, `remaining = 300` stops mid-character at bundle boundaries, not unit boundaries.
  - *Failure mode A (silent mid-character split):* Unit 1 (100) + Unit 2 (100) + Unit 3 (120) -> `splitter.py` truncates Unit 3 to 100 entries. `_select_agent_ordinary_packs` sees `200 + 100 <= 300`, ships a truncated Unit 3 (leaving 20 ordinary lines behind), and prematurely pairs Unit 3's skills.
  - *Failure mode B (orphan OPEN packs):* When `_select_agent_ordinary_packs` rejects Unit 3 (`picked >= 250`), `split_workpacks` has already committed Unit 3's packs to SQLite (`workpacks` `status='OPEN'`) and disk (`workspace/workpacks/`).
- **Fix:** Move unit-boundary soft/hard selection (`soft=250, hard=300`) directly into `split_workpacks` (or pass `soft_entry_limit`/`hard_entry_limit` when `unit_first=True`), so `splitter.py` never writes half-characters or undispatched orphan packs.

#### 5. **P2 — `manifest.py:418-425` Never Emits `"unit_id"` on Ordinary Pack Specs (Fragile Regex Fallback + N+1 SQL Queries)**
- **Code proof:** `protocol.py:812-817` (`_pack_unit_key`) checks `spec.get("unit_id")` first, then falls back to `_UNIT_ID_FROM_WP_RE = re.compile(r"_(\d{6})_p\d+_")`.
- Yet `manifest.py:418-425` omits `"unit_id": pack["unit_id"]` from `spec`! Consequently:
  1. Any non-6-digit unit ID (tests, future collab/event IDs) returns `None` and gets merged across characters on the wire.
  2. `auto_flow.py:411-418` and `480-489` run N redundant `SELECT unit_id FROM workpacks WHERE workpack_id = ?` queries just to recover the `unit_id` that `manifest.verify_generation()` already had in hand!
- **Fix:** Add `"unit_id": pack["unit_id"]` to `spec` in `manifest.py:418-425` (1 line) and drop the N+1 SQL loops in `auto_flow.py`.

#### 6. **P3 — Final `step` Re-Reads Every Checkpoint File on Disk & Writes Cache Twice (`protocol.py:1308`, `1113`)**
- **Code proof:** `_step_agent` writes `.worker.counts.json` at line 1289, then calls `_render_batch_view(..., next_first_pending=None, new_pending_count=0)` at line 1308 -> `_resolve_counts` line 1113 bypasses cache whenever `first_pending is None`, re-reading and JSON-decoding all N (e.g. 710) checkpoint files from `results/`, fingerprinting `results/` twice more, and overwriting `.worker.counts.json` a second time.
- **Fix:** Pass precomputed `counts={"saved": ..., "held": new_holds, "remaining": new_pending_count}` into `_render_batch_view` inside `_step_agent`.

---

## Deliverable 2: Remaining LLM Token-Burning Inefficiencies & Operator Friction (Worker Protocol v2)

Ranked by real token/turn/operator impact:

1. **Wasted Turn 0 (`PROMPT.txt` + `README_WORKER.md` Split & ~50% Duplication) — `agent_job.py:265-306`, `protocol.py:76-129`**
   - *Problem:* `PROMPT.txt` (27 lines) already documents `batch`, `step`, `_out.json`, holds, retry, and `auto-collect-apply`, yet tells the Agent `Read: <folder>\README_WORKER.md`. `README_WORKER.md` repeats the exact same `batch`/`step`/`_out.json` mechanics and adds only ~4 general lines (+ 4 `SKILL_GUIDE_CORE` lines for skills). Worse, `agent_job.py:266` explicitly discards `pack_types` (`_ = pack_types`). Every single Agent session wastes **1 full LLM round-trip + ~450–700 tokens** just reading `README_WORKER.md`.
   - *Fix:* Keep `README_WORKER.md` on disk for `ASSIGNMENT.json` `rules_sha256` integrity, but inline the 3 concise translation bullets into `PROMPT.txt` (+ inline the 4 `SKILL_GUIDE_CORE` bullets **only** when `"skill_effects" in (pack_types or ())`), remove the Turn-0 `Read: README_WORKER.md` instruction, and pass `pack_types` in `format_handoff()`. Saves 1 turn on 100% of Agent jobs.

2. **Dead Glossary Avoid Enforcement -> Full Repair Dispatch Overhead — `manifest.py:211`, `skill/workflow.py:106`**
   - Fixing the P1 bug catches avoid-term leaks inside `worker.py step` (1 quick JSON key edit) instead of failing post-collection and burning a separate repair job.

3. **Self-Cancelling Skill Tail Absorption -> Wasted Tail Turn + `.NET` Subprocess — `skill/workflow.py:282-299`, `protocol.py:1014`**
   - Aligning `WINDOW_SKILL_MAX_ENTRIES` (`12 -> 14`, bounded by 12 KB) eliminates 1- or 2-skill tail turns completely.

4. **Sliced-Pack Glossary Over-Emission on the Wire — `protocol.py:844-876, 1025`**
   - *Problem:* When `_build_turn_window` slices a pack (or resumes a half-finished pack), `_merge_window_glossary([first_packet])` emits the **entire pack's glossary** (up to 60 terms), including terms that only appeared in already-saved or later-window entries.
   - *Fix:* Filter merged glossary terms to those whose `jp` or `matched_surfaces` actually occur in the current window's pending JP texts (for ordinary: `e["jp"]`; for skills: `jp_popup + skill_name_jp + skill_desc_jp`). Zero quality loss, smaller windows, fewer spurious avoid false positives.

5. **Verbose Raw DB Numeric Arrays in Skill `act[]` — `skill/metadata.py:178-214`, `protocol.py:947-965`**
   - *Problem:* Every visible skill action emits raw `values: {"v1": ..., "v2": ..., "v3": ...}` and opaque `detail: [10, 2]` arrays (~60–100 bytes/action × 5–10 actions = 400–800 bytes/skill) even for standard visible actions whose dynamic numbers are `{1}` placeholders and whose `duration`/`radius`/`range`/`const_value` are already cleanly extracted.
   - *Recommendation (opt-in / test on 20 real skills first):* Keep `duration`, `radius`, `range`, `area`, `const_value`, `hidden`, `depend_slot`, `type`; emit raw `values`/`detail` only for conditional/branch/hidden/special action types (`hidden=True` or `type in {7, 28, 35, 45, 77, 83, ...}`) or drop zero-signal scaling coefficients (`v2`/`v3` on standard damage/heal/buff actions whose `{0}` is already a `{k}` placeholder). Measure byte savings vs translation accuracy before locking in.

6. **Operator Friction & Unnecessary Disk Churn:**
   - **Dead `.prompt.md` writes on every `auto_start` (`splitter.py:972-980, 1032`):** `auto_start` never reads `.prompt.md` files; add `write_prompts: bool = True` (set `False` in `auto_start`) to avoid generating dozens of unused markdown files per run.
   - **Stale `README.md` (`README.md:7-59`):** Still documents legacy `run --backend prepare` -> `finish` as the primary workflow and never mentions `mimi.bat` launcher, `auto-sync`, `auto-start`, `auto-collect-apply`, `dispatch`, `collect`, or `skill`.
   - **Misleading missing-folder guard (`exporter.py:875-890`) & `mimi export --force` skill drop (`cli.py:971-991`):** Fix error classification (`missing` vs `modified`) and unify `skill_state_path` across `export` and `auto-collect-apply`.
   - **Redundant browser popup in Agent mode (`auto_flow.py:572, 597`):** When Agent prompt is already copied to clipboard (`clipboard_copied is True`), auto-opening `worker_dashboard.html` steals window focus unnecessarily; still write `worker_dashboard.html`, and only auto-open browser if ZIP/GitHub mode or clipboard copy failed (or explicit `--open`).

---

## Deliverable 3: Dead, Obsolete & Overengineered Code Inventory (`src/mimi/` & `tests/`)

### Repository LOC Breakdown (`45,214` Total Lines at `57cbaf0`)

| Area | Files | LOC | Classification |
|---|---:|---:|---|
| `src/mimi/cli.py`, `config.py`, `progress.py`, `__init__`/`__main__` | 5 | 1,680 | Core CLI + config (keep; fix `--config` & `auto-collect-apply`) |
| `src/mimi/db/` (`schema.sql`, `store.py`) | 3 | 706 | Core Mimi SQLite store (keep; Mimi-specific) |
| `src/mimi/extract/` (v2 + readonly + extractor + relations + text_utils) | 6 | 2,190 | Core MasterDB extraction + v2 glossary (keep; Mimi-specific) |
| `src/mimi/extract/glossary_v3*.py` | 5 | 3,957 | Opt-in Glossary v3 stack (keep in Mimi while dual-profile contract holds; **DO NOT port to Misora** — Misora already has `core/glossary_plugin/`) |
| `src/mimi/workpack/` (binding, splitter, importer, validator, materialize, warning_review, v3_batching) | 8 | 4,531 | Core integrity pipeline (keep; skip `.prompt.md` in `auto_start`) |
| `src/mimi/workpack/env_builder.py` | 1 | 314 | **Legacy** (`env-init` / `run` workspace markdown generator; candidate for Tier B retirement) |
| `src/mimi/ops/` (`protocol.py` 1,580, `auto_flow.py` 880, `wizard.py` 736, `manifest.py` 522, `github.py` 405, `collector.py` 332, `agent_job.py` 306, `dashboard.py` 238, `zip_bundle.py` 193, `capacity.py` 67) | 11 | 5,260 | Core worker/ops framework (keep & harden; trim dead overlaps; source of patterns for Misora Option B) |
| `src/mimi/skill/` (production: `inventory`, `assembly`, `provenance`, `state`, `workflow`, `compiler`, `metadata`, `collisions`, `dotnet`, `reconstruct`, `cli`) | 12 | 5,039 | MasterDB skill-popup compiler (keep production core; trim ~190 LOC of pilot-only helpers inside `metadata.py`/`collisions.py`/`compiler.py`) |
| `src/mimi/skill/pilot.py` + `pilot_specs.py` | 2 | 609 | **Dead / permanently HOLD** Slice 1B pilot (Tier A immediate removal) |
| `src/mimi/xuat/` (`archiver` 1,278, `exporter` 1,151, `indexer` 699, `ownership` 616, `codec` 585, `seeder` 297, `patterns` 277, `rhs_scanner` 274, `simulator` 254, `lookup_forms` 103) | 11 | 5,586 | Core XUAT integrity/export/undo layer (**DO NOT weaken**; Mimi-specific) |
| `src/mimi/audit/` (`auditor.py`, `reporter.py`) | 3 | 771 | Standalone PriconneRe-TL auditor (keep as utility; Mimi-specific) |
| `src/mimi/runner/` (`pipeline.py`, `backends.py`) | 3 | 605 | **Legacy** pre-ops orchestrator (`mimi run` / `mimi finish`; Tier B retirement candidate) |
| `config/` (`default_config.json`, `extraction_schema.json`, `pattern_rules.json`) | 3 | 906 | MasterDB schema & config |
| `tests/` (27 test modules) | 27 | 13,060 | Comprehensive safety/regression suite (`358 passed`) |

### Tiered Trimming Recommendations for Mimi

- **Tier A — Safe Immediate Trims (~800–900 LOC removed, zero integrity loss):**
  1. Delete `src/mimi/skill/pilot.py` (279 LOC), `src/mimi/skill/pilot_specs.py` (330 LOC), `verify-pilot` subcommand in `src/mimi/skill/cli.py`, and pilot-only functions: `metadata.review()`/`observe()`/`SHARED` (~80 LOC), `collisions.index()`/`resolve()`/`shortlist()`/`common()`/`digest()` (~75 LOC), and `compiler.render()` (~32 LOC). Migrate the 4 non-pilot unit tests in `tests/test_m_skill_01_slice1b.py` (`test_whole_popup`, `test_utf16`, `test_host_failure`, `test_context_fields`) to test `compiler`/`dotnet`/`metadata.extract_skill_group_metadata` directly.
  2. Remove N+1 SQL unit lookups in `auto_flow.py:411-418,480-489` once `manifest.py` emits `"unit_id"`.
  3. Skip writing unused `.prompt.md` files during `auto_start` (`write_prompts=False`).

- **Tier B — Decision-Gated Retirements (only after Owner confirms zero active usage):**
  1. `src/mimi/runner/` (`605 LOC`) + `src/mimi/workpack/env_builder.py` (`314 LOC`) + `run`/`finish`/`env-init` CLI wiring (~950+ LOC total) — superseded by `mimi.bat` launcher (`auto-sync` / `auto-start` / `auto-collect-apply`) and `ops/`. Requires re-homing integration tests in `test_runner_pipeline.py`, `test_workpack_rt05_*`, `test_glossary_profile_and_readonly.py`, and `test_glossary_v3_extract_and_candidates.py`.
  2. Legacy worker commands `next`/`save`/`next-pack`/`save-pack` in `protocol.py` (~230 LOC) — keep during transition; drop only once zero in-flight v1 jobs remain.
  3. `src/mimi/ops/github.py` (`405 LOC`) + GitHub dashboard JS (`~85 LOC` in `dashboard.py`) — keep ONLY if GitHub Private Board PR delivery is actually used in practice; otherwise Agent + ZIP cover 100% of real workflows.

- **Tier C — Do NOT Trim (Real Data-Integrity Core):**
  - `xuat/archiver.py`, `xuat/exporter.py`, `xuat/ownership.py`, `xuat/codec.py`, `xuat/rhs_scanner.py` — write-ahead apply manifests, LIFO undo, interrupted-apply recovery, key-ownership routing, and tag/XU003 guards.
  - `workpack/binding.py`, `workpack/validator.py`, `workpack/importer.py` — cryptographic snapshot/glossary binding, protected-translation anti-clobber, 7-gate checks.
  - `extract/readonly.py` — SQLite URI read-only + sidecar/hardlink/alias guards.
  - `skill/state.py`, `skill/workflow.py`, `skill/inventory.py`, `skill/assembly.py`, `skill/reconstruct.py` — active production skill-effect pipeline.

---

## Deliverable 4: Concrete Keep / Simplify / Drop Architectural Blueprint for Misora (`ImaterialC/Misora-Editor` Option B)

### Critical Context: What Misora ALREADY Owns (Merged Option A)

Misora is **not** starting from scratch. With PR #56 (`GLOSS-02`) and PR #57 (`STORY-BATCH-01`) merged, `ImaterialC/Misora-Editor` **already has** pure-Python, zero-Tk implementations of:
- **`core/glossary_plugin/`** — Canonical Glossary v3 loader, `GlossaryEngine` (`[[G_...]]` token masking/restoration), `resolve_story_speaker_evidence()`, `collect_active_cast_briefing()`, 3-tier `build_glossary_micro_prompt()`, `parse_canonical_sparse_csif_with_metadata()`, `verify_and_restore_sparse_blocks()`, `scan_story_doc_xu003()`.
- **`core/story_glossary.py`** — Durable target descriptors (zero persisted `Record.uid`), raw-segment digests, `DEC-17` flat-first multi-segment staging.
- **`core/story_batch/{models,extract,workpack,verify,rebuild,cli}.py`** — Reparse-safe `.unity3d` bundle discovery & extraction, pinned `glossary_snapshot.<sha12>.json`, deterministic chunked workpacks (`--max-boxes 60`, `--max-chars 12000`), Box 0 metadata, sparse `--locked-boxes`, live anti-drift verification, `review_sha256`-bound soft-flag acceptance, and `DEF-01` fixed-point scratch-copy rebuild + atomic publish.

**Therefore, Misora Option B ONLY needs Mimi's operational/worker execution layer — NOT Mimi's database, extractor, glossary engine, validator, or exporter!**

### Keep / Simplify / Drop Matrix for Misora Option B

| Mimi Module / Pattern | Decision for Misora | Rationale & Story/Script Adaptation |
|---|---|---|
| **Worker Protocol v2 (`batch` + `step`, JSONL in, numbered JSON map `1..N` out, 8-hex `batch` token)** (`ops/protocol.py`) | **KEEP & SIMPLIFY** | Best asset in Mimi (-63.6% turns, -48.3% input, -49.9% output). Build a fresh **~350–450 LOC standalone stdlib `story_worker.py`** with v2 `batch`/`step` ONLY (zero legacy `next`/`save`/`next-pack`/`save-pack`/`responses`, zero PowerShell `.NET` skill verifier). Include the 15-line `pending_batch` crash-intent fix from day 1. |
| **Isolated Agent Job Folder + File Hygiene + Atomic Per-Part/Per-Box Checkpoints + `.worker.lock`** (`ops/agent_job.py`, `ops/protocol.py`) | **KEEP** | `safe_path`, `atomic`, `lock`, `check_job_hygiene` (banning stray `.py`/`.ps1`/`.bat` scripts), self-contained `PROMPT.txt` (zero wasted Turn-0 `README` read), Windows clipboard copy, and `observe()` double-scan concurrency guard transfer 1:1. |
| **Built-In Worker Self-Audit inside `step`** (`ops/protocol.py`) | **KEEP & ADAPT TO STORY DOMAIN** | Instead of Mimi's MasterDB/XUAT checks, Misora's `step` self-audit validates: (1) slot completeness/canonical keys/no overlap, (2) `[[G_...]]` token parity & zero `XU003` / `TL Note:` / JP leaks / dummy collapse, (3) Box 0 metadata non-blank & token-preservation, (4) enforced glossary `avoid` terms (using the fixed `enforce in (True, "error")` contract!), and (5) optional story line-length/wrap advisories. Keep authoritative `core.story_batch.verify` + `rebuild` on the collector side. |
| **3-Action Click-and-Apply Launcher (`auto-start` / `auto-collect-apply` / `mimi.bat` -> `misora_batch.bat`)** (`ops/auto_flow.py`, `mimi.bat`) | **KEEP & SIMPLIFY** | Adopt the dead-simple 3-action UX (`1. Start/Resume Job`, `2. Collect, Verify & Rebuild`, `3. Status / Review Soft-Flags`) + `--dispatch-id` fail-closed auto-collect command at end of `PROMPT.txt`, with `py -3.12 -P` + `PYTHONUTF8=1` parity from day 1. |
| **Static Local HTML Dashboard** (`ops/dashboard.py`) | **SIMPLIFY (OPTIONAL)** | Keep a tiny ~80-LOC static status HTML (no GitHub JS API panel!), written on disk for progress/prompt copy, without stealing focus when clipboard copy succeeds. |
| **ZIP Round-Trip Bundle (`ops/zip_bundle.py`)** | **SIMPLIFY (DEFER TO PHASE B2)** | Only add if Web AI upload/download tabs are actually used for stories alongside local Agents; keep `story_worker.py` clean of ZIP logic in Phase B1. |
| **SQLite Workspace DB (`db/schema.sql`, `db/store.py`)** | **DROP** | Overkill for story `.unity3d` batches! Misora's `core.story_batch` already uses immutable per-bundle manifests + SHA-256 bindings + atomic JSON state files. A single JSON job manifest + `state.json` + `results/` checkpoints is simpler, inspectable, and zero-schema-migration. |
| **MasterDB Extractor, Relations, Schema, Glossary v2 + v3 (`extract/*`, `config/extraction_schema.json`)** | **DROP** | 100% MasterDB-specific; Misora already has `core/story_batch/extract.py` + `core/glossary_plugin/`. |
| **Workpack Splitter / Binding / Importer / Validator / Materialize (`workpack/*`)** | **DROP** | Superseded in Misora by `core/story_batch/workpack.py`, `verify.py`, and `core/story_glossary.py`. |
| **XUAT Codec / Ownership / Exporter / Archiver / Indexer / Seeder / Simulator (`xuat/*`)** | **DROP** | 100% Kevga XUAT `.txt` format; Misora rebuilds binary `.unity3d` bundles via `core/story_batch/rebuild.py` + `core/bundle_io.py` (`DEF-01` fixed-point + atomic create-if-absent). |
| **Skill-Effects Compiler & `.NET` Pipeline (`skill/*`)** | **DROP** | 100% Priconne MasterDB combat popup regex synthesis; irrelevant to stories. |
| **GitHub Private Worker Board (`ops/github.py`), Legacy Runner (`runner/*`), Standalone Auditor (`audit/*`), `env_builder.py`, `pilot_verified_modes` ceremony** | **DROP** | High LOC (~2,300 LOC combined), zero need for Misora Option B. |

### Story-Domain Adaptation Rules (CRITICAL — Do NOT Blindly Copy Mimi's Ordinary Windowing!)

MasterDB strings are largely independent catalog rows; **story scripts are continuous dramatic dialogue**. Misora Option B must enforce four story-specific invariants that differ from Mimi:

1. **Never Deduplicate or Reorder Dialogue Boxes Across Scenes:** Identical Japanese lines (`「……」`, `「はい！」`, `「えっ？」`) mean different things in different scenes/speakers. Every box keeps its exact ordinal `(part_index, box_ordinal)` in narrative order.
2. **Episode/Part-Coherent Windows with Trailing Context Window:** Group consecutive boxes within one story bundle (e.g., `<= 40–60` boxes / `<= 12 KB` wire bytes). When a long episode spans multiple windows, include the **last 2–3 translated `(speaker, en)` turns as read-only `prev_context`** in the next window header so pronouns, tone, and ongoing jokes stay coherent across window boundaries!
3. **Carry `GLOSS-02` Cast Briefing & Speaker Labels on the Wire:** Emit compact `["cast", ...]` (Tier 1 voices + Tier 2 cast + Tier 3 hints from `core.glossary_plugin`) once per bundle/window, and emit dialogue rows as `[slot, speaker_jp_or_en, masked_jp]` (plus optional `["meta", ["title", ...], ["subtitle", ...], ["summary", ...]]` on Part 1), preserving `[[G_...]]` tokens verbatim.
4. **Soft-Flag Gate Stays Human-Owned:** On `Ready for collection` with **0 soft-flags / 0 holds**, the Agent may run `auto-collect-rebuild --dispatch-id <run>`. If `core.story_batch.verify` surfaces any `soft_flag` (e.g., `TOKEN_DROP`), **stop without rebuilding** and present the exact per-bundle `review_sha256` + `--accept-soft-flag-codes` command to the Owner (preserving Misora `DEC-29`).

```mermaid
flowchart LR
    subgraph MisoraCore["Already Merged in Misora-Editor (Option A)"]
        GP["core/glossary_plugin/<br/>GLOSS-02 cast, voices, tokens"]
        SB["core/story_batch/<br/>extract · export · verify · rebuild"]
    end

    subgraph OptionB["Lean New Layer (~800–1,200 LOC): core/story_ops/"]
        ST["dispatch.py<br/>Select pending .unity3d bundles<br/>Freeze job manifest + pinned glossary"]
        WK["story_worker.py (standalone stdlib)<br/>v2 batch/step JSONL · slots 1..N · 8-hex token<br/>prev_context carryover · intent-safe checkpoints<br/>built-in token/avoid/XU003 self-audit"]
        CL["collect.py<br/>Observe checkpoints -> Sparse CSIF<br/>core.story_batch.verify -> rebuild<br/>fail-closed on soft_flags/holds"]
        LN["launcher.py + misora_batch.bat<br/>py -3.12 -P + PYTHONUTF8=1<br/>3-action CLI + self-contained PROMPT.txt"]
    end

    GP --> SB
    SB --> ST --> WK --> CL --> SB
    LN --> ST & CL
```

---

## Proposed Changes — Mimi Hardening & Cleanup Plan (Before Misora Option B)

Execute in **2 crisp, reviewable PRs** inside `ImaterialC/Leave-it-to-Mimi` (no source edits will be made until Owner approves this plan):

### PR 1: Bug Fixes, Worker v2 Hardening & Token/Friction Wins

#### 1. Fix P1 Dead Glossary-Avoid Self-Audit & Skill Tail Absorption
- #### [MODIFY] `src/mimi/ops/manifest.py`
  - Line 211 (`project_glossary`): change `if type(item.get("enforce")) is bool:` to normalize `raw_enf = item.get("enforce")` -> if `raw_enf is True or raw_enf == "error": projection["enforce"] = True` (and preserve `False` if explicit bool).
  - Line 418 (`verify_generation`): include `"unit_id": pack["unit_id"]` in `spec`.
- #### [MODIFY] `src/mimi/skill/workflow.py`
  - Line 106 (`_match_skill_glossary` v2 branch): change `if term.enforce == "hard":` -> `if term.enforce == "error":`.
- #### [MODIFY] `src/mimi/ops/protocol.py`
  - Line 137: raise `WINDOW_SKILL_MAX_ENTRIES = 14` (matching `AGENT_SKILL_PACK_SIZE (12) + 2` tail absorption; still bounded by `WINDOW_MAX_WIRE_BYTES = 12000`).
  - Line 360 (`_check_glossary_avoid`): accept `term.get("enforce") in (True, "error")`.
  - Line 977 / 1025 (`_build_turn_window`): filter window glossary to terms matching the current window's pending JP texts when slicing a pack.
  - Line 1187–1314 (`_step_agent`):
    - Write compact `pending_batch` intent (`token`, `payload_sha`, `confirmed`, `held`) into `.worker.counts.json` **before** checkpoint writes; on retry with matching `pending_batch.token`, verify identical `payload_sha` (reject conflict), idempotently complete any unwritten checkpoints (verifying already-written bytes), and finalize `last_batch`.
    - Pass precomputed `counts` into `_render_batch_view` at line 1308 to eliminate the final-batch double disk scan.
  - Line 1089 (`_build_turn_window` `json_view`): expose `"wire_bytes": wire_bytes` and `"oversized": wire_bytes > WINDOW_MAX_WIRE_BYTES`.

#### 2. Eliminate Turn-0 `PROMPT.txt` Waste & Fix `auto-collect-apply` / `auto-start`
- #### [MODIFY] `src/mimi/ops/agent_job.py`
  - Update `prompt()` to use `pack_types`: inline the 3 concise translation bullets (+ 4 `SKILL_GUIDE_CORE` bullets only when `"skill_effects" in (pack_types or ())`) and remove the Turn-0 `Read: README_WORKER.md` command. Pass `pack_types` from `format_handoff()`.
- #### [MODIFY] `src/mimi/ops/auto_flow.py`
  - Remove N+1 `SELECT unit_id FROM workpacks` loops (read `p.get("unit_id")` directly from `spec`).
  - Pass `write_prompts=False` to `split_workpacks()` in `auto_start`, and pass a unit-boundary lookahead / unit-aware soft/hard ceiling so characters are never clipped mid-unit at `300`.
  - In `auto_collect_apply()`: abort before `export_translations()` if `col_res["errors"]` is non-empty; do not auto-close dispatch when `col_res["errors"]` blocked ordinary import; expose `reconcile_missing: bool = False` (opt-in only) for missing `0_MasterDB/` recovery without bypassing modified-file protection.
  - In `auto_start()`: for Agent mode, skip `webbrowser.open()` when `clipboard_copied is True` (still write `worker_dashboard.html`).
- #### [MODIFY] `src/mimi/workpack/splitter.py`
  - Add `write_prompts: bool = True` (default preserves CLI `split` / `run` behavior; skips `.prompt.md` disk writes when `False`) and optional `soft_entry_limit: int | None = None` for clean character-boundary stops when `unit_first=True`.
- #### [MODIFY] `src/mimi/cli.py`
  - `auto-collect-apply`: return exit code `5` if `res["collected"]` has `exit_code != 0` or non-empty `errors`/`skill_errors`.
  - `export`: wire `skill_state_path` (when `state.json` exists) so `mimi export --apply` and `auto-collect-apply` never diverge on skill rules.
- #### [MODIFY] `src/mimi/xuat/exporter.py`
  - Split `dirty` (`exporter.py:863-890`) into `missing` vs `modified` with distinct, accurate messages (and support `reconcile_missing=True` strictly for absent files, never overwriting modified files).

#### 3. Config & Windows Launcher Safety
- #### [MODIFY] `src/mimi/config.py`
  - Fail closed (`FileNotFoundError` / `ValueError`) when explicit `config_path is not None` and not a regular file; validate positive ints for `split.*`, `validation.*`, `runner.timeout_seconds`.
- #### [MODIFY] `mimi.bat` & `mimi.ps1`
  - Harmonize UTF-8 (`PYTHONUTF8=1`, UTF-8 console encoding in `mimi.ps1`) and pass `-P` to `py -3.12 -P -m mimi` in both scripts so hostile CWD modules never shadow `src/mimi`.

---

### PR 2: Safe Dead-Code Cleanup (`verify-pilot` Retirement + Docs Sync)

- #### [DELETE] `src/mimi/skill/pilot.py`, `src/mimi/skill/pilot_specs.py`
- #### [MODIFY] `src/mimi/skill/cli.py`, `src/mimi/skill/metadata.py`, `src/mimi/skill/collisions.py`, `src/mimi/skill/compiler.py`
  - Remove `verify-pilot` subcommand and dead pilot-only helpers (`metadata.review/observe/SHARED`, `collisions.index/resolve/shortlist/common/digest`, `compiler.render`), keeping `verify-refs` and 100% of production `skill/state.py` + `skill/workflow.py` intact.
- #### [MODIFY] `tests/test_m_skill_01_slice1b.py`
  - Keep/adapt the production unit tests (`compiler`, `dotnet`, `metadata.extract_skill_group_metadata`) and drop the dead `pilot_specs` assertions.
- #### [MODIFY] `README.md`
  - Update primary quickstart to document `mimi.bat` launcher (`auto-sync`, `auto-start`, `auto-collect-apply`, Worker Protocol v2, `skill verify-refs`) while noting legacy `run`/`finish` as secondary.

---

## Verification Plan

### Automated Tests (Single Chores Pass After Each PR)
1. **Linter:** `py -3.12 -m ruff check --no-cache src tests` (0 errors).
2. **Full Suite:** `PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 py -3.12 -m pytest -q -ra` (all existing 358 tests updated/green + new targeted regression tests):
   - End-to-end `split_workpacks (v2 & v3) -> manifest.verify_generation -> protocol.step` proving `"error"`-enforced glossary avoid terms fail inside `worker.py step` (plus v2 `skill/workflow._match_skill_glossary`).
   - Skill tail absorption (`13` and `14` skills) served in **1** turn window on `batch`/`step` (not re-sliced to 12 + 1..2).
   - Fault-injection crash tests in `_step_agent`: crash after checkpoint 1, middle checkpoint, and final checkpoint before cache commit -> identical retry succeeds with exact counts; conflicting payload fails closed.
   - `auto-collect-apply` exit code `5` on parse errors (zero export mutation) & `mimi export --apply` preserving compiled skill rules.
   - Character-boundary `auto_start` with `Unit1(100)+Unit2(100)+Unit3(120)` -> ships Units 1+2 cleanly (0 mid-unit truncation, 0 orphan `OPEN` packs).
   - Missing/directory `--config` fails closed; `mimi.bat` & `mimi.ps1` invoked from a temp directory containing a hostile `mimi.py` resolve repo `src/mimi` cleanly with UTF-8 active.
   - `exporter.py` missing-managed-file vs modified-managed-file distinct errors + `reconcile_missing` refusing modified files.
3. **Offline Replay Regression:** Re-run the 710-entry disposable replay confirming `<= 20` windows, lower wire bytes, and `710/710` exact checkpoint parity.

### Manual Verification
- Run `mimi.bat auto-sync` and `mimi.bat auto-start --mode agent --no-open` on a disposable workspace copy to verify self-contained `PROMPT.txt` (ordinary-only vs mixed skill job) and clean `0_MasterDB/` dry-run diff.
