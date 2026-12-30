# Session 1 Walkthrough — Multi-CPU Engine, Pipelined Kyouka Sync & Character Persona Enforcement

**Commits on `main` (`D:\Misora-Editor`):**
- Source: `fbeb5f2c` (`feat(story): Session 1 — 16-core multi-CPU engine, pipelined Kyouka sync, and strict character persona enforcement`)
- Symbol Index: `019962fa` (`docs(architecture): refresh symbol index for Story Session 1`)

---

## Changes Implemented

### 1. True Multi-CPU Parallel Engine & Thread-Safety
- **[core/story_parallel.py](file:///d:/Misora-Editor/core/story_parallel.py)** *(NEW, pure stdlib at import — Rule 22 compliant)*:
  - `validate_workers` (`0` = Auto, `1..64`) & `default_cpu_workers` (resolves to **16 workers** on a 24-thread CPU, respecting `story_workflow.workers` or `MISORA_STORY_WORKERS`).
  - `parallel_map`: bounded `ThreadPoolExecutor` with input-order preservation, per-item watchdog timeout, and non-deadlocking Ctrl+C shutdown.
  - `parallel_process_map`: spawns `ProcessPoolExecutor` across real CPU cores when `len(items) >= 8` and unmocked, with automatic `ThreadPoolExecutor` fallback.
  - Picklable top-level workers (`init_extract_worker`, `extract_episode_worker`, `inspect_lipsync_worker`, `verify_and_parse_synced_bundle_worker`, `rebuild_episode_worker`, `inspect_installed_bundle_worker`).
- **[core/story_bundle.py](file:///d:/Misora-Editor/core/story_bundle.py)**: Guarded global `redirect_stdout` to run only on the main thread, fixing thread-safety under concurrent UnityPy bundle loading.
- **[core/installed_bundles.py](file:///d:/Misora-Editor/core/installed_bundles.py)**: Upgraded `Audit` default worker count from hardcoded `4` (cap `8`) to `story_parallel.default_cpu_workers(paths.workers)` (up to `os.cpu_count()`).

### 2. Glossary v4 Hot-Loop Caching & Strict `2026-12-30` Character Persona Enforcement
- **[core/glossary_v4/worker.py](file:///d:/Misora-Editor/core/glossary_v4/worker.py)**:
  - Cached read-only `(engine, people, voices, addresses)` in `_cached_engine_bundle()` and added `copy_snapshot: bool = True` on `Assignment.__init__` (eliminating 6,904× `deepcopy(resolution)` per dispatch).
  - Emits `first_person_jp` and `speech_markers_jp` inside `packet["speakers"][id]` alongside `en`, `pronoun`, `self_ref_style`, `tone`, `calls_yuuki`, and `tl_guidance` (with reference dialogue examples & `Avoid:` rules).
- **[core/story_packet.py](file:///d:/Misora-Editor/core/story_packet.py)**: Added thread-safe `_cached_adv_tables()` caching `(homonyms, _nameplates)` and forwarded `copy_snapshot`.
- **[core/story_worker.py](file:///d:/Misora-Editor/core/story_worker.py)** *(strictly 0 `core.*` imports)*:
  - Resets `seen["speakers"]` at **every new episode boundary** and every **8 batches** inside long episodes so speaker personas, `Avoid:` rules, and dialogue examples stay fresh in LLM context.
  - Strengthened `BATCH_RULE` with an explicit `PERSONA:` contract covering `tone`, `calls_yuuki`, `self_ref_style` (`third_person_name`), `first_person_jp`/`speech_markers_jp`, `Avoid:` rules, and quoted `tl_guidance` examples.
  - Added non-blocking `_persona_drift_warnings()` in `audit()` to flag unquoted first-person `"I"`/`"I'm"`/`"my"` drift on `third_person_name` characters without flagging quoted speech.
- **[core/story_dispatch.py](file:///d:/Misora-Editor/core/story_dispatch.py)**: Strengthened `PROMPT` with `PERSONA MANDATE` binding Agent, Hybrid, ZIP, and Web workers to each speaker's profile and quoted dialogue examples.

### 3. Pipelined Streaming Kyouka Sync & Parallel Story Hot Paths
- **[core/story_kyouka.py](file:///d:/Misora-Editor/core/story_kyouka.py)** & **[core/story_config.py](file:///d:/Misora-Editor/core/story_config.py)**:
  - Added `DEFAULT_SYNC_CHUNK_SIZE = 150`, `max_chunk` on `_bundle_chunks()`, and persistent `story_workflow.workers` config (`--workers` CLI flag).
  - Upgraded `sync_cdn()` to a **producer-consumer streaming pipeline**: parallel local CDN status checks + chunked Kyouka downloads where Chunk `k` is submitted non-blocking to the multi-CPU pool (`verify_and_parse_synced_bundle_worker`: MD5 + LipSync inspection + ADV/Movie pre-parse cache) **while Kyouka immediately downloads Chunk `k+1`**, persisting `.local/lipsync_inspect_cache.json` and `.local/bundle_parse_cache.json` atomically.
- **[core/story_workflow.py](file:///d:/Misora-Editor/core/story_workflow.py)** & **[core/story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py)**:
  - Added verified directory `os.scandir()` caching (`_safe_dir_files`) inside `Library.scan()` and `episodes()`, eliminating tens of thousands of repeated per-episode ancestor reparse walks.
  - Parallelized `_probe_workspace()` (8 probes), `_scan_libraries()` (3 families), `Library.inspect()` (LipSync multi-CPU), `Library.dispatch()` (multi-CPU extraction + single-pass `.packet` write), and `Library._apply_prepared()` (multi-CPU bundle rebuild staging + atomic main-thread receipt/publish).

---

## Verification Results

| Check | Command / Scope | Result |
|---|---|---|
| Headless Story & Glossary Suites | `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_story_cli_resilience_and_ui tests.test_glossary_v4_core` | **84 / 84 PASS** (0 fail, 0 error, 0 skip) |
| Fresh-Process Rule 22 | `import sys, core, core.story_parallel, core.story_dashboard, core.story_apply, core.story_web` (no `tkinter`, no `UnityPy`) | **RULE 22 PASS** |
| Worker Zero-`core.*` AST Check | AST walk of `core/story_worker.py` | **WORKER ZERO CORE PASS** |
| Bytecode Hygiene | `fd -HI -e pyc . \| wc -l` before vs after (`168 -> 168`) | **0 new `.pyc`** |
| Symbol Index Parity | `tools/generate_symbol_index.py` + `--check` | **CHECK PASS** (`019962fa`) |

---

## Handoff Summary

- **Session 1 Status:** Complete and committed on `main` (`fbeb5f2c` + `019962fa`).
- **Next Planned Session (Session 2):** Mimi-Parity Nested 2-Tier Hybrid (`b01..bM` → `w01..wN`, `--segment wXX`, `.collected_episodes.json`), `@GitHub MCP Server` Direct REST API Sharded Board, and Strictly 1 Unified HTML Dashboard (`dashboards/latest_dashboard.html`) + `127.0.0.1` Live Health Server + `D` Main Menu shortcut.
- **Unverified / Remaining Manual Checks:** Live 24-thread Windows benchmark on full 6,904-episode CDN sync/extract (planned alongside Session 2–3 final manual QA).
