# Misora Story Pipeline — Rev 2: Git-First Publishing & Full UX Overhaul Plan

> **Revision 2 (2026-12-30):** Replaces Rev 1's REST-API-centric approach with a **Git-First architecture (`git commit-tree` + `git push`) via an auto-managed internal bare cache** (zero manual clone, zero GitHub REST API rate limits, ~5–15s for 9,478 files) and adds a **comprehensive 8-pillar UX overhaul** across `story.bat` CLI, Settings, Desktop Options sync, and the HTML Dashboard.

---

## Goal Description

Why Misora Story felt broken, slow, and exhausting over the last 3 days came down to **two compounding failures**:
1. **Wrong transport architecture:** Even though `git` is installed on the user's PC (Git 2.51.0 with Windows Credential Manager), Misora defaulted `web_repo` to a broken REST API loop that fired **9,478 sequential `POST /git/blobs` requests** (hitting GitHub's 5,000 req/hr rate limit and hanging 30–60+ minutes) instead of simply running **`git commit` + `git push`**!
2. **Hostile UX traps throughout the wizard:**
   - Two confusing GitHub settings (`web_repo` vs `web_repo_dir`) + a Main Menu that still prints `Web repo [unset]` even after `web_repo` is saved.
   - Pressing `Ctrl+C` or hitting an error during GitHub publish **deletes all freshly built local Agent batches and ZIP segments**, leaving a broken half-state run and forcing a Reset & Restart.
   - A 7-step blind interrogation before extraction starts (with double-scanning of 10,745 files, no preflight auth check, no repo-overlap warning, and a broken `#N episodes` Hybrid prompt).
   - Silent/misleading spinners (`07:48 / 03:00` with zero progress), single-threaded 6,904-episode `prepare()` bottlenecks, and a Live Dashboard that wipes filters/pages every 15 seconds and erases sibling active runs on `handoff()`.

### Why Git-First (`git commit` + `git push`) Beats GitHub REST API on Every Axis

| Metric (9,478 files / 6,904 ADV episodes) | Old Misora REST API (`POST /git/blobs`) | Mimi-style REST API (inline `/git/trees`) | **Rev 2 Primary: Managed Bare Git Push (`git commit-tree` + `git push`)** |
|---|---|---|---|
| **Manual local clone needed?** | No | No | **No** (auto-managed bare cache in `.local/web_cache/<slug>.git`) |
| **GitHub REST API rate limit** | **FAILS** (~9,514 reqs > 5,000/hr) | ~35–50 reqs (still uses API quota) | **ZERO API calls, ZERO rate limit** |
| **Compression & deduplication** | None (base64 +33% bloat) | None (raw JSON text) | **Automatic zlib + delta + blob dedup** (858 identical `AGENTS.md` = 1 blob) |
| **Estimated Publish Time** | 30–60+ min (then HTTP 403/429) | ~20–40 sec | **~5–15 sec (1 compressed packfile)** |
| **Collect (`truncated: true` risk)** | **FAILS** (`?recursive=1` on root) | Needs manual subtree walking | **ZERO truncation risk** (`git fetch` + local `ls-tree` + `cat-file --batch`) |
| **Auth setup** | Needs PAT extraction | Needs PAT extraction | **Works natively with Git Credential Manager, SSH, `gh`, OR env tokens** |
| **Fallback if `git` CLI missing** | — | — | Automatic fallback to fixed inline `POST /git/trees` API (never `POST /git/blobs`) |

---

## Complete UX & Engineering Audit (8 Pillars)

### Pillar 1 — Git-First Zero-Setup Board (`web_repo` only, no manual clone!)
- **Current pain:** User had to choose between two unexplained settings (`web_repo` vs `web_repo_dir`). Filling `web_repo` kept Main Menu saying `Web repo [unset]` and secretly ran the slow 9,478-request REST API.
- **Fix:**
  - Make **Managed Bare Git Cache** (`<work_dir>/.local/web_cache/<owner>__<repo>.git`) the **default engine** whenever `web_repo` is set and `git` CLI is on `PATH`.
  - Keep `web_repo_dir` only as an **Advanced/Legacy** optional setting (hidden from Main Menu unless explicitly configured, clearly marked optional in Settings & Desktop Options).
  - Keep REST API (`GitHubBoard`) **only** as an automatic fallback when `git` is unavailable — and fix it too (inline `POST /git/trees` 300 files / ≤4 MiB, subtree Collect, diagnostic errors) so even the fallback can never hang or rate-limit.

### Pillar 2 — Repo-Overlap Guard & Instant Preflight Auth (Catch Mistakes in 1 Second, Not 5 Minutes Later)
- **Current pain:**
  - `misora_config.json` currently has `work_dir = D:\Reference\Misora-Reference` AND `web_repo = ImaterialC/Misora-Reference`. Misora never warned that publishing would dump ~10,000 packet files onto `main` of the user's documentation/reference repo!
  - Invalid repo slug, missing permissions, or expired auth is only discovered *after* spending 2–4 minutes extracting 7,000+ episodes.
- **Fix:**
  - Detect when `work_dir` is inside a Git repo whose `origin` matches `web_repo`, and display a clear plain-language warning in Main Menu, Settings, Desktop Options, and the Pre-Flight Card.
  - When saving `web_repo` in Settings (`5`), immediately run a fast 1-second `git ls-remote` connectivity/auth check and print `✓ Connected to ImaterialC/<repo> (main reachable)` or an exact actionable fix.
  - Before starting extraction (`Option 1`), run the same 1-second preflight check whenever Web or Hybrid+GitHub publish is selected (and fail immediately on `Via = Web` if `web_repo` isn't configured at all!).

### Pillar 3 — Local-First Ironclad Safety (Ctrl+C Never Destroys Local Work Again!)
- **Current pain:** In `core/story_dispatch.py:782-800`, `_publish_packets()` ran *inside* `with _publish_dispatch(...):`. Pressing `Ctrl+C` (`KeyboardInterrupt`) during GitHub publish bypassed `except (OSError, ValueError, StoryError)` and triggered `_publish_dispatch` rollback — **deleting all freshly-built local Agent batches (`exchange/`) and ZIPs (`zips/`)** while leaving the run corrupted in `phase="sent"`!
- **Fix:**
  - Always commit local `exchange/` + `zips/` + `lib.persist(updated)` **FIRST**, completely outside any remote GitHub step.
  - Print `✓ Local jobs saved (Agent batches & ZIP segments are ready to use).` before starting `git push`.
  - If `git push` fails or user presses `Ctrl+C`, local Agent + ZIP jobs stay **100% intact** (`web_publish_state = "unpublished"` / `"partial"`), and the user can push anytime later via **Option 9 → Publish to GitHub** or `story.bat publish-web --run <run>`.

### Pillar 4 — Unified Pre-Flight Summary Card (Replace the 7-Step Blind Interrogation)
- **Current pain:** Starting a run required 7 separate scattered prompts (double-scan → Target → Queue confirm → Formatting prompt → Dispatch mode → Token/episode prompt → Blind `Also publish... [Y/n]`), AND `#N episodes` in Hybrid silently partitioned the **wrong tier** (Agent parent batch `bXX` instead of Web/ZIP segment `wXX`!).
- **Fix:**
  - Skip the redundant second scan on Option 1/4 when the Main Menu just completed a fresh scan.
  - Fix `partition_nested_hybrid()` so `#N episodes` partitions **Web/ZIP segments (`wXX`)** as promised by the prompt (while parent Agent batches stay sized by `hybrid_agent_tokens`).
  - Combine final confirmation + ADV Formatting + GitHub Publish toggle into **ONE clean Pre-Flight Summary Card** before touching a single episode:
    ```text
    ------------------------------------------------------------------
      Ready to Create Jobs (3 types · 8,025 episodes)
      ADV      7,184 episodes  |  Wrap: ON  |  PA-04 Auto Box: ON
      LipSync    488 episodes
      Movie      353 episodes
      Mode     Hybrid  (Agent ~400k tok · Web/ZIP segments ~45k tok)
      GitHub   ImaterialC/Misora-Board  [ON · via Git push]
    ------------------------------------------------------------------
      [Enter] Start  |  W=Wrap  |  B=Auto Box  |  G=GitHub ON/OFF  |  0=Cancel
    ```
  - In `story_reset.py`, clarify that **Option 1 (Delete active queue)** preserves `cdn_non_translatable.json` (proven empty CDN cache), and in **Option 2 (Clear work & caches)** keep `cdn_non_translatable.json` by default (only wiped in Option 4 Reset All) so retrying a queue never forces re-verifying the same 280 official empty CDN files!

### Pillar 5 — Real Progress Everywhere & 6–10× Faster `prepare()`
- **Current pain:**
  - Publish showed a blind spinner `07:48 / 03:00` with a fake `03:00` timeout and zero progress.
  - `Library.prepare()` ran a single-threaded `Assignment.from_state()` replay loop over all 6,904 episodes on EVERY `send`, `collect`, `apply`, `resume`, and `publish-web` — even milliseconds after 16-core `dispatch()` just created them!
- **Fix:**
  - Show real stage-by-stage progress during Git push (`[1/4] Fetching main` → `[2/4] Staging 9,478 files` → `[3/4] Committing` → `[4/4] Pushing packfile...` streaming Git's own `%` / object counts to stderr) and real `ProgressBar` for API fallback.
  - Never display a fake `/ 03:00` timeout when no hard timeout exists.
  - In `Library.prepare()`: skip redundant full replay when `dispatch()` just built the run inside the same call, and parallelize `replay()` across up to 8 threads via `parallel_map` on `collect`/`apply`/`resume`/`publish-web` (100% identical tamper detection, ~6–8× faster).

### Pillar 6 — Honest Main Menu & Active Run Visibility
- **Current pain:**
  - Main Menu printed `Web repo [unset]` even when `web_repo` was set.
  - `Hld/I` double-counted episodes that were both `"Isolated"` in `lib.busy` and in `lib.isolations`.
  - Active Runs didn't show GitHub publish state (`local only` vs `GitHub live` vs `GitHub partial`).
  - Hotkey `W` (Watch Live) was invisible in the menu.
  - Option 9 (`Resume Active Run`) hid `"Publish to GitHub"` on partial/failed publishes and hardcoded `"through Git"`.
- **Fix:**
  - Replace the broken `Web repo` line with:
    - `Web board    [saved]   ImaterialC/...  [OK · Git push]` (or `[API fallback]` / `[unset]`)
    - Only show `Web git` row if `web_repo_dir` is explicitly configured.
  - Deduplicate `Hld/I` via set union of SIDs.
  - Show Web status badge on each Active Run line (`[hybrid · local only]` / `[hybrid · GitHub live]`).
  - Show both `D` (Open Dashboard) and `W` (Watch Live) when active runs exist.
  - In Option 9, always show `Publish / Retry GitHub Push` whenever `via == "hybrid"` and `web_publish_state != "published"`.

### Pillar 7 — Live HTML Dashboard Stability & Honesty
- **Current pain:**
  - `checkHealth()` / 15s auto-refresh reset search box, filter pills, batch page, episode page, and expanded `<details>` cards back to page 1 / collapsed!
  - `handoff()` overwrote `dashboards/latest_dashboard.html` with only `[view]` (1 run), erasing sibling active runs from the offline file.
  - `_live_views()` in the background HTTP thread shared `sha_cache` without a lock and re-scanned 10,745 files on every poll.
  - Disabled GitHub button falsely said `"GitHub MCP (Set web_repo in Settings)"` even when `web_repo` WAS set (just unpublished for that run).
- **Fix:**
  - Persist per-run UI state (`batchFilter`, `batchPage`, `batchSearch`, `selectedStatus`, `epPage`, `epSearch`, `allExpanded`, `expandedBatches`) across live refreshes in `story_dashboard.py`.
  - Render `"GitHub MCP (Not published yet — Option 9 -> Publish)"` when `data.web_configured` is true vs `"GitHub MCP (Set web_repo in Settings)"` when unset, plus show GitHub status pill in header.
  - Guard `_live_views()` with a dedicated lock & private cache.
  - Preserve sibling active runs in `latest_dashboard.html` whenever `handoff()` runs in a multi-run workspace.

### Pillar 8 — Plain-Language Actionable Errors & GUI Options Alignment
- **Current pain:** Opaque errors (`GitHub API refused POST ... (HTTP 403)`, `set story_workflow.web_repo_dir...`) and Desktop Options (`Paths` tab) showing two unexplained GitHub fields.
- **Fix:**
  - Surface exact Git stderr (redacting any credentials) or GitHub JSON `message` / `X-RateLimit-Remaining` with concrete next-step hints.
  - Update `ui/dialogs/options_tabs/paths_tab.py` labels/hints so `"GitHub Board Repo (owner/repo)"` is clearly the single primary setting (`Auto-managed Git push — no manual clone needed`), while `"Local Web Checkout"` is clearly labeled `(Optional / Advanced)`.

---

## Architecture Flow (Rev 2: Git-First + Local-First)

```mermaid
flowchart TD
    U["User: story.bat -> Option 1 -> Target -> Mode"] --> PF["Unified Pre-Flight Summary Card\n(Wrap / PA-04 Box / GitHub ON-OFF)"]
    PF -->|"GitHub ON"| AUTH["1-sec Preflight: git ls-remote\n(checks repo + auth BEFORE extracting!)"]
    AUTH -->|"Auth/Repo Error"| ERR["Immediate clear fix hint\n(0 seconds wasted)"]
    AUTH -->|"OK"| EXT["Extract Episodes (16 CPUs)"]
    PF -->|"Local Only (GitHub OFF)"| EXT
    EXT --> LOCAL["Commit Local Agent Batches + ZIPs FIRST\n& persist run record"]
    LOCAL -->|"✓ Local work permanently safe"| PUSH_Q{"GitHub Publish ON?"}
    PUSH_Q -->|"No"| DASH["Open Unified Dashboard"]
    PUSH_Q -->|"Yes (git CLI available — Default)"| GIT["Managed Bare Cache (.local/web_cache/<slug>.git)\n1. fetch --depth=1 --filter=blob:none main\n2. read-tree + add + write-tree + commit-tree\n3. git push --progress (1 compressed packfile, ~5-15s)\n   (auto-retry 3x on concurrent main move)"]
    PUSH_Q -->|"Yes (no git CLI — Rare Fallback)"| API["Fixed REST API: Inline POST /git/trees\n(300 files / <=4 MiB per req, per-shard commit)"]
    GIT -->|"Success"| SAVE_PUB["Persist web_publish_state='published' + pub_sha"] --> DASH
    GIT -->|"Ctrl+C or Network Drop"| SAFE["Local Agent + ZIP stay 100% INTACT!\nPush anytime via Option 9 -> Publish to GitHub"]
```

---

## User Review Required

> [!WARNING]
> **Dedicated Board Repo Recommendation (`ImaterialC/Misora-Reference`)**
> Your `misora_config.json` currently has BOTH `work_dir = D:\Reference\Misora-Reference` AND `web_repo = ImaterialC/Misora-Reference`. Even with fast `git push` (~10s), pushing 8,025 episodes into `ImaterialC/Misora-Reference` will commit ~10,000 packet files onto `main` of your documentation/reference repo.
>
> **Recommended:** Point `web_repo` to a dedicated clean board repo (e.g. `ImaterialC/Misora-Board`, just like Mimi uses `ImaterialC/Mimi`), OR keep `ImaterialC/Misora-Reference` if intentional. Our code will support either cleanly and show a clear non-blocking warning when `web_repo` matches `work_dir`'s Git remote.

> [!IMPORTANT]
> **2 Quick UX Decisions Before Execution**
> 1. **Hybrid GitHub publish default on the Pre-Flight Card:** Start with GitHub publish **`OFF`** by default (`G` toggles ON/OFF right on the summary card), OR **`ON`** by default whenever `web_repo` is configured (since `git push` now takes ~10 seconds and never destroys local work)? *(Recommended: **ON** when `web_repo` is configured, clearly displayed on the summary card with instant `G=Toggle OFF` before pressing Enter!)*
> 2. **Hybrid `#N episodes` input:** Confirm `#N` sets the **Web/ZIP segment (`wXX`)** episode count (matching the prompt text) while Agent parent batches (`bXX`) stay sized by `hybrid_agent_tokens`? *(Recommended: **Yes**)*

---

## Proposed Changes

### 1. Git-First Managed Bare Cache + Fixed API Fallback

#### [MODIFY] `core/story_web.py`
- **Managed Bare Git Board (`ManagedGitBoard` / `_ensure_managed_git_cache`):**
  - Cache location: `<work_dir>/.local/web_cache/<owner>__<repo>.git`.
  - Remote URL: `https://github.com/<slug>.git` (never embedding tokens in `.git/config`; if `MISORA_GITHUB_TOKEN`/`GITHUB_TOKEN`/`GH_TOKEN` is set in env and GCM fails, support one-shot `Authorization: Basic` via `-c http.extraheader=...` in process args only, redacted from all error strings).
  - `preflight_git_board(slug: str) -> tuple[bool, str]`: runs `git ls-remote --heads https://github.com/<slug>.git main` (15s timeout) to verify `git` availability, repo existence, and credentials *before* extraction.
  - `detect_git_remote_slug(directory: Path) -> str | None`: checks if `work_dir` is inside a Git checkout and returns its GitHub `owner/repo` slug for the repo-overlap UX warning.
  - `_publish_managed_git(cache_dir, slug, stage, prefix, expected, run, *, on_phase=None) -> str`:
    1. Initialize/clone lightweight bare cache (`--bare --no-tags --depth=1 --filter=blob:none`, falling back cleanly if remote is empty or lacks partial clone).
    2. Fetch `origin main` (handles empty repo by creating root commit when `refs/heads/main` doesn't exist yet).
    3. Stage with private `GIT_INDEX_FILE`: `read-tree` → `add -- <prefix>` → verify exact staged paths → `write-tree` → `commit-tree`.
    4. Push with `git push --progress origin <commit>:refs/heads/main` (streaming live progress lines to stderr so user sees real MB / object count / percentage!).
    5. Auto-retry up to 3 times if remote `main` moved concurrently (non-fast-forward reject).
  - `_collect_managed_git(cache_dir, slug, run, prefix, allowed, folders, by_unit, names, *, blocked=None)`:
    1. Fetch `main` + `refs/heads/misora/<run>/*` into the bare cache (zero API rate limits, zero truncation).
    2. Reuse `_web_entries` (`git ls-tree -r -l -z`) and batch blob reads cleanly (handling partial-clone promisor fetch in one batch if needed) + `_web_blob` / `_web_preference`.
- **Transport selection in `_publish_packets()` and `_web_results()`:**
  - Priority order:
    1. Explicit `web_repo_dir` (user's manual local checkout) → existing `_publish_web` / `_fetch_web_refs`
    2. `web_repo` + `shutil.which("git")` available (unless forced API in tests) → **Managed Bare Git (`git commit-tree` + `git push`)**!
    3. `web_repo` without `git` CLI → **Fixed `GitHubBoard` REST API** (Mimi-parity inline `POST /git/trees` batched 300 files / ≤4 MiB, per-shard commits with `web_shards` checkpoints, 409/422 retry, diagnostic HTTP error parsing, subtree `list_tree_blobs()` without root `?recursive=1`).
- **Resumable `publish_web(lib, run)`:**
  - Allow publishing/retrying any active Hybrid run whose `web_publish_state != "published"` (including runs where local work succeeded and GitHub push was skipped, cancelled, or partially landed).

---

### 2. Local-First Dispatch Safety & Hybrid `#N` Segment Partitioning

#### [MODIFY] `core/story_dispatch.py`
- **Commit local work BEFORE remote GitHub publish (`send()`):**
  - Move `lib._publish_packets(...)` **after** `with _publish_dispatch(lib.jobs / run, destinations):` exits and `lib.persist(updated)` succeeds (for `via == "hybrid"`).
  - Print `✓ Local Agent batches & ZIP segments saved.` before starting remote push.
  - Catch `KeyboardInterrupt` cleanly around Hybrid remote push: print clear guidance that local jobs remain intact and can be pushed anytime via Option 9 / `story.bat publish-web --run <run>`, and return cleanly without deleting anything!
- **Fix `partition_nested_hybrid()` (`batch_size` = segment size):**
  - When `batch_size` is set, partition each parent batch's nested Web/ZIP segments (`wXX`) using `partition_episodes(b_ids, family, batch_size=batch_size)` while parent Agent batches (`bXX`) stay grouped by `agent_tokens`.

---

### 3. Fast Parallel `prepare()` & Safe Cache Preservation

#### [MODIFY] `core/story_workflow.py`
- Skip redundant full `Assignment.from_state()` replay inside `prepare()` when `dispatch()` just built and verified the run in the same call.
- Parallelize `prepare()` episode replay via `_parallel.parallel_map(..., max_workers=min(8, cpu_workers))` on `collect`/`apply`/`resume`/`publish-web` while preserving 100% of tamper-detection invariants.

#### [MODIFY] `core/story_reset.py`
- Include `"web_cache"` in `_work_entries` for `scope in ("work", "all")` (never `"active"`).
- Preserve `cdn_non_translatable.json` during `scope == "work"` (Clear jobs & work) so users don't have to re-verify the same 280 official empty CDN files after clearing jobs — only wipe it on `scope == "all"` (Reset All).

---

### 4. UX Overhaul in Launcher, Settings, Dashboard & Desktop Options

#### [MODIFY] `core/story_launcher.py`
- **Main Menu honesty & clarity:**
  - Show `Web board` (`web_repo`) with live badge (`[OK · Git push]`, `[API fallback]`, or `[unset]`). Only show `Web git` (`web_repo_dir`) if explicitly set.
  - Detect and warn if `web_repo` matches `work_dir`'s Git remote.
  - Deduplicate `Hld/I` count using SID set union.
  - Show Web status tag on Active Runs (`[hybrid · local only]` / `[hybrid · GitHub live]` / `[hybrid · GitHub partial]`).
  - Display both `D` (Open Dashboard) and `W` (Watch Live) when active runs exist.
- **Unified Pre-Flight Summary Card & Preflight Auth:**
  - Eliminate redundant second `_scan_libraries` pass when entering Option 1/4 immediately after Main Menu scan.
  - Validate `web_repo` presence immediately if `via == "web"`.
  - Present the single Pre-Flight Summary Card (`[Enter] Start | W=Wrap | B=Auto Box | G=GitHub ON/OFF | 0=Cancel`) showing exact episode counts, dispatch mode, GitHub repo, and transport (`Git push`).
  - Run 1-second `preflight_git_board()` (or API `verify_access()`) **before** starting extraction.
- **Settings (`5`):**
  - Clarify `"GitHub board repo (owner/repo)"` as the primary single setting (auto Git push, no manual clone), immediately verify connectivity with `git ls-remote` when saved, and mark `"Web checkout"` as `(Advanced / optional manual clone)`.
- **Option 9 (`Resume Active Run`):**
  - Show `"Publish / Retry GitHub Push"` whenever `via == "hybrid"` and `web_publish_state != "published"`.
- **Dashboard views & `_live_views()`:**
  - Guard `_live_views()` with a dedicated lock & private `sha_cache`.
  - Resolve per-segment `pub_sha` from `web_shards` when present; pass `web_configured` and `web_publish_state` to Dashboard.
  - Preserve sibling active runs when writing `dashboards/latest_dashboard.html` on `handoff()`.

#### [MODIFY] `core/story_dashboard.py`
- Lift filter, search, pagination, and expanded-segment UI state into per-run JS state (`runUiState`) so 15s live refreshes never kick the user back to Page 1 or collapse open cards.
- Fix disabled GitHub button text: `"GitHub MCP (Not published yet — Option 9 -> Publish)"` when `web_configured` is true vs `"GitHub MCP (Set web_repo in Settings)"` when unset; show GitHub status pill in header.

#### [MODIFY] `ui/dialogs/options_tabs/paths_tab.py`
- Update labels/hints on the synced Auto Story section so `GitHub Board Repo (owner/repo)` clearly states `(Auto Git push — no manual clone needed)` and `Local Web Checkout` states `(Optional / Advanced)`.

---

## Verification Plan

### Automated Tests (Windows / Python 3.12 `-B -W error::SyntaxWarning`)
1. **Real local-bare-remote Git-First integration tests** (in `tests/test_story_cli_resilience_and_ui.py`):
   - `test_managed_git_board_publish_and_collect_end_to_end`: create a local bare Git remote with `main`, publish a multi-segment Hybrid run through the managed bare cache (zero manual checkout, zero REST API calls!), simulate a Web AI pushing `results/<id>.txt` directly to `main`, and verify Collect fetches & validates it cleanly.
   - `test_managed_git_board_handles_concurrent_main_advance_and_empty_repo`: verify 3× rebase retry when `main` advances mid-push, AND initial push onto an empty bare repo.
   - `test_hybrid_ctrl_c_during_publish_preserves_local_agent_and_zip`: simulate `KeyboardInterrupt` during Git push and verify local `exchange/` + `zips/` remain 100% intact and `publish_web(run)` succeeds afterward.
   - `test_github_board_api_fallback_uses_inline_trees_and_subtree_collect`: verify the no-git REST API fallback makes **0** `POST /git/blobs` calls for 650 UTF-8 files (3 `POST /git/trees` calls), retries 409/422, and traverses subtrees without root `?recursive=1`.
   - `test_hybrid_batch_size_partitions_segments`: verify `#N` in Hybrid partitions `wXX` segments, not `bXX` parent batches.
   - `test_launcher_ux_web_board_display_overlap_warning_and_hld_i_dedup`: verify Main Menu shows `Web board` with `[OK · Git push]`, warns when `web_repo` overlaps `work_dir`'s Git remote, and does not double-count `Hld/I`.
   - `test_dashboard_preserves_ui_state_and_accurate_unpublished_label`: verify JS state persistence across live refreshes and accurate unpublished vs unset GitHub button labels.
2. **Exact test commands:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_story_cli_resilience_and_ui tests.test_story_workflow_headless_contract tests.test_story_family
   py -3.12 -B -W error::SyntaxWarning -m py_compile core/story_web.py core/story_dispatch.py core/story_workflow.py core/story_launcher.py core/story_dashboard.py core/story_reset.py ui/dialogs/options_tabs/paths_tab.py
   ```
3. **Rule 22 & architecture guard checks** + symbol index check (`--check`).

### Manual Verification
1. Launch `story.bat` → verify Main Menu shows `Web board [saved] ImaterialC/... [OK · Git push]` (no `Web repo [unset]`), shows the repo-overlap warning if `web_repo` matches `work_dir`, and shows `D` + `W` when runs are active.
2. Open Settings (`5`) → set `web_repo` → verify instant 1-second connectivity check feedback.
3. Run Option 1 → select target → Hybrid → verify the single **Pre-Flight Summary Card** (`W` / `B` / `G` toggles) → press Enter:
   - Verify 1-second Git preflight runs *before* extraction.
   - Verify local Agent + ZIP complete and save FIRST (`✓ Local jobs saved`).
   - Verify Git push uploads all files in **~5–15 seconds** with live progress and zero API rate limit.
   - Test `Ctrl+C` during push → verify local Agent + ZIP stay untouched and Option 9 → Publish pushes cleanly.
4. Open Dashboard (`D`) → search/filter/paginate/expand cards → click `Check Batch Health` → verify nothing resets.
