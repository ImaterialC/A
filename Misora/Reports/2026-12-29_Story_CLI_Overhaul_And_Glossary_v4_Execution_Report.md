# Misora Story CLI Overhaul & Glossary v4 Expansion Adaptation — Execution Report

- **Date:** 2026-12-29
- **Baseline:** `Misora v1.6.2` (`release/v162-integrity-and-inspection`, uncommitted working tree in `D:\Misora-Editor`)
- **Plan Reference:** [2026-12-29_Story_CLI_Architecture_Audit_Token_Optimization_And_Glossary_v4_Plan.md](../Plans/2026-12-29_Story_CLI_Architecture_Audit_Token_Optimization_And_Glossary_v4_Plan.md)
- **Glossary Handoff Addressed:** [2026-12-29_Glossary_v4_Expansion_Notice.md](../Comms/2026-12-29_Glossary_v4_Expansion_Notice.md)
- **Verification Executed:** Single syntax + AST boundary check only: `SYNTAX+BOUNDARY PASS (22 files)` under `py -3.12 -B -W error::SyntaxWarning` (`core/story_worker.py` confirmed zero `core.*` imports).
- **Unverified:** Full unit test suites (`test_story_workflow_headless_contract.py`, `test_story_family.py`, `test_gloss_v4*.py`), new fault-injection/resilience/token-benchmark tests, `MISORA_SYMBOL_INDEX.md` regeneration, and live `story.bat` manual verification were NOT executed per coding-scope stop rules.

---

## Changes

### Phase 1 — Main Menu Dashboard, Universal Progress Bars & Anti-Stuck Hardening
- **`core/story_progress.py` (NEW):** Pure-stdlib TTY-aware `ProgressBar`, `Spinner`, and `StageProgress` on `sys.stderr` (throttled redraw, terminal-width clamping, ETA, ASCII fallback, guaranteed line cleanup on exit/`KeyboardInterrupt`, zero `stdout` pollution).
- **`core/story_resilience.py` (NEW):** `PathHealth`, `ScanWarning`, Windows `GetLogicalDrives()` / `GetDriveTypeW()` instant `< 1 ms` drive-offline guard (`is_drive_mounted`), bounded-timeout `probe_path_health` (`4s`), `inspect_master_db_health` (`2s` + SQLite 16-byte header + best-effort `truth_version` probe), `validate_unity_bundle_preflight` (`256 MiB` + Unity magic bytes), and `run_bounded` watchdog.
- **`core/story_config.py`:** Replaced Windows 10s `msvcrt.locking(LK_NBLCK)` freeze in `lock()` with instant Win32 `LockFileEx(LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY)` + explicit `UnlockFileEx` + advisory `.lock.info` (PID, start time, action); filtered `discover_workflow_paths()` with `is_drive_mounted()`; added single-pass `_scan_redirected_resources_all()`; capped manifest reads at `64 MiB`; wired `Spinner` and `ProgressBar` across `sync_cdn()`.
- **`core/story_kyouka.py`:** Upgraded `_invoke()` to streaming `subprocess.Popen` + `stdin=subprocess.DEVNULL` + live `32 MiB` stdout cap + 100ms spinner poll + clean termination on timeout/`Ctrl+C` (preserving `subprocess.run` fallback when monkeypatched in tests).
- **`core/story_web.py`:** Added `stdin=subprocess.DEVNULL`, `Spinner` on Git fetch/pull/push, and `ProgressBar` on `_web_results()`.
- **`core/story_bundle.py` & `core/lipsync_others.py`:** Enforced `256 MiB` bundle safety cap in `_read_bundle_bytes_with_fingerprint()` and fast Unity magic-byte preflight in `inspect_lipsync_bundle()`.
- **`core/installed_bundles.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`:** Replaced blocking `ThreadPoolExecutor` / `pool.map` in `Audit.parallel()` with sliding-window `Future` polling, `30s` per-item timeout (`PARSE_TIMEOUT` via `timeout_factory`), and non-blocking `pool.shutdown(wait=False, cancel_futures=True)` on cancel/timeout; added progress reporting in `Audit.candidates()` and `_backup_index()`.
- **`core/story_holds.py` & `core/story_reset.py`:** Added `ProgressBar`/`Spinner` to hold verification and reset preview/execute; added `lipsync_inspect_cache.json`, `.lock.info`, and `glossary_snapshots` to reset work cleanup; isolated unreadable run JSONs in `active_runs()`.

### Phase 2 — Official Glossary v4 Expansion Adaptation & Contract Fixes
- **`core/glossary_v4/catalog.py`:** Added `export_snapshot_bundle()` and `load_snapshot_bundle()` for content-addressed v4 glossary snapshots.
- **`core/glossary_v4/masking.py`:** Gated `subtype == "real_world_given_name"` + `mode == "prompt_only"` entries (`より`, `望`, `光`, `純`, `宙`, `善`, `智`, `怜`) in `substitute()` so they never fire on ordinary Japanese grammar/words unless their canonical `entity_id` is explicitly active.
- **`core/glossary_v4/worker.py`:** Added bounded thread-safe `_ENGINE_CACHE` per `(snapshot.digest, adapter)` (eliminates per-episode 816-entry re-indexing); suppressed false `"missing guidance"` flags and hollow speaker objects for minor NPCs (`subtype == "npc_name"` without `voice`).
- **`core/story_packet.py`:** Added `_homonym_npc_labels()` (reads `rules.json` `protected_contexts` homonym notes for `マリア`, `アリス`, `ジャック`, `ハナ`) and excluded `prompt_only` `real_world_given_name` aliases from `_nameplates()` auto-binding.
- **`core/story_workflow.py`:** Added content-addressed `.local/glossary_snapshots/<digest>.json` persistence on `dispatch()` and transparent snapshot fallback in `prepare()` (mid-run glossary updates never brick active runs); skipped full `Assignment.from_state()` replay on already-`Installed` episodes in `prepare()`; added shared single-pass `scan()`, in-session read-only receipt SHA cache (`_fast_inspect_receipt`), persistent `.local/lipsync_inspect_cache.json` + `15s` watchdog, corrupt-state isolation into `ScanWarning`, local `results/<id>.txt` (`@v4`) reply support, and `watch` CLI action.

### Phase 3 — Token Optimization & Worker Burden Reduction
- **`core/story_packet.py` & `core/story_apply.py`:** Implemented host-side `_auto_resolve_masked_label()` (100%-masked canonical nameplates), per-episode deduplication of identical unmasked `label` slots across `rows`, and deterministic `_auto_resolve_punctuation()` for pure punctuation-only lines (with fallback so an episode never ends up with 0 worker lines); applied `"auto"` values in `inject()` and `patch_rows()`.
- **`core/story_workflow.py`:** Emitted `arc_overview` only on the first episode of each arc instead of duplicating across all episodes.
- **`core/story_worker.py` (pure stdlib, zero `core.*`):** Added session-delta `speakers`/`tok`/`terms` emission via `results/.worker_seen.json` (reset on `worker.py batch` or `--full`); added 1-pass inline self-heal (`_MAX_INLINE_SELF_HEAL = 5`) before permanent isolation; bumped window to `120` lines / `6,000` chars; compacted wire line objects (omitted default `"role":"dialogue"` and redundant `"who"` when `spk` is present); removed recursive `check_job_hygiene` double-pass in `run_worker()`; accepted local `results/<id>.txt` in `check_job_hygiene()`; added line numbers to `_parse_slots` errors; tuned `_collapse()` (`>= 5` distinct sources for short `< 18`-char phrases).
- **`core/story_dispatch.py`:** Eliminated 4× duplicated prompt/AGENTS/BATCH_RULE boilerplate; wired `ProgressBar` into `retry_isolated()`, `send()`, and `collect()`; enabled `decode_episode_reply` for local `.txt`/`.json` replies.

### Phase 4 — Practical Workflow Streamlining
- **`core/story_dashboard.py`:** Added `Translating` live status badge + `render_multi()` single-page unified dashboard for multi-type dispatches.
- **`core/story_launcher.py`:** Redesigned `_show_runs()` (Misora version, full `Workspace & Paths` with `[source]` and live `[OK/MISSING/OFFLINE/CORRUPT/DISABLED]` badges, `TruthVersion` with source & timestamp, `Glossary v4` summary, full per-type table `Listed/Local/NoCDN/Inst/Ready/Activ/Hld/New/Chg/Bklg`, live `Active Runs` mid-episode checkpoint progress `saved/total`, waiting `inbox/*.zip` count, and `Health / Warnings`); moved `_resolve()` inside `_launcher()` recovery with corrupt-config backup (`R`) and `Ctrl+C` return to Main Menu; added `Collect & Apply ALL`, `watch_active_runs()` (`W` / `story.bat watch [--auto-apply]`), unified multi-type dashboard without triple clipboard overwrite, status-filtered paged Option 4 (`Browse Episodes`), and `ProgressBar` adapter for Options 7 & 8.

---

## Test Focus

1. **Existing Regression Suites:** Verify `tests/test_story_workflow_headless_contract.py`, `tests/test_story_family.py`, and `tests/test_gloss_v4*.py` against all updated signatures/behavior — pay special attention to any tests asserting exact worker slot counts (label auto-resolve/dedup + punctuation auto-resolve), `_print_window()` exact wire keys (`role`/`who`/delta `speakers`/`tok`/`terms`), inline 1-pass self-heal vs immediate isolation in `story_worker`, and `_show_runs()` output.
2. **Anti-Stuck & Fault-Injection Scenarios:**
   - Offline Windows drive letter (`DRIVE_OFFLINE` < 50ms) and stalling `os.lstat` (`IO_TIMEOUT`).
   - Instant Win32 `LockFileEx` contention (< 0.5s with holding PID in error message).
   - Corrupt `misora_config.json`, `inventory*.json`, `.local/<run>.json`, `isolation.json`, `cdn_non_translatable.json`, `kyouka_inventory.json`, and `lipsync_inspect_cache.json`.
   - Zero-byte, garbage, oversized (>256 MiB), and stalling `.unity3d` bundles in `inspect_lipsync_bundle` and `Audit.parallel`.
   - Real `Popen` Kyouka timeout, `KeyboardInterrupt`, and `> 32 MiB` stdout termination.
3. **Glossary v4 Expansion Contracts:**
   - `より`/`望`/`光`/`純` `real_world_given_name` (`mode: "prompt_only"`) must NOT match ordinary JP lines or bind speakers unless active.
   - Homonym NPCs (`マリア`, `アリス`, `ジャック`, `ハナ`) listed in `rules.json` `protected_contexts` must NOT auto-attach voices across stories.
   - Minor `npc_name` entries without `voice` produce 0 `"missing guidance"` flags; `notes` (`Appears in:...`) never appears in worker packets.
   - Mid-run `docs/glossary/` update still allows `prepare()`/`collect()`/`apply()` via `.local/glossary_snapshots/<digest>.json`.
4. **End-to-End Packet/Apply & Local `.txt` Collection:**
   - Verify ADV/LipSync/Movie round-trip & DEF-01 reopen with host-resolved `"auto"` labels/punctuation and deduplicated label `rows`.
   - Verify local `results/<id>.txt` (`@v4`) collection and conflict detection when `.txt` and `.json` disagree.

---

## Remaining Chores

- Run existing test suites (`test_story_workflow_headless_contract.py`, `test_story_family.py`, `test_gloss_v4*.py`) and reconcile any test assertions coupled to old verbose wire format or uncached/immediate-isolation expectations.
- Author `tests/test_story_cli_resilience_and_ui.py` covering all 4 phases.
- Regenerate and `--check` `docs/architecture/MISORA_SYMBOL_INDEX.md` (`py -3.12 -B tools/generate_symbol_index.py`).
- Perform manual verification in `story.bat` (startup progress bar, Main Menu directories/TruthVersion/Glossary v4, warm refresh speed, `Collect ALL`, `Watch Live`, `Ctrl+C`, and offline-drive handling).
