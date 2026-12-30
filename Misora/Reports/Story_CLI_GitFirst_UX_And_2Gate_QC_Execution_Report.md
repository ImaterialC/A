# Misora Story Pipeline — Rev 4 Overhaul Execution Report & Handoff

**Date:** 2026-12-30  
**Plan Reference:** [Story_CLI_Full_Audit_And_Hardening_Plan.md](https://github.com/ImaterialC/A/blob/main/Misora/Plans/Story_CLI_Full_Audit_And_Hardening_Plan.md) (Rev 4, `5f83ce6`)  
**Verification Executed:** Single syntax compile check (`py -3.12 -B -W error::SyntaxWarning -m py_compile` on all 10 files) → **`SYNTAX_OK`**. Unit tests, integration tests, symbol index regeneration, and manual QA remain **unverified** and ready for Testing & Chores.

---

## Changes

### 1. New 2-Gate Validator (`core/story_qc.py`)
- **`QCFinding` / `QCReport`:** Structured machine-readable reporting (`gate`, `severity`, `code`, `message`, `slot`).
- **`check_translation_qc()` (Check 2a — Pre-Compile QC, zero false positives):**
  - Hard rejects: illegal `<br>` / `<br/>` / `/n` break hacks, intra-box duplicate translated slots across distinct JP lines, extreme single-slot stripping (`>=25` JP kana/kanji stripped to `<15` visible EN chars), multi-sentence stripping (`>=3` JP sentences & `>=35` JP chars stripped to `<20` EN chars), and whole-episode systematic stripping (`>=15` spoken lines & `>=400` JP chars with EN/JP ratio `< 0.55×`).
  - Non-blocking warnings only for borderline terse lines / ratios so short natural English translations never false-positive reject.
- **`check_compiled_bundle_health()` (Check 1 Compiled Health + Check 2b Post-Compile Linebreak Compliance):**
  - Reopens compiled scratch `.unity3d` via `installed_bundles.opened()` across **ALL 3 families (ADV, LipSync, Movie)** before installation.
  - Validates Unity container header, `asset_name`, `asset_path_id`, ADV DEF-01 binary/layout parity, non-empty PA-04 continuation boxes, LipSync row round-trip & non-placeholder checks, Movie row count + exact float32 `start`/`end` timing parity, zero `hazards()`, zero leftover Japanese (`translation_inspector.japanese()`), preserved native breaks (`compiled_breaks >= orig_breaks`), and wrapped ADV line width compliance when `word_wrap=ON`.

### 2. Post-Compile Gate & Worker Token Optimization (`core/story_apply.py`, `core/story_worker.py`)
- **`core/story_apply.py` (`rebuild()`):** Wired `story_qc.check_compiled_bundle_health()` for ADV, LipSync, and Movie (capturing pristine Movie timings & expected LipSync/Movie texts prior to save).
- **`core/story_worker.py`:**
  - Standalone `_BREAK_HACK` check in `_validate_value()` (zero `core.*` imports preserved).
  - Per-speaker staleness refresh (`_SPEAKER_STALE_STEPS = 12`, `spk_step`) + compact `["spk_pin", ...]` reminder on episode change for `third_person_name` characters instead of wiping all `seen["speakers"]` every episode.
  - Smart tail-absorption in `_window()` (`_WINDOW_TAIL_MAX_LINES = 150`, `_WINDOW_TAIL_MAX_CHARS = 7500`).
  - Tightened `BATCH_RULE` and English speaker names in `prev` context.

### 3. Git-First Managed Bare Board & Fixed API Fallback (`core/story_web.py`)
- **Managed Bare Git Cache (`.local/web_cache/<owner>__<repo>.git`):** Primary engine whenever `web_repo` + `git` CLI are present (`has_git_cli`, `probe_github_auth`, `detect_git_remote_slug`, `preflight_git_board`, `_publish_managed_git`, `_collect_git_results`). Uses private `GIT_INDEX_FILE`, `git commit-tree`, `git push --progress` streaming live progress, 3× concurrent `main` rebase retry, and empty-repo root commit support — **0 REST API calls, 0 rate limit, 0 truncation**.
- **Fixed `GitHubBoard` REST API Fallback:** Inline `"content"` inside `POST /git/trees` (batched up to 300 files / 4 MiB, 0 per-file `POST /git/blobs` for UTF-8), 409/422 head-race & 502/503/504/429 retry, diagnostic JSON error parsing, per-shard checkpoints, subtree `list_tree_blobs()` (no root `?recursive=1`), and parallel blob fetch.
- **1 Shared `WORKER_RULES.md`** at run root on GitHub (removes per-segment `AGENTS.md` + `PROMPT.txt` bloat); `web_url` points to `.../tree/main/<prefix>`; resumable `publish_web()` allows retrying unpublished/partial Hybrid runs.

### 4. Local-First Safety, Whole-Episode Guarantee & Pipeline Hardening (`core/story_dispatch.py`, `core/story_workflow.py`, `core/story_reset.py`)
- **`core/story_dispatch.py`:** `assert_whole_episode_partition()` invariant (1 episode = 1 `.unity3d` never cut across batches/segments); Hybrid CLI `--batch-size` partitions `wXX` segments; Hybrid `send()` commits local Agent batches + ZIP segments and persists run record **before** remote GitHub push (`Ctrl+C` or push failure never rolls back local jobs); leaner prompts (`PROMPT`, `AGENT`, `DIRECT`, `_web_prompt`, `_batch_prompts`).
- **`core/story_workflow.py`:** Wired Check 2a (`story_qc.check_translation_qc`) into `review()` (rejections quarantine into `isolation.json`); added `Library.verify_run(run, as_json=...)` + CLI `verify-run --run <run> [--json]`; parallelized `prepare()` replay & skipped redundant replay right after `dispatch()`; silent read-only MD5 auto-verification of official empty CDN holds (`no_translatable_lines` / `no_text_asset`) before prompting; truncated `remove()` episode ID listing to 8 IDs + `... (+N more)`.
- **`core/story_reset.py`:** Preserves `cdn_non_translatable.json` during `scope="work"` (wiped only on `scope="all"`), cleans `.local/web_cache` in `work`/`all`, and removes stale `dashboards/latest_dashboard.html` when active runs are deleted.

### 5. UX Overhaul (`core/story_launcher.py`, `core/story_dashboard.py`, `ui/dialogs/options_tabs/paths_tab.py`)
- **`core/story_launcher.py`:**
  - Removed obsolete interactive `Web/ZIP segment token budget or #N episodes >` prompt.
  - Added unified `_confirm_preflight()` Pre-Flight Summary Card (GitHub Push default **ON**, live `W`/`B`/`G` toggles, repo-overlap note) + 1-sec `_preflight_github_if_needed()` before extraction.
  - Compact Main Menu showing `Web board [saved] <slug> [OK · Git push]`, honest `Master DB` status, deduplicated `Hld/I`, repo-overlap warning, active run GitHub status badges, and explicit `D` + `W` shortcuts.
  - `_settings()` loops until `0 Back` with immediate `git ls-remote` check on `web_repo` save.
  - Option 2 consistently offers Watch Live / Watch + Auto-Apply even with 1 active run; Option 9 no longer auto-opens browser on entry and adds `Verify Returned Work (Check 1+2)` + `Publish / Retry GitHub Push`.
  - Eliminated redundant double-scans on read-only actions, added interactive Enter pause after action summaries, isolated `_live_views()` cache under a lock, and preserved sibling active runs in `handoff()`.
- **`core/story_dashboard.py`:** Preserved per-run UI state (`batchFilter`, `batchPage`, `batchSearch`, `selectedStatus`, `epPage`, `epSearch`, `allExpanded`, `expandedBatches`) across live health refreshes; accurate unpublished vs unset GitHub button labels + header status pill.
- **`ui/dialogs/options_tabs/paths_tab.py`:** Clarified `GitHub Board Repo (owner/repo)` as primary auto Git push and `Local Web Checkout (Adv)` as optional/advanced.

---

## Test Focus

1. **Managed Bare Git Board (end-to-end vs local bare remote):** Initial push onto empty repo, subsequent push onto populated `main`, 3× concurrent `main` non-fast-forward retry, and Collect reading `.txt`/`.json` from `main` and `misora/<run>/<unit>` branches with zero API calls.
2. **REST API Fallback:** Verify 650+ UTF-8 files make `0` `POST /git/blobs` calls and `3` `POST /git/trees` calls, 409/422 retry, and non-truncated subtree `list_tree_blobs()`.
3. **Local-First `Ctrl+C` Safety:** Simulate `KeyboardInterrupt` during Hybrid GitHub push and confirm local `exchange/` + `zips/` remain intact and `publish_web(run)` succeeds afterward.
4. **Whole-Episode Integrity:** Confirm `partition_episodes_by_tokens()` and `partition_nested_hybrid()` never split a single episode (including oversized single episodes).
5. **Check 1 (Compiled Bundle Health):** Verify `rebuild()` catches corrupt/mismatched ADV, LipSync, AND Movie compiled scratch bundles (including Movie float32 timing drift, LipSync placeholder/mismatch, empty PA-04 continuation boxes, and leftover JP).
6. **Check 2 (QC Zero-False-Positive Calibration):**
   - Must reject: `<br>`/`/n` hacks, intra-box duplicate slots, stripped compiled linebreaks (`orig_breaks >= 1 -> 0`), unwrapped long ADV lines when `wrap=ON`, single-slot gutting (`>=25 JP -> <15 EN`), multi-sentence gutting, whole-episode gutting (`<0.55x`).
   - Must pass (no false positives): short natural EN (`"Morning!"`, `"Got it."`, `"Huh?!"`), emoticons, masks, intentional `wrap=OFF` single-line boxes, borderline lines (warnings only).
7. **Scriptable CLI `verify-run --run <run> --json`:** Exit `0` on clean run, `1` on health fail, `2` on QC fail, zero writes to `RedirectedResources/`.
8. **Worker Token Efficiency & Existing Tests:** Update `test_character_persona_profile_and_per_episode_refresh` (if asserting full speaker re-dump on Episode 2 — now uses `spk_step` staleness + `spk_pin` for `third_person_name`) and verify `test_story_workflow_headless_contract` + `test_story_cli_resilience_and_ui`.
9. **UX & Reset:** Main Menu `Web board` + honest `Master DB` + deduplicated `Hld/I`, Settings loop, silent auto-verification of official empty CDN holds, `scope="work"` preserving `cdn_non_translatable.json`, and Dashboard JS state persistence.

---

## Remaining Chores

- Author and update unit/integration tests in `tests/test_story_cli_resilience_and_ui.py` (especially adapting `test_character_persona_profile_and_per_episode_refresh` and `test_github_mcp_prompt_and_direct_api_board` to the new Git-First / inline-tree / `spk_step` contracts).
- Run `py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_story_cli_resilience_and_ui tests.test_story_workflow_headless_contract tests.test_story_family` and Tier 1/Tier 2 verification via `tests.run_tier`.
- Verify Rule 22 (`core/story_qc.py`, `core/story_web.py`, `core/story_dashboard.py`, `core/story_worker.py` zero `tkinter`; `core/story_worker.py` zero `core.*`).
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` and run `--check`.
- Manual QA on `story.bat` (recommend switching `web_repo` away from `ImaterialC/Misora-Reference` to a dedicated board repo like `ImaterialC/Misora-Board`).


---

## Final Test, Merge & Push Verification (2026-12-30)

- **Concurrent commit safety:** `2e630a57` (`chore(tests): adopt Tier 0-3 runner and prune 100 obsolete test suites`) was already at `origin/main` with zero overlap against our 10 Story source files.
- **Additional fix caught by tests:** `core/story_qc.py` now passes `asset_name=binding["asset"]` to `story_packet.opened()` for ADV multi-asset bundle reopen health checks.
- **Tests updated & added:** Updated 7 existing test expectations for Rev 4 contracts (`_confirm_preflight`, `spk_step`/`spk_pin`, lean prompt text, UX-19 silent auto-verify, UX-22 `scope="work"` preserving `cdn_non_translatable.json`, Hybrid `--batch-size` segment partitioning, 165-line window test) and added `StoryRev4HardeningAndQCTests` (6 new regression tests) in `tests/test_story_cli_resilience_and_ui.py`.
- **Exact verification results (Windows / Python 3.12 `-B -W error::SyntaxWarning`):**
  - `python -B -W error::SyntaxWarning -m tests.run_tier --tier 1`: **173/173 PASS** (`2.468s`)
  - `python -B -W error::SyntaxWarning -m tests.run_tier --tier 2`: **614/614 PASS** (`6` skipped, `0` fail, `0` error, `34.959s`)
  - `StoryResetTests` targeted re-check after fixing `scope="all"` assertion: **2/2 PASS** (`0.187s`)
  - Rule 22 AST boundary check (`story_qc.py`, `story_web.py`, `story_dashboard.py`, `story_worker.py` zero `tkinter`; `story_worker.py` zero `core.*`): **`RULE22_OK`**
  - Symbol index generator + `--check`: **`CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`**
- **Commits pushed to `ImaterialC/Misora-Editor` (`main`):**
  - `a921c7d1` — `feat(story): Rev 4 — Git-First bare push, 2-gate Health+QC validator, UX overhaul & Agent token optimization`
  - `c8b9db91` — `docs(architecture): refresh symbol index for Story Rev 4`
- **Cleanup:** Working tree clean, no temporary branches or worktrees created.
