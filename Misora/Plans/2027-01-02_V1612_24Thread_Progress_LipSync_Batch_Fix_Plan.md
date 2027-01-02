# Misora v1.6.12 — Complete Fix Plan (Rev 3 · Wrap/PA-04 Safeguards, 80/80 Unwrap, 24-Thread Parsing, Static CLI Bar, 44/44 LipSync & Flat UX)

- **Date:** 2027-01-02
- **Target Repo:** `ImaterialC/Misora-Editor` (`main @ e3fd2cee` -> `v1.6.12`)
- **Status:** `READY FOR APPROVAL` — zero source code modified in `D:\Misora-Editor`.

---

## 1. Complete Verified Defect Table (All 8 Owner-Reported Failures)

| # | Exact Failure Reported | Verified Root Cause (Live Code & Disk Proof) |
|---|---|---|
| **1** | **Wrap & PA-04 Auto Insert Box toggles missing on Dispatch + fear of old bug returning** | (a) `misora_config.json` currently has `word_wrap: False` and `auto_insert_box: False` (OFF — so Auto Wrap is NOT running right now); (b) `story_launcher.py:671` (`_start` Resend/Resume) and `repair_session.py:_prompt_transport` (Option 7 Dispatch) **bypass `_confirm_preflight()`**, hiding `W=Wrap` / `B=Auto Box` toggles; (c) in `core/story_apply.py:68-73,114`, when `word_wrap=True` + `auto_insert_box=True`, `inject()` blindly wraps multi-segment boxes while `apply_auto_insert_boxes()` silently skips `len(box.segs) != 1` with **zero warning**, creating `>3L` overflow boxes without inserting any PA-04 box! |
| **2** | **80/80 `AUTO_WRAP` files fail `Revert Auto-Wrap` and loop forever** | Live dry-run across all 80 `HEALTH_ISSUE` files (`52` `wrap+over3L`, `28` `wrap`) proved **80/80** have JP CDN slots starting with a leading `\n` (`orig_breaks == 1`, inner body breaks `== 0`) and wrapped English adding soft `\n` inside the body (`cur_breaks == 2`). `bundle_integrity.py:809` checks `if orig_breaks == 0:` -> skips all 80 -> throws `"Nothing written"` -> infinite loop! |
| **3** | **CLI loading animation drops downward instead of staying static on 1 line** | (a) `story_progress.py:42-48,151-158` clamps using `len(text)` instead of visual terminal cell width (East Asian Ambiguous `█░⠋·…` wrap on Windows ConHost/CJK) and stale `_last_len` pad overflows resized terminals; (b) `\r\n\t` in `detail`/`label` unsanitized; (c) `bundle_io.py:44` checks wrong attribute `UnityPy.config.UnityVersionFallbackWarning` so warnings leak to `stderr` mid-progress bar! |
| **4** | **`Collecting ADV (6,664)` takes 15+ min (`ETA 15:07`) & parsers don't use 24 threads** | (a) `story_parallel.py:21,49` caps `DEFAULT_CPU_CAP = 16` + `cpus - 2`, while `story_workflow.py:858,944`, `story_config.py:1031`, `story_dispatch.py:940,1088,1097`, `search_engine.py:52`, `xuat_index.py:659` hard-cap at `8`; (b) `story_workflow.py:941` (`Validating job`) runs pure-Python `replay()` on a **GIL-bound `ThreadPoolExecutor`** (~1 core) AND has an **$O(N^2)$** `arc_overview` loop at line 885 (`44M` iterations!); (c) `bundle_integrity` & `translation_inspector` run UnityPy in `ThreadPoolExecutor` (`71–87s`) instead of 24-process `ProcessPoolExecutor`. |
| **5** | **38 + 1 of 44 partial-JP LipSync bundles not detected as `UNTRANSLATED_JP`** | Live scan proved **38/38** `Legacy_Global\lipsync_love_Partial\` files have `lv.layout == jv.layout`, yet `repair_plan.py:223` forced `baseline()` -> `"Set MISORA_GLOBAL_LIPSYNCOTHERS..."` -> `Review`. Plus `lipsync_love_1033` has identical JP rows `11..16` (only 1 timing metadata diff on row 11) and is safe to patch in-place (`Base L`). |
| **6** | **Duplicates & review force 1-by-1 picking** | `repair_duplicates.py:81-97` only batched `Auto/Misora vs Legacy_Global`, dumping `Legacy_Global\lipsync_love` vs `Legacy_Global\lipsync_love_Partial` into 1-by-1 `AMBIGUOUS`. `_review_unresolved_cli` lacked batch actions. |
| **7** | **Commit loops & `.bak` confusion** | (a) `_installed_action()` on `protected=True` only offered `Compare with JP` / `Keep installed` then looped back to `Review Unresolved Issues`; (b) `RULES = "global-repair-3.2"` rejected legacy `3.1` journals (`movie_210200501.json`); (c) `.bak` saves to `D:\Misora-Editor\backups\` (outside `RedirectedResources` intentionally) without clearly printing the backup folder. |
| **8** | **Minimal Flat UX (zero menu bloat)** | Keep Option 7 as ONE flat 1-level menu (max 6–7 clean non-empty items) with 1 `Search / Inspect Any File` entry covering ID/Path/Regional/Audio on demand. |

---

## 2. Exact Fixes by File (Zero Bloat, Zero Regressions)

### A. Wrap / PA-04 Dispatch Visibility & Honest Multi-Segment Guard
1. **`core/story_launcher.py`**:
   - Show the **exact same `_confirm_preflight()` card with `W=Wrap | B=Auto Box`** on **Option 9 Resend/Resume** (`_start(..., run=run)`) as well as Option 1 New!
   - Always print current `ADV Wrap: OFF/ON | PA-04 Auto Box: OFF/ON` clearly on Option 7 Repair Dispatch (`_prompt_transport`) too (default stays `OFF` — never silently enabled!).
2. **`core/story_apply.py`**:
   - Keep `word_wrap=False` and `auto_insert_box=False` default OFF.
   - When `word_wrap=True` IS enabled: never silently pretend `auto_insert_box` split a multi-segment or PA-04-hazard box! If `auto_insert_box=True` and a box is `>3L` but skipped (`len(box.segs) != 1` or `scan_continuation_hazards`), record an explicit diagnostic warning (`PA04_SPLIT_SKIPPED_MULTISEG` / `PA04_SPLIT_SKIPPED_HAZARD`) in `rebuild()` diagnostics AND preserve leading/trailing native `\n` during `inject()` wrapping (`_split_edge_breaks`) so multi-segment boxes are never corrupted!

### B. 80/80 Word-Wrap Revert Fix & Zero-Loop Guarantee
3. **`core/bundle_integrity.py`**:
   - Add `_split_edge_breaks(text) -> (lead, body, trail)` and ONE shared pure helper `_plan_slot_unwrap(cur_text, orig_text, *, brk, flatten_all, fix_illegal_breaks)`:
     - When `_norm_break_count(orig_body) == 0` and `_norm_break_count(cur_body) > 0`: unwrap ONLY `cur_body` and return `cur_lead + unwrapped_body + cur_trail` (preserves leading `\n` on all 80/80 files!).
   - Drive BOTH `_adv_health_metrics()` (`can_revert_wrap`) AND `revert_autowrap()` from this exact helper so **`can_revert_wrap == True` guarantees at least 1 real edit & `.bak` write** — zero no-op loops ever again!

### C. Static 1-Line CLI Progress Bar & Warning Suppression
4. **`core/story_progress.py` & `core/bundle_io.py`**:
   - Enable Windows VT100 on `stderr` TTY (`\r\x1b[2K` atomic line clear), strip `\r\n\t`, compute visual cell width via `unicodedata.east_asian_width()` (safe single-width ASCII `[####----]` on legacy non-VT Windows ConHost so East Asian Ambiguous `█░⠋` never wraps!), and clamp strictly to `max(20, terminal_width - 2)`.
   - Fix `UnityVersionFallbackWarning` filter in `bundle_io.py` (`warnings.filterwarnings("ignore", message=r".*No valid Unity version found.*")` + `UnityPy.exceptions`/`BundleFile`/`SerializedFile`) in both main and spawned worker processes.

### D. True 24-Thread Multi-CPU Parallelism Across ALL Parsers & Validators
5. **`core/story_parallel.py`**:
   - Set `DEFAULT_CPU_CAP = 24` and `default_cpu_workers(0) -> min(cap, cpus)` (full **24** on 24-thread CPUs).
   - Add picklable `init_validate_worker` + `validate_episode_worker` (loads glossary once per process, uses precomputed $O(N)$ `arc_index`, compares raw packet bytes directly, runs across **24 processes** via `parallel_process_map`).
   - Add picklable `parse_integrity_bundle_worker` (suppressing `UnityVersionFallbackWarning` inside child workers) opening installed + CDN `.unity3d` across **24 processes** for `bundle_integrity.check_integrity_with_views()` and `translation_inspector.inspect_translations()` (with automatic thread fallback when monkey-patched in unit tests or `< 8` items).
6. **`core/story_workflow.py`, `core/story_config.py`, `core/story_dispatch.py`, `core/translation_inspector.py`, `core/search_engine.py`, `core/xuat_index.py`**:
   - Remove every hardcoded `min(8, cpu_workers)` cap (`story_workflow.py:858,944`, `story_config.py:1031`, `story_dispatch.py:940,1088,1097`) -> full `cpu_workers` (**24**).
   - Wire `prepare()` (`Validating job`) to precompute `arc_index` ($O(N)$) and run 24-process `parallel_process_map`.
   - Wire `check_integrity_with_views()` and `inspect_translations()` to 24-process pre-parsing.
   - Raise `MAX_SEARCH_WORKERS = 24` and `MAX_XUAT_WORKERS = 24`.

### E. 44/44 LipSync Partial-JP Detection & Legacy `3.1` Compatibility
7. **`core/repair_plan.py` & `core/repair_state.py`**:
   - Route `PROVENANCE_GLOBAL_DERIVATIVE` with `d.local.layout == d.jp.layout` (38/38 `Legacy_Global\lipsync_love_Partial\`) through safe **`Base L`** when `MISORA_GLOBAL_*` is unset -> `Translate` (`UNTRANSLATED_JP`).
   - Allow safe **`Base L`** in-place JP-row translation on `LIPSYNC` when `len(d.local.slots) == len(d.jp.slots)` and all untranslated JP rows match `d.jp` verbatim (`lipsync_love_1033`, preserving all timings!).
   - Accept `r["rules"] in {"global-repair-3.1", RULES}` in `repair_state.py` (`verify()` & `exclusions()`) and allow `Base L` verification without `MISORA_GLOBAL_*`.

### F. Dynamic Folder-Pair 1-Click Batch Duplicates, Zero-Loop Review & Minimal Flat Hub
8. **`core/repair_duplicates.py`, `core/story_launcher.py`, `ui/dialogs/bundle_audit_common.py`**:
   - Add `PATTERN_FOLDER_PAIR` + `folder_pair: tuple[str, str]` so ANY 2-copy readable duplicate pair across two distinct folders (`lipsync_love vs lipsync_love_Partial`, `Auto/Misora vs Legacy_Global`, etc.) offers **1-click batch resolution** in CLI & Desktop GUI.
   - `_installed_action()` returns `(next_action, mutated: bool)` (zero loop on `Keep installed`/cancel) and offers `Backup & Quarantine (.bak)` on defective `protected=True` files; `_review_unresolved_cli()` adds group batch actions (`Sync All Missing CDN`, `Backup & Quarantine All (.bak)`).
   - Print explicit backup directory summary (`Backups saved in: D:\Misora-Editor\backups\ (N files)`) after every mutation.
   - Keep Option 7 as **ONE clean flat menu** (max 6–7 non-empty items) with 1 `Search / Inspect Any File` option (ID/path search, Regional diff, Audio info).
9. **`__init__.py` (`1.6.12`) & `tests/test_integrity_global_repair_redesign.py`**:
   - Bump version to `1.6.12` and add focused tests for all 8 fixes.

---

## 3. Live & Automated Verification Plan (Executed Before Any PR)

1. **Live Proof on Owner's 24-Thread Machine (Strictly Read-Only / `%TEMP%` Copy Only):**
   - **80/80 Word-Wrap Disposable Copy Proof:** Copy the 80 `HEALTH_ISSUE` files into `%TEMP%` -> run `revert_autowrap()` -> confirm **80/80** succeed, leading `\n` preserved, `.bak` created, re-scan drops `HEALTH_ISSUE` **`80 -> 0`**.
   - **44/44 LipSync Partial-JP Proof:** Read-only scan confirms **`44/44`** partial LipSync files land in `UNTRANSLATED_JP` (`0` `MISORA_GLOBAL_LIPSYNCOTHERS` errors).
   - **24-Core Speed Benchmarks:** Measure `check_integrity_with_views` (~2,965 files) vs prior `71–87s`, AND `prepare()` (`Validating job` on `20261231-6ea385b499`, 6,664 episodes) vs prior `15:07` ETA!
   - **Static 1-Line Progress Bar Proof:** Confirm `0` wrapped lines and `0` `UnityVersionFallbackWarning` leaks on `stderr`.
2. **Automated Suites:** Focused tests + `test_v162_integrity_and_translation_inspection` + `test_story_workflow_headless_contract` + `test_story_cli_resilience_and_ui` + Tier 1 + Tier 2 + `generate_symbol_index.py --check`.
