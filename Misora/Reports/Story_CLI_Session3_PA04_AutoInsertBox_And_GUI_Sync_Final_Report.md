# Misora Auto Story Overhaul — Final Consolidated Walkthrough (Sessions 1–3 Complete)

All 3 planned sessions have been implemented, verified, and committed directly on `main` in `D:\Misora-Editor` (with zero new `.pyc` files and pre-existing unstaged `AGENTS.md` untouched).

---

## Commit Ledger (`D:\Misora-Editor` `main`)

| Session | Source Commit | Symbol Index Commit | Scope |
|---|---|---|---|
| **Session 1** | `fbeb5f2c` | `019962fa` | 16-core multi-CPU engine (`story_parallel.py`), pipelined Kyouka sync + background parse, strict `2026-12-30` character persona enforcement, verified `os.scandir()` cache |
| **Session 2** | `d33be2d1` | `f4677ac4` | Mimi-parity Nested 2-Tier Hybrid (`b01..bM` → `w01..wN`), `--segment wXX` + `.collected_episodes.json`, `@GitHub MCP Server` direct REST API sharded board, strictly 1 unified HTML dashboard (`dashboards/latest_dashboard.html`) + `127.0.0.1` live health server + `D` shortcut |
| **Session 3** | `e8d65cdd` | `43858b19` | PA-04 Auto Insert Continuation Box (`>3` lines + `misora_artificial_boxes.json` registry), visible ADV Wrap / PA-04 toggles in Main Menu / Settings / Start, and full bidirectional Desktop GUI ↔ CLI Options sync |

---

## Session 3 — PA-04 Auto Insert Box (`>3` Lines) & Bidirectional Desktop GUI ↔ CLI Sync

### Changes Implemented
1. **Persistent `story_workflow.auto_insert_box` & CLI Flags:**
   - **[core/story_config.py](file:///d:/Misora-Editor/core/story_config.py)**: Added `WorkflowPaths.auto_insert_box: bool = False`, persisted in `story_workflow.auto_insert_box` via `normalize_workflow_config()` / `save_workflow_config()` (only writing the key when set to preserve legacy config shapes) and resolved with `CLI > saved > default` provenance.
   - **[core/story_workflow.py](file:///d:/Misora-Editor/core/story_workflow.py)**: Added `--auto-insert-box` / `--no-auto-insert-box` CLI flags (`config` action and runtime override) and `auto_insert_box` on `Library.__init__`, forwarding into both single-process `story_apply.install()` and 16-core parallel `rebuild_episode_worker()` with main-thread `_merge_temp_pa04_registry()` merging.

2. **PA-04 Auto Insert Continuation Box Engine (`>3` Lines Budget):**
   - **[core/story_apply.py](file:///d:/Misora-Editor/core/story_apply.py)** & **[core/story_parallel.py](file:///d:/Misora-Editor/core/story_parallel.py)**:
     - Added `apply_auto_insert_boxes(doc, modified_uids, max_lines=3)` using `core/word_wrap.py::split_wrapped_lines_into_boxes(text, max_lines=3)` (preserving NGUI tag carry-over) and `core/continuation_box.py::scan_continuation_hazards()` + `insert_continuation_box()`.
     - Processes overflowing single-segment modified ADV dialogue/narration boxes in **strict reverse `box_idx` order** so earlier indices stay valid; safely skips Box 0, multi-segment boxes, and boxes adjacent to PA-04 control-flow hazards (`choice#91`, `choice_jump#92`, `flag_jump#122`, `movie#14`, `window_visible#80`, `end#125`) with per-box rollback protection.
     - Verifies exact post-insert box layout & binary bytes through the existing `DEF-01` reopen check in `rebuild()`.
     - Registers exact final bundle SHA-256 descriptors into `misora_artificial_boxes.json` on atomic install so Misora Desktop GUI and Tool 1/2 recognize the inserted continuation boxes cleanly.

3. **Visible ADV Wrap & PA-04 Controls Across CLI + Dashboard + Desktop GUI:**
   - **[core/story_launcher.py](file:///d:/Misora-Editor/core/story_launcher.py)**:
     - Main Menu status block displays `ADV Auto Word Wrap: ON/OFF  |  ADV Auto Insert Box (PA-04): ON/OFF` and `CPU Workers: Auto (N)`.
     - `5 Settings / Paths` shows both states and provides direct toggles for `word_wrap` and `auto_insert_box`.
     - `1 Start / Resume` shows a pre-dispatch quick-toggle prompt (`Enter=continue, W=toggle Wrap, B=toggle Auto Insert Box, 0=cancel`) before queuing ADV runs.
     - Unified HTML dashboard badges include both `ADV Wrap ON/OFF` and `PA-04 Auto Insert Box ON/OFF`.
   - **[ui/dialogs/options_tabs/paths_tab.py](file:///d:/Misora-Editor/ui/dialogs/options_tabs/paths_tab.py)**, **[ui/dialogs/options_modal.py](file:///d:/Misora-Editor/ui/dialogs/options_modal.py)** & **[ui/kernels/lifecycle_prefs_kernel.py](file:///d:/Misora-Editor/ui/kernels/lifecycle_prefs_kernel.py)**:
     - Added scrollable **`AUTO STORY & BATCH FORMATTING (SYNCED WITH STORY.BAT)`** section inside **`Options -> Paths & Folders`** (preserving the exact 5-tab `CATEGORIES` tuple and zero module-scope `import misora` across `ui/**`).
     - Synchronizes `word_wrap`, `auto_insert_box` (also synced with Desktop `app._ww_auto_insert_boxes`), `workers`, `hybrid_agent_tokens`, `hybrid_batch_tokens`, `web_repo`, `kyouka_root`, `work_dir`, and `web_repo_dir` bidirectionally with `misora_config.json["story_workflow"]` preserving exact typed booleans and integers.

---

## Final Consolidated Verification Results

| Gate | Command / Scope | Result |
|---|---|---|
| **6 Headless & Tool Suites** | `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_story_cli_resilience_and_ui tests.test_pa04_headless_contract tests.test_v15_s06_tools_word_wrap tests.test_pa02b_headless_contract tests.test_glossary_v4_core` | **128 / 128 PASS** (0 fail, 0 error, 0 skip) |
| **Fresh-Process Rule 22** | `import sys, core, core.story_parallel, core.story_dashboard, core.story_apply, core.story_web` (no `tkinter`, no `UnityPy`) | **RULE 22 PASS** |
| **Worker Zero-`core.*` AST** | AST walk of `core/story_worker.py` | **WORKER ZERO CORE PASS** |
| **UI Zero-`import misora` AST** | AST walk across all `ui/**/*.py` | **UI ZERO IMPORT MISORA PASS** |
| **Bytecode Hygiene** | `fd -HI -e pyc . \| wc -l` (`168 -> 168`) | **0 new `.pyc`** |
| **Symbol Index Parity** | `tools/generate_symbol_index.py` + `--check` | **CHECK PASS** (`43858b19`) |

---

## Remaining Manual Verification (Windows Desktop + Live CDN)

- Live 24-thread Windows test of `story.bat` Option `10 Sync CDN via Kyouka (S)` confirming 150-bundle chunked download overlapping with multi-core CPU parsing.
- Live Windows test of `Options -> Paths & Folders` GUI save → `story.bat` Main Menu instant sync and pressing `D` to open `http://127.0.0.1:<port>/`.
- Live game-client / Desktop GUI inspection of an ADV bundle installed with both `ADV Auto Word Wrap: ON` and `ADV Auto Insert Box (PA-04): ON`.
