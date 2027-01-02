# Misora v1.6.12 — 24-Thread Parsing, Static CLI Bar, 80/80 Wrap Unwrap, 44/44 LipSync Partial JP & Minimal Flat UX (Rev 2)

- **Date:** 2027-01-02
- **Target Repo:** `ImaterialC/Misora-Editor` (`main @ e3fd2cee` -> `v1.6.12`)
- **Status:** `SHARPENED PLAN / AWAITING OWNER APPROVAL` — zero source code modified in `D:\Misora-Editor`.

---

## 1. Seven Live Bugs Verified Directly on Owner's Machine (100% Ground Truth)

| # | Live Failure | Verified Exact Root Cause |
|---|---|---|
| **1** | **80/80 `AUTO_WRAP` files fail `Revert Auto-Wrap` and loop forever (`0` fixed, `0` `.bak`)** | Live dry-run across all 80 `HEALTH_ISSUE` files (`52` `wrap+over3L`, `28` `wrap`) proved **80/80 (`100%`)** have `orig_slot.text` starting with a native leading `\n` (`orig_breaks == 1`, body breaks `== 0`) and wrapped English adding 1+ soft `\n` *inside* the body (`cur_breaks == 2`). `core/bundle_integrity.py:809` checks `if orig_breaks == 0:` -> skips ALL 80 files (`skipped_multibreak += 1`) -> throws `"No eligible wrap... Nothing written"` -> all 80 stay stuck in `Revert Auto-Wrap (80)` forever! |
| **2** | **CLI loading animation wraps & prints downward instead of staying static on 1 line** | (a) `core/story_progress.py:42-48,151-158` uses `len(text)` instead of visual terminal cell width (`█`/`░`/`⠋`/`·`/`…` can render 2 columns wide on Windows ConHost/CJK codepages), and `pad = _last_len - len(line)` can exceed terminal width -> auto-wrap -> `\r` returns only to the wrapped line; (b) `\r`/`\n` in `detail` not sanitized; (c) `core/bundle_io.py:44` looks up wrong attribute `UnityPy.config.UnityVersionFallbackWarning` so warnings leak to `stderr` mid-progress bar. |
| **3** | **`Collecting ADV (6,664)` takes 15+ min (`ETA 15:07`) & parsers don't use 24 threads** | (a) `story_parallel.py:21,49` caps `DEFAULT_CPU_CAP = 16` + `cpus - 2`, while `story_workflow.py:858,944`, `story_config.py:1031`, `story_dispatch.py:940,1088,1097`, `search_engine.py:52`, and `xuat_index.py:659` hard-cap at `8`; (b) `story_workflow.py:941` (`Validating job`) runs pure-Python `replay()` on a **GIL-bound `ThreadPoolExecutor`** (~1 core) AND has an **$O(N^2)$** `arc_overview` scan at line 885 (`6,664 × 6,664 ≈ 44M` iterations); (c) `bundle_integrity` / `translation_inspector` run UnityPy in `ThreadPoolExecutor` (`71–87s`) instead of `ProcessPoolExecutor`. |
| **4** | **38 + 1 of 44 partial-JP LipSync bundles missed (`Set MISORA_GLOBAL_LIPSYNCOTHERS`)** | Live scan proved **38/38** `Legacy_Global\lipsync_love_Partial\` files have `lv.layout == jv.layout`, yet `repair_plan.py:223` required `global_reference.baseline()` -> failed into `Review`. Plus `lipsync_love_1033` has identical JP rows on slots `11..16` (only 1 timing metadata diff on row 11) and is 100% safe to patch in-place (`Base L`). |
| **5** | **Duplicates & review force 1-by-1 picking** | `repair_duplicates.py:81-97` only offered batch for `Auto/Misora vs Legacy_Global`. Owner's actual pairs were `Legacy_Global\lipsync_love` vs `Legacy_Global\lipsync_love_Partial` -> all fell into `AMBIGUOUS` (1-by-1). |
| **6** | **Commit loops & missing `.bak` visibility** | (a) `_installed_action()` for `protected=True` files offered only `Compare with JP` / `Keep installed` (writing nothing) then looped back to `Review Unresolved Issues`; (b) `RULES = "global-repair-3.2"` rejected legacy `3.1` journals (`movie_210200501.json`); (c) `.bak` files go to `D:\Misora-Editor\backups\` (outside `RedirectedResources` intentionally), not renamed in-place, without printing the backup folder clearly. |
| **7** | **Option 7 UX must stay minimal & flat (not cluttered)** | Keep 1 compact hub menu with zero dead-end loops, zero extra sub-layers, and 1 clean `Search / Inspect Any File` option covering ID/Path/Regional/Audio on demand. |

---

## 2. Minimal, Flat UX Design (Zero Complexity, Zero Dead-End Loops)

```text
==================================================================
  INSTALLATION INTEGRITY · TruthVersion 10072000
==================================================================
  Scanned:    2,965 files (2,965 episodes)
  Healthy:    2,8xx OK
  Actionable: 80 Auto-Wrap · 44 Untranslated JP · 18 Missing Text · 4 Hazard
  Info:       2,608 files lack local audio banks (info only)
  Report:     ...\integrity_report.html
------------------------------------------------------------------
  1  Revert Auto-Wrap & Spacing (80)          — Unwrap soft breaks (preserves leading \n, .bak saved)
  2  Queue Untranslated JP to Auto Story (44) — Batch queue all ADV/LipSync/Movie JP lines -> 1 job
  3  Resolve Duplicate Pairs (N pairs)        — 1-click batch by folder pair (.bak saved, undoable)
  4  Review Remaining Issues (22)             — Missing Text, Hazards, Conflicts (batch or single)
  5  Manage Active Repair Jobs (M)            — Dispatch, Collect & Apply, Recover, or Undo
  6  Search / Inspect Any File                — Jump to any ID, path, Regional diff, or Audio note
  R  Open HTML Report
  0  Back to Main Menu
==================================================================
```

**UX Simplicity Guarantees:**
- **Every visible count is guaranteed solvable:** If Choice `1` shows `(80)`, running it fixes **80/80** (`80 -> 0`) and prints `Backups saved in: D:\Misora-Editor\backups\ (80 files)`.
- **Max 1 level deep:** No nested sub-menus for HTML logs (HTML report already links to Technical Log), no `Keep installed` infinite loops, no forcing 1-by-1 picking for repeated folder pairs.
- **24-thread speed is automatic:** Zero user setup required — `workers=0` (Auto) automatically uses all 24 threads.

---

## 3. Exact Code Changes by Component

### A. 80/80 Leading/Trailing-Break-Preserving Unwrap & Zero-Loop Guarantee (`core/bundle_integrity.py`)
Add ONE shared pure helper `_plan_slot_unwrap(cur_text, orig_text, *, brk, flatten_all, fix_illegal_breaks) -> tuple[str | None, bool, bool]` used by **both** `_adv_health_metrics()` (`can_revert_wrap`) AND `revert_autowrap()`:
```python
_LEAD_BRK_RE = re.compile(r"^(?:\r?\n|\\n)+")
_TRAIL_BRK_RE = re.compile(r"(?:\r?\n|\\n)+$")

def _split_edge_breaks(text: str) -> tuple[str, str, str]:
    if not text:
        return "", "", ""
    lead_m = _LEAD_BRK_RE.match(text)
    lead = lead_m.group(0) if lead_m else ""
    rest = text[len(lead):]
    trail_m = _TRAIL_BRK_RE.search(rest)
    trail = trail_m.group(0) if trail_m else ""
    body = rest[:len(rest) - len(trail)] if trail else rest
    return lead, body, trail
```
- When `orig_text` is present:
  - Split `orig_text -> (orig_lead, orig_body, orig_trail)` and `cur_text -> (cur_lead, cur_body, cur_trail)`.
  - If `_norm_break_count(orig_body) == 0` AND `_norm_break_count(cur_body) > 0`:
    - Unwrap **ONLY `cur_body`** via `word_wrap.unwrap_text(cur_body, break_char=brk, preserve_blank_paragraphs=False, clean_illegal_breaks=...)` and reconstruct `cur_lead + res.unwrapped_text + cur_trail`!
    - Preserves exact leading `\n` (`\nThe Guild Management...`) and trailing `\n` — **fixes all 80/80 live bundles deterministically!**
- **Zero-Loop Invariant:** Compute `revertable_slots` using this exact helper inside `_adv_health_metrics()`; set `can_revert_wrap` to `True` **ONLY** when `revert_autowrap(flatten_all=False)` is guaranteed to modify at least 1 slot/box/PA-04/glued boundary! (Files with only intentional multi-break `orig_body` diffs are never dumped into a no-op loop.)

### B. Static 1-Line CLI Progress Bar & Warning Suppression (`core/story_progress.py`, `core/bundle_io.py`)
- **`core/story_progress.py`**:
  - Enable Windows VT100 (`ENABLE_VIRTUAL_TERMINAL_PROCESSING`) on `stderr` TTY when available -> redraw with `\r\x1b[2K` + clamped single-line frame (eliminates wrap-on-resize permanently!).
  - Strip `\r`, `\n`, `\t` from `label` & `detail`.
  - Compute exact terminal column width via `unicodedata.east_asian_width()` (counting `W`/`F` as 2 cols, and on non-VT/legacy Windows ConHost using safe single-width ASCII `[####----]` / `|/-\\` so East Asian Ambiguous `█░⠋` never double-width wraps!). Clamp strictly to `max(20, terminal_width - 2)`.
- **`core/bundle_io.py`**:
  - Fix `UnityVersionFallbackWarning` suppression: filter `warnings.filterwarnings("ignore", message=r".*No valid Unity version found.*")` plus `UnityPy.exceptions` / `UnityPy.files.BundleFile` / `UnityPy.files.SerializedFile` in both main and worker processes.

### C. True 24-Thread Multi-CPU Parallelism Across ALL Parsing & Validation Paths
- **`core/story_parallel.py`**:
  - Set `DEFAULT_CPU_CAP = 24` and `default_cpu_workers(0) -> min(cap, cpus)` (full **24** on a 24-thread CPU).
  - Add **`init_validate_worker`** + **`validate_episode_worker`** for `story_workflow.prepare()` (`Validating job`): loads glossary once per process, uses precomputed $O(N)$ `arc_index` (eliminating 44M iterations!), compares raw packet bytes directly, and runs across **24 processes** via `parallel_process_map` (falling back safely when mocked in tests).
  - Add **`parse_integrity_bundle_worker`** (suppressing `UnityVersionFallbackWarning` in child processes) opening installed + CDN `.unity3d` across **24 processes** for `bundle_integrity.check_integrity_with_views()` and `translation_inspector.inspect_translations()` (falling back to threads when `inspect_file` / `audit.pristine` are monkey-patched in tests or `< 8` items).
- Remove ALL hardcoded `min(8, cpu_workers)` caps in `core/story_workflow.py` (`858`, `944`), `core/story_config.py` (`1031`), `core/story_dispatch.py` (`940`, `1088`, `1097`).
- Raise `MAX_SEARCH_WORKERS = 24` (`core/search_engine.py:52`) and `MAX_XUAT_WORKERS = 24` (`core/xuat_index.py:659`).

### D. 44/44 LipSync Partial-JP Detection & Legacy `3.1` Compatibility (`core/repair_plan.py`, `core/repair_state.py`)
- **`core/repair_plan.py`**:
  - When `provenance == PROVENANCE_GLOBAL_DERIVATIVE` and `d.jp is not None` and `d.local.layout == d.jp.layout` and `baseline()` is unavailable: route cleanly through **`Base L`** (`_select_parts(d)`) -> `Translate` (`UNTRANSLATED_JP`) without requiring `MISORA_GLOBAL_*` (immediately detects all **38/38** `Legacy_Global\lipsync_love_Partial\` files!).
  - For `LIPSYNC` where `len(d.local.slots) == len(d.jp.slots)` and every JP slot's `(key, text)` matches `d.jp` verbatim (`lipsync_love_1033`): allow safe **`Base L`** in-place JP-row translation preserving all installed timings!
- **`core/repair_state.py`**:
  - Accept `r["rules"] in {"global-repair-3.1", RULES}` in `verify()` and `exclusions()` (upgrading to `RULES` on save) so `movie_210200501.json` works cleanly.
  - Allow `Base L` verification on `GLOBAL_DERIVATIVE` / `LIPSYNC` without `MISORA_GLOBAL_*`.

### E. Dynamic Folder-Pair Batch Duplicates, Zero-Loop Review & Hub Search (`core/repair_duplicates.py`, `core/story_launcher.py`, `ui/dialogs/bundle_audit_common.py`)
- **`core/repair_duplicates.py`**: Add `PATTERN_FOLDER_PAIR` + `folder_pair: tuple[str, str]` so ANY 2-copy readable duplicate pair across two distinct folders (`lipsync_love vs lipsync_love_Partial`, `Auto/Misora vs Legacy_Global`, etc.) groups dynamically for **1-click batch resolution**.
- **`core/story_launcher.py` & `ui/dialogs/bundle_audit_common.py`**:
  - Dynamic folder-pair batch menu + clear `.bak` backup folder summary (`Backups saved in: D:\Misora-Editor\backups\`).
  - `_installed_action()` returns mutation flag (never looping on `Keep installed`/cancel) and offers `Backup & Quarantine (.bak)` on defective `protected=True` files; `_review_unresolved_cli()` adds group batch actions (`Sync All Missing CDN`, `Backup & Quarantine All (.bak)`).
  - Add 1 clean `Search / Inspect Any File` option in Option 7's flat hub (search by ID/path, view `REGIONAL_DIFFERENCE` or `AUDIO_UNVERIFIED` on demand).

---

## 4. Verification Plan (Executed Before Any PR)

1. **Live Read-Only Verification on Owner's 24-Thread Machine (`%TEMP%` only, zero writes to `C:\[Gacha]\PriconneRe-TL` or `D:\CDN`):**
   - **80/80 Word-Wrap Proof:** Run dry-run/disposable copy of those exact 80 `HEALTH_ISSUE` files -> confirm **80/80** unwrap cleanly, preserve leading `\n`, create `.bak`, and drop `HEALTH_ISSUE` from `80 -> 0`.
   - **44/44 LipSync Partial-JP Proof:** Confirm **44/44** partial LipSync bundles land in `UNTRANSLATED_JP` (`0` stuck on `Set MISORA_GLOBAL_LIPSYNCOTHERS`).
   - **24-Core Speed Benchmarks:** Measure `check_integrity_with_views` (~2,965 files) and `prepare()` (`Validating job` on `20261231-6ea385b499`, 6,664 episodes) vs prior `71–87s` and `15:07` ETA!
   - **Static 1-Line Progress Proof:** Verify `0` wrapped frames and `0` `UnityVersionFallbackWarning` lines on `stderr`.
2. **Automated Suites:** Focused new tests + `test_v162_integrity_and_translation_inspection` + `test_story_workflow_headless_contract` + `test_story_cli_resilience_and_ui` + Tier 1 + Tier 2 + `generate_symbol_index.py --check`.
