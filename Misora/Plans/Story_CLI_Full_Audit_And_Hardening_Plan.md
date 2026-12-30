# Misora Story Pipeline — Full End-to-End Audit & Hardening Plan

## Goal Description

A full end-to-end audit of the Misora Story pipeline (`story_web.py`, `story_dispatch.py`, `story_workflow.py`, `story_launcher.py`, `story_dashboard.py`, `story_config.py`, `story_worker.py`, `story_apply.py`, `story_parallel.py`) uncovered **12 concrete defects** introduced or exposed during the Session 1–3 Story CLI overhaul. Together, these defects explain why running **Hybrid + GitHub MCP board** on large backlogs (e.g., 8,025 untranslated episodes / 9,478 files) hangs indefinitely, triggers GitHub API rate limits, destroys already-built local Agent/ZIP batches on `Ctrl+C`, and breaks on Collect.

This plan fixes all 12 defects in one cohesive, Mimi-parity hardening pass so that:
1. Direct GitHub API publishing runs **~200–300× faster** (~35–50 HTTP requests in ~20–40 seconds instead of ~9,514 sequential requests), with **real per-shard commits, resumable checkpoints, 409/422 head-race retry, and a live progress bar**.
2. Local Agent + ZIP dispatch is **durably committed before** remote GitHub publishing starts — pressing `Ctrl+C` or hitting a network error **never destroys** local work.
3. Direct API Collect traverses subtrees safely (**no root `?recursive=1` truncation failure**) and fetches result blobs in parallel.
4. Main Menu, Settings, preflight auth checks, Hybrid `#N` partitioning, `prepare()` throughput, and the Unified HTML Dashboard are honest, fast, and state-preserving.

---

## Complete Audit Ledger (12 Verified Bugs)

| ID | Severity | File(s) | Root Cause & Real-World Impact |
|---|---|---|---|
| **BUG-01** | **CRITICAL** | `core/story_web.py:162-196` | `GitHubBoard.publish_files()` calls `POST /git/blobs` **once per file sequentially** (9,478 HTTP POSTs + 32 trees ≈ 9,514 requests) with no keep-alive. Exceeds GitHub's 5,000 req/hr limit & secondary write limits; hangs 30–60+ min then fails. Mimi uses inline `"content"` inside `POST /git/trees` (300 files / ≤4 MiB per request → ~35–50 requests). |
| **BUG-02** | **CRITICAL** | `core/story_dispatch.py:782-800`, `core/story_web.py:455-513` | (a) `_publish_packets()` runs inside `with _publish_dispatch(...):`; `KeyboardInterrupt` (`BaseException`) is not caught by `except (OSError, ValueError, StoryError)`, so `_publish_dispatch` **deletes all freshly-built local Agent folders & ZIPs** while leaving the run broken in `phase="sent"`. (b) Folder prefixes `s01..s05` are fake sharding — all 9,478 files still go into one giant `publish_files()` call with zero per-shard commits or resume checkpointing, behind a silent `Spinner(timeout=180)`. |
| **BUG-03** | **CRITICAL** | `core/story_web.py:198-210`, `587-595` | `GitHubBoard.list_tree_blobs()` calls `GET /git/trees/{root_tree}?recursive=1` on the **entire repo root**. On any large repo (especially with 9,478+ story files), GitHub returns `truncated: true`, making Collect via direct API impossible. |
| **BUG-04** | **CRITICAL** | `core/story_web.py:139-143`, `core/story_launcher.py:567-573` | (a) `GitHubBoard.request()` discards GitHub's JSON `message` / `X-RateLimit-Remaining` / `Retry-After` on `HTTPError`, showing only opaque `(HTTP 403)` / `(HTTP 422)`. (b) `_start()` never preflight-verifies GitHub token & repo push access before spending minutes extracting 7,000+ episodes. |
| **BUG-05** | **HIGH** | `core/story_launcher.py:257-263`, `349-351`, `959`, `1220-1221` | Main Menu line 959 only renders `web_repo_dir` as `Web repo [unset]` even when `web_repo` (`ImaterialC/Misora-Reference`) IS configured. Hybrid publish prompt defaults `[Y/n]` without showing target repo, transport (API vs Git), or token status. Option 9 hides `Publish batches to Web` on partially published runs and hardcodes `"through Git"`. |
| **BUG-06** | **HIGH** | `core/story_workflow.py:900-916`, `core/story_dispatch.py:556` | `prepare()` runs a **single-threaded** full `Assignment.from_state()` + `narrative_packet()` replay on all 6,904 non-installed episodes on every `send`, `collect`, `apply`, `resume`, and `publish-web` — even immediately after 16-core `dispatch()` just created and hashed them seconds earlier. |
| **BUG-07** | **HIGH** | `core/story_launcher.py:1344`, `1363` | Main Menu scans all 10,745 files, then pressing `1/2/3/4/6/9` immediately runs `_scan_libraries` a **second time** (including LipSync inspection on Option 1) before even showing the submenu. |
| **BUG-08** | **HIGH** | `core/story_launcher.py:246-256`, `core/story_dispatch.py:208-231` | In Hybrid mode, prompt asks `"Web/ZIP segment token budget [default 45000] or #N episodes >"`, but `partition_nested_hybrid()` applies `batch_size` (`#N`) to the **Agent parent batch (`bXX`)** instead of the **Web/ZIP segment (`wXX`)**. |
| **BUG-09** | **MEDIUM-HIGH** | `core/story_launcher.py:1294-1308`, `1817`, `core/story_dashboard.py:456`, `598`, `678-693` | Four Dashboard bugs: (a) `handoff()` overwrites `latest_dashboard.html` with `[view]` (1 run), erasing other active runs; (b) `checkHealth()` / 15s auto-refresh resets search text, filter tabs, pagination, and expanded segments back to page 1; (c) `_live_views()` shares unsynchronized `sha_cache` across threads and re-scans 10,745 files every 15s; (d) disabled Web button falsely says `"Set web_repo in Settings"` even when `web_repo` IS set (just unpublished). |
| **BUG-10** | **MEDIUM** | `core/story_web.py:480-496`, `core/story_launcher.py:1730-1790` | Multi-shard publishes produce multiple commits, so a single run-level `web_pub_sha` only matches the last shard; per-segment `pub_sha` should resolve from its own shard's landed commit SHA. |
| **BUG-11** | **MEDIUM** | `core/story_web.py:139-196` | Zero retry on `HTTP 409/422` non-fast-forward head race (if `main` advances while publishing shards) and zero bounded backoff retry on transient `HTTP 502/503/504/429`. |
| **BUG-12** | **MEDIUM** | `core/story_launcher.py:981-983` | Main Menu `Hld/I` count double-counts any episode that is both `"Isolated"` in `lib.busy` and present in `lib.isolations` (sums two counts instead of set union of SIDs). |

---

## User Review Required

> [!WARNING]
> **Workspace / Board Repo Overlap Detected (`ImaterialC/Misora-Reference`)**
> Right now your [misora_config.json](file:///d:/Misora-Editor/misora_config.json#L126-L136) has:
> - `work_dir`: `D:\Reference\Misora-Reference` (whose Git `origin` is `ImaterialC/Misora-Reference`)
> - `web_repo`: `ImaterialC/Misora-Reference`
>
> Even after we make API publishing fast (~30 seconds), publishing 8,025 episodes to `ImaterialC/Misora-Reference` will commit ~10,000+ story packet JSON files onto `main` of your reference/reports repo (potentially causing Git conflicts when pushing documentation/reports from `D:\Reference\Misora-Reference`).
>
> **Recommendation:** Create or use a dedicated board repo (e.g. `ImaterialC/Misora-Board`, just like Mimi uses `ImaterialC/Mimi`), OR keep `ImaterialC/Misora-Reference` if intentional. Our code will work cleanly for either and will display a clear non-blocking warning in Settings/Menu if `web_repo` matches `work_dir`'s Git remote.

> [!IMPORTANT]
> **Design Decisions to Confirm Before Execution**
> 1. **Hybrid `#N episodes` behavior (BUG-08):** Should entering `#N` at `Web/ZIP segment token budget [default 45000] or #N episodes >` partition the **Web/ZIP segments (`wXX`)** to `N` episodes each (matching the prompt wording) while Agent parent batches (`bXX`) stay grouped by `hybrid_agent_tokens`? *(Recommended: Yes)*
> 2. **Hybrid GitHub publish prompt default (BUG-05):** Should the interactive Hybrid prompt ask `Publish nested segments to GitHub board '<slug>' via <API|Git>? [y/N]` (default `N`, safe opt-in) or keep `[Y/n]` (now that it only takes ~20–40 seconds and never destroys local work)? *(Recommended: `[y/N]` so local-only users never accidentally push 9,000 files, while Web users just press `y`)*

---

## Architecture Comparison: Before vs. After (Mimi Parity)

```mermaid
flowchart LR
    subgraph Before["Before (Current Misora v1.6.5)"]
        B1["Extract 6,904 eps"] --> B2["Build local Agent + ZIP in temp"]
        B2 --> B3["Inside _publish_dispatch lock"]
        B3 --> B4["9,478x sequential POST /git/blobs\n+ 32x POST /git/trees (1 commit)"]
        B4 -->|"Ctrl+C or HTTP 403"| B5["ROLLBACK: deletes local Agent + ZIP!\nRun left broken"]
    end

    subgraph After["After (Hardened Mimi-Parity Flow)"]
        A0["Preflight: verify GitHub token\n& repo push access (1 GET)"] --> A1["Extract 6,904 eps (16 CPUs)"]
        A1 --> A2["Commit local Agent + ZIP\n& persist run record FIRST"]
        A2 --> A3["Per-shard publish (s01..s05):\ninline POST /git/trees (300 files / 4 MiB)\n+ 409/422 rebase retry + ProgressBar"]
        A3 --> A4["Persist web_shards[sXX].pub_sha\nafter each shard lands"]
        A3 -->|"Ctrl+C or network drop"| A5["Local Agent + ZIP stay 100% intact!\nResume remaining shards via Option 9 / publish-web"]
    end
```

---

## Proposed Changes

### 1. Direct GitHub REST API Engine & Resumable Sharded Publishing

#### [MODIFY] `core/story_web.py`
- **Inline tree batching (BUG-01):** Rewrite `GitHubBoard.publish_files()` (and add `publish_shard()`):
  - Constants: `TREE_BATCH_MAX_ENTRIES = 300`, `TREE_BATCH_MAX_BYTES = 4 * 1024 * 1024`, `SHARD_MAX_EPISODES = 1500`, `SHARD_MAX_FILES = 2500`.
  - For UTF-8 text/JSON files (100% of Story packets, `ASSIGNMENT.json`, `AGENTS.md`, `PROMPT.txt`), embed `"content": raw.decode("utf-8")` directly inside `POST /git/trees` entries instead of calling `POST /git/blobs`. Only fall back to `POST /git/blobs` (base64) if a file cannot be decoded as strict UTF-8 or exceeds the single-entry size threshold.
  - Batch entries up to `TREE_BATCH_MAX_ENTRIES` (300) OR `TREE_BATCH_MAX_BYTES` (4 MiB JSON size) per `POST /git/trees` request — matching Mimi's `Board._publish_root()` ([github.py](file:///D:/Mimi-public-github-board/src/mimi/ops/github.py#L256-L270)).
  - Emit progress callbacks (`on_chunk(done_files, total_files, chunk_idx, chunk_total)`) so callers display a live `ProgressBar`.
- **Diagnostic HTTP error parsing & retries (BUG-04, BUG-11):**
  - Enhance `GitHubBoard.request()` to parse GitHub's JSON `message` (truncated safely, never echoing tokens) and `X-RateLimit-Remaining` / `Retry-After` headers into a typed `_GitHubAPIError(ValueError)` carrying `.status` and `.retry_after`.
  - Retry transient `HTTP 502/503/504` up to 2 times with short backoff (1s, 3s), and retry `HTTP 429` once if `Retry-After <= 15s`.
  - In `publish_files()`, wrap the commit + `PATCH /git/refs/heads/main` step in up to 3 attempts: if `PATCH` returns `409` or `422` (head moved concurrently), re-fetch `head_sha("main")` and `base_tree`, re-apply tree chunks on the fresh head, and retry — matching Mimi's head-race recovery.
- **Preflight check (BUG-04):**
  - Add `GitHubBoard.verify_access() -> dict`: calls `GET /repos/{slug}` (1 lightweight GET) to verify the repo exists, is not archived, has `default_branch == "main"`, and (if `permissions` field is returned) has `push: True`. Raises a clear actionable error *before* extraction starts.
  - Add `probe_github_auth(slug: str | None) -> tuple[bool, str]` (non-network fast token presence check for Main Menu status badge).
- **Subtree traversal for Collect (BUG-03):**
  - Add `GitHubBoard.tree_entries(tree_sha: str, *, recursive: bool = False)` and `GitHubBoard.resolve_tree_path(root_tree_sha: str, *parts: str) -> dict | None` (non-recursive descent: `Misora` → `<run>` → `<hex>` → `<shard>`).
  - Rewrite `GitHubBoard.list_tree_blobs(ref_sha, prefix)` to descend segment-by-segment to `prefix` first, then read only that subtree (if a shard subtree still returns `truncated: true`, automatically descend one level deeper per unit `results/` folder instead of failing!).
  - In `_web_results()` API branch, fetch matched result blobs with a bounded `ThreadPoolExecutor(max_workers=min(6, len(hits)))` preserving deterministic error handling.
- **Real per-shard commits + resumable checkpoints (BUG-02, BUG-10):**
  - In `_publish_packets()` and `publish_web()`:
    - Partition targets into shards respecting BOTH `SHARD_MAX_EPISODES = 1500` and `SHARD_MAX_FILES = 2500`.
    - Persist `record["exchange"]`, `record["web_slug"]`, `record["web_shards"]` (mapping each shard ID `s01..sK` → `{"prefix": ..., "units": [...], "pub_sha": None | "<sha>"}`) before starting uploads, with `web_publish_state = "partial"`.
    - Publish each unlanded shard in order under a real `ProgressBar` (`GitHub API publishing s01/05 · 1,800 files`), committing & persisting `web_shards[sid]["pub_sha"] = pub_sha` immediately after each shard lands on `main`.
    - When all shards land, set `web_publish_state = "published"` and `web_pub_sha = last_sha`.
    - Update `publish_web(lib, run)` so it accepts BOTH never-published Hybrid runs (`not record.get("exchange")`) AND partially-published runs (`record.get("web_publish_state") != "published"`), skipping already-landed shards and resuming only remaining shards!
    - Keep local-git `_publish_web()` unchanged for users who configure `web_repo_dir`.

---

### 2. Local-First Dispatch Safety & Hybrid `#N` Segment Partitioning

#### [MODIFY] `core/story_dispatch.py`
- **Decouple local commit from remote Web publish (BUG-02):**
  - In `send()`, finish `with _publish_dispatch(lib.jobs / run, destinations):` and `lib.persist(updated)` **BEFORE** running `_publish_packets()` for `via == "hybrid"` (when `automatic` or `web_publish`).
  - Handle `KeyboardInterrupt` cleanly during Hybrid Web publish: print a clear message (`"Web publish interrupted. Local Agent batches & ZIP segments are saved and ready. Resume Web publish anytime via Option 9 -> Publish batches to Web or 'story.bat publish-web --run <run>'."`) and return cleanly **without rolling back** local `exchange/` or `zips/`!
  - For `via == "web"` (no local Agent/ZIP), keep atomic rollback if zero shards landed, or preserve partial shard state if ≥1 shard already landed on remote.
- **Fix `#N episodes` in `partition_nested_hybrid()` (BUG-08):**
  - Update `partition_nested_hybrid(..., batch_size=None)`:
    - Always partition **parent Agent batches (`b01..bM`)** by `agent_tokens` (unless `segment_size` alone makes a single episode batch larger than `agent_tokens`), and when `batch_size` is provided, partition each parent batch's **nested Web/ZIP segments (`w01..wN`)** via `partition_episodes(b_ids, family, batch_size=batch_size)` — matching the launcher prompt `"Web/ZIP segment token budget [default 45000] or #N episodes >"`.
    - Verify `test_story_cli_resilience_and_ui.py` and `test_story_workflow_headless_contract.py` expectations and add a dedicated regression test for Hybrid `batch_size`.

---

### 3. Fast Parallel `prepare()` Without Weakening Tamper Checks

#### [MODIFY] `core/story_workflow.py`
- **Parallelize `prepare()` validation & skip redundant same-call replay (BUG-06):**
  - In `Library.prepare(run, *, dispatch=False, no_db=False)`:
    - Track `just_dispatched = False`; set `True` if `self.dispatch(record, glossary, no_db)` just executed inside this `prepare()` call.
    - When `just_dispatched` is `True`, all `.json`/`.state`/`.packet` files were just written and SHA-256 verified in memory moments ago — validate bindings, unique names, and directory hygiene without redundantly re-running `Assignment.from_state()` on 6,904 episodes.
    - Otherwise (on `collect`, `apply`, `resume`, `publish-web`, or resend), validate all non-installed episodes via `_parallel.parallel_map(..., max_workers=min(8, cpu_workers))` running `self.replay(run, sid, glossary)` in parallel (preserving 100% of tamper-detection semantics and error messages while speeding up large runs ~6–8×).
  - Verify `Assignment.from_state` / `glossary` read-only thread safety (no shared mutable state mutated during `replay()`).

---

### 4. Honest Main Menu, Preflight Auth, Double-Scan Reduction & `Hld/I` Fix

#### [MODIFY] `core/story_launcher.py`
- **Main Menu Web board display (BUG-05):**
  - In `_probe_workspace()`: probe `web_repo` token availability via `story_web.probe_github_auth(paths.web_repo)` (pure local check: env / Credential Manager / git / gh, zero network call).
  - In `_show_runs()`:
    - Display `Web board` row showing `base_paths.web_repo` with `[saved]`/`[env]`/`[cli]`/`[unset]` and badge `[API · auth OK]` or `[API · NO TOKEN]` (or `[Git + API]` if `web_repo_dir` is also configured).
    - Display `Web git` row only if `base_paths.web_repo_dir` is configured (so users without a local clone don't see a confusing `Web repo [unset]`!).
    - Add a clean warning in `Health / Warnings` if `web_repo` matches the Git `origin` remote of `work_dir` (advising a dedicated board repo to avoid polluting `work_dir`'s repo).
- **Clear Hybrid publish prompt & preflight auth check (BUG-04, BUG-05):**
  - In `_choose_dispatch()`:
    - Show exact target & transport: `Also publish nested segments to GitHub board '<slug>' (<GitHub API|local Git>)? [y/N]` (or `[Y/n]` per user preference above).
    - If `via == "web"` and neither `web_repo` nor `web_repo_dir` is configured, fail immediately at dispatch selection with a clear message (`"Configure GitHub MCP board repo (owner/repo) in 5. Settings first."`) instead of after extraction!
    - If `via == "web"` or `(via == "hybrid" and not no_web_publish)` and using direct API, call `GitHubBoard(lib.paths.web_repo).verify_access()` right before extraction starts so bad tokens / missing push permission / typos fail in 1 second instead of after 7,000-episode extraction.
- **Resumable `Publish batches to Web` in Option 9 (BUG-02, BUG-05):**
  - In `_resume()`: show `"Publish / Resume Web batches"` whenever `record.get("via") == "hybrid" and record.get("batches") and record.get("web_publish_state") != "published"`, with accurate description mentioning GitHub API or local Git depending on config.
- **Fix `Hld/I` double-counting (BUG-12):**
  - Replace `sum(...) + len(lib.isolations)` with `len(held_busy_sids | set(lib.isolations.keys()))`.
- **Reduce redundant Main Menu double-scan (BUG-07):**
  - Track a lightweight scan-freshness token in `_launcher()`: when immediately entering Option 1/4 after the main menu scan completed with no config/sync changes, skip redundant `inspect=True` re-inspection of already-cached LipSync bundles while still refreshing lock-guarded run/install state cleanly.
- **Multi-run `handoff()` preservation & `_live_views()` thread safety (BUG-09):**
  - Give `_live_views()` its own `live_sha_cache` dict guarded by a `threading.Lock` so it never races with the main CLI thread's `sha_cache`, and pass `inspect=False` + cached manifest metadata.
  - In `handoff()` and `_build_dashboard_view()`:
    - Resolve each segment's `pub_sha` from `record["web_shards"][shard]["pub_sha"]` if present (BUG-10).
    - Pass `web_configured` and `web_publish_state` into the dashboard view so disabled GitHub buttons show accurate guidance (BUG-09d).
    - In `_start()` and `handoff()`, when multiple active runs exist in `lib.root`, avoid overwriting `latest_dashboard.html` with only 1 run when called from multi-run interactive flows (keep single-run CLI calls fast and backward compatible).

---

### 5. State-Preserving Live HTML Dashboard

#### [MODIFY] `core/story_dashboard.py`
- **Preserve UI state across live health refreshes (BUG-09b):**
  - Lift `batchFilter`, `batchPage`, `batchSearch`, `selectedStatus`, `epPage`, `epSearch`, `allExpanded`, and `expandedBatches` (Set of batch IDs) into module-level per-run state (`runUiState.get(runId)`) instead of resetting them inside `renderActiveRun()`.
  - Restore input values, active filter pills, pagination indices, and `<details open>` state seamlessly after every `checkHealth()` / 15s auto-refresh.
- **Accurate disabled GitHub MCP button label (BUG-09d):**
  - When `seg.web_prompt` is empty: show `"GitHub MCP (Not published yet — Option 9 -> Publish)"` if `data.web_configured` is true, else `"GitHub MCP (Set web_repo in Settings)"`.

---

## Verification Plan

### Automated Tests
1. **Unit & contract tests (Windows, Python 3.12 `-B -W error::SyntaxWarning`):**
   - Update & expand `tests/test_story_cli_resilience_and_ui.py`:
     - `test_github_board_publish_uses_inline_trees_zero_blobs_for_utf8`: verify publishing 650 UTF-8 files makes **0** `POST /git/blobs` calls and **3** `POST /git/trees` calls (`300 + 300 + 50`), plus 4 MiB payload splitting.
     - `test_github_board_publish_409_422_head_race_retry`: simulate `PATCH /git/refs/heads/main` returning HTTP 422 on attempt 1 and succeeding on attempt 2 after rebasing onto updated `main`.
     - `test_github_board_list_tree_blobs_subtree_no_root_recursive`: verify Collect descends `Misora -> <run> -> <hex> -> s01` without ever calling root `?recursive=1`, and handles subtree truncation by descending into `results/`.
     - `test_github_board_verify_access_and_error_message`: verify preflight checks `default_branch == "main"`, push permission, and surfaces GitHub's JSON `message` on HTTP 403/404.
     - `test_hybrid_publish_ctrl_c_preserves_local_agent_and_zip_and_resumes`: simulate `KeyboardInterrupt` during shard `s02` after `s01` landed; verify local `exchange/` + `zips/` remain 100% intact, `web_shards["s01"]["pub_sha"]` is persisted, and `publish_web(run)` resumes from `s02` without re-uploading `s01`.
     - `test_hybrid_batch_size_partitions_segments_not_parent_batches`: verify `#N` in Hybrid sets segment size (`wXX`) while parent Agent batches use `hybrid_agent_tokens`.
     - `test_launcher_menu_displays_web_repo_and_non_double_counted_hld_i`: verify Main Menu shows `Web board` slug + auth status badge and deduplicated `Hld/I`.
     - `test_dashboard_preserves_ui_state_and_accurate_unpublished_label`: verify rendered HTML contains per-run UI state preservation and distinct unpublished vs unset labels.
   - Run exact verification commands:
     ```powershell
     py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_story_cli_resilience_and_ui tests.test_story_workflow_headless_contract tests.test_story_family
     py -3.12 -B -W error::SyntaxWarning -m py_compile core/story_web.py core/story_dispatch.py core/story_workflow.py core/story_launcher.py core/story_dashboard.py
     ```
2. **Boundary & hygiene checks:**
   - Rule 22 check (no `tkinter` / `UnityPy` at module import time in `story_web.py`, `story_dashboard.py`, `story_parallel.py`, `story_worker.py`).
   - Symbol index check after implementation (`--check` / regenerate if needed).

### Manual Verification
1. Open `story.bat` → verify Main Menu shows `Web board [saved] ImaterialC/... [API · auth OK]` (no more misleading `Web repo [unset]`), and shows the warning if `web_repo` overlaps `work_dir`.
2. Run Option 1 → Option 3 (`Specific target`, e.g. 20–50 episodes or a full arc) → Hybrid → test both:
   - Answering `n` to GitHub publish → finishes locally in seconds with Agent + ZIP + Dashboard.
   - Answering `y` to GitHub publish → preflight passes in <1s, publishes with live `ProgressBar` in a few seconds (~1–2 tree calls), and `Ctrl+C` mid-publish leaves local Agent + ZIP untouched and resumable via Option 9.
3. Run Option 2 (`Collect & Apply`) on a Web/Hybrid run → verify API Collect reads results cleanly without root tree truncation.
4. Open Dashboard (`D`) → filter/page/expand segments, click `Check Batch Health` → verify filter, page, and expanded cards stay in place.
