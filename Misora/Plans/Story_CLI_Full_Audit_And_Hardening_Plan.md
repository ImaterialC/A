# Misora Story Pipeline — Rev 3 (Final): Git-First Publishing, 22-Point UX & Reliability Overhaul, and Agent Token Optimization

> **Revision 3 (2026-12-30):** Incorporates all owner decisions (**Git-First `git commit` + `git push`**, **GitHub Push default `ON`** on the Pre-Flight Card, **removal of the obsolete episode/budget splitting prompt** from the interactive wizard), expands the audit to **26 total verified items** (12 core bugs + 10 newly discovered UX traps + 4 major Agent/Web token-efficiency upgrades), and is ready for execution upon approval.

---

## Goal Description

Three days of friction and repeated resets on Misora Story came from three stacked root causes:
1. **Broken GitHub transport:** Sending **9,478 sequential `POST /git/blobs` REST API calls** instead of `git commit-tree` + `git push` (which compresses 9,478 files into 1 packfile in ~5–15 seconds with **zero API rate limits** and **zero Collect truncation**).
2. **22 stacked reliability & UX traps:** From `Ctrl+C` wiping freshly-built local Agent/ZIP jobs, to 6–7 repetitive prompts, double-scanning 10,745 files, Settings kicking you back to Main Menu after every single edit, `Master DB [off] (disabled via --no-db)` lying when `--no-db` wasn't passed, 280 official empty CDN files interrupting multi-type runs mid-way, and Cancel/Undo dumping 7,184 episode IDs (57,000 chars) into the terminal.
3. **Hidden Agent token waste:** Re-emitting ~582–682 bytes per speaker on **every single episode boundary**, splitting 130–150 line episodes into 2 full LLM turns, repeating identical instructions across `PROMPT.txt`/`AGENTS.md`/`BATCH_RULE`, and uploading **1,716 duplicate `AGENTS.md`/`PROMPT.txt` files** onto GitHub.

---

## Complete 26-Item Master Ledger

### A. Core Transport & Reliability Bugs (12 items)

| ID | Severity | File(s) | Problem & Fix |
|---|---|---|---|
| **BUG-01** | **CRITICAL** | `core/story_web.py` | **9,478 sequential `POST /git/blobs` calls.** → Replace primary engine with **Managed Bare Git Cache** (`.local/web_cache/<owner>__<repo>.git`: `git commit-tree` + `git push`, 0 API calls, ~5–15s). Fix REST API fallback to use inline `POST /git/trees` (300 files / ≤4 MiB per req). |
| **BUG-02** | **CRITICAL** | `core/story_dispatch.py`, `core/story_web.py` | **`Ctrl+C` during GitHub publish deletes local Agent + ZIP jobs.** → Commit local `exchange/` + `zips/` + `lib.persist(updated)` **FIRST**, completely outside remote push. On `Ctrl+C` or network drop, local jobs stay 100% intact and push can be retried anytime via Option 9 / `publish-web`. |
| **BUG-03** | **CRITICAL** | `core/story_web.py` | **Collect API fails with `truncated: true`** (`?recursive=1` on repo root). → Primary Git-First Collect uses `git fetch` + `git ls-tree` (zero truncation ever). API fallback walks `Misora/<run>/<hex>/<shard>` subtrees without root `?recursive=1`. |
| **BUG-04** | **CRITICAL** | `core/story_web.py`, `core/story_launcher.py` | **Opaque errors & late auth failure.** → Run 1-second `git ls-remote` preflight check *before* extracting 7,000+ episodes (and immediately when saving `web_repo` in Settings). Surface exact redacted Git stderr / GitHub JSON `message` + `Retry-After`. |
| **BUG-05** | **HIGH** | `core/story_launcher.py` | **Main Menu lies `Web repo [unset]`** even when `web_repo` is set, and Option 9 hides publish on partial runs. → Show `Web board [saved] <slug> [OK · Git push]`, hide `Web git` unless explicitly set, warn if `web_repo` overlaps `work_dir`'s Git remote, and always show `Publish / Retry GitHub Push` in Option 9 when unpublished. |
| **BUG-06** | **HIGH** | `core/story_workflow.py` | **Single-threaded 6,904-episode `prepare()` bottleneck** even milliseconds after `dispatch()` just created the run. → Skip redundant same-call replay after `dispatch()`, and parallelize `replay()` across up to 8 threads on `collect`/`apply`/`resume`/`publish-web`. |
| **BUG-07** | **HIGH** | `core/story_launcher.py` | **Double-scan on Main Menu → Option 1/2/3/4/6/9** and unnecessary full rescans after read-only actions (`D`, `4`, `5 -> Back`). → Reuse fresh scan state / skip redundant LipSync re-inspection and avoid rescanning when nothing mutated. |
| **BUG-08** | **HIGH** | `core/story_dispatch.py` | **`partition_nested_hybrid` applied `batch_size` to parent Agent batch (`bXX`)** instead of Web/ZIP segment (`wXX`). → Fix CLI `--batch-size` on Hybrid to partition `wXX` segments cleanly while removing the obsolete interactive prompt completely (see UX-15). |
| **BUG-09** | **MEDIUM-HIGH** | `core/story_dashboard.py`, `core/story_launcher.py` | **4 Dashboard bugs:** (a) `handoff()` overwrites `latest_dashboard.html` with 1 run, erasing sibling active runs; (b) 15s live refresh resets filters/search/pages/expanded cards; (c) `_live_views()` shares unsynchronized `sha_cache`; (d) disabled GitHub button lies `"Set web_repo in Settings"` when `web_repo` IS set. → Fix all 4. |
| **BUG-10** | **MEDIUM** | `core/story_web.py`, `core/story_launcher.py` | **Multi-shard `pub_sha` mismatch.** → Git push produces 1 clean commit SHA for all shards; API fallback stores per-shard `web_shards[sid]["pub_sha"]` and resolves each segment's exact commit SHA. |
| **BUG-11** | **MEDIUM** | `core/story_web.py` | **Zero retry on concurrent `main` advance / transient errors.** → Auto-retry up to 3× on non-fast-forward `git push` (and HTTP 409/422 + 502/503/504/429 in API fallback). |
| **BUG-12** | **MEDIUM** | `core/story_launcher.py` | **`Hld/I` double-counts episodes** present in both `lib.busy` and `lib.isolations`. → Deduplicate via SID set union. |

---

### B. Additional Deep UX Traps Found (10 items: UX-13..UX-22)

| ID | File(s) | Stupid UX Trap Found | Clean Fix |
|---|---|---|---|
| **UX-13** | `core/story_launcher.py:955, 1328` | **`Master DB [off] - (disabled via --no-db)`** printed even when user NEVER passed `--no-db` (just because no DB file was auto-found). | Distinguish `[auto] - (not found — optional)` vs `[saved] - (disabled in Settings)` vs `[cli] - (disabled via --no-db)`. |
| **UX-14** | `core/story_launcher.py:1349-1370` | **Full 10,745-file rescan after read-only actions** (`4. Browse`, `D. Dashboard`, `5. Settings -> Back`, invalid key). | Only trigger workspace rescan after actions that actually mutate state (`1/2/3/5-changed/6/7/8/9/10/11`). |
| **UX-15** | `core/story_launcher.py:246-256` | **Obsolete `Web/ZIP segment token budget [default 45000] or #N episodes >` prompt** on every single Hybrid/ZIP/Web dispatch. | **DELETE from interactive wizard completely!** Auto-use configured token budgets (editable in `5. Settings` / Desktop Options) and display them read-only on the Pre-Flight Card. |
| **UX-16** | `core/story_launcher.py:258, 509, 566` | **6–7 separate prompts before creating a run** (`Target` → `Queue all?` → `Formatting` → `Dispatch Mode` → `Budget/#N` → `Publish to GitHub?`). | Collapse into **3 clean steps**: `1. Target` → `2. Mode` → **`3. Single Pre-Flight Summary Card`** (`[Enter] Start \| W=Wrap \| B=Auto Box \| G=GitHub ON/OFF \| 0=Cancel`) with **GitHub Push default `ON`** when `web_repo` is set! |
| **UX-17** | `core/story_launcher.py:1135-1198` | **Option 2 hides Watch Live when only 1 run is active**; **Option 9 launches a new browser tab EVERY time you open Option 9** (even just to cancel or push!). | Make Option 2 always offer `Collect & Apply`, `Watch Live`, `Watch + Auto-Apply` consistently; in Option 9 show a clean terminal status summary + explicit `Open Dashboard` action instead of auto-spawning browser tabs. |
| **UX-18** | `core/story_launcher.py:108-193` | **`5. Settings / Paths` exits to Main Menu after EVERY SINGLE edit** (forcing a full rescan just to change 2 settings!). | Loop inside `_settings()` until `0 Back`, reloading config instantly in-place after each edit; immediately run 1-sec `git ls-remote` verification when saving `web_repo`. |
| **UX-19** | `core/story_launcher.py:854-863`, `core/story_workflow.py:786-803` | **280 official empty ADV CDN files interrupt multi-type runs mid-way** and default to `[0]` (Keep as Held forever!). | Auto-verify `no_translatable_lines` / `no_text_asset` holds against official manifest MD5 silently (read-only, ~1s): mark official matches as `Proven` automatically (`cdn_non_translatable.json`) and **ONLY prompt the user** if any file is actually corrupt / MD5-mismatched / suspect! |
| **UX-20** | `core/story_launcher.py:710-748, 1054-1064, 1365` | **Main Menu is ~50 lines tall** (pushes Workspace/Inventory off screen), hides active `W` (Watch Live) shortcut, and **immediately scrolls away run summaries/errors** when looping back to Main Menu. | Compact 1-line-per-option Main Menu showing `D` (Dashboard) & `W` (Watch Live) when active runs exist; add a clean `Press Enter to return to Main Menu...` pause after completing mutating/report actions (interactive TTY only) so summaries & errors are never wiped off screen. |
| **UX-21** | `core/story_workflow.py:1360` | **Cancel/Undo dumps ALL 7,184 episode IDs** (`57,000+ chars`) onto the screen, burying `Confirm [y/N]`. | Show first 8 IDs + `... (+7,176 more)`. |
| **UX-22** | `core/story_reset.py:19-24, 180-220` | **Reset Option 2 wipes `cdn_non_translatable.json`** (forcing re-verification of the same 280 empty CDN files), and Reset Option 1 leaves deleted runs inside `dashboards/latest_dashboard.html`. | Keep `cdn_non_translatable.json` in `scope="work"` (only wipe in `scope="all"`), include `web_cache` in `scope in ("work", "all")`, and clear/refresh `latest_dashboard.html` on active-run deletion. |

---

### C. Agent & Web Token-Efficiency Upgrades (4 items: TOK-01..TOK-04)

| ID | Estimated Savings | File(s) | Exact Optimization (Zero Persona / Quality Loss) |
|---|---|---|---|
| **TOK-01** | **~60–80% fewer speaker tokens** (~60k–80k tokens saved per 100-ep batch) | `core/story_worker.py:600-668` | Measured live glossary: each voiced speaker profile averages **582 bytes** (max 682 bytes). Currently `ep_changed` wipes ALL `seen["speakers"] = []` on **every single episode boundary**, dumping ~3 KB of identical Pecorine/Kokkoro/Karyl profiles every turn! **Fix:** Track per-speaker `spk_step[id]` in `.worker_seen.json`. Emit full profile on first appearance in session, then only re-emit full profile when that speaker hasn't appeared for `>= 12` steps (`_SPEAKER_STALE_STEPS = 12`). On episode change for recently-seen `third_person_name` speakers, emit a tiny ~15-byte reminder `["spk_pin", {"1058": "Pecorine (3rd-person)"}]` instead of 600 bytes. |
| **TOK-02** | **~25–35% fewer Agent turns** (cuts repeated context replay) | `core/story_worker.py:433-434, 687-695` | Currently `_WINDOW_MAX_LINES = 120`, `_WINDOW_MAX_CHARS = 6000`. A 145-line episode (~3,200 chars) splits into 2 full LLM turns (`120 + 25` stub). **Fix:** Add **smart tail-absorption** in `_window()`: if total remaining pending lines `<= 150` and chars `<= 7500`, finish the episode in **1 turn** instead of leaving a tiny ≤30-line stub turn! |
| **TOK-03** | **~35–45% fewer instruction tokens + `-1,716` junk GitHub files** | `core/story_dispatch.py:33-135`, `core/story_web.py:478-492` | (a) Deduplicate & tighten `PROMPT`, `AGENTS.md`, `BATCH_RULE`, and `_web_prompt()` into ultra-lean zero-fluff directives (retaining exact `PERSONA` and `third_person_name` mandates). (b) On GitHub board publish, write **1 shared `WORKER_RULES.md`** at run root (`Misora/<run>/<hex>/WORKER_RULES.md`) instead of 858 duplicate `AGENTS.md` + 858 `PROMPT.txt` files (**cuts 9,478 files → ~7,762 files** = -18% repo bloat!), and set `web_url` to `.../tree/main/<prefix>`. |
| **TOK-04** | **Cleaner, smaller wire context** (100% replay-compatible) | `core/story_worker.py:857-863` | Keep `narrative_packet()` unchanged so existing runs/replays stay 100% compatible, while ensuring `prev` context uses short English speaker names when `speaker` is resolved, and `tok`/`terms` session-delta cache persists across episode boundaries (never wiped). |

---

## Pre-Flight Summary Card Preview (UX-16)

Instead of 6–7 disjointed prompts, `Option 1` becomes **3 crisp steps**:
1. **Target** (`1` New / `2` All untranslated / `3` Specific)
2. **Dispatch Mode** (`1` Agent / `2` Hybrid / `3` ZIP / `4` Web) — *no budget/#N prompt!*
3. **One Pre-Flight Summary Card** (with live toggles + 1-sec Git preflight right on Enter):

```text
------------------------------------------------------------------
  Ready to Dispatch (3 types · 8,025 episodes)
  ADV      7,184 episodes  |  Wrap: ON  |  PA-04 Auto Box: ON
  LipSync    488 episodes
  Movie      353 episodes
  Mode     Hybrid  (Agent 400k tok · Web/ZIP 45k tok · from Settings)
  GitHub   ImaterialC/Misora-Board  [ON · via Git push]
  [!] Note: web_repo matches work_dir Git remote (consider a dedicated board repo)
------------------------------------------------------------------
  [Enter] Start  |  W=Wrap  |  B=Auto Box  |  G=GitHub ON/OFF  |  0=Cancel
Confirm >
```

---

## Architecture Flow (Git-First + Local-First)

```mermaid
flowchart TD
    U["story.bat -> 1. Target -> 2. Mode -> 3. Pre-Flight Card (GitHub ON)"] --> PF{"GitHub ON?"}
    PF -->|"Yes"| AUTH["1-sec Preflight: git ls-remote\n(fail fast BEFORE extraction)"]
    PF -->|"No"| EXT["Extract Episodes (16 CPUs)\n+ Silent auto-verify official empty CDN holds"]
    AUTH -->|"OK"| EXT
    EXT --> LOCAL["Commit Local Agent Batches + ZIPs FIRST\n& persist run record"]
    LOCAL -->|"✓ Local jobs permanently safe"| PUSH{"GitHub ON?"}
    PUSH -->|"No"| DASH["Open Unified Dashboard\n(preserves all active runs)"]
    PUSH -->|"Yes (git CLI — Default)"| GIT["Managed Bare Cache (.local/web_cache/<slug>.git)\n1. fetch --depth=1 --filter=blob:none main\n2. read-tree + add + write-tree + commit-tree\n3. git push --progress (1 packfile, ~5-15s, 3x rebase retry)"]
    PUSH -->|"Yes (no git — Fallback)"| API["Fixed REST API: Inline POST /git/trees\n(300 files / <=4 MiB, per-shard commit)"]
    GIT -->|"Success"| DONE["Persist web_publish_state='published' + pub_sha"] --> DASH
    GIT -->|"Ctrl+C / Network Drop"| SAFE["Local Agent + ZIP stay 100% INTACT!\nPush anytime via Option 9 -> Publish to GitHub"]
```

---

## User Review Required

> [!WARNING]
> **Reminder about `ImaterialC/Misora-Reference` overlap**
> Your `misora_config.json` currently has both `work_dir = D:\Reference\Misora-Reference` and `web_repo = ImaterialC/Misora-Reference`. With Git-First push, pushing 8,025 episodes takes only ~5–15 seconds, **but** it will commit ~7,760 story packet files onto `main` of `ImaterialC/Misora-Reference` (mixing story jobs with your documentation/reports repo). We strongly recommend switching `web_repo` in `5. Settings` to a dedicated board repo (e.g. `ImaterialC/Misora-Board`), though our code works cleanly with either and will display a non-blocking warning when an overlap is detected.

---

## Proposed File Changes

### 1. `core/story_web.py`
- Implement **Managed Bare Git Board** (`_managed_cache_dir`, `preflight_git_board`, `detect_git_remote_slug`, `_publish_managed_git`, `_collect_managed_git`) using private `GIT_INDEX_FILE`, `git commit-tree`, `git push --progress` (streaming real progress to stderr), 3× non-fast-forward rebase retry, and empty-repo root commit support.
- Route `_publish_packets()` and `_web_results()` as: `web_repo_dir` (explicit manual checkout) → **Managed Bare Git** (default when `web_repo` + `git` CLI available) → **Fixed `GitHubBoard` REST API** fallback (inline `POST /git/trees` 300 files / ≤4 MiB, 0 `POST /git/blobs` for UTF-8, per-shard commits + checkpoints, 409/422 & 502/503/504/429 retry, diagnostic error parsing, subtree `list_tree_blobs()` without root `?recursive=1`).
- Write **1 shared `WORKER_RULES.md`** at run root (`base/WORKER_RULES.md`) instead of per-segment `AGENTS.md` + `PROMPT.txt` (cutting ~1,716 junk files on large runs); set `web_url` to `.../tree/main/<prefix>`.
- Update `publish_web(lib, run)` to allow publishing/retrying any active Hybrid run with `web_publish_state != "published"`.

### 2. `core/story_dispatch.py`
- **Local-First commit order in `send()`:** Commit local `exchange/` + `zips/` and `lib.persist(updated)` **before** calling `_publish_packets()` for Hybrid runs; catch `KeyboardInterrupt` cleanly without rolling back local work.
- Fix `partition_nested_hybrid()` so CLI `--batch-size` partitions nested segments (`wXX`), not parent Agent batches (`bXX`).
- Tighten `PROMPT`, `AGENT`, `DIRECT`, `_web_prompt()`, and `render_agents_md()` into ultra-lean zero-fluff directives preserving all `PERSONA` and `third_person_name` rules.

### 3. `core/story_worker.py`
- **Per-speaker staleness refresh (`_SPEAKER_STALE_STEPS = 12`):** Replace `seen["speakers"] = []` wipe-on-every-episode with per-speaker step tracking + tiny `spk_pin` reminder for `third_person_name` speakers on episode changes (**~60–80% speaker token savings**).
- **Smart tail-absorption in `_window()`:** Allow up to `_WINDOW_TAIL_MAX_LINES = 150` / `_WINDOW_TAIL_MAX_CHARS = 7500` when the remaining episode fits in 1 turn (eliminates tiny stub turns).
- Tighten `BATCH_RULE` (keeping exact `PERSONA` + `third_person_name` contract) and resolve English speaker names in `prev` context.

### 4. `core/story_workflow.py`
- Skip redundant full replay inside `prepare()` when `dispatch()` just created the run in the same call; parallelize `replay()` across up to 8 threads via `parallel_map` on `collect`/`apply`/`resume`/`publish-web`.
- Auto-verify `no_translatable_lines` / `no_text_asset` holds against official manifest MD5 silently in `dispatch()` before prompting (prompt ONLY if any file fails MD5 / is corrupt / suspect!).
- Truncate `remove()` episode list preview to 8 IDs + `... (+N more)`.

### 5. `core/story_reset.py`
- Include `web_cache` in `scope in ("work", "all")`; preserve `cdn_non_translatable.json` in `scope == "work"` (only wipe in `scope == "all"`); clean up stale `dashboards/latest_dashboard.html` when active runs are removed.

### 6. `core/story_launcher.py`
- Compact Main Menu showing `Web board [saved] <slug> [OK · Git push]`, honest `Master DB` status (no false `--no-db`), repo-overlap warning, deduplicated `Hld/I`, Active Run GitHub badges, and visible `D` + `W` shortcuts.
- Remove the obsolete `Web/ZIP segment token budget or #N episodes >` interactive prompt completely.
- Replace scattered prompts with the **Unified Pre-Flight Summary Card** (GitHub default **ON**, live `W`/`B`/`G` toggles, 1-sec `git ls-remote` preflight before extraction).
- Loop `_settings()` until `0 Back` with immediate `git ls-remote` check when saving `web_repo`.
- Fix Option 2 (always show Watch Live / Watch + Auto-Apply even with 1 active run) and Option 9 (don't auto-pop browser tab on entry; always show `Publish / Retry GitHub Push` when unpublished).
- Eliminate redundant rescans after read-only menu actions; add interactive `Press Enter to return to Main Menu...` after action summaries; make `_live_views()` thread-safe and preserve sibling active runs in `latest_dashboard.html`.

### 7. `core/story_dashboard.py` & `ui/dialogs/options_tabs/paths_tab.py`
- Persist per-run Dashboard UI state (`batchFilter`, `batchPage`, `batchSearch`, `selectedStatus`, `epPage`, `epSearch`, `allExpanded`, `expandedBatches`) across live health refreshes.
- Distinguish unpublished vs unset GitHub button labels + show GitHub status pill in header.
- Clarify Desktop Options `Paths` tab labels (`GitHub Board Repo (owner/repo)` = primary auto Git push; `Local Web Checkout` = optional/advanced).

---

## Verification Plan

### Automated Tests (`py -3.12 -B -W error::SyntaxWarning`)
- Update & add comprehensive tests in `tests/test_story_cli_resilience_and_ui.py` covering:
  1. End-to-end **Managed Bare Git Board** publish + collect against a real local bare Git remote (including concurrent `main` advance 3× retry and empty repo root commit, 0 API calls!).
  2. Hybrid `Ctrl+C` (`KeyboardInterrupt`) during publish preserves 100% of local `exchange/` + `zips/` and allows `publish_web(run)` retry.
  3. REST API fallback: 0 `POST /git/blobs` calls for 650 UTF-8 files (3 `POST /git/trees` calls), 409/422 retry, and non-truncated subtree Collect.
  4. Agent token efficiency: per-speaker staleness refresh (no 600B re-dump on consecutive episodes, full refresh after 12 steps, tiny `spk_pin` for `third_person_name`), smart tail-absorption (140-line episode finishes in 1 window instead of 2), and 1 shared `WORKER_RULES.md` on GitHub.
  5. UX fixes: honest `Web board` + `Master DB` display, repo-overlap warning, deduplicated `Hld/I`, silent auto-verification of official empty CDN holds, truncated `remove()` output, and Dashboard JS state persistence.
- Run full Story test suites + compile check + Rule 22 check + symbol index `--check`:
  ```powershell
  py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_story_cli_resilience_and_ui tests.test_story_workflow_headless_contract tests.test_story_family
  py -3.12 -B -W error::SyntaxWarning -m py_compile core/story_web.py core/story_dispatch.py core/story_workflow.py core/story_worker.py core/story_launcher.py core/story_dashboard.py core/story_reset.py ui/dialogs/options_tabs/paths_tab.py
  ```

### Manual Verification
1. Open `story.bat` → verify compact Main Menu fits on screen, shows `Web board [saved] ... [OK · Git push]`, honest `Master DB`, and `D`/`W` shortcuts.
2. Open `5. Settings` → adjust settings in one loop without being kicked out to Main Menu; verify instant `git ls-remote` check on `web_repo`.
3. Run `1. Start` → `All untranslated` → `Hybrid` → confirm on the **1 Pre-Flight Summary Card** (no budget/#N prompt!) → watch silent empty-hold verification + local Agent/ZIP save + **~5–15s Git push** with live progress.
4. Test `Ctrl+C` during push → verify local jobs stay 100% intact and Option 9 → `Publish / Retry GitHub Push` succeeds cleanly.
5. Open Dashboard (`D`) → filter/page/expand cards → click `Check Batch Health` → verify nothing resets.
