# Misora Auto Story — Agent & Web Overhaul Implementation Report

**Date:** 2026-12-30  
**Plan Reference:** [2026-12-30_Auto_Story_Agent_Web_Lean_Plan.md](https://github.com/ImaterialC/A/blob/main/Misora/Plans/2026-12-30_Auto_Story_Agent_Web_Lean_Plan.md) (approved with Option 1A, Hybrid `agent_groups` vs Web `segments` decoupling, and fail-closed parser + `collect --dry-run`)  
**Workspace State:** `D:\Misora-Editor` left uncommitted & clean (only the 8 target files modified; zero temporary files or `.pyc`).  
**Verification Executed:** Single syntax check only (`py -3.12 -B -W error::SyntaxWarning -m py_compile` on all 8 modified files) — **PASS** (`0` errors, `0` warnings).  
**Unverified:** Unit/integration tests (`tests/run_tier.py --tier 1` / `--tier 2`), new regression tests, empirical read-only QC sweep against live `b01`/`b24`/`b25` replies, symbol index regeneration (`tools/generate_symbol_index.py`), and manual `story.bat`/dashboard walkthrough have **not** been run (stopped after core implementation per Global Coding & Quota Efficiency Rules).

---

## Changes

- **`core/story_packet.py`**
  - `narrative_packet(..., include_box: bool = True)`: emits `"box"` on spoken (`dialogue`/`narration`) slots when `field.get("box") is not None`; deterministic and backwards-compatible for legacy packet replay.
- **`core/story_worker.py`** (pure stdlib preserved; zero `core.*` / `tkinter` imports)
  - Expanded Agent window limits to `_WINDOW_MAX_LINES = 350`, `_WINDOW_MAX_CHARS = 14000`, `_WINDOW_TAIL_MAX_LINES = 480`, `_WINDOW_TAIL_MAX_CHARS = 20000`, `_WINDOW_BOX_OVERFLOW_MAX = 15`, and `_MAX_INLINE_SELF_HEAL = 12`.
  - `_window()`: completes active dialogue `box` boundaries before cutting a window so a box is never split mid-turn; `_print_window()` emits `"box"` on lines.
  - `run_worker()` & `_checkpoint_parts()`: implemented **box-atomic inline self-heal** (`box_staged` in checkpoint) holding back sibling slots of a failed spoken box for one coherent whole-box retry before falling back to per-slot partial save + isolation on 2nd failure.
  - `_build_retry_ctx()`: emits compact per-cluster read-only `["ctx", ...]` surrounding lines (radius 2 per cluster, capped at 24) on retry windows instead of single-anchor `prev`.
  - `_resolve_segment_ids()`, `_validate_partition_map()`, `check_job_hygiene()`, `main()`: added support for `agent_groups` (`aXX`) alongside `segments` (`wXX`) via `--segment aXX|wXX` and `_out_aXX.txt`.
  - `_box_mask_drop_warnings()` & `BATCH_RULE`: added explicit Japanese `【...】` bracket preservation + exact-line `[[G_...]]` pin rules and non-blocking `["qa", ...]` warnings for boxes that lose non-`self` masks.
- **`core/story_qc.py`**
  - `_is_lowercase_continuation()`: strips only visual formatting tags and replaces `{0}`/`{playername}`/`[[G_...]]` with `"X"` (preventing `{0} and ...` false positives) while ignoring ellipsis starts.
  - `check_translation_qc()`: added **Check 2a-4** (`choice_continuation_fragment`, `choice_length_mismatch`), **Check 2a-5** (`speaker_shift_detected` hard reject at `>= 2` speaker boundaries or `>= 1` choice + `>= 1` speaker boundary; `speaker_boundary_suspect` warning for 1 isolated hit), and **Check 2a-6** (`box_mask_drop` non-blocking warning).
- **`core/story_config.py`**
  - Added `DEFAULT_HYBRID_AGENT_SEGMENT_TOKENS = 120000` and `DEFAULT_WEB_MAX_SLOTS = 450`; calibrated defaults `DEFAULT_HYBRID_BATCH_TOKENS = 18000`, `DEFAULT_ZIP_BATCH_TOKENS = 25000`, `DEFAULT_WEB_BATCH_TOKENS = 18000`.
  - Wired `hybrid_agent_segment_tokens` through `WorkflowPaths`, `normalize_workflow_config()`, `save_workflow_config()`, and `resolve_workflow_paths()`.
- **`core/story_dispatch.py`**
  - Updated `PROMPT`, `AGENT`, and `DIRECT` with explicit `【...】` bracket rule, exact-line `[[G_...]]` pin, and a verbatim multi-line `@v4` example + JSON alternative.
  - `partition_episodes_by_tokens()`: added optional `slot_map`, `max_slots`, and `tail_merge_ratio` (merges `< 25%` trailing micro-segments within `125%` cap).
  - `partition_nested_hybrid()`, `assert_whole_episode_partition()`, `_job_files()`, `render_agents_md()`, `send()`: decoupled `segments` (`wXX`, Web/ZIP slot-capped `<= 450`) from `agent_groups` (`aXX`, `~120K` tok with tail-merge, heaviest-first note in `AGENTS.md`).
  - `_classify_dry_run_error()`, `_collect_dry_run()`, `collect(..., dry_run: bool = False)`: added read-only dry-run collect categorizing local/ZIP/Web replies (`clean`, `already_installed`, `shift_detected`, `format_error`, `audit_qc_failed`, `held`, `missing`) with zero writes or installs.
- **`core/story_workflow.py`**
  - Re-exported `DEFAULT_HYBRID_AGENT_SEGMENT_TOKENS` and `DEFAULT_WEB_MAX_SLOTS`.
  - `Library.replay()`: adaptive `include_box = any("box" in line for line in packet.get("lines", {}).values())` so in-flight legacy runs (`20261230-3d2a2f95ae`) replay cleanly without hash mismatch.
  - `Library.collect(..., dry_run=False)` and CLI `main()`: enabled `--dry-run` on `collect` and added `--hybrid-agent-segment-tokens`.
- **`core/story_launcher.py`**
  - Added `HYBRID AGENT sub-group tokens (aXX)` input in Settings → Token Budgets.
  - Added `"Inspect / Dry-Run Collect (No Apply)"` action to `_resume()`.
  - Built `agent_groups` cards (with per-group `agent_prompt`, episode count, and slot count) in `_build_dashboard_view()`.
- **`core/story_dashboard.py`**
  - Rendered `"Agent Parallel Groups (a01..aK)"` grid with copy-prompt buttons on Hybrid batch cards above the collapsible Web/ZIP segments section.

---

## Test Focus

1. **Legacy Replay Compatibility:** Verify `Library.replay()` succeeds on both newly built packets (containing `"box"`) and existing in-flight packets without `"box"` (`20261230-3d2a2f95ae`).
2. **Box-Atomic Inline Self-Heal & Technical Spec Partial Save:**
   - Simulate `1010500 #71–73` (mask moved from `#71` to `#73` in same `box`) → verify 1st failure holds `#71` & `#72` in `box_staged` and retries `#71–73` together with `["ctx", ...]` context.
   - Verify 2nd failure saves valid siblings (`#71–72`) into `state["t"]` and isolates only `#73`.
   - Verify 7 simultaneous `【...】` → `[...]` errors (`1008402` pattern) enter inline self-heal (`<= 12`).
3. **Box-Boundary Windowing & Pure-Stdlib Boundary:** Verify `_window()` never splits a dialogue box across turns and `core/story_worker.py` retains zero `core.*`/`tkinter` imports.
4. **Shift & Choice QC Zero-FP Calibration:**
   - Verify `story_qc.check_translation_qc()` hard-rejects `1407003 #52` (`choice_continuation_fragment`) and `1390003 #40–50` (`speaker_shift_detected`).
   - Verify **0 false positives** across all 110 completed `b01` episodes (especially `{0} and Akari...`, ellipses `...`, and normal multi-line boxes).
5. **Hybrid Dual-Tier Partitioning & Dry-Run Collect:**
   - Verify `segments` (`wXX`) enforce `max_slots=450` (oversized single episode intact) while `agent_groups` (`aXX`) apply `tail_merge_ratio=0.25` and pass `check_job_hygiene()` + `--segment a01`.
   - Verify `collect(..., dry_run=True)` performs zero writes to `RedirectedResources`, `inbox/`, `returns/`, `isolation.json`, or `run.json`.
6. **Existing Test Constant Alignment:** Check existing tests in `tests/test_story_workflow_headless_contract.py` and `tests/test_story_cli_resilience_and_ui.py` for any hardcoded old defaults (`45000`, `25000`, `120`, `5`).

---

## Remaining Chores

- Author the 10 new unit tests in `tests/test_story_workflow_headless_contract.py` and `tests/test_story_cli_resilience_and_ui.py` (and align any legacy constant assertions).
- Run `python -B -W error::SyntaxWarning -m tests.run_tier --tier 1` and `--tier 2`.
- Run a one-shot read-only empirical QC check against the 110 completed `b01` episodes (confirm 0 FP) and `b24`/`b25` (`1390003`, `1407003`).
- Regenerate & verify `docs/architecture/MISORA_SYMBOL_INDEX.md` via `python -B -W error::SyntaxWarning tools/generate_symbol_index.py` + `--check`.
- Perform operational recovery on `b01` (8 isolations + ~10 priority boxes) and run `story.bat collect --run 20261230-3d2a2f95ae --dry-run` on `b24`/`b25`.
