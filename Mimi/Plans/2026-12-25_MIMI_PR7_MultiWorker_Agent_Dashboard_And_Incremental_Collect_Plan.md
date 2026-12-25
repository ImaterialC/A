# Leave-it-to-Mimi — PR 7 Draft Implementation Plan (Multi-Worker Agent Dispatch, HTML Dashboard Parity & Incremental Collection)

**Date:** 2026-12-25  
**Status:** Initial Draft v1 (Lead AI — open for Smart Agent `/plan` investigation, expansion, critique, and pushback)  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `ae7246b2507452ebd6cb7073ca658207ec4feddc`  
**Target Branch (once approved):** `feat/multi-worker-agent-dashboard-p7`

---

## 1. Problem Statement & Observed Live Evidence

During the first live production run after PR 6A/6B (`20261225T035044Z_4eeeac4f2234`, Luna Medium on `109,268` pending items = `107,883` ordinary + `1,385` skills):
1. **Per-session budget worked great for quality, but was applied to the wrong layer:**
   - The single job (`251` packs / `1,195` items) produced clean results: `250/251` complete packs, `179` `clauses_v2` skills passing `715` `.NET` checks in `0.8s`, `0` flagged, `0` soft-warning, `1` held skill, and only `2` compactions.
   - However, PR 6A applied the ~`1,000–1,200` ordinary / `180` skill ceiling to the **entire `auto-start --mode agent` dispatch** instead of **per worker**. As a result, clicking `1 -> 1 (Agent)` only created `w01` (`1,195` items) out of `109,268` pending items, forcing the operator to manually repeat `Start -> 1 tab -> Collect & Apply -> Start` ~90 times sequentially.
2. **UX gap vs. Web lanes (`ZIP` / `GitHub`):**
   - The Web lanes (`2. ZIP`, `3. GitHub`) already partition work into multiple worker slots (`w01`, `w02`, `w03`, ...) surfaced in `worker_dashboard.html` with per-worker Copy Prompt buttons and incremental collection.
   - `agent_job.py`, `manifest.py`, `collector.py`, and `dashboard.py` already contain multi-worker primitives (`w01`, `w02`, ...), yet `auto_flow.py` currently forces Agent mode into a single truncated worker and auto-closes the entire dispatch as soon as any partial/complete Agent work is collected.
3. **Minor live-log friction observed (secondary):**
   - Around item `663` of the live run, `worker.py step` printed the next batch but Codex truncated stdout (*"the active batch output was truncated, and I couldn't recover its full contents without another batch call"*), pausing until the user typed `retry` (`WINDOW_MAX_WIRE_BYTES = 9000` still brushed terminal truncation on a dense batch, and the agent hesitated to call `worker.py batch` on truncation because `PROMPT.txt` only mentioned compaction loss).

---

## 2. Core Objectives (PR 7)

1. **Multi-Worker Bounded Agent Dispatch:**
   - Shift the PR 6A per-tab compaction limits (`~1,000–1,200` ordinary entries, `~180–200` skill groups, `~120k` JP chars, `~2.5 MB` packets) from **dispatch-wide truncation** to **per-worker partitioning** (`w01`, `w02`, `w03`, ...), preserving character-cohort cohesion and interleaved unit skills within each worker.
   - Each worker gets its own isolated job folder (`<agent_jobs_dir>/<run_id>/w01/`, `w02/`, ...), `PROMPT.txt`, protected/hashed `AGENTS.md`, `worker.py`, `ASSIGNMENT.json`, and `packs/`.
2. **HTML Dashboard Parity (`worker_dashboard.html`):**
   - Auto-open `worker_dashboard.html` in multi-worker Agent runs (just like ZIP/GitHub), presenting clean cards for `w01`, `w02`, `w03`, ... with:
     - exact job directory & `codex --cd "<job_dir>"` launch command,
     - per-worker entry/skill/pack counts and live status (`Pending`, `In Progress`, `Ready`, `Collected`, `Needs Clarification`),
     - one-click **Copy Prompt** button per worker (and clear visual cue for which workers are done vs. remaining).
3. **Safe Incremental Collect & Apply (`auto-collect-apply`):**
   - Collecting completed packs from `w01`/`w02` must commit and apply them to `0_MasterDB/` **without closing or invalidating untouched or currently running sibling workers (`w03..wN`)**.
   - Close/release the active dispatch automatically only when all packs across all workers are collected (or via explicit close).
4. **Live-Run Polish (Optional / Evaluate):**
   - Evaluate tightening `WINDOW_MAX_WIRE_BYTES` (e.g., `9000 -> 7500` or `8000`) and clarifying recovery in `PROMPT.txt` / `BATCH_RULE` so terminal-truncated `step` output triggers one immediate `py -3.12 worker.py batch` recovery instead of stopping as a blocker.

---

## 3. Critical Architectural Risks & Open Questions for Smart Agent Investigation

Smart Agent is explicitly encouraged to inspect the live codebase (`ae7246b2`) and local DB (`107k` pending items) and **critique, refine, or push back** on every design point below:

1. **Wave Sizing vs. Full-Queue Materialization (`107,225` pending items ≈ `90–100` workers):**
   - If `auto-start --mode agent` materializes all ~95 workers at once (~20,000+ frozen pack JSON files, ~95 `worker.py` copies, giant `manifest.json` & `worker_dashboard.html`), how long does `auto-start` take and how big are the manifest/HTML artifacts?
   - **Trade-off to evaluate:** Should `auto-start --mode agent` default to a fast, comfortable **multi-worker wave** (e.g., `5` or `10` workers per dispatch = ~`6,000–12,000` items per HTML dashboard, customizable via `--workers N` / `--all` or launcher prompt) vs. materializing all ~95 workers up front? Measure empirically against the live DB (`D:\Leave-it-to-Mimi\data\mimi.db`) before recommending!
2. **Incremental Collection vs. `collector.verify_pending()` & Partial-Pack Drift:**
   - Currently `auto_collect_apply()` sets `should_close = all_done or (is_agent and any_committed)` because committing partial entries inside an incomplete pack mutates live DB rows (`UNTRANSLATED -> REVIEWED`) and causes `verify_pending()` to raise target-drift errors on the next `collect`.
   - **Core invariant to design cleanly:**
     - Complete packs from `w01` get receipts and are skipped on subsequent collects — verify whether `collector.py` already allows `w01` to be collected while `w02..wN` remain untouched/in-progress.
     - What if `w01` finishes at `Needs clarification` (`250` complete packs + `1` held pack, like the live run `20261225T035044Z_4eeeac4f2234`) while `w02..w05` are still running? Should `auto-collect-apply` collect all **complete** packs from `w01` (keeping the dispatch `PARTIAL` so `w02..w05` continue safely, and holding off on partial-pack abandonment until close or worker-scoped recovery), or allow per-worker partial recovery without triggering `verify_pending()` drift on sibling workers?
3. **Cross-Worker Shared Keys & Post-Collect `materialize_literals()` Drift:**
   - Verify whether `split_workpacks()` guarantees zero duplicate `key_collapsed_sha` across packs in a single generation (`w01` vs `w02`), or whether two workers could hold sibling entries sharing a key.
   - **Crucial hazard:** In PR 5B, `auto_collect_apply()` runs `materialize_literals()` after collection when `dispatch_closed`. If `auto_collect_apply()` runs incrementally while `w03..wN` are still active (`PARTIAL`), `materialize_literals()` MUST NOT mutate any `PENDING` entry currently assigned to an uncollected worker in the active dispatch (otherwise `verify_pending()` will detect DB drift and block `w03..wN`!). Verify and design the exact safety boundary.
4. **Multi-Worker Auto-Apply Behavior in `PROMPT.txt` / `AGENTS.md`:**
   - With `N > 1` workers running in parallel tabs, if `w01` finishes and automatically executes `mimi.bat auto-collect-apply --dispatch-id <run>` while `w02` is writing checkpoints (or also finishing simultaneously):
     - Does `operation_lock` + `observe()` double-scan handle concurrent `w02` checkpoint writes cleanly, or will `w01`'s `auto-collect-apply` fail with `"w02: results changed during observation; retry"`?
     - Should multi-worker `PROMPT.txt` either (a) pass `--worker w01` to `auto-collect-apply` so `w01` only observes/collects its own folder without colliding with live writes in `w02`, OR (b) skip auto-apply in multi-worker mode and instruct the worker to stop cleanly at `Ready for collection` so the operator clicks Option `2` in `mimi.bat`?
5. **Alignment Across `ZIP`, `GitHub`, and `Agent` Lanes:**
   - Check if any small improvements in `dashboard.py` / `auto_flow.py` should stay unified across `Agent`, `ZIP`, and `GitHub` (especially launcher UX for `1. Agent`, `2. ZIP`, `3. GitHub` and status display in `mimi.bat`).
6. **Standalone `worker.py` & Compatibility Invariants:**
   - Preserve Python 3.12 stdlib-only runtime, `SCHEMA_VERSION = "2"`, zero `mimi.*` imports in `src/mimi/ops/protocol.py`, portable `config/default_config.json`, existing single-worker & `--unlimited` / `--max-packs` / `--unit` flows, and green Windows CI (`pytest -q`, `ruff`).

---

## 4. Expected Plan Output from Smart Agent

After inspecting `src/mimi/ops/{auto_flow,capacity,manifest,agent_job,collector,dashboard,protocol,wizard}.py`, `src/mimi/workpack/splitter.py`, `src/mimi/cli.py`, and measuring real behavior against local `data/mimi.db` (read-only), Smart Agent should publish a concrete, critiqued implementation plan to `ImaterialC/A` (updating this file or writing `Mimi/Plans/2026-12-25_MIMI_PR7_MultiWorker_Agent_Final_Plan.md`) covering:
- Concrete recommendations & empirical measurements on Open Questions 1–6 (pushing back wherever a simpler/safer design exists),
- Exact module-by-module design & state-machine transitions (`PREPARED -> PARTIAL -> RECEIVED / CLOSED`),
- Concise acceptance test & live disposable smoke plan for Chores Agent (remembering that once coding & verification gates are 100% green, Chores Agent commits, merges to `main`, and pushes directly).
