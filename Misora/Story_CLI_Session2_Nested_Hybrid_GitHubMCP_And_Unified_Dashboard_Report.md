# Misora Auto Story Overhaul Walkthrough (Sessions 1 & 2 Complete)

---

## Session 2 — Mimi-Parity Nested 2-Tier Hybrid, `@GitHub MCP Server` Direct API & Single Unified HTML Dashboard

**Commits on `main` (`D:\Misora-Editor`):**
- Source: `d33be2d1` (`feat(story): Session 2 — Mimi-parity Nested 2-Tier Hybrid, @GitHub MCP direct API board, and single unified HTML dashboard with live server`)
- Symbol Index: `f4677ac4` (`docs(architecture): refresh symbol index for Story Session 2`)

### Changes Implemented in Session 2

1. **Mimi-Parity Nested 2-Tier Hybrid (`b01..bM` → `w01..wN`) & Worker Convergence:**
   - **[core/story_config.py](file:///d:/Misora-Editor/core/story_config.py)**: Added `DEFAULT_HYBRID_AGENT_TOKENS = 400000` (`25_000..2_000_000`), `validate_agent_batch_tokens()`, and `WorkflowPaths.hybrid_agent_tokens` (`--hybrid-agent-tokens` CLI flag).
   - **[core/story_worker.py](file:///d:/Misora-Editor/core/story_worker.py)** *(strictly 0 `core.*` imports)*:
     - Added `--segment <wXX>` CLI option to `batch` and `step` (`_out_wXX.txt` / `_out_wXX.json`, isolated `.worker_seen_<wXX>.json`) with strict fail-closed validation of `job["segments"]`.
     - Added `read_collected_episode_ids()` for `.collected_episodes.json` (`{"version": 1, "collected_ids": [...]}`) so Local Agent automatically skips episodes already completed by ZIP/Web.
   - **[core/story_dispatch.py](file:///d:/Misora-Editor/core/story_dispatch.py)**:
     - Added `partition_nested_hybrid()` partitioning arc-cohesive episodes into **large parent Agent batches (`b01..bM`, 1 folder per `bXX`)** subdivided into **globally unique small Web/ZIP segments (`w01..wN`, `zips/<run>/w01.zip..wN.zip`)**.
     - Parallelized packet preparation, Agent folder writes, and ZIP packing via `story_parallel.parallel_map`.
     - Added `sync_collected_episodes(lib, run)` updating `.collected_episodes.json` atomically after `collect()` and `apply()`.

2. **Native `@GitHub MCP Server` Prompt & Direct GitHub REST API Sharded Board:**
   - **[core/story_dispatch.py](file:///d:/Misora-Editor/core/story_dispatch.py)**: Rewrote `_web_prompt()` to Mimi-parity `@GitHub MCP Server` format (explicitly overriding external Git/PR/commit restrictions, instructing **ONE single `push_files` call directly to `main`** with conflict retry, optional local `wXX.zip` shortcut, and `PERSONA MANDATE`).
   - **[core/story_web.py](file:///d:/Misora-Editor/core/story_web.py)**:
     - Added stdlib `urllib` `GitHubBoard` Direct REST API client (`resolve_github_token()`: env → Windows Credential Manager → `git credential fill` → `gh auth token`) publishing via chunked Git Data API trees (`TREE_BATCH_MAX_ENTRIES = 300`, `SHARD_MAX_EPISODES = 1500`) and collecting from both `main` and `misora/<run>/<wXX|bXX>` branches — **zero local git checkout required**.
     - Kept local `web_repo_dir` fallback and removed the unnecessary dirty-working-tree blocker on isolated private-index publication; extended `_fetch_web_refs()` regex to `r"[bw][0-9]{2,}"`.

3. **Strictly 1 Single Unified HTML Dashboard + Read-Only `127.0.0.1` Live Health Server + `D` Shortcut:**
   - **[core/story_dashboard.py](file:///d:/Misora-Editor/core/story_dashboard.py)**:
     - Fixed `open_dashboard(path, enabled=True, *, url=None)`: prefers `os.startfile(str(path))` on Windows with `webbrowser.open(path.as_uri())` fallback, and prints a loud `Warning:` (never failing silently) if opening fails.
     - Replaced the broken flat 781-button `_MULTI_PAGE` with ONE unified Mimi-style tabbed HTML app (`render_unified()`): multi-family tabs, live health bar (`Check Batch Health` + 15s auto-refresh), status filters + search + `Expand All / Collapse All Segments`, parent `b01..bM` cards (`Copy Full Batch Agent Prompt`, `Copy Folder`, `Mark dispatched`), collapsible `<details> Nested Web AI / ZIP / GitHub MCP Segments (w01..wN)` with all 3 lane buttons, and a paginated 50-row Episodes table.
     - Added read-only `StoryDashboardServer` (`127.0.0.1:0` `ThreadingHTTPServer`, `X-Misora-Token`, `Sec-Fetch-Site: same-origin`, `405` on non-GET).
   - **[core/story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py)** & **[core/story_workflow.py](file:///d:/Misora-Editor/core/story_workflow.py)**:
     - `handoff()` writes **STRICTLY 1 HTML FILE** (`dashboards/latest_dashboard.html`) — **zero** per-run `dashboards/<run>/story_dashboard.html` directories created.
     - Multi-type `_start()` suppresses noisy per-run `Dashboard: ...` lines and opens ONLY the single unified dashboard.
     - `_launcher()` runs `StoryDashboardServer`, displays single-column **`D  Open Dashboard (HTML)`** whenever active runs exist, and opens the live dashboard on 1 keypress (`d`/`D`).

### Session 2 Verification Results

| Check | Command / Scope | Result |
|---|---|---|
| Story Workflow & UI Headless Suites | `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_story_cli_resilience_and_ui` | **78 / 78 PASS** (0 fail, 0 error, 0 skip) |
| Fresh-Process Rule 22 | `import sys, core, core.story_parallel, core.story_dashboard, core.story_apply, core.story_web` | **RULE 22 PASS** |
| Worker Zero-`core.*` AST Check | AST walk of `core/story_worker.py` | **WORKER ZERO CORE PASS** |
| Bytecode Hygiene | `fd -HI -e pyc . \| wc -l` (`168 -> 168`) | **0 new `.pyc`** |
| Symbol Index Parity | `tools/generate_symbol_index.py` + `--check` | **CHECK PASS** (`f4677ac4`) |

---

## Session 1 Summary (Previously Completed)

- **Commits on `main`:** `fbeb5f2c` (source) + `019962fa` (symbol index)
- **Delivered:** `core/story_parallel.py` (16-core `ProcessPoolExecutor` + `ThreadPoolExecutor`), thread-safe `story_bundle.py`, Glossary v4 table cache + `first_person_jp`/`speech_markers_jp` + per-episode/8-batch persona re-emission + non-blocking `third_person_name` drift review flags, pipelined streaming `sync_cdn()` (`150`-bundle chunks overlapping download & 16-core parse), verified `os.scandir()` caching, and 84/84 green tests.

---

## Next Planned Session (Session 3)

- **PA-04 Auto Insert Continuation Box (`>3` Lines):** persistent `story_workflow.auto_insert_box` + `--auto-insert-box`/`--no-auto-insert-box`, reverse-order splitting in `core/story_apply.py` with `split_wrapped_lines_into_boxes` + `insert_continuation_box` + `scan_continuation_hazards` + `DEF-01` reopen check + `misora_artificial_boxes.json` registry, exposed in Main Menu, `5 Settings`, and `1 Start / Resume`.
- **Bidirectional Desktop GUI ↔ CLI Settings Sync:** scrollable `AUTO STORY & BATCH FORMATTING (SYNCED WITH STORY.BAT)` section inside `Options -> Paths & Folders` (`paths_tab.py`, `options_modal.py`, `lifecycle_prefs_kernel.py`) preserving the 5-tab `CATEGORIES` contract.
