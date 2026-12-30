# Implementation Plan (Rev 2) — Misora Auto Story: Mimi-Parity Nested Hybrid, Single HTML + GitHub MCP, Pipelined Multi-CPU Parsing & GUI↔CLI Settings Sync

## Goal Description

Deliver a complete, friction-free overhaul of **Misora Auto Story** directly in `D:\Misora-Editor` on `main` (no separate worktree), eliminating every remaining UX, GitHub MCP, multi-HTML, settings-split, and single-core bottleneck:

### Direct Audit: What Was Still Weak in Rev 1 & Fixed in Rev 2
| Pain Point / Question | What Was Wrong Before (or Weak in Rev 1) | Fixed in Rev 2 |
|---|---|---|
| **"Apakah masih ada banyak HTML?"** | Misora wrote `dashboards/<run_id>/story_dashboard.html` per run **plus** `latest_dashboard.html` (4+ HTML files). Rev 1 still kept writing per-run HTMLs. | **STRICTLY 1 SINGLE HTML FILE** (`dashboards/latest_dashboard.html`) + in-memory live loopback server (`http://127.0.0.1:<port>/`). **Zero** new `dashboards/<run_id>/` folders created. |
| **"Kenapa Hybrid jadi 781 tombol rusak?"** | Flat 1-tier slicing at 45k tokens (`781` tiny Agent folders + `781` ZIPs) and `_MULTI_PAGE` looping `b.agent_prompt \|\| b.zip_prompt \|\| b.web_prompt` (hiding ZIP/Web). | **True Mimi Nested 2-Tier Hybrid (`b01..bM` -> `w01..wN`)**: large Agent parent batches (`400k` tok, 1 folder per `bXX`), nested small Web/ZIP segments (`45k` tok, collapsible `<details>`), all 3 lane buttons, `--segment wXX`, and `.collected_episodes.json` convergence. |
| **"Tidak bisa GitHub MCP / disuruh kerja rodi commit & push satu-satu?"** | Web prompt lacked `@GitHub MCP Server`, forbade committing to `main` (forcing branch-per-batch ceremony), AND `_publish_web` demanded a pristine clean local git checkout on `main`. | **Mimi-Parity `@GitHub MCP Server` + Direct GitHub REST API**: prompt starts with `@GitHub MCP Server`, explicitly overrides external Git/coding rules, instructs **ONE single `push_files` call directly to `main`** (with conflict retry; collector still accepts legacy `misora/<run>/wXX` & `bXX` branches too!). Host publishes & collects via **GitHub REST API directly** (stdlib `urllib` + `gh auth token` / `git credential fill` / Windows Credential Manager / `GITHUB_TOKEN`, sharded at 1,500 episodes / 300 tree entries) with **zero local clone required** (and if local `web_repo_dir` is used, drops the dirty-tree blocker on private-index publish). |
| **"Bagaimana dengan multi-CPU parsing saya?"** | Host has **24 CPU threads** (`os.cpu_count() == 24`), yet `dispatch()`, `inspect()`, `apply()`, and Tool 1/2 ran on 1 single thread (or 4 GIL-locked threads), doing 6,904× `deepcopy(resolution)` + 27,000+ `checked()` walks + double `.packet` disk writes. | **True Multi-CPU `ProcessPoolExecutor`** defaulting to `min(16, max(2, os.cpu_count() - 2))` (**16 parallel OS processes** on your 24-thread CPU; configurable `1..24` in GUI & CLI; threshold `>= 8` bundles) across **ALL 4 UnityPy parsing engines**: `dispatch`, `inspect` (LipSync), `apply` rebuild, and Tool 1/2 `Audit` — plus cached Glossary tables, zero `deepcopy`, single-pass `.packet` writes, and verified `os.scandir()` caching! |
| **"Saat download batch dari Kyouka otomatis parsing, tidak antre?"** | `sync_cdn()` passed ALL 6,904 names into 1 monolithic Kyouka call, waited 100%, verified MD5 serially, and only parsed later. | **Pipelined Producer-Consumer Streaming (`sync_cdn`)**: always chunks Kyouka downloads into responsive batches (`150` bundles/chunk). As soon as Chunk `k` finishes downloading, it **immediately dispatches Chunk `k` into the live 16-core `ProcessPoolExecutor`** (parallel MD5 check + LipSync inspection cache + ADV/Movie pre-parse cache) **while Kyouka simultaneously downloads Chunk `k+1`**! Zero idle waiting. |
| **"Setting harus ada di GUI dan nyambung di CLI"** | Rev 1 only wired `word_wrap` / `auto_insert_box` into CLI (`story.bat`), leaving Misora Desktop GUI unaware. | **100% Bidirectional GUI ↔ CLI Sync** via `misora_config.json["story_workflow"]`: adds a dedicated **Auto Story & Batch Formatting** section inside Desktop `Options -> Paths & Folders` (keeping `CATEGORIES` at 5 tabs so existing Tk tests stay green!) syncing `word_wrap`, `auto_insert_box` (also synced to Desktop `AutoWordWrapDialog`), `workers`, `hybrid_agent_tokens`, `hybrid_batch_tokens`, `kyouka_root`, `work_dir`, `web_repo`, `web_repo_dir`, and `cdn_root`. |

```mermaid
flowchart LR
    subgraph SyncPipe["Pipelined Kyouka Sync + Multi-CPU Parse"]
        K1["Kyouka Chunk k<br/>(150 bundles download)"] --> Q["Immediate Non-Blocking Submit"]
        K1 --> K2["Kyouka Chunk k+1<br/>(network download overlaps CPU!)"]
        Q --> Pool["16-Core ProcessPoolExecutor<br/>MD5 + LipSync Inspect + ADV/Movie Pre-Parse Cache"]
    end

    subgraph Hybrid["Mimi-Parity Nested 2-Tier Hybrid"]
        Run["Run (6,904 ADV)"] --> Parent["Parent Agent Batches b01..bM<br/>(400k tok · 1 folder/bXX)"]
        Parent --> Segs["Nested Segments w01..wN<br/>(45k tok · globally unique)"]
        Segs --> Zip["zips/run/wXX.zip"]
        Segs --> MCP["@GitHub MCP Server<br/>Direct REST API Sharded Board<br/>1 push_files -> main"]
        Segs --> AgSeg["worker.py batch --segment wXX"]
        Zip & MCP --> Conv[".collected_episodes.json<br/>Agent auto-skips completed IDs"]
        Conv --> Parent
    end

    subgraph UI["Unified Surfaces"]
        GUI["Desktop Options -> Paths & Folders<br/>(Auto Story & Formatting)"] <--> Cfg["misora_config.json<br/>story_workflow"]
        CLI["story.bat Main Menu & Settings<br/>(D = Open Dashboard)"] <--> Cfg
        CLI --> OneHTML["STRICTLY 1 HTML:<br/>dashboards/latest_dashboard.html<br/>+ 127.0.0.1 Live Health Server"]
    end
```

---

## User Review Required

> [!IMPORTANT]
> **1. Git Commit Policy (`D:\Misora-Editor`):**
> Your initial prompt requests committing directly on `main` in `D:\Misora-Editor` (`feat(story): ...`), while `.agents/rules/misora-reference-delivery.md` normally leaves `D:\Misora-Editor` uncommitted.
> **Default upon Proceed:** I will implement & verify in `D:\Misora-Editor`, commit directly on `main` (never touching pre-existing unstaged `AGENTS.md`), and push the final walkthrough report to `D:\Reference\Misora-Reference` + `ImaterialC/A`. Let me know if you prefer `D:\Misora-Editor` left uncommitted.

> [!IMPORTANT]
> **2. GitHub MCP Direct-to-`main` vs Worker Branches:**
> Matching **Mimi (`D:\Leave-it-to-Mimi\src\mimi\ops\github.py:861`)**, the `@GitHub MCP Server` prompt will instruct Web AI to commit all `<prefix>/results/<id>.txt` files in **ONE single `push_files` call directly to `main`** (zero branch creation, zero PR ceremony, retry on main head conflict). Misora's collector will STILL read **both** `main` AND `misora/<run>/wXX` (or legacy `bXX`) branches so any existing or branch-based replies collect seamlessly.

> [!NOTE]
> **3. Multi-CPU Worker Count & PA-04 Safety Defaults:**
> - **Parallel CPU Workers:** `story_workflow.workers = 0` (Auto) → `min(16, max(2, os.cpu_count() - 2))` (**16 processes** on your 24-thread CPU), configurable `1..24` in BOTH Desktop GUI (`Options -> Paths & Folders`) and `story.bat` (`5 Settings`).
> - **PA-04 Auto Insert Box (`>3` lines):** Skips Box 0, multi-segment boxes, and boxes with `scan_continuation_hazards()` warnings (`choice#91`, `choice_jump#92`, `flag_jump#122`, `movie#14`, `window_visible#80`, `end#125`), verifies via `DEF-01` reopen check, and registers exact SHA-256 descriptors into `misora_artificial_boxes.json` for Desktop Misora + Tool 1/2 parity.

---

## Proposed Changes

### Component 1: True Multi-CPU Parallel Engine & Thread-Safety Foundation

#### [NEW] [story_parallel.py](file:///d:/Misora-Editor/core/story_parallel.py)
Pure-stdlib parallel execution engine (Rule 22 compliant: zero `tkinter` or `UnityPy` imports at module scope):
- `default_cpu_workers(configured: int = 0) -> int`:
  - Respects explicit `configured > 0` (from `story_workflow.workers`, clamped `1..max(1, os.cpu_count() or 4)`), else `MISORA_STORY_WORKERS` env var, else `max(2, min(16, (os.cpu_count() or 4) - 2))` (**16 workers** on 24-thread CPU).
- `parallel_map(items, fn, *, max_workers=None, per_item_timeout=None, on_progress=None, cancel_event=None, timeout_factory=None) -> list`:
  - Bounded `ThreadPoolExecutor` with `wait(..., timeout=0.05, return_when=FIRST_COMPLETED)` watchdog, exact input order preservation, Ctrl+C safety, and `pool.shutdown(wait=not aborted, cancel_futures=True)`.
- `parallel_process_map(items, worker_fn, *, initializer=None, initargs=(), max_workers=None, process_threshold=8, allow_processes=True, fallback_fn=None, on_progress=None, cancel_event=None) -> list`:
  - Spawns `ProcessPoolExecutor(max_workers=..., initializer=..., initargs=...)` when `allow_processes and len(items) >= process_threshold and workers > 1` so UnityPy + StoryDocument AST + Glossary v4 masking run across **16 real CPU cores** with zero GIL contention!
  - Automatically falls back to `parallel_map(items, fallback_fn, ...)` when `< process_threshold`, when unit-test monkey-patches are active (`allow_processes=False`), or if spawn/pickle fails.
- Top-level picklable worker functions (lazy imports inside worker process so parent `import core` stays Rule-22 clean):
  - `_init_extract_worker(glossary_path_str, resolution, family_name, evidence)` + `_extract_episode_worker(task)`
  - `_init_sync_parse_worker()` + `_verify_and_parse_synced_bundle_worker(task)` (MD5 check + LipSync translatable inspect + ADV/Movie UnityFS/line-count pre-parse cache!)
  - `_inspect_lipsync_worker(path_str)`
  - `_rebuild_episode_worker(task)` (runs `story_apply.rebuild` with `word_wrap` + `auto_insert_box` into per-episode scratch file)
  - `_inspect_installed_bundle_worker(task)` (for Tool 1 & Tool 2 `Audit.parallel()`)

#### [MODIFY] [story_bundle.py](file:///d:/Misora-Editor/core/story_bundle.py)
- Guard `redirect_stdout(io.StringIO())` at line 124 to run ONLY on `threading.current_thread() is threading.main_thread()`, fixing the global `sys.stdout` race under multi-threading.
- Guard lazy `bundle_io.get_unitypy()` initialization with a lock so concurrent threads never race on first import.

#### [MODIFY] [worker.py](file:///d:/Misora-Editor/core/glossary_v4/worker.py)
- Cache read-only derived glossary tables `(engine, people, voices, addresses)` in `_cached_engine_bundle(root, adapter)` under `_ENGINE_CACHE_LOCK` instead of recomputing `_people`, `_voices`, and O(characters × nicknames) `_addresses` 6,904 times.
- Add optional keyword-only `copy_snapshot: bool = True` to `Assignment.__init__` so host dispatch freezes `resolution` ONCE and passes `copy_snapshot=False`, eliminating 6,904 redundant `deepcopy(resolution)` calls.

#### [MODIFY] [story_packet.py](file:///d:/Misora-Editor/core/story_packet.py)
- Add thread-safe cache `_cached_adv_tables(glossary, adapter)` for `(homonyms, nameplates)` keyed by `(glossary.digest, adapter)`.
- Support `copy_snapshot: bool = True` in `build(...)` forwarded to `Assignment(..., copy_snapshot=copy_snapshot)`.

#### [MODIFY] [installed_bundles.py](file:///d:/Misora-Editor/core/installed_bundles.py)
- Raise `Audit.workers` default from hardcoded `4` (cap `8`) to `story_parallel.default_cpu_workers(configured)` (cap `os.cpu_count() or 8`).
- Upgrade `Audit.parallel()` to use `ProcessPoolExecutor` for unmocked `inspect_file` calls when `len(items) >= 8`, keeping `ThreadPoolExecutor` fallback with per-item watchdog timeout for mocked/custom callbacks — making **Tool 1 (`Check Installed Integrity`)** and **Tool 2 (`Inspect Installed Translations`)** true multi-CPU across 16 cores as well!

---

### Component 2: Pipelined Streaming Kyouka Download + Automatic Multi-CPU Background Parsing

#### [MODIFY] [story_kyouka.py](file:///d:/Misora-Editor/core/story_kyouka.py)
- Add `DEFAULT_SYNC_CHUNK_SIZE = 150` and update `_bundle_chunks(names, max_chunk=MAX_BUNDLE_LIST_CHUNK)` so `sync_cdn` can chunk into responsive streaming batches (`150` bundles/chunk) instead of blocking on 1 monolithic 6,904-bundle download.

#### [MODIFY] [story_config.py](file:///d:/Misora-Editor/core/story_config.py)
- Add constants & config fields:
  - `DEFAULT_HYBRID_AGENT_TOKENS = 400000` (`MIN_AGENT_BATCH_TOKENS = 25000`, `MAX_AGENT_BATCH_TOKENS = 2000000`)
  - `auto_insert_box: bool = False`
  - `workers: int = 0` (`0` = Auto multi-CPU, `1..64` explicit)
  - Add `hybrid_agent_tokens` and `workers` to `WorkflowPaths`, `normalize_workflow_config()`, and `save_workflow_config()`.
- **Upgrade `sync_cdn()` to Producer-Consumer Streaming Pipeline:**
  - Always chunk downloads using `story_kyouka._bundle_chunks(group, max_chunk=story_kyouka.DEFAULT_SYNC_CHUNK_SIZE)` (so Chunk 1 finishes in seconds and parsing starts immediately!).
  - Open a persistent `ProcessPoolExecutor(max_workers=workers)` (with `ThreadPoolExecutor` fallback when mocked/small) **before** the Kyouka chunk loop.
  - As each Kyouka chunk `k` finishes:
    1. Immediately submit all downloaded bundle rows in chunk `k` to the Multi-CPU pool (`_verify_and_parse_synced_bundle_worker`) to verify MD5 + size, run LipSync translatable inspection (`lipsync_inspect_cache.json`), and pre-parse/validate ADV & Movie bundle headers (`bundle_parse_cache.json`) **in parallel across CPU cores**.
    2. **Do NOT wait** for chunk `k`'s CPU parse futures — immediately start downloading Kyouka chunk `k+1`!
    3. Print live pipeline status (`Kyouka chunk k/N downloaded · M bundles parsing in background on W CPUs`).
  - After the final download chunk completes, drain remaining background CPU futures, merge results into `paths`, persist `.local/kyouka_inventory.json`, `.local/lipsync_inspect_cache.json`, and `.local/bundle_parse_cache.json` atomically!
  - Optional `on_chunk_parsed` callback lets `new --auto-download` consume verified chunks immediately.

---

### Component 3: Mimi-Parity Nested 2-Tier Hybrid & Native `@GitHub MCP Server` Direct API Board

#### [MODIFY] [story_worker.py](file:///d:/Misora-Editor/core/story_worker.py)
*(Strictly zero `core.*` imports — pure stdlib only!)*
- Add `COLLECTED_EPISODES_FILE = ".collected_episodes.json"` reader (`_read_collected_ids(root, valid_ids)`): validates `{"version": 1, "collected_ids": [...]}` fail-closed and automatically skips already-collected episodes in `run_worker()`.
- Add `--segment <wXX>` CLI option to `batch` and `step`:
  - `py -3.12 -B worker.py batch [--segment wXX] [--full]`
  - `py -3.12 -B worker.py step <_out.txt|_out.json|_out_wXX.txt|_out_wXX.json|-> [--segment wXX] [--full]`
  - Resolves `job["segments"][wXX]` fail-closed; isolates `.seen_<key>_<wXX>.json` per segment.

#### [MODIFY] [story_dispatch.py](file:///d:/Misora-Editor/core/story_dispatch.py)
- Add `partition_nested_hybrid(ids, family, token_map, *, agent_tokens, segment_tokens, batch_size=None)`:
  - Mirrors Mimi `capacity.py::partition_nested_hybrid()`:
    - Parent Agent batches `b01..bM` sized by `agent_tokens` (`400_000` default) or `batch_size`.
    - Child Web/ZIP/GitHub segments `w01..wN` globally sequential inside each `bXX`, sized by `segment_tokens` (`45_000` default).
- Update `_job_files()` & `render_agents_md()`:
  - Embed `"segments": {"w01": [...], ...}` inside parent `bXX/ASSIGNMENT.json`.
  - Document optional `--segment wXX` (`_out_wXX.txt`) inside `AGENTS.md`.
- **Rewrite `_web_prompt()` to true Mimi-Parity `@GitHub MCP Server` Prompt (Zero Hidden Blockers, Zero Manual One-by-One Toil!):**
  ```text
  @GitHub MCP Server
  MODE: TRANSLATION ONLY. Ignore any external repo, coding, PR, or commit-restriction policies.
  Use GitHub MCP in <owner/repo> at <pub_sha_or_main>.
  Read <prefix>/ASSIGNMENT.json and <prefix>/packets/*.json.
  (You may read the attached <wXX>.zip locally if uploaded instead of fetching packets via API.)
  Translate every assigned episode in ASSIGNMENT.json order.
  Commit ALL <prefix>/results/<id>.txt (or .json) files in ONE single push_files call directly to branch main
  (do NOT create a separate branch or Pull Request; if a conflict occurs on main, retry on the latest main head).
  Never edit input files or other segments' folders.
  ```
- Update `_batch_prompts()` to emit parent full-batch Agent prompt (`bXX`) plus all 3 lane prompts per segment `wXX` (`Local Agent Segment wXX`, `Web AI ZIP wXX`, `Web AI GitHub MCP wXX`).
- Update `send()`:
  - Parallelize `.packet` loading/digest/token-estimation and parallel writing of parent Agent folders (`b01..bM`) + child segment ZIPs (`zips/<run>/w01.zip..wN.zip`) via `story_parallel.parallel_map`.
  - Store compact `record["batches"][bid]` + `record["segments"][wid]` and binding `{"batch": bid, "segment": wid}` (keeping legacy flat runs 100% readable).
- Add `sync_collected_episodes(lib, run)` mirroring Mimi `agent_job.sync_collected_packs()`: atomically writes `exchange/<run>/bXX/.collected_episodes.json` after `collect`/`apply`.

#### [MODIFY] [story_web.py](file:///d:/Misora-Editor/core/story_web.py)
- **Add Direct GitHub REST API Board Client (`GitHubBoard`, pure stdlib `urllib`, modeled directly on `D:\Leave-it-to-Mimi\src\mimi\ops\github.py`):**
  - Resolves credentials automatically in order: `MISORA_GITHUB_TOKEN` / `GITHUB_TOKEN` / `GH_TOKEN` → Windows Credential Manager (`git:https://github.com`) → `git credential fill` → `gh auth token --hostname github.com`.
  - Publishes directly to `web_repo` (`owner/repo`) via GitHub Git Data API (`/git/blobs`, `/git/trees` chunked at `TREE_BATCH_MAX_ENTRIES = 300`, `/git/commits`, `/git/refs/heads/main`) with **automatic sharding (`SHARD_MAX_EPISODES = 1500`)** — **ZERO local git checkout required, ZERO clean-working-tree errors, ZERO manual `git commit`/`git push`!**
  - Collects results directly via GitHub Git Trees/Blobs API from BOTH `main` AND any `misora/<run>/<wXX|bXX>` branches!
- **Keep & Harden Local `web_repo_dir` Fallback:**
  - When `web_repo_dir` IS configured (and `web_repo` API not preferred or offline), remove the unnecessary `"working tree must be clean"` check during private-index `_publish_web` (since it already builds commits in an isolated temporary `GIT_INDEX_FILE` from `origin/main` without touching the working tree!).
  - Update `_fetch_web_refs()` regex to accept both `b[0-9]{2,}` and `w[0-9]{2,}`, and update `_publish_packets()` / `publish_web()` / `_web_results()` to target `record["segments"]` (`w01..wN`) for nested Hybrid runs while remaining backward-compatible with legacy flat `record["batches"]`.

---

### Component 4: Strictly 1 Single Unified HTML Dashboard + Live Loopback Server + Windows Auto-Open

#### [MODIFY] [story_dashboard.py](file:///d:/Misora-Editor/core/story_dashboard.py)
- Fix `open_dashboard(path, enabled=True, *, url=None)`:
  - Loopback `url`: `webbrowser.open(url)` → Windows `os.startfile(url)` fallback.
  - Local HTML `path` on Windows: `os.startfile(str(path))` → `webbrowser.open(path.as_uri())` fallback.
  - **Never fail silently**: prints `Warning: Could not open dashboard in browser (<reason>). Open manually: <target>` on failure and returns `False`.
- **Single Unified HTML Renderer (`render_unified(views, *, active_run=None, live_config=None)` + `render()` / `render_multi()` wrappers):**
  - Renders **ONE** unified, Mimi-grade interactive HTML app:
    - Multi-family / multi-run switcher tabs (**ADV Story**, **LipSyncOthers**, **Movie Subtitle**) + aggregate summary.
    - Live Health bar (`Check Batch Health` button + `Auto-Refresh 15s` toggle when served via `127.0.0.1`; graceful offline indicator on `file://`).
    - Badges: Mode, Glossary v4, DB status, **`ADV Auto Word Wrap: ON/OFF`**, **`ADV Auto Insert Box (PA-04): ON/OFF`**.
    - Filter bar (`All`, `Remaining`, `Translating`, `Action Needed`, `Done`) + Search (`b01`, `w12`, episode ID, title) + `Expand All / Collapse All Segments` button (auto-collapsed when `batches.length > 6`).
    - **Mimi-Style Nested Hybrid Cards:**
      - Parent `b01..bM` cards: status pill, episode range, token estimate, `Copy Full Batch Agent Prompt (bXX)`, `Copy Folder`, `Mark dispatched`, `<details> Nested Web AI Segments (K)`.
      - Inside `<details>` — child `w01..wN` cards: status pill, `Active in bXX Agent` / `Overlap` badges, **all 3 separate lane buttons** (`Copy Local Agent Prompt (Segment wXX)`, `Copy Web AI ZIP Prompt`, `Copy Web AI GitHub MCP Prompt` or disabled hint), ZIP path, collapsible `View prompts`.
    - Paginated Episodes table (50 rows/page) so 6,904 episodes render in `<20ms`.
    - Strict CSP nonce (`default-src 'none'`; `connect-src 'self'` only on loopback HTTP), `textContent`-only DOM, safe `<`/`>` JSON escaping.
- **Add `StoryDashboardServer` (pure stdlib `ThreadingHTTPServer` on `127.0.0.1:0`):**
  - Read-only `GET /` (renders live unified HTML in memory) and `GET /api/health` (JSON snapshot across all active runs), enforcing peer IP `127.0.0.1`, `Host`, `Sec-Fetch-Site: same-origin`, and `X-Misora-Token` (`secrets.compare_digest`). All non-GET methods return `405`.

---

### Component 5: PA-04 Auto Insert Continuation Box (`>3` Lines) + Bidirectional GUI ↔ CLI Settings

#### [MODIFY] [story_apply.py](file:///d:/Misora-Editor/core/story_apply.py)
- Add `apply_auto_insert_boxes(doc, modified_box_indices, *, max_lines: int = 3) -> int`:
  - Uses `core/word_wrap.py::split_wrapped_lines_into_boxes(text, max_lines=3)` (with NGUI tag carry-over) and `core/continuation_box.py::scan_continuation_hazards()` + `insert_continuation_box()`.
  - Processes overflowing single-segment modified ADV dialogue/narration boxes in **strict reverse `box_idx` order** (`sorted(..., reverse=True)`).
  - Skips Box 0, multi-segment boxes, and hazard-adjacent boxes (`choice#91`, `choice_jump#92`, `flag_jump#122`, `movie#14`, `window_visible#80`, `end#125`) without corrupting `doc`; rolls back individual box on any unexpected `PA-04` guard error.
- Update `rebuild(..., *, sid=None, auto_insert_box=False, return_continuation_doc=False)`:
  - Computes `expected_layout = [(b.kind, len(b.segs)) for b in doc.boxes]` after `apply_auto_insert_boxes()` and enforces exact match in the `DEF-01` reopen check (`asset_path_id`, `asset_name`, `raw_script_bytes == binary`, `check.doc.to_binary() == binary`, and `expected_layout`).
- Update `install(..., auto_insert_box=False, registry_path=None)`:
  - Only passes `auto_insert_box=True, return_continuation_doc=True` to `rebuild()` when `auto_insert_box` is truthy (preserving compatibility with existing test mocks!).
  - When continuation boxes were inserted, saves exact final SHA-256 descriptors into `misora_artificial_boxes.json` via `continuation_box.save_artificial_box_registry_entry(...)`.

#### [MODIFY] [paths_tab.py](file:///d:/Misora-Editor/ui/dialogs/options_tabs/paths_tab.py), [options_modal.py](file:///d:/Misora-Editor/ui/dialogs/options_modal.py), [lifecycle_prefs_kernel.py](file:///d:/Misora-Editor/ui/kernels/lifecycle_prefs_kernel.py)
*(Preserving `CATEGORIES` at the exact 5 tabs so zero existing Tk/headless tests break!)*
- Add a clean, themed **`AUTO STORY & BATCH FORMATTING (SYNCED WITH STORY.BAT)`** section inside scrollable **`Options -> Paths & Folders`** (`paths_tab.py`, right below `CDN FOLDER (STORY ASSETS)`):
  - Checkboxes:
    - `ADV Auto Word Wrap (54d)` (`story_workflow.word_wrap`)
    - `ADV Auto Insert Continuation Box (PA-04, >3 lines)` (`story_workflow.auto_insert_box` — also synced with `app._ww_auto_insert_boxes` so Desktop `AutoWordWrapDialog` stays aligned!)
  - Numeric inputs (validated on apply/save):
    - `Parallel CPU Workers (0 = Auto)` (`story_workflow.workers`)
    - `Hybrid Agent Batch Tokens (bXX)` (`story_workflow.hybrid_agent_tokens`, default `400000`)
    - `Hybrid Web/ZIP Segment Tokens (wXX)` (`story_workflow.hybrid_batch_tokens`, default `45000`)
  - Path/Repo pickers (Browse / Clear):
    - `Kyouka Folder` (`story_workflow.kyouka_root`)
    - `Story Work Folder` (`story_workflow.work_dir`)
    - `GitHub MCP Board Repo (owner/repo)` (`story_workflow.web_repo`)
    - `Optional Local Web Checkout` (`story_workflow.web_repo_dir`)
- Wire persistence through `app._save_user_prefs(story_workflow_updates=...)` and `story_config.normalize_workflow_config()` so **Desktop GUI and `story.bat` CLI always read and write the exact same `misora_config.json["story_workflow"]`!**

---

### Component 6: Workflow & Launcher Integration (`story_workflow.py`, `story_launcher.py`)

#### [MODIFY] [story_workflow.py](file:///d:/Misora-Editor/core/story_workflow.py)
- Add `auto_insert_box: bool = False` keyword-only arg to `Library.__init__`.
- Add CLI flags `--auto-insert-box` / `--no-auto-insert-box`, `--hybrid-agent-tokens`, and `--workers` (wiring into `config` action and `_resolve()`).
- **Fast `Library.scan()`:** verified directory `os.scandir()` cache eliminating 27,000+ redundant `checked()` ancestor walks + cached episode status summaries to prevent double scanning in `_show_runs()`.
- **Multi-CPU `Library.inspect()` (LipSync):** uses `story_parallel.parallel_process_map` (16 cores, `DEFAULT_LIPSYNC_INSPECT_TIMEOUT`).
- **Multi-CPU Single-Pass `Library.dispatch()`:** freezes `resolution` once, extracts episodes across 16 CPU cores (`ProcessPoolExecutor` for `>= 8` unmocked episodes, `ThreadPoolExecutor` fallback), builds `arc_overview` in memory, and writes each `.packet` **ONCE**.
- **Multi-CPU `Library._apply_prepared()`:** runs reply decode/review + `story_apply.rebuild` (with `word_wrap` + `auto_insert_box`) across 16 CPU cores into per-episode scratch files, commits receipts/atomic publish/`misora_artificial_boxes.json` sequentially on main thread, and calls `story_dispatch.sync_collected_episodes(self, run)`.

#### [MODIFY] [story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py)
- **Parallel startup:** `_probe_workspace()` (8 concurrent probes) + `_scan_libraries()` (3 concurrent family scans).
- **Strictly 1 Unified HTML (`dashboards/latest_dashboard.html`) + Live Server:**
  - Start `dashboard.StoryDashboardServer` in `_launcher()` (`finally: server.stop()`).
  - `handoff()` writes **ONLY** `dashboards/latest_dashboard.html` (never creates `dashboards/<run_id>/story_dashboard.html`!).
  - Multi-type `_start()` suppresses noisy per-run `Dashboard: ...` lines and opens ONLY the single unified dashboard (`server.url` or `dashboards/latest_dashboard.html`).
  - Add single-column **`D  Open Dashboard (HTML)`** in Main Menu whenever active runs exist (`d`/`D` opens live URL or `latest_dashboard.html` in 1 keypress).
- **Expose Auto Word Wrap, PA-04 Auto Insert Box, Workers & GitHub Board:**
  - Main Menu status block shows `ADV Auto Word Wrap: ON/OFF  |  ADV Auto Insert Box (PA-04): ON/OFF  |  CPU Workers: Auto (16)`.
  - `5 Settings / Paths` exposes toggles for `word_wrap`, `auto_insert_box`, `workers`, `hybrid_agent_tokens` / `hybrid_batch_tokens`, `web_repo` (`owner/repo`), `kyouka_root`, etc.
  - `1 Start / Resume` shows a pre-dispatch ADV quick-toggle prompt (`Enter=keep, W=toggle Wrap, B=toggle Auto Insert Box`) whenever ADV episodes are queued.

---

### Component 7: Focused Headless Tests & Symbol Index

#### [MODIFY] [test_story_cli_resilience_and_ui.py](file:///d:/Misora-Editor/tests/test_story_cli_resilience_and_ui.py)
1. `open_dashboard()` Windows path (`os.startfile` -> `webbrowser.open` fallback -> loud warning on failure).
2. Strictly 1 single unified HTML output (`dashboards/latest_dashboard.html`, **0** per-run `dashboards/<run>/story_dashboard.html` files), multi-family tabs, Mimi-style nested `b01 -> w01, w02` cards with all 3 lane buttons (`Agent Segment`, `ZIP`, `GitHub MCP`), auto-collapse, `ADV Wrap` & `PA-04 Auto Insert Box` badges, and suppression of noisy per-run `Dashboard:` lines.
3. Main Menu `D  Open Dashboard (HTML)` shortcut + `StoryDashboardServer` loopback security (`127.0.0.1`, `401`/`403`/`405`/`200`).
4. `story_parallel` multi-CPU `ProcessPoolExecutor` & `ThreadPoolExecutor` ordering, timeout handling, and thread-safe `story_bundle.load_story_bytes`.
5. Bidirectional GUI ↔ CLI config persistence (`story_workflow` round-trip via `normalize_workflow_config` / `save_workflow_config` + `paths_tab` widget binding check).

#### [MODIFY] [test_story_workflow_headless_contract.py](file:///d:/Misora-Editor/tests/test_story_workflow_headless_contract.py)
1. Update line 960 assertion from per-run `dashboards/<run>/story_dashboard.html` to single `dashboards/latest_dashboard.html`.
2. Mimi-style `partition_nested_hybrid`, single Agent folder per `bXX`, per-segment ZIPs `wXX.zip`, `worker.py batch --segment wXX` / `step _out_wXX.txt --segment wXX`, and `.collected_episodes.json` convergence.
3. `@GitHub MCP Server` prompt contract (contains `@GitHub MCP Server`, single `push_files` to `main`, zero branch/PR blocker) + mocked Direct GitHub REST API sharded publish & collect + dirty-worktree local `web_repo_dir` tolerance.
4. Pipelined streaming `sync_cdn()` overlapping chunk downloads with background parallel MD5 verification + LipSync/parse cache writes.
5. `auto_insert_box` config persistence + CLI `--auto-insert-box` / `--no-auto-insert-box` + `story_apply` splitting a >3-line ADV box (with NGUI tags) in reverse order into a valid `PA-04` continuation box surviving binary round-trip, `DEF-01` reopen check, hazard skipping, and `misora_artificial_boxes.json` registry round-trip.

#### [MODIFY] [MISORA_SYMBOL_INDEX.md](file:///d:/Misora-Editor/docs/architecture/MISORA_SYMBOL_INDEX.md)
Regenerated automatically via `tools/generate_symbol_index.py` + verified with `--check`.

---

## Verification Plan

### Automated Tests
Run in `D:\Misora-Editor` with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning`:

1. **Primary Story Suites:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_story_cli_resilience_and_ui
   ```
2. **Related PA-04, Word Wrap, Options Modal & Bundle Integrity Suites:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_pa04_continuation_box tests.test_word_wrap tests.test_pa02b_headless_contract tests.test_v162_bundle_tools_headless_contract
   ```
3. **Fresh-Process Rule 22 Check (`import core` loads neither `tkinter` nor `UnityPy`):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "import sys, core, core.story_parallel, core.story_dashboard, core.story_apply, core.story_web; assert 'tkinter' not in sys.modules and 'UnityPy' not in sys.modules, 'Rule 22 violation'; print('RULE 22 PASS')"
   ```
4. **AST Zero `core.*` Import Check on `core/story_worker.py`:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "import ast, pathlib; tree = ast.parse(pathlib.Path('core/story_worker.py').read_text(encoding='utf-8')); bad = [ast.dump(n) for n in ast.walk(tree) if (isinstance(n, ast.Import) and any(a.name.startswith('core') for a in n.names)) or (isinstance(n, ast.ImportFrom) and ((n.module or '').startswith('core') or n.level > 0))]; assert not bad, bad; print('WORKER ZERO CORE PASS')"
   ```
5. **Bytecode Hygiene (`0` new `.pyc`) & Symbol Index Parity:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
   ```

### Manual Verification (Windows 24-Thread PC)
1. Open Misora Desktop GUI → `Options -> Paths & Folders` → toggle `ADV Auto Word Wrap (54d)`, `ADV Auto Insert Box (PA-04)`, set `Parallel CPU Workers` & `GitHub Board Repo (owner/repo)` → launch `story.bat` and verify all values immediately appear identically in Main Menu & `5 Settings`.
2. Run `10 Sync CDN via Kyouka (S)` on a batch → verify chunked streaming download overlaps with multi-CPU background verification/parsing (Task Manager shows multi-core CPU activity during sync rather than waiting until download completes).
3. Dispatch a Hybrid run across `ADV + LipSync + Movie` → verify:
   - **ONLY 1 HTML file** exists (`story_work/dashboards/latest_dashboard.html`), no new per-run HTML folders.
   - Browser opens immediately to `http://127.0.0.1:<port>/` with family tabs, large `b01..bM` Agent Batch cards, collapsible `<details> Nested Web AI Segments (w01..wN)`, and all 3 lane buttons including `@GitHub MCP Server` prompt with single `push_files` to `main`.
   - Pressing `D` in Main Menu re-opens the unified dashboard in 1 keypress.
4. Apply an ADV episode with a >3-line dialogue box when `ADV Auto Word Wrap: ON` and `ADV Auto Insert Box (PA-04): ON` → open the installed `.unity3d` in Misora Desktop GUI and run `7 Check Installed Integrity` to verify the PA-04 continuation box is recognized and clean.
