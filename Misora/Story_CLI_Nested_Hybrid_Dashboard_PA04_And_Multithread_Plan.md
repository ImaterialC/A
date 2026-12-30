# Implementation Plan — Misora Auto Story: Mimi-Style Nested Hybrid, Unified Dashboard, PA-04 Auto Insert Box & Multi-Threaded Engine

## Goal Description

Fix four major UX, architectural, and performance gaps in **Misora Auto Story** directly in `D:\Misora-Editor` on `main` (without creating a separate worktree):

1. **Align Hybrid Dispatch to Mimi's Proven Nested 2-Tier Hybrid Architecture (`D:\Leave-it-to-Mimi`):**
   - Today, Misora slices Hybrid runs flat at 1 tier using `DEFAULT_HYBRID_BATCH_TOKENS = 45000` (`core/story_dispatch.py:513`), causing 6,904 ADV episodes to explode into **781 tiny Agent folders + 781 tiny ZIPs**.
   - Worse, `core/story_dashboard.py:310-312` (`_MULTI_PAGE`) dumps all 781 batches as flat `Copy b01 Prompt .. Copy b781 Prompt` buttons and evaluates `b.agent_prompt || b.zip_prompt || b.web_prompt`, **hiding ZIP and Web prompts completely**.
   - **Target (matching Mimi `capacity.py` / `agent_job.py` / `protocol.py` / `dashboard.py`):**
     - **Parent Tier (`b01..bM`, LARGE Agent Batches):** Cohesive arc-preserving batches sized for long autonomous Local Agent (Codex PC) runs (`DEFAULT_HYBRID_AGENT_TOKENS = 400_000`, configurable `25_000..2_000_000`). **One single Agent folder per `bXX`** (`exchange/<run>/b01/`).
     - **Child Tier (`w01..wN`, SMALL Nested Web/ZIP Segments):** Each `bXX` is subdivided into globally unique segments `w01..wN` sized for Web AI / ZIP / GitHub limits (`hybrid_batch_tokens`, default `45_000`, or `zip_batch_tokens` / `web_batch_tokens`). Each `wXX` gets its own small ZIP (`zips/<run>/w01.zip`) and Web branch (`misora/<run>/w01`).
     - **Worker `--segment wXX` + `.collected_episodes.json` Convergence:** `core/story_worker.py` (remaining 100% pure stdlib, zero `core.*` imports) adds `--segment wXX` (using `_out_wXX.txt`) and reads `.collected_episodes.json` written by host `collect`/`apply` so Local Agent automatically skips episodes already completed by ZIP/Web.

2. **Single Unified Mimi-Style HTML Dashboard + Read-Only Live Health Server + Reliable Windows Auto-Open:**
   - Replace the broken `_MULTI_PAGE` button wall with **ONE unified HTML dashboard** (`dashboards/latest_dashboard.html`) supporting:
     - Multi-family tabs (**ADV Story**, **LipSyncOthers**, **Movie Subtitle**, plus multi-run view) with aggregate KPIs, progress bar, `ADV Auto Word Wrap: ON/OFF`, and `ADV Auto Insert Box (PA-04): ON/OFF` badges.
     - Mimi-style **Nested Hybrid UI**: parent `b01..bM` cards (`Copy Full Batch Agent Prompt (bXX)`, `Copy Folder`, `Mark dispatched`, status/progress) containing collapsible `<details> Nested Web AI Segments (K)` (auto-collapsed when `batches.length > 6` + `Expand All / Collapse All Segments` button) where every `wXX` exposes **all 3 lane buttons** (`Copy Local Agent Prompt (Segment wXX)`, `Copy Web AI ZIP Prompt`, `Copy Web AI Git Prompt`).
     - Status filters (`All / Remaining / Translating / Action Needed / Done`), live search (`b01`, `w12`, episode ID, title), and paginated Episodes table (50 rows/page so 6,904 episodes render instantaneously).
   - Add a lightweight **read-only loopback live health server** (`StoryDashboardServer`, pure stdlib `ThreadingHTTPServer` on `127.0.0.1:0` with `X-Misora-Token` + `Sec-Fetch-Site: same-origin`, mirroring Mimi's `DashboardHealthServer`) while `story.bat` is open, powering `Check Batch Health` + auto-refresh without spawning extra tabs, while keeping `dashboards/latest_dashboard.html` fully usable offline.
   - Fix `open_dashboard()` on Windows to prefer `os.startfile(str(path))` for local HTML files (and `webbrowser.open(url)` for loopback HTTP) with explicit fallback and a **visible warning** (never failing silently).
   - Suppress noisy per-run `Dashboard: ...` stdout lines during multi-type dispatch (still writing per-run HTML silently for compatibility) and add 1-keypress **`D  Open Dashboard (HTML)`** in the Main Menu whenever active runs exist.

3. **Expose Auto Word Wrap & Integrate PA-04 Auto Insert Continuation Box (`>3` Lines Budget):**
   - Persist `story_workflow.auto_insert_box` (default `False`, CLI `--auto-insert-box` / `--no-auto-insert-box`) alongside `word_wrap`.
   - Display both `ADV Auto Word Wrap: ON/OFF` and `ADV Auto Insert Box (PA-04): ON/OFF` in the Main Menu status block, `5 Settings / Paths`, and a quick summary/toggle step inside `1 Start / Resume` before dispatching ADV runs.
   - Wire `auto_insert_box` into `core/story_apply.py` using existing `core/word_wrap.py::split_wrapped_lines_into_boxes(text, max_lines=3)` and `core/continuation_box.py::insert_continuation_box()` + `scan_continuation_hazards()`:
     - Process overflowing modified ADV dialogue/narration boxes in **strict reverse `box_idx` order** so earlier indices remain valid.
     - Skip Box 0, multi-segment boxes, and boxes with `PA-04` control-flow hazards or guard rejections safely without corrupting the document.
     - Verify exact post-insert box layout & binary bytes via `DEF-01` reopen check in `rebuild()`.
     - Register inserted continuation boxes in `misora_artificial_boxes.json` on atomic install so Misora Desktop GUI and Tool 1 (`Check Installed Integrity`) / Tool 2 (`Inspect Installed Translations`) recognize them cleanly.

4. **Multi-Threaded & Multi-Core Loading, Parsing, Dispatch & Apply (`core/story_parallel.py`):**
   - Eliminate six proven serial bottlenecks causing slow Misora startup and 6,904-episode parsing:
     1. **Thread-safety fix in `core/story_bundle.py:124`**: guard global `redirect_stdout` so concurrent worker threads never race on `sys.stdout`.
     2. **Glossary v4 & Packet hot-loop elimination (`core/glossary_v4/worker.py`, `core/story_packet.py`)**: cache read-only derived tables (`_people`, `_voices`, `_addresses`) alongside `_cached_engine`, eliminate **6,904 redundant `deepcopy(resolution)`** calls per dispatch, and cache `(homonyms, _nameplates)` per `(glossary.digest, adapter)`.
     3. **Verified directory `os.scandir()` caching (`core/story_workflow.py`, `core/story_launcher.py`)**: replace ~27,000+ repeated per-episode ancestor reparse walks (`checked()`) during `scan()` and `_show_runs()` with parent-verified directory listings + eliminate duplicate `episodes()` rescanning in `_show_runs()`.
     4. **Single-pass `.packet` write (`core/story_workflow.py::dispatch`)**: stop reading and rewriting every `.packet` file twice on disk (eliminates 6,904 redundant disk round-trips).
     5. **Bounded `ThreadPoolExecutor` (`core/story_parallel.py`)**: parallelize `_probe_workspace` (8 probes), `_scan_libraries` (3 families), `story_dispatch.send` (packet reading/token estimation + parallel ZIP archive compression), and small/mocked extraction/apply batches with per-item timeouts and Ctrl+C-safe shutdown.
     6. **Bounded `ProcessPoolExecutor` with automatic `ThreadPoolExecutor` fallback**: for large unmocked CPU+UnityPy workloads (`>= 24` episodes in `Library.dispatch()`, `Library.inspect()` LipSync, and `Library._apply_prepared()` bundle rebuild staging), fan out across real CPU cores (`min(os.cpu_count() or 4, 8)`) with one-time worker initialization (zero GIL bottleneck!), while keeping receipt writes, atomic publishes, and `misora_artificial_boxes.json` updates serialized on the main thread.

```mermaid
flowchart TD
    subgraph Hybrid["Mimi-Style Nested 2-Tier Hybrid"]
        Run["Run (e.g. 6,904 ADV episodes)"] --> P["Parent Agent Batches b01..bM<br/>(DEFAULT_HYBRID_AGENT_TOKENS = 400k)"]
        P --> Folder["1 Agent Folder: exchange/run/b01/<br/>worker.py + AGENTS.md + ASSIGNMENT.json"]
        P --> Segs["Nested Web/ZIP Segments w01..wN<br/>(hybrid_batch_tokens = 45k)"]
        Segs --> Zip["Small ZIP: zips/run/w01.zip"]
        Segs --> Web["Web Branch: misora/run/w01"]
        Segs --> AgSeg["Agent Segment: worker.py batch --segment w01"]
        Zip & Web --> Conv["Host collect/apply writes<br/>.collected_episodes.json into b01/"]
        Conv --> Folder
    end

    subgraph Parallel["Multi-Threaded / Multi-Core Engine"]
        Probe["Startup Preflight<br/>ThreadPool(8)"] --> Scan["3-Family Scan + scandir Cache<br/>ThreadPool(3)"]
        Scan --> Extract["Packet Extract + Glossary Cache<br/>ProcessPool / ThreadPool"]
        Extract --> Pack["ZIP & Batch Write<br/>ThreadPool"]
        Pack --> Apply["Bundle Rebuild + Wrap + PA-04<br/>ProcessPool / ThreadPool -> Main-Thread Atomic Publish"]
    end

    subgraph Dash["Unified Dashboard"]
        Live["Read-Only Loopback Server<br/>http://127.0.0.1:port/"] -. "/api/health (X-Misora-Token)" .-> UI["1 Unified HTML UI<br/>Tabs + bXX -> details wYY + 3-Lane Prompts"]
        Offline["dashboards/latest_dashboard.html<br/>(Offline CSP Snapshot)"] --> UI
    end
```

---

## User Review Required

> [!IMPORTANT]
> **1. Git Commit Policy Conflict (`D:\Misora-Editor`):**
> Your initial prompt's `Deliver:` section requests committing directly on `main` in `D:\Misora-Editor` (`feat(story): ...`), while the workspace rule [misora-reference-delivery.md](file:///d:/Misora-Editor/.agents/rules/misora-reference-delivery.md) keeps `D:\Misora-Editor` uncommitted and only commits reports to `D:\Reference\Misora-Reference`.
> **Default plan:** Upon approval, I will implement and verify all changes in `D:\Misora-Editor`, commit directly on `main` as explicitly requested in your prompt (leaving pre-existing unstaged `AGENTS.md` untouched), and publish the walkthrough report to `D:\Reference\Misora-Reference` + `ImaterialC/A`. Please tell me if you prefer `D:\Misora-Editor` left uncommitted instead.

> [!IMPORTANT]
> **2. Nested Hybrid Default Token Budgets:**
> - **Parent Agent Batch (`hybrid_agent_tokens`):** default **`400_000`** tokens (configurable `25_000..2_000_000`, CLI `--hybrid-agent-tokens`).
> - **Nested Web/ZIP Segment (`hybrid_batch_tokens`):** keeps existing default **`45_000`** tokens (`4_000..500_000`, CLI `--hybrid-batch-tokens` / `--batch-tokens`) so existing configs and tests remain 100% compatible.
> - Legacy flat Hybrid runs already in `story_work/.local/` (without `"segments"`) remain fully collectible and render cleanly without migration.

> [!NOTE]
> **3. PA-04 Auto Insert Box Safety & Registry Policy:**
> - Budget is strictly **3 lines** (`max_lines=3`) via `core/word_wrap.py::split_wrapped_lines_into_boxes`.
> - Boxes adjacent to ADV control-flow hazards (`scan_continuation_hazards()` non-empty: `choice#91`, `choice_jump#92`, `flag_jump#122`, `movie#14`, `window_visible#80`, `end#125`), multi-segment boxes, and Box 0 are **safely skipped** (fail-closed, never corrupting the script).
> - Successfully inserted continuation boxes are automatically registered in `misora_artificial_boxes.json` (keyed by exact final bundle SHA-256) so Misora Desktop GUI and Tool 1/2 recognize them as valid PA-04 artificial boxes.

---

## Proposed Changes

### Component 1: Multi-Threaded / Multi-Core Execution & Thread-Safety Foundation

#### [NEW] [story_parallel.py](file:///d:/Misora-Editor/core/story_parallel.py)
Pure-stdlib parallel execution utility (Rule 22 compliant: zero `tkinter` or `UnityPy` imports at module scope):
- `default_workers(*, cap: int = 8) -> int`: respects optional `MISORA_STORY_WORKERS` env var (`1..32`), defaults to `min(cap, max(2, os.cpu_count() or 4))`.
- `parallel_map(items, fn, *, max_workers=None, per_item_timeout=None, on_progress=None, cancel_event=None, timeout_factory=None) -> list`:
  - Preserves exact input order (`results[idx]`).
  - Uses bounded `ThreadPoolExecutor` with `wait(..., timeout=0.05, return_when=FIRST_COMPLETED)` watchdog loop (mirroring `installed_bundles.py::parallel()`), handling `KeyboardInterrupt` cleanly via `pool.shutdown(wait=not aborted, cancel_futures=True)`.
- `parallel_process_map(items, worker_fn, *, initializer=None, initargs=(), max_workers=None, process_threshold=24, allow_processes=True, fallback_fn=None, on_progress=None) -> list`:
  - Uses `ProcessPoolExecutor(max_workers=..., initializer=..., initargs=...)` when `allow_processes and len(items) >= process_threshold and workers > 1` so heavy pure-Python + UnityPy parsing bypasses the GIL across real CPU cores.
  - Automatically falls back to `parallel_map(items, fallback_fn, ...)` when `< process_threshold`, when `allow_processes=False` (e.g. unit-test monkey-patches detected), or if process spawning fails.
- Top-level picklable worker helpers for `ProcessPoolExecutor`:
  - `_init_extract_worker(glossary_path_str, resolution, family_name, evidence)` + `_extract_episode_worker(args)`
  - `_init_lipsync_worker()` + `_inspect_lipsync_worker(path_str)`
  - `_rebuild_episode_worker(args)` (runs `story_apply.rebuild` into isolated scratch file)

#### [MODIFY] [story_bundle.py](file:///d:/Misora-Editor/core/story_bundle.py)
- Fix thread-unsafe `with redirect_stdout(io.StringIO())` at line 124 inside `load_story_bytes()`:
  - Only redirect `sys.stdout` when `threading.current_thread() is threading.main_thread()` (avoiding concurrent mutation of global `sys.stdout` across worker threads).
- Ensure `bundle_io.get_unitypy()` is safely initialized once before spawning threads (guarded by a module lock).

#### [MODIFY] [worker.py](file:///d:/Misora-Editor/core/glossary_v4/worker.py)
- Cache read-only derived glossary tables `(engine, people, voices, addresses)` in `_cached_engine_bundle(root, adapter)` protected by `_ENGINE_CACHE_LOCK` instead of recomputing `_people`, `_voices`, and O(characters × nicknames) `_addresses` on every episode (`Assignment.__init__`).
- Add optional keyword-only `copy_snapshot: bool = True` to `Assignment.__init__` so `story_packet.build(..., copy_snapshot=False)` skips 6,904 redundant `deepcopy(resolution)` calls when `Library.dispatch()` already froze an immutable snapshot once.

#### [MODIFY] [story_packet.py](file:///d:/Misora-Editor/core/story_packet.py)
- Add thread-safe LRU cache `_cached_adv_tables(glossary, adapter)` caching `(homonyms, nameplates)` per `(glossary.digest, adapter)` so `build()` no longer rebuilds `_homonym_npc_labels` and `_nameplates` 6,904 times.
- Pass `copy_snapshot=False` into `Assignment(glossary, resolution, copy_snapshot=False)` when `build()` runs with a host-frozen resolution snapshot (preserving exact behavior for external callers).

---

### Component 2: Mimi-Style Nested 2-Tier Hybrid Dispatch & Worker Convergence

#### [MODIFY] [story_config.py](file:///d:/Misora-Editor/core/story_config.py)
- Add constants and validation:
  - `DEFAULT_HYBRID_AGENT_TOKENS = 400000`, `MIN_AGENT_BATCH_TOKENS = 25000`, `MAX_AGENT_BATCH_TOKENS = 2000000`.
  - `validate_agent_batch_tokens(value, *, field="hybrid_agent_tokens") -> int`.
  - Add `hybrid_agent_tokens: int = DEFAULT_HYBRID_AGENT_TOKENS` to `WorkflowPaths`.
- Add persistent boolean `auto_insert_box` (default `False`):
  - `normalize_workflow_config()`: `out["auto_insert_box"] = raw.get("auto_insert_box") is True`, validate `hybrid_agent_tokens` if present.
  - `save_workflow_config()`: accept `"auto_insert_box"` alongside `("word_wrap", "no_db")` and `"hybrid_agent_tokens"`.

#### [MODIFY] [story_worker.py](file:///d:/Misora-Editor/core/story_worker.py)
*(Strictly zero `core.*` imports — pure stdlib only!)*
- Add `COLLECTED_EPISODES_FILE = ".collected_episodes.json"` reader (`_read_collected_ids(root, valid_ids)`):
  - Validates strict JSON schema `{"version": 1, "collected_ids": [...]}` with fail-closed checks (unknown IDs / duplicates / invalid types raise `ValueError`).
  - Automatically skips collected episode IDs in `run_worker()` so Local Agent never re-translates episodes already completed via ZIP or Web!
- Add `--segment <wXX>` support (matching Mimi's `protocol.py`):
  - Validate segment ID (`re.fullmatch(r"w[0-9]{2,}", seg)`) and resolve `job["segments"][seg]` (fail-closed if missing/unknown).
  - Support `py -3.12 -B worker.py batch [--segment wXX] [--full]` and `py -3.12 -B worker.py step <reply_file> [--segment wXX] [--full]`, accepting `_out.txt`, `_out.json`, `-`, plus segment-scoped `_out_<wXX>.txt` and `_out_<wXX>.json`.
  - Keep `.seen_<key>.json` / `.seen_<key>_<wXX>.json` isolated per segment so parallel segment workers inside the same batch folder never stomp each other's seen-context state.
  - Add optional `collected` count to stderr summary (`saved=.. held=.. isolated=.. collected=.. rem=..`).

#### [MODIFY] [story_dispatch.py](file:///d:/Misora-Editor/core/story_dispatch.py)
- Add `partition_nested_hybrid(ids, family, token_map, *, agent_tokens, segment_tokens, batch_size=None) -> list[dict]`:
  - Mirrors `D:\Leave-it-to-Mimi\src\mimi\ops\capacity.py::partition_nested_hybrid()`:
    - Partitions arc-cohesive episodes into parent Agent batches `b01..bM` using `agent_tokens` (or `batch_size` when explicitly specified).
    - Subdivides each `bXX` into globally unique child Web/ZIP segments `w01..wN` using `segment_tokens`.
    - Returns `[{"batch_id": "b01", "ids": [...], "est_tokens": ..., "oversized": ..., "segments": [{"segment_id": "w01", "batch_id": "b01", "segment_index": 1, "segment_total": K, "ids": [...], "est_tokens": ..., "oversized": ...}, ...]}, ...]`.
- Update `_job_files()` to accept optional `segments: dict[str, list[str]] | None = None`, embedding `"segments"` into parent `bXX/ASSIGNMENT.json` and updating `render_agents_md()` to document optional `--segment wXX` usage (`_out_wXX.txt`) just like Mimi's `agent_job.agents_md()`.
- Update `_batch_prompts()` to emit:
  - Parent full-batch Agent prompt (`bXX`, `codex --cd "<folder>"`)
  - Segment-scoped Local Agent prompt (`--segment wXX`, `_out_wXX.txt`)
  - Segment-scoped ZIP prompt (`wXX.zip`, return to `inbox/`)
  - Segment-scoped Web/Git prompt (`misora/<run>/wXX`)
- Update `send()` for `via == "hybrid"`:
  - Parallelize `.packet` loading, digest verification, and `estimate_episode_tokens()` via `story_parallel.parallel_map`.
  - Use `partition_nested_hybrid(...)` to create:
    - `record["batches"][bid]` (parent `b01..bM` with `ids`, `segments: [w01, ...]`, `folder`, `agent_hash`, `est_tokens`, `oversized`)
    - `record["segments"][wid]` (child `w01..wN` with `batch`, `ids`, `segment_index`, `segment_total`, `zip`, `zip_hash`, `est_tokens`, `oversized`, plus `web_*` when published)
    - `record["bindings"][sid]["batch"] = bid` and `record["bindings"][sid]["segment"] = wid`
  - Write parent Agent folders (`b01..bM`) and child segment ZIPs (`zips/<run>/w01.zip .. wN.zip`) **in parallel** via `story_parallel.parallel_map` (zlib compression releases GIL!).
- Update `_transport(record, binding)` and `_import_reply()` / `collect()` to recognize both nested `record["segments"][seg_id]` (for `zip_hash` and `web_*`) and legacy flat `record["batches"][bid]`.
- Add `sync_collected_episodes(lib, run)` helper (mirroring Mimi's `agent_job.sync_collected_packs()`): atomically writes `exchange/<run>/bXX/.collected_episodes.json` for installed/collected episodes so active Agent sessions skip completed Web/ZIP work automatically.

#### [MODIFY] [story_web.py](file:///d:/Misora-Editor/core/story_web.py)
- Update `_fetch_web_refs()` regex from `r"b[0-9]{2,}"` to `r"[bw][0-9]{2,}"` so both nested segment branches (`misora/<run>/w01`) and legacy batch branches (`misora/<run>/b01`) are fetched safely.
- Update `_publish_packets()`, `publish_web()`, and `_web_results()` to target `record["segments"]` (`w01..wN`) for nested Hybrid runs while remaining 100% backward-compatible with legacy flat `record["batches"]` (`b01..bM`) and single-batch Web runs.

---

### Component 3: Single Unified Mimi-Style Dashboard, Live Loopback Server & Windows Auto-Open

#### [MODIFY] [story_dashboard.py](file:///d:/Misora-Editor/core/story_dashboard.py)
- Fix `open_dashboard(path, enabled=True, *, url=None)`:
  - When `url` is provided (`http://127.0.0.1:...`): try `webbrowser.open(url)`, fallback to `os.startfile(url)` on Windows.
  - When opening a file path on Windows (`os.name == "nt"`): try `os.startfile(str(path))`, fallback to `webbrowser.open(path.as_uri())`.
  - Never fail silently: if all open attempts fail (or return `False`), print a clear warning (`Warning: Could not open dashboard in browser (<reason>). Open manually: <target>`) and return `False`.
- Replace the broken flat `_MULTI_PAGE` and enhance `render()` / `render_unified(views, *, live_config=None)` (keeping `render_multi(views)` as an alias/wrapper calling `render_unified` for full test compatibility!):
  - **Unified Multi-Family / Multi-Run Tabbed App**:
    - Top header with run/family tabs (`ADV Story`, `LipSyncOthers`, `Movie Subtitle`, or single run), live health banner + `Check Batch Health` button + `Auto-Refresh (15s)` toggle (active when served by loopback server; graceful offline indicator on `file://`).
    - Badges displaying Mode, Glossary v4, DB mode, **`ADV Wrap: ON/OFF`**, and **`ADV Auto Insert Box (PA-04): ON/OFF`**.
    - KPI metrics grid + overall progress bar.
    - Filter bar (`All`, `Remaining`, `Translating`, `Action Needed`, `Done`) + search box + `Expand All / Collapse All Segments` button (when `batches.length > 6`).
    - **Mimi-Style Nested Hybrid Rendering** when `batches` contain `segments`:
      - Parent Agent Batch cards (`b01..bM`): status pill, episode range, token estimate, `Copy Full Batch Agent Prompt (bXX)`, `Copy Folder`, `Mark dispatched`, collapsible `<details> Nested Web AI Segments (K)` (collapsed by default when `batches.length > 6`).
      - Child Segment cards (`w01..wN`) inside `<details>`: status pill, `Active in bXX Agent` / `Overlap` cues, episode range, token estimate, **all 3 lane buttons** (`Copy Local Agent Prompt (Segment wXX)`, `Copy Web AI ZIP Prompt`, `Copy Web AI Git Prompt` / disabled hint if Web unconfigured), ZIP path, and collapsible `View prompts`.
    - Paginated Episodes table (50 rows/page with Prev/Next + status filter + search) so 6,904 episodes never lag DOM rendering.
    - Strict CSP nonce (`default-src 'none'`; `connect-src 'self'` only on loopback HTTP), `textContent`-only DOM construction, safe `<`/`>` JSON escaping.
- Add `StoryDashboardServer` (pure stdlib `ThreadingHTTPServer`, mirroring Mimi's `DashboardHealthServer`):
  - Strictly bound to `127.0.0.1:0` (ephemeral port), daemon thread, read-only `GET /` and `GET /api/health` only (all other methods return `405`).
  - Validates peer IP (`127.0.0.1`), `Host` header, `Sec-Fetch-Site: same-origin`, and `X-Misora-Token` via `secrets.compare_digest`.
  - Clean `start() -> str` and `stop()` lifecycle managed by `_launcher()`.

---

### Component 4: Auto Word Wrap & PA-04 Auto Insert Continuation Box (`>3` Lines)

#### [MODIFY] [story_apply.py](file:///d:/Misora-Editor/core/story_apply.py)
- Add `apply_auto_insert_boxes(doc, modified_box_indices, *, max_lines: int = 3) -> int`:
  - Imports `split_wrapped_lines_into_boxes` from `.word_wrap` and `insert_continuation_box`, `scan_continuation_hazards` from `.continuation_box`.
  - Rebuilds `doc._rebuild_boxes()` after `inject()`.
  - Filters `modified_box_indices` to valid 0-based `box_idx >= 0` single-segment dialogue/narration boxes where:
    - `len(doc.boxes[box_idx].segs) == 1`
    - `scan_continuation_hazards(doc, box_idx)` is empty
    - Normalized text splits into `len(chunks) > 1` via `split_wrapped_lines_into_boxes(norm_text, max_lines=max_lines)`.
  - Iterates candidates in **strict reverse `box_idx` order** (`sorted(..., reverse=True)`):
    - Saves pre-box rollback copy of `(list(doc.records), set(doc.removed_records), orig_args)` so any unexpected `PA-04` guard error (`ValueError`, `IndexError`, `RuntimeError`) safely restores that box and skips it without corrupting `doc`.
    - Writes `chunks[0]` to the source segment (`args[1]` for `print`, `args[0]` for `tag`) using `doc.break_char`.
    - Chains `insert_continuation_box(doc, prev_idx)` for each overflow chunk `chunks[1:]`, writing each chunk using `doc.break_char`.
  - Returns total number of inserted continuation boxes.
- Update `inject(doc, addresses, restored, wrap)` to return the `set[int]` of 0-based `box_idx` values whose dialogue/narration text was modified (or compute them cleanly via a helper while keeping `inject()` fully backward-compatible for callers ignoring its return value).
- Update `rebuild(source, scratch, binding, addresses, restored, wrap, *, sid=None, auto_insert_box=False, return_continuation_doc=False)`:
  - When `family is ADV and auto_insert_box`: calls `apply_auto_insert_boxes(doc, modified_boxes, max_lines=3)` and computes `expected_layout = [(b.kind, len(b.segs)) for b in doc.boxes]` (equals original `layout` when 0 boxes inserted).
  - Runs the existing `DEF-01` reopen check verifying `asset_path_id`, `asset_name`, `raw_script_bytes == binary`, `check.doc.to_binary() == binary`, and `[(b.kind, len(b.segs)) for b in check.doc.boxes] == expected_layout`.
  - Returns `continuation_doc` (only when `return_continuation_doc=True` and `inserted > 0`) so `install()` can register exact SHA-256 descriptors without breaking existing `rebuild()` callers/mocks!
- Update `install(..., auto_insert_box=False, registry_path=None)`:
  - Only forwards `auto_insert_box=True, return_continuation_doc=True` to `rebuild()` when `auto_insert_box` is truthy (preserving 100% compatibility with existing test mocks `def fake_rebuild(..., *, sid=None)`!).
  - When `continuation_doc is not None`, persists exact final bundle SHA-256 descriptors via `continuation_box.save_artificial_box_registry_entry(reg_path, final_sha, continuation_doc, source_path=str(dest), is_bundle=True)` right before/upon publish (defaulting `reg_path` to `_REPO_ROOT / "misora_artificial_boxes.json"`).

---

### Component 5: Workflow, Launcher, CLI Flags & Multi-Threaded Hot Paths

#### [MODIFY] [story_workflow.py](file:///d:/Misora-Editor/core/story_workflow.py)
- Add `auto_insert_box: bool = False` keyword-only argument to `Library.__init__` (stored as `self.auto_insert_box = bool(auto_insert_box)`).
- Add CLI flags `--auto-insert-box` / `--no-auto-insert-box` (`dest="auto_insert_box"`, default `None`) and `--hybrid-agent-tokens` (`type=int`), wiring them through `config` action and `_resolve()`.
- **Optimize `Library.scan()` (eliminating 27,000+ redundant `checked()` calls):**
  - Build a per-scan verified directory index `_dir_files(directory)` (verifying parent once via `checked()`, scanning once via `os.scandir()` with leaf reparse check) for `self.sources`, `self.state / run_id`, and each `exchange/<run>/<bid>/results/` + `jobs/<run>/returns/<hash>/`.
  - Cache computed per-run episode status summaries on `self._scan_episodes_cache` so `_show_runs()` does not re-scan 6,904 files a second time!
- **Parallelize `Library.inspect()` (LipSync):**
  - Run uncached `inspect_lipsync_bundle()` calls through `story_parallel.parallel_process_map` (with automatic `ThreadPoolExecutor` fallback when mocked or `< 24` items) and per-item timeout `DEFAULT_LIPSYNC_INSPECT_TIMEOUT`.
- **Parallelize & Single-Pass `Library.dispatch()`:**
  - Freeze `resolution` once before dispatching.
  - Extract all pending episodes concurrently via `story_parallel.parallel_process_map` (using `ProcessPoolExecutor` for `>= 24` unmocked episodes, `ThreadPoolExecutor` otherwise) while writing `<sid>.json` + `<sid>.state` inside the staging directory.
  - Compute `arcs` over returned metadata in memory and write `<sid>.packet` **ONCE** (eliminating the second read+rewrite pass over all 6,904 `.packet` files!).
- **Parallelize `Library._apply_prepared()` + Wire `auto_insert_box` + Sync `.collected_episodes.json`:**
  - Stage ready episodes in parallel (reply decode/review + `story_apply.rebuild` into per-episode staging scratch files), then execute receipt journaling, collision check, `publish_file_atomic()`, and `misora_artificial_boxes.json` registration sequentially on the main thread (keeping atomic transactional guarantees intact!).
  - Pass `auto_insert_box=True` to `story_apply.install()` when `self.auto_insert_box and self.family is ADV`.
  - Call `story_dispatch.sync_collected_episodes(self, run)` after applying/collecting so Hybrid Agent folders immediately know which episodes were finished by ZIP/Web.
  - Include `Auto Insert Box: ON/OFF` in ADV apply summary output.

#### [MODIFY] [story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py)
- **Parallelize `_probe_workspace()`**: execute all 8 independent path/DB/glossary probes concurrently via `ThreadPoolExecutor(max_workers=8)`.
- **Parallelize `_scan_libraries()`**: run `ADV`, `LipSync`, and `Movie` `lib.scan()` concurrently via `ThreadPoolExecutor(max_workers=3)` after the shared Kyouka inventory + RedirectedResources scan, preserving deterministic `[ADV, LipSync, Movie]` order.
- **Update `_resolve()`**: resolve `auto_insert_box` safely with `getattr(args, "auto_insert_box", None)` (`sources["auto_insert_box"] = "cli" | "saved" | "default"`).
- **Expose Auto Word Wrap & Auto Insert Box (PA-04):**
  - `_show_runs()`: clearly show `ADV Auto Word Wrap: ON/OFF  |  ADV Auto Insert Box (PA-04): ON/OFF` in the status block.
  - `_settings()`: display `auto_insert_box [source]` and add menu item `Turn ADV Auto Insert Box (PA-04) on/off`.
  - `_start()`: before dispatching when ADV episodes are in `plans`, display a concise quick-toggle summary (`ADV Auto Word Wrap: ON/OFF · ADV Auto Insert Box (PA-04): ON/OFF — Enter to continue, W=toggle Wrap, B=toggle Auto Insert Box`), updating `lib.wrap` / `lib.auto_insert_box` and persisting to config (unless CLI-overridden).
- **Unified Dashboard + Live Server + `D  Open Dashboard (HTML)`:**
  - Start `dashboard.StoryDashboardServer` when entering `_launcher()` (and stop cleanly in `finally:`).
  - Add `_write_and_open_unified_dashboard(libraries, *, open_browser=True, server_url=None)` which builds views for all active runs across families, writes `dashboards/latest_dashboard.html` atomically, and calls `dashboard.open_dashboard(unified_path, enabled=open_browser, url=server_url)`.
  - In `_start()` multi-type dispatch: suppress per-run `handoff(..., present=True)` stdout noise (`Dashboard: ...`), write per-run HTML silently (`present=False`), and emit/open **ONLY** the single unified dashboard!
  - In `_show_runs()` and `_launcher()`: whenever active runs exist, display single-column option **`D  Open Dashboard (HTML)`** right in the Main Menu, and handle `d`/`D` at `Story > ` to open the live unified dashboard (or `latest_dashboard.html`) with 1 keypress!
  - Update `_build_dashboard_view()` to populate Mimi-style nested `batches` + `segments` (with 3-lane prompts, active-in-agent/overlap cues, `wrap`, and `auto_insert_box` badges).

---

### Component 6: Focused Headless Tests & Symbol Index

#### [MODIFY] [test_story_cli_resilience_and_ui.py](file:///d:/Misora-Editor/tests/test_story_cli_resilience_and_ui.py)
Add focused headless unit tests covering:
1. `open_dashboard()` on Windows: prefers `os.startfile(str(path))`, falls back to `webbrowser.open(path.as_uri())` on `OSError`, and prints a clear warning (returns `False`) when both fail.
2. Unified single-HTML multi-type output (`render_unified` / `render_multi`): tabbed multi-family layout, nested `b01 -> w01, w02` Hybrid cards with all 3 lane buttons (`Agent Segment`, `ZIP`, `Web`), auto-collapse toggle, `ADV Wrap` & `PA-04 Auto Insert Box` badges, and suppression of noisy per-run `Dashboard: ...` lines during multi-type `_start()`.
3. Main Menu `D  Open Dashboard (HTML)` presence when active runs exist and 1-keypress dispatch.
4. `StoryDashboardServer` loopback security (`127.0.0.1`, token check `401`, `Sec-Fetch-Site` check `403`, `405` on `POST`, `200` on `GET /` and `GET /api/health`).
5. `story_parallel.parallel_map` deterministic ordering, timeout isolation, and thread-safe `story_bundle.load_story_bytes` without global `stdout` race.

#### [MODIFY] [test_story_workflow_headless_contract.py](file:///d:/Misora-Editor/tests/test_story_workflow_headless_contract.py)
Add focused headless unit tests covering:
1. Mimi-style `partition_nested_hybrid`: large parent `b01..bM` -> globally unique nested `w01..wN`, single Agent folder per `bXX`, per-segment ZIPs `wXX.zip`, `worker.py batch --segment wXX` / `step _out_wXX.txt --segment wXX`, and `.collected_episodes.json` convergence skipping already-collected episodes.
2. `auto_insert_box` config persistence (`normalize_workflow_config` / `save_workflow_config`), CLI `--auto-insert-box` / `--no-auto-insert-box` flags, and `_resolve()` precedence.
3. `story_apply` PA-04 auto-split:
   - Splits a `>3`-line ADV box (including NGUI color tag carry-over) into valid `PA-04` continuation box(es) in reverse `box_idx` order.
   - Survives UnityPy binary round-trip + `DEF-01` reopen verification in `rebuild()`.
   - Registers descriptors in `misora_artificial_boxes.json` via `install(..., registry_path=...)` and restores tags cleanly on reopen (`restore_artificial_box_tags`).
   - Safely skips boxes with `PA-04` control-flow hazards (e.g. adjacent `choice#91` or `end#125`) and multi-segment boxes without corrupting the script.

#### [MODIFY] [MISORA_SYMBOL_INDEX.md](file:///d:/Misora-Editor/docs/architecture/MISORA_SYMBOL_INDEX.md)
Regenerated automatically via `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` (never hand-edited).

---

## Verification Plan

### Automated Tests
All commands run in `D:\Misora-Editor` with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning`:

1. **Targeted Story Workflow & UI Suites:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_story_cli_resilience_and_ui
   ```
2. **Related Core Suites (PA-04, Word Wrap, Bundle Integrity):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_pa04_continuation_box tests.test_word_wrap tests.test_bundle_integrity
   ```
3. **Fresh-Process Rule 22 Check (`import core` loads neither `tkinter` nor `UnityPy`):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "import sys, core, core.story_parallel, core.story_dashboard, core.story_apply; assert 'tkinter' not in sys.modules and 'UnityPy' not in sys.modules, 'Rule 22 violation'; print('RULE 22 PASS')"
   ```
4. **AST Zero `core.*` Import Check on `core/story_worker.py`:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "import ast, pathlib; tree = ast.parse(pathlib.Path('core/story_worker.py').read_text(encoding='utf-8')); bad = [ast.dump(n) for n in ast.walk(tree) if (isinstance(n, ast.Import) and any(a.name.startswith('core') for a in n.names)) or (isinstance(n, ast.ImportFrom) and ((n.module or '').startswith('core') or n.level > 0))]; assert not bad, bad; print('WORKER ZERO CORE PASS')"
   ```
5. **Bytecode Hygiene (`0` new `.pyc` files) & Syntax Compile Check:**
   - Snapshot `.pyc` count before and after; assert `delta == 0`.
6. **Symbol Index Regeneration & Parity Check:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
   ```

### Manual Verification (Windows `story.bat`)
1. Launch `story.bat` and confirm fast startup (parallel preflight + 3-family `scandir` scan) and that the Main Menu displays `ADV Auto Word Wrap: ON/OFF`, `ADV Auto Insert Box (PA-04): ON/OFF`, and `D  Open Dashboard (HTML)` when active runs exist.
2. Press `D` in Main Menu — confirm browser opens the single unified dashboard (`http://127.0.0.1:<port>/`) immediately without spawning multiple tabs.
3. Dispatch a Hybrid run across `ADV + LipSync + Movie` — confirm:
   - Parent batches are large (`b01..bM`), NOT 781 flat buttons.
   - Expanding `<details> Nested Web AI Segments` reveals `w01..wN` with all 3 lane buttons (`Local Agent Segment`, `ZIP`, `Web`).
   - Only ONE unified dashboard opens, with zero noisy per-run `Dashboard: ...` spam.
4. Toggle `ADV Auto Word Wrap: ON` and `ADV Auto Insert Box (PA-04): ON` in `1 Start / Resume`, apply an ADV episode containing a >3-line dialogue box, and open the resulting `.unity3d` in Misora Desktop GUI (or run `7 Check Installed Integrity`) to verify the continuation box appears cleanly and passes integrity checks.
