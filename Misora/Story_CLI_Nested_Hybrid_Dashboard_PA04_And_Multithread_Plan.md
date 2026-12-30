# Implementation Plan (Rev 3 — 3-Session Phased Roadmap) — Misora Auto Story Overhaul

## Goal Description

Deliver all requested upgrades to **Misora Auto Story** directly in `D:\Misora-Editor` on `main` (no separate worktree), split cleanly into **3 focused, independently verifiable sessions** so every session ends with green tests and zero half-finished risk:

1. **Session 1 — True Multi-CPU Parsing (24-Thread PC), Pipelined Kyouka Sync & Strict Character Persona Enforcement (`2026-12-30` Glossary v4)**
2. **Session 2 — Mimi-Parity Nested 2-Tier Hybrid (`b01..bM` → `w01..wN`), `@GitHub MCP Server` Direct API Board & Strictly 1 Unified HTML Dashboard**
3. **Session 3 — PA-04 Auto Insert Continuation Box (`>3` Lines) + Bidirectional Desktop GUI ↔ CLI Settings Sync + Final Verification Gate**

---

### Deep Audit of Character Persona Gaps (`2026-12-30` Glossary v4)

Direct inspection of `C:\[Gacha]\PriconneRe-TL\docs\glossary\characters.json` (updated `2026-12-30`) shows **376 characters**, **261 full `voice` profiles** (**261/261** include quoted reference dialogue examples `"..." / "..."`, **260/261** include explicit `Avoid:` prohibitions), and **`self_ref_style`** (`first_person`: 116, `third_person_name`: 11, `mixed`: 11).

Current Misora code has **4 persona enforcement leaks** that cause Agent and Web workers to drift into generic English:
1. **Dropped voice fields (`core/glossary_v4/worker.py:187`):** Only `tone`, `calls_yuuki`, and `tl_guidance` are emitted — **`first_person_jp`** and **`speech_markers_jp`** (signature catchphrases/speech tics like Kyaru's `うにゃ`/`あんた`/`ぶっ殺`) are silently dropped before packets are built.
2. **Forever-suppressed speaker personas (`core/story_worker.py:553`):** `.worker_seen.json` puts every speaker ID into `seen["speakers"]` permanently across the entire run. In a 100-episode Agent batch, a character's persona & examples are shown **once on Batch 1** and **never shown again for the next 299 batches**, so after context growth/compaction the model forgets the character's voice.
3. **Weak prompt & missing `BATCH_RULE` enforcement (`core/story_worker.py:396`, `core/story_dispatch.py:29-33`):** `BATCH_RULE` never mentions speaker personas, `self_ref_style`, `Avoid:`, or reference dialogue examples; `PROMPT` only has a passing 5-word clause.
4. **No mechanical persona review check (`core/story_worker.py`):** Clear mechanical persona breaks (e.g., a `third_person_name` character using first-person `"I"` / `"I'm"` in non-quoted dialogue, or leaking `avoid` spellings) are not flagged in review reports.

---

### Full Problem-to-Solution Map Across All 3 Sessions

| Area | Current Defect | Target Fix | Session |
|---|---|---|---|
| **Character Persona Fidelity** | Drops `first_person_jp`/`speech_markers_jp`; suppresses personas forever in `.worker_seen.json`; weak `BATCH_RULE`/`PROMPT`; no drift flags. | Emit full voice profile (`first_person_jp`, `speech_markers_jp`, `tone`, `calls_yuuki`, `tl_guidance` + examples + `Avoid:`, `self_ref_style`); re-emit personas at every episode start & every 8 batches; enforce strict persona & example matching in Agent/Web/ZIP prompts; add non-blocking persona drift flags. | **Session 1** |
| **Multi-CPU Parsing (24 Threads)** | 1 thread (or 4 GIL threads) across `dispatch`, LipSync `inspect`, `apply`, and Tool 1/2 `Audit`; 6,904× `deepcopy(resolution)`; 27k+ redundant `checked()` walks; double `.packet` disk writes; thread-unsafe `redirect_stdout`. | `core/story_parallel.py` **`ProcessPoolExecutor`** defaulting to `min(16, max(2, os.cpu_count() - 2))` (**16 processes** on 24-thread CPU; configurable `1..24`; threshold `>= 8`) across all 4 UnityPy engines + Glossary/packet caching + verified `os.scandir()` cache + single-pass `.packet` write. | **Session 1** |
| **Kyouka Batch Download + Parsing** | Monolithic 6,904-bundle download call; waits 100% before verifying MD5 serially; parses only later. | **Pipelined Producer-Consumer Streaming (`sync_cdn`)**: chunks downloads at `150` bundles/chunk; submits Chunk `k` non-blocking to the 16-core `ProcessPoolExecutor` (MD5 + LipSync cache + ADV/Movie pre-parse cache) **while Kyouka immediately downloads Chunk `k+1`**. | **Session 1** |
| **Mimi-Parity Nested Hybrid** | Flat 1-tier 45k-token slicing → 781 tiny Agent folders + 781 ZIPs + 781 broken buttons. | **Nested 2-Tier Hybrid (`b01..bM` → `w01..wN`)**: large parent Agent batches (`400k` tok, 1 folder per `bXX`), nested small Web/ZIP segments (`45k` tok), `worker.py --segment wXX`, and `.collected_episodes.json` convergence. | **Session 2** |
| **GitHub MCP & Zero Manual Push** | Missing `@GitHub MCP Server`, forbade direct `main` commits, demanded pristine local git clone on `main`. | Mimi-parity **`@GitHub MCP Server`** prompt (overrides external Git rules, **1 `push_files` call directly to `main`** with conflict retry; collector still reads `main` & `misora/<run>/wXX|bXX`) + **Direct GitHub REST API sharded publisher/collector** (1,500 ep / 300 tree entries; zero local clone needed; local `web_repo_dir` drops dirty-tree blocker). | **Session 2** |
| **Single Unified HTML Dashboard** | Created `dashboards/<run>/story_dashboard.html` per run + `latest_dashboard.html` (4+ HTMLs); flat button wall hiding ZIP/Web; silent open failure. | **STRICTLY 1 HTML FILE** (`dashboards/latest_dashboard.html`, **0** per-run HTML folders) + read-only `127.0.0.1` `StoryDashboardServer` + multi-family tabs + collapsible `bXX → <details> wYY` with all 3 lane buttons + paginated 50-row Episodes table + Windows `os.startfile`/`webbrowser.open` + loud warning + Main Menu `D` shortcut. | **Session 2** |
| **Auto Word Wrap & PA-04 Auto Insert Box** | `word_wrap` hidden in `5 Settings`; `PA-04` never wired into `story_apply`; Desktop GUI settings disconnected from `story.bat`. | Persistent `story_workflow.auto_insert_box` (`>3` lines via `split_wrapped_lines_into_boxes` + `insert_continuation_box` in reverse `box_idx` order, hazard-skip, `DEF-01` reopen check, `misora_artificial_boxes.json` registry), Main Menu / `5 Settings` / `1 Start` ADV toggle, plus **full bidirectional Desktop GUI ↔ CLI sync** in `Options -> Paths & Folders`. | **Session 3** |

```mermaid
flowchart LR
    S1["SESSION 1<br/>16-Core Multi-CPU Engine<br/>Pipelined Kyouka Sync<br/>Strict Persona Enforcement"] --> S2["SESSION 2<br/>Mimi Nested Hybrid bXX->wYY<br/>@GitHub MCP Direct API<br/>Strictly 1 Unified HTML + Live Server"]
    S2 --> S3["SESSION 3<br/>PA-04 Auto Insert Box (>3L)<br/>GUI <-> CLI Options Sync<br/>Final Gate & Symbol Index"]
```

---

## User Review Required

> [!IMPORTANT]
> **1. Recommended 3-Session Execution Cadence:**
> Because this spans 7 subsystems (~16 files across Core, Worker, Web/GitHub API, Dashboard, Launcher, and Desktop GUI), executing in **3 sequential sessions (Session 1 → Session 2 → Session 3)** ensures each milestone is fully implemented, unit-tested, verified against Rule 22 / zero-`core.*` worker / `0` `.pyc`, and cleanly delivered before moving to the next. Confirm if you want to start **Session 1** first right after approval!

> [!IMPORTANT]
> **2. Git Commit Policy (`D:\Misora-Editor`):**
> Your initial prompt requests committing directly on `main` in `D:\Misora-Editor`, while `.agents/rules/misora-reference-delivery.md` normally leaves `D:\Misora-Editor` uncommitted.
> **Default upon Proceed:** Commit cleanly on `main` at the end of each verified session (never touching pre-existing unstaged `AGENTS.md`) and publish each session's report to `D:\Reference\Misora-Reference` + `ImaterialC/A`. Tell me if you prefer `D:\Misora-Editor` left uncommitted instead.

> [!NOTE]
> **3. Persona Enforcement Strictness Policy:**
> - **Hard prompt contract + fresh context:** Every Agent/Web/ZIP prompt mandates following each speaker's `tone`, `calls_yuuki`, `self_ref_style`, `first_person_jp`, `speech_markers_jp`, `Avoid:`, and matching the exact cadence of the quoted reference examples in `tl_guidance`; personas re-emit at every episode start and every 8 batches.
> - **Non-blocking audit flags (never false-positive quarantine):** Mechanical checks (e.g., `third_person_name` speaker using unquoted first-person `"I"`/`"I'm"`) are recorded as **review flags** (`flags_by_id`) rather than hard-rejecting valid quoted speech, avoiding false isolations while giving full visibility.

---

## Proposed Changes

---

### SESSION 1 — True 16-Core Multi-CPU Engine, Pipelined Kyouka Sync & Strict Character Persona Enforcement

#### [NEW] [story_parallel.py](file:///d:/Misora-Editor/core/story_parallel.py)
Pure-stdlib parallel engine (Rule 22 compliant: zero `tkinter`/`UnityPy` at import time):
- `default_cpu_workers(configured: int = 0) -> int`: respects explicit `configured > 0` (`story_workflow.workers`), else `MISORA_STORY_WORKERS`, else `max(2, min(16, (os.cpu_count() or 4) - 2))` (**16 parallel processes** on 24-thread CPU).
- `parallel_map(...)`: bounded `ThreadPoolExecutor` with per-item watchdog timeout, input order preservation, and Ctrl+C-safe non-deadlocking shutdown.
- `parallel_process_map(...)`: spawns `ProcessPoolExecutor` when `allow_processes and len(items) >= 8 and workers > 1` with one-time worker `initializer`; falls back cleanly to `parallel_map` when `< 8`, when unit-test mocks are active, or on spawn error.
- Top-level picklable workers (lazy imports inside child process): `_extract_episode_worker`, `_verify_and_parse_synced_bundle_worker`, `_inspect_lipsync_worker`, `_rebuild_episode_worker`, `_inspect_installed_bundle_worker`.

#### [MODIFY] [story_bundle.py](file:///d:/Misora-Editor/core/story_bundle.py)
- Guard `redirect_stdout(io.StringIO())` (line 124) to run only on `threading.current_thread() is threading.main_thread()`, fixing the global `sys.stdout` thread race.
- Lock lazy `bundle_io.get_unitypy()` initialization.

#### [MODIFY] [worker.py](file:///d:/Misora-Editor/core/glossary_v4/worker.py)
- Cache derived read-only tables `(engine, people, voices, addresses)` in `_cached_engine_bundle(root, adapter)` under `_ENGINE_CACHE_LOCK`.
- Add `copy_snapshot: bool = True` kwarg to `Assignment.__init__` so host dispatch freezes `resolution` once and eliminates 6,904× `deepcopy(resolution)`.
- **Character Persona Enhancement (line 187):** Emit `first_person_jp` and `speech_markers_jp` alongside `en`, `pronoun`, `self_ref_style`, `tone`, `calls_yuuki`, and `tl_guidance` inside `profile` (keeping JSON compact by omitting empty lists/strings).

#### [MODIFY] [story_packet.py](file:///d:/Misora-Editor/core/story_packet.py)
- Cache `(homonyms, _nameplates)` per `(glossary.digest, adapter)` under a thread-safe lock.
- Add `copy_snapshot: bool = True` parameter on `build(...)` forwarded to `Assignment(...)`.
- Add compact `"persona_contract"` rule string inside generated packets whenever `packet.get("speakers")` is non-empty so Web/ZIP direct-mode workers ALWAYS see the persona mandate inside every packet file.

#### [MODIFY] [story_worker.py](file:///d:/Misora-Editor/core/story_worker.py)
*(Strictly zero `core.*` imports — pure stdlib only!)*
- **Per-Episode & Periodic Persona Re-Emission:** Track `seen["episode"]` and `seen["batch_count"]` in `.worker_seen.json`; reset `seen["speakers"]` whenever `sid` changes to a new episode **and** every 8 batches inside long episodes so active speakers' `tone`, `calls_yuuki`, `self_ref_style`, `first_person_jp`, `speech_markers_jp`, `Avoid:`, and reference examples stay fresh in context!
- **Strengthen `BATCH_RULE`:** Explicitly mandate adhering to each speaker's `speakers` persona profile (`tone`, `calls_yuuki`, `self_ref_style`, `speech_markers_jp`, `Avoid:`, and matching the exact voice/cadence of the quoted dialogue examples in `tl_guidance`).
- **Non-Blocking Persona Review Flags:** In host-side `audit_episode()` / review, flag mechanical persona slips (e.g., `self_ref_style == "third_person_name"` speaker using unquoted first-person `\b(?:I|I'm|I've|I'll|I'd|my|mine|myself)\b` in non-quoted dialogue) as review warnings in `flags` (never false-blocking valid quotes).

#### [MODIFY] [story_dispatch.py](file:///d:/Misora-Editor/core/story_dispatch.py) *(Session 1 persona prompt upgrade)*
- Strengthen `PROMPT` and `render_agents_md()` so BOTH Agent and Web/ZIP workers treat `speakers` persona profiles as binding: enforce `tone`, `calls_yuuki`, `self_ref_style` (`third_person_name` characters refer to themselves by name, not `"I"`), `speech_markers_jp`, `Avoid:` prohibitions, and consistency with the quoted reference examples in `tl_guidance`.

#### [MODIFY] [story_kyouka.py](file:///d:/Misora-Editor/core/story_kyouka.py) & [story_config.py](file:///d:/Misora-Editor/core/story_config.py)
- Add `DEFAULT_SYNC_CHUNK_SIZE = 150` and `max_chunk` parameter on `_bundle_chunks()`.
- Add `workers: int = 0` to `WorkflowPaths`, `normalize_workflow_config()`, and `save_workflow_config()`.
- **Pipelined Streaming `sync_cdn()`:** Always chunk Kyouka downloads into `150`-bundle batches. Open a persistent 16-core `ProcessPoolExecutor` (with `ThreadPoolExecutor` fallback when mocked/small) before the loop; submit Chunk `k` immediately (non-blocking) for parallel MD5 verification + LipSync inspection cache (`.local/lipsync_inspect_cache.json`) + ADV/Movie pre-parse cache (`.local/bundle_parse_cache.json`) **while Kyouka immediately downloads Chunk `k+1`**. Drain futures after final chunk and save caches + `kyouka_inventory.json` atomically.

#### [MODIFY] [story_workflow.py](file:///d:/Misora-Editor/core/story_workflow.py), [story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py), [installed_bundles.py](file:///d:/Misora-Editor/core/installed_bundles.py)
- Add `--workers` CLI flag (`story_workflow.py`).
- Add verified directory `os.scandir()` cache in `Library.scan()` (eliminates 27,000+ redundant `checked()` calls) + reuse scan episode rows in `_show_runs()`.
- Upgrade `_probe_workspace()` (`ThreadPoolExecutor(8)`) and `_scan_libraries()` (`ThreadPoolExecutor(3)`).
- Upgrade `Library.dispatch()` (16-core `ProcessPoolExecutor` + single-pass `.packet` write!), `Library.inspect()` (16-core `ProcessPoolExecutor`), `Library._apply_prepared()` (16-core parallel rebuild staging -> atomic main-thread publish), and `installed_bundles.py::Audit.parallel()` (configurable multi-CPU `ProcessPoolExecutor` with `ThreadPoolExecutor` fallback).

---

### SESSION 2 — Mimi-Parity Nested 2-Tier Hybrid, `@GitHub MCP Server` Direct API & Strictly 1 Unified HTML Dashboard

#### [MODIFY] [story_config.py](file:///d:/Misora-Editor/core/story_config.py)
- Add `DEFAULT_HYBRID_AGENT_TOKENS = 400000` (`MIN_AGENT_BATCH_TOKENS = 25000`, `MAX_AGENT_BATCH_TOKENS = 2000000`) and `hybrid_agent_tokens` in `WorkflowPaths`, `normalize_workflow_config()`, and `save_workflow_config()`.

#### [MODIFY] [story_worker.py](file:///d:/Misora-Editor/core/story_worker.py)
*(Zero `core.*` imports preserved!)*
- Add `COLLECTED_EPISODES_FILE = ".collected_episodes.json"` convergence reader (`{"version": 1, "collected_ids": [...]}`), automatically skipping already-collected episodes.
- Add `--segment <wXX>` CLI option on `batch` and `step` (`_out_wXX.txt` / `_out_wXX.json`, isolated `.worker_seen_<wXX>.json`).

#### [MODIFY] [story_dispatch.py](file:///d:/Misora-Editor/core/story_dispatch.py)
- Add `partition_nested_hybrid()` mirroring `D:\Leave-it-to-Mimi\src\mimi\ops\capacity.py`:
  - Parent Agent batches `b01..bM` (`hybrid_agent_tokens`, default `400k` tok) → **1 Agent folder per `bXX`** (`exchange/<run>/b01/`).
  - Child Web/ZIP/GitHub segments `w01..wN` (`hybrid_batch_tokens`, default `45k` tok, globally unique) → `zips/<run>/w01.zip..wN.zip`.
- Rewrite `_web_prompt()` to true Mimi-parity **`@GitHub MCP Server`** prompt:
  - Starts with `@GitHub MCP Server`.
  - Explicitly overrides external Git/coding/PR rules (no hidden blocker!).
  - Instructs **ONE single `push_files` call directly to `main`** (with conflict retry on latest `main` head; optional attached `wXX.zip` local-read shortcut) + strict persona compliance reminder.
- Parallelize `.packet` loading, token estimation, Agent folder writes, and ZIP compression via `story_parallel.parallel_map`.
- Add `sync_collected_episodes(lib, run)` writing `.collected_episodes.json` atomically into affected `exchange/<run>/bXX/` folders.

#### [MODIFY] [story_web.py](file:///d:/Misora-Editor/core/story_web.py)
- Add stdlib `urllib` **`GitHubBoard`** Direct REST API client (modeled directly on `D:\Leave-it-to-Mimi\src\mimi\ops\github.py`):
  - Auto-auth via `MISORA_GITHUB_TOKEN` / `GITHUB_TOKEN` / `GH_TOKEN` → Windows Credential Manager → `git credential fill` → `gh auth token`.
  - Automatic sharding (`SHARD_MAX_EPISODES = 1500`, `TREE_BATCH_MAX_ENTRIES = 300`) — **zero local git checkout needed, zero manual commit/push**.
  - Collects from BOTH `main` AND `misora/<run>/<wXX|bXX>` branches.
- Keep local `web_repo_dir` fallback AND remove the unnecessary dirty-working-tree blocker on private-index publication; update `_fetch_web_refs()` regex to `r"[bw][0-9]{2,}"`.

#### [MODIFY] [story_dashboard.py](file:///d:/Misora-Editor/core/story_dashboard.py) & [story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py)
- **STRICTLY 1 SINGLE HTML FILE (`dashboards/latest_dashboard.html`)** — stop creating `dashboards/<run_id>/story_dashboard.html` directories completely!
- Add read-only `127.0.0.1:0` **`StoryDashboardServer`** (stdlib `ThreadingHTTPServer`, `X-Misora-Token` + `Sec-Fetch-Site: same-origin` + `405` on non-GET, started/stopped by `_launcher()`).
- Replace broken `_MULTI_PAGE` with Mimi-style unified tabbed dashboard (`ADV` / `LipSync` / `Movie`, `Check Batch Health` + 15s auto-refresh, status filters, search, `Expand All / Collapse All Segments`, parent `b01..bM` cards with collapsible `<details> Nested Web AI Segments (w01..wN)` and all 3 lane buttons, paginated 50-row Episodes table).
- Fix `open_dashboard()` on Windows (`os.startfile` → `webbrowser.open` fallback + loud warning, never silent) + suppress noisy per-run `Dashboard:` lines during multi-type dispatch + add 1-keypress **`D  Open Dashboard (HTML)`** in Main Menu.

---

### SESSION 3 — PA-04 Auto Insert Box (`>3` Lines) + Bidirectional Desktop GUI ↔ CLI Settings Sync

#### [MODIFY] [story_config.py](file:///d:/Misora-Editor/core/story_config.py), [story_apply.py](file:///d:/Misora-Editor/core/story_apply.py), [story_workflow.py](file:///d:/Misora-Editor/core/story_workflow.py), [story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py)
- Add persistent `story_workflow.auto_insert_box` (`False` default) + CLI flags `--auto-insert-box` / `--no-auto-insert-box` + `--hybrid-agent-tokens`.
- Wire `apply_auto_insert_boxes(doc, modified_box_indices, max_lines=3)` in `core/story_apply.py`:
  - Uses `word_wrap.split_wrapped_lines_into_boxes(..., max_lines=3)` + `continuation_box.scan_continuation_hazards()` + `insert_continuation_box()` in strict reverse `box_idx` order.
  - Safely skips Box 0, multi-segment boxes, and hazard-adjacent boxes without corrupting `doc`; verifies exact post-insert layout in `DEF-01` reopen check; registers exact SHA-256 descriptors into `misora_artificial_boxes.json` on atomic install.
- Expose BOTH `ADV Auto Word Wrap: ON/OFF` and `ADV Auto Insert Box (PA-04): ON/OFF` clearly in Main Menu status block, `5 Settings / Paths`, and a pre-dispatch quick-toggle prompt inside `1 Start / Resume` for ADV runs.

#### [MODIFY] [paths_tab.py](file:///d:/Misora-Editor/ui/dialogs/options_tabs/paths_tab.py), [options_modal.py](file:///d:/Misora-Editor/ui/dialogs/options_modal.py), [lifecycle_prefs_kernel.py](file:///d:/Misora-Editor/ui/kernels/lifecycle_prefs_kernel.py)
*(Preserves the exact 5-tab `CATEGORIES` tuple so all existing Tk & headless tests stay green!)*
- Add scrollable **`AUTO STORY & BATCH FORMATTING (SYNCED WITH STORY.BAT)`** section inside **`Options -> Paths & Folders`** synced bidirectionally with `misora_config.json["story_workflow"]`:
  - `ADV Auto Word Wrap (54d)` (`word_wrap`)
  - `ADV Auto Insert Continuation Box (PA-04, >3 lines)` (`auto_insert_box`, also synced with Desktop `AutoWordWrapDialog` `_ww_auto_insert_boxes`)
  - `Parallel CPU Workers (0 = Auto)` (`workers`)
  - `Hybrid Agent Batch Tokens (bXX)` (`hybrid_agent_tokens`) & `Hybrid Web/ZIP Segment Tokens (wXX)` (`hybrid_batch_tokens`)
  - `Kyouka Folder` (`kyouka_root`), `Story Work Folder` (`work_dir`), `GitHub MCP Board Repo (owner/repo)` (`web_repo`), `Optional Local Web Checkout` (`web_repo_dir`), plus existing `CDN Folder` (`cdn_root`).

#### [MODIFY] [MISORA_SYMBOL_INDEX.md](file:///d:/Misora-Editor/docs/architecture/MISORA_SYMBOL_INDEX.md)
Regenerated automatically via `tools/generate_symbol_index.py` + verified with `--check`.

---

## Verification Plan

### Per-Session Automated Gates (Run After Every Session)
All commands run in `D:\Misora-Editor` with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning`:

1. **Targeted Story & UI Headless Suites:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_story_cli_resilience_and_ui
   ```
   - **Session 1 additions:** multi-CPU `story_parallel` process/thread ordering & timeout isolation, thread-safe `story_bundle`, pipelined streaming `sync_cdn()` chunk overlap, `first_person_jp`/`speech_markers_jp` packet emission, per-episode/periodic speaker persona re-emission in `story_worker`, `BATCH_RULE`/`PROMPT` persona contract, and non-blocking `third_person_name` drift review flags.
   - **Session 2 additions:** `partition_nested_hybrid`, `worker.py --segment wXX` + `.collected_episodes.json`, `@GitHub MCP Server` prompt + mocked Direct REST API sharded publish/collect, strictly 1 HTML `dashboards/latest_dashboard.html` (0 per-run HTMLs), `open_dashboard()` Windows fallback + loud warning, Main Menu `D` shortcut, and `StoryDashboardServer` loopback security (`401`/`403`/`405`/`200`).
   - **Session 3 additions:** `auto_insert_box` persistence + `--auto-insert-box`/`--no-auto-insert-box` CLI flags, `story_apply` reverse-order >3-line `PA-04` split surviving binary round-trip + `DEF-01` + `misora_artificial_boxes.json` registry + hazard skip, and GUI ↔ CLI `story_workflow` round-trip sync.
2. **Related Regression Suites (Session 1 & Session 3):**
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

### Manual Verification Checklist (After Session 3)
1. **GUI ↔ CLI Sync:** Toggle `ADV Auto Word Wrap`, `ADV Auto Insert Box (PA-04)`, `Parallel CPU Workers`, and `GitHub MCP Board Repo` in Misora Desktop `Options -> Paths & Folders` → open `story.bat` and verify immediate parity.
2. **Pipelined Kyouka Sync + Multi-CPU:** Run `10 Sync CDN via Kyouka (S)` → confirm downloads stream in 150-bundle chunks while Task Manager shows active multi-core CPU parsing overlapping downloads.
3. **Single HTML + Nested Hybrid + GitHub MCP:** Dispatch Hybrid `ADV + LipSync + Movie` → verify only **1 HTML** exists (`dashboards/latest_dashboard.html`), browser opens `http://127.0.0.1:<port>/` with family tabs, large `b01..bM` cards, collapsible `w01..wN` segments, `@GitHub MCP Server` single-`push_files` prompt, and `D` re-opens dashboard in 1 keypress.
4. **Character Persona Fidelity:** Inspect a generated ADV packet (`packets/<sid>.json`) and `worker.py batch` output for Kyaru / Kokkoro / a `third_person_name` character → confirm `first_person_jp`, `speech_markers_jp`, `tone`, `calls_yuuki`, `Avoid:`, and quoted examples appear fresh per episode and inside prompts.
5. **PA-04 Auto Insert Box:** Apply an ADV episode with a >3-line dialogue box when both Wrap and Auto Insert Box are ON → verify clean reopen in Misora Desktop GUI and `OK` in `7 Check Installed Integrity`.
