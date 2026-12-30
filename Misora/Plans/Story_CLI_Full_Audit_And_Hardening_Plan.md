# Misora Story Pipeline — Rev 4 (Final): Git-First Publishing, UX Overhaul, Agent Token Optimization, Whole-Episode Integrity & 2-Gate Health/QC Validator

> **Revision 4 (2026-12-30):** Adds **Section D (Whole-Episode Integrity Guarantee + Mandatory Scriptable 2-Gate Validator: Check 1 Compiled Health + Check 2 Zero-False-Positive Quality Control)** on top of Rev 3's Git-First architecture, 22 UX/reliability fixes, and 4 Agent token optimizations (**30 total verified items**). Ready for execution upon approval.

---

## Goal Description

This plan delivers a complete, end-to-end engineering & UX overhaul of the **Misora Story** pipeline:
1. **Git-First Publishing & Collection (`git commit-tree` + `git push`)** via an auto-managed internal bare cache (`.local/web_cache/<owner>__<repo>.git`): **zero manual clone, zero GitHub REST API rate limits, ~5–15 seconds for 9,478 files, zero Collect truncation** (with fixed Mimi-parity inline-tree REST API only as a rare no-git fallback).
2. **Whole-Episode Integrity Guarantee:** 1 episode = 1 complete `.unity3d` file — **never split mid-episode** across batches, segments, or translators, preventing translator hallucination and mid-episode tone/context breaks.
3. **Mandatory Scriptable 2-Gate Validation (`core/story_qc.py` + `story.bat verify-run [--json]`):**
   - **Check 1 (Compiled Bundle Health):** Reopens and validates every compiled scratch `.unity3d` bundle across **ALL 3 families (ADV, LipSync, Movie)** *before* installing to `RedirectedResources/Auto/Misora/`.
   - **Check 2 (Quality Control — Linebreak Compliance & Anti-Stripping / "Penggundulan"):** Strictly calibrated for **ZERO false positives** — rejects replies/bundles where the Agent stripped linebreaks, inserted illegal `<br>`/`\\n` hacks, duplicated slots across a multi-line box, or gutted substantial JP sentences into stubs. Rejected episodes are cleanly quarantined (`isolation.json`) and never installed.
4. **22-Point Reliability & UX Overhaul + 4 Agent Token Optimizations:** Local-first `Ctrl+C` safety, 3-step wizard with 1 Pre-Flight Summary Card (GitHub Push default **ON**, obsolete episode/budget prompt **removed**), Settings loop without rescan, silent auto-verification of official empty CDN files, compact Main Menu, and ~60–80% speaker token savings for Agents.

---

## Complete 30-Item Master Ledger

### A. Core Transport & Reliability Bugs (12 items)

| ID | Severity | File(s) | Problem & Fix |
|---|---|---|---|
| **BUG-01** | **CRITICAL** | `core/story_web.py` | **9,478 sequential `POST /git/blobs` calls.** → Primary engine switched to **Managed Bare Git Cache** (`git commit-tree` + `git push`, 0 API calls, ~5–15s). REST API fallback fixed to inline `POST /git/trees` (300 files / ≤4 MiB). |
| **BUG-02** | **CRITICAL** | `core/story_dispatch.py`, `core/story_web.py` | **`Ctrl+C` during GitHub publish wipes local Agent + ZIP jobs.** → Commit local `exchange/` + `zips/` + `lib.persist(updated)` **FIRST**, completely outside remote push. `Ctrl+C` or network drop leaves local jobs 100% intact and retryable via Option 9 / `publish-web`. |
| **BUG-03** | **CRITICAL** | `core/story_web.py` | **Collect API fails with `truncated: true`** (`?recursive=1` on repo root). → Primary Git-First Collect uses `git fetch` + `git ls-tree` (zero truncation). API fallback walks subtrees `Misora/<run>/<hex>/<shard>` safely. |
| **BUG-04** | **CRITICAL** | `core/story_web.py`, `core/story_launcher.py` | **Opaque errors & late auth failure.** → Run 1-sec `git ls-remote` preflight check *before* extracting episodes (and on Save in Settings). Surface exact redacted Git stderr / GitHub JSON `message` + `Retry-After`. |
| **BUG-05** | **HIGH** | `core/story_launcher.py` | **Main Menu lies `Web repo [unset]`** even when `web_repo` is set. → Show `Web board [saved] <slug> [OK · Git push]`, hide `Web git` unless explicitly set, warn on `work_dir` repo overlap, always show `Publish / Retry GitHub Push` in Option 9 when unpublished. |
| **BUG-06** | **HIGH** | `core/story_workflow.py` | **Single-threaded 6,904-episode `prepare()` bottleneck.** → Skip redundant same-call replay right after `dispatch()`, and parallelize `replay()` across up to 8 threads on `collect`/`apply`/`resume`/`publish-web`. |
| **BUG-07** | **HIGH** | `core/story_launcher.py` | **Double-scan on Main Menu → Option 1/2/3/4/6/9.** → Reuse fresh scan state and skip redundant rescans after read-only actions. |
| **BUG-08** | **HIGH** | `core/story_dispatch.py` | **CLI `--batch-size` on Hybrid partitioned `bXX` instead of `wXX`.** → Fix `partition_nested_hybrid()` for headless CLI scripts while removing the interactive prompt completely (UX-15). |
| **BUG-09** | **MEDIUM-HIGH** | `core/story_dashboard.py`, `core/story_launcher.py` | **4 Dashboard bugs:** `handoff()` erasing sibling active runs; 15s refresh resetting filters/search/pages/expanded cards; unsynchronized `_live_views()` cache; false `"Set web_repo in Settings"` label. → Fix all 4. |
| **BUG-10** | **MEDIUM** | `core/story_web.py`, `core/story_launcher.py` | **Multi-shard `pub_sha` mismatch.** → Git push creates 1 clean commit SHA; API fallback persists per-shard `web_shards[sid]["pub_sha"]`. |
| **BUG-11** | **MEDIUM** | `core/story_web.py` | **Zero retry on concurrent `main` advance / transient errors.** → Auto-retry up to 3× on non-fast-forward `git push` (and HTTP 409/422 + 502/503/504/429 in API fallback). |
| **BUG-12** | **MEDIUM** | `core/story_launcher.py` | **`Hld/I` double-counts episodes** in both `lib.busy` and `lib.isolations`. → Deduplicate via SID set union. |

---

### B. Deep UX Fixes (10 items: UX-13..UX-22)

| ID | File(s) | UX Trap & Fix |
|---|---|---|
| **UX-13** | `core/story_launcher.py` | **False `Master DB [off] (disabled via --no-db)`.** → Distinguish `[auto] - (not found — optional)` vs `[saved] - (disabled in Settings)` vs `[cli] - (disabled via --no-db)`. |
| **UX-14** | `core/story_launcher.py` | **Full 10,745-file rescan after read-only actions** (`4. Browse`, `D`, `5 -> Back`). → Rescan only after mutating actions. |
| **UX-15** | `core/story_launcher.py` | **Obsolete `Web/ZIP segment token budget or #N episodes >` prompt.** → **DELETED** from interactive wizard; uses configured budgets from `5. Settings` / Desktop Options automatically. |
| **UX-16** | `core/story_launcher.py` | **6–7 scattered prompts before starting.** → Collapsed into **3 steps**: `1. Target` → `2. Mode` → **`3. Unified Pre-Flight Summary Card`** (`[Enter] Start \| W=Wrap \| B=Auto Box \| G=GitHub ON/OFF \| 0=Cancel`, GitHub default **ON**). |
| **UX-17** | `core/story_launcher.py` | **Option 2 hides Watch Live for 1 active run; Option 9 auto-opens browser every entry.** → Always offer Collect / Watch / Watch+Auto-Apply in Option 2; in Option 9 show concise terminal summary + explicit `Open Dashboard` action. |
| **UX-18** | `core/story_launcher.py` | **`5. Settings` kicks back to Main Menu after every single edit.** → Loop inside `_settings()` until `0 Back` with immediate 1-sec `git ls-remote` test when saving `web_repo`. |
| **UX-19** | `core/story_launcher.py`, `core/story_workflow.py` | **280 official empty CDN files interrupt runs mid-way & default to Held.** → Silently auto-verify `no_translatable_lines` / `no_text_asset` holds against official manifest MD5 (~1s, read-only), mark official matches as `Proven`, and **ONLY prompt** if any file is actually corrupt / MD5-mismatched! |
| **UX-20** | `core/story_launcher.py` | **50-line Main Menu pushes inventory off screen & scrolls away run summaries.** → Compact 1-line-per-option Main Menu showing `D` & `W` shortcuts + interactive `Press Enter to return to Main Menu...` pause after action summaries. |
| **UX-21** | `core/story_workflow.py` | **Cancel/Undo dumps 7,184 episode IDs (57k chars) into terminal.** → Truncate preview to first 8 IDs + `... (+7,176 more)`. |
| **UX-22** | `core/story_reset.py` | **Reset Option 2 wipes `cdn_non_translatable.json` & Option 1 leaves stale dashboard HTML.** → Keep `cdn_non_translatable.json` in `scope="work"` (only wipe in `scope="all"`), include `web_cache` in `work`/`all`, and clear/refresh `latest_dashboard.html` on active deletion. |

---

### C. Agent & Web Token-Efficiency Optimizations (4 items: TOK-01..TOK-04)

| ID | Estimated Savings | File(s) | Exact Optimization |
|---|---|---|---|
| **TOK-01** | **~60–80% fewer speaker tokens** | `core/story_worker.py` | Replace `seen["speakers"] = []` wipe-on-every-episode with per-speaker `spk_step` staleness tracking (`_SPEAKER_STALE_STEPS = 12`) + compact 1-line `["spk_pin", ...]` reminder for `third_person_name` characters on episode change. |
| **TOK-02** | **~25–35% fewer Agent turns** | `core/story_worker.py` | Smart tail-absorption in `_window()`: allow up to `150` lines / `7500` chars when the remaining tail of an episode fits in 1 turn (prevents tiny ≤30-line stub turns). |
| **TOK-03** | **~35–45% fewer instruction tokens + `-1,716` GitHub files** | `core/story_dispatch.py`, `core/story_web.py` | Tighten `PROMPT`/`AGENTS.md`/`BATCH_RULE`/`_web_prompt()` to zero-fluff directives (keeping exact `PERSONA` + `third_person_name` rules). Push **1 shared `WORKER_RULES.md`** at run root on GitHub instead of 858 duplicate `AGENTS.md` + 858 `PROMPT.txt` files. |
| **TOK-04** | **Cleaner wire context** | `core/story_worker.py` | Keep `narrative_packet()` 100% replay-compatible while resolving short English speaker names in `prev` context and keeping `tok`/`terms` delta cache persistent across episodes. |

---

### D. Whole-Episode Integrity & Scriptable 2-Gate Validation (4 items: QA-01..QA-04)

| ID | File(s) | Requirement & Exact Implementation |
|---|---|---|
| **QA-01** | `core/story_dispatch.py`, `core/story_worker.py` | **Whole-Episode Integrity Guarantee (Never Cut Mid-Episode):** Enforce `assert_whole_episode_partition()` across `partition_episodes_by_tokens()` and `partition_nested_hybrid()` guaranteeing every `sid` (1 complete `.unity3d` file) belongs to **exactly 1 batch (`bXX`)** and (in Hybrid) **exactly 1 segment (`wXX`)**, with **100% of that episode's lines** inside `packets/<sid>.json`. Oversized single episodes stay intact in 1 unit (`oversized=True`) — never split across different translators. |
| **QA-02** | `core/story_qc.py` *(NEW)*, `core/story_apply.py` | **Check 1 — Post-Compile Bundle Health Gate (ALL 3 Families: ADV + LipSync + Movie):** Runs automatically on the compiled scratch `.unity3d` file *before* `publish_file_atomic()` installs it to `RedirectedResources/Auto/Misora/`:<br>• **Container & Asset:** Non-zero `UnityFS\0` header, clean reopen via `opened()`, exact `asset_path_id` & `asset_name`.<br>• **ADV:** Exact `raw_script_bytes == binary`, `doc.to_binary() == binary`, `expected_layout` match, non-empty PA-04 continuation boxes, zero `installed_bundles.hazards()` (unbalanced NGUI/ruby tags, broken escapes, control chars).<br>• **LipSync *(previously missing reopen check!)*:** Reopen compiled bundle, verify exact `len(doc.all_records)` & row indices, exact round-trip text match, zero placeholder rows, zero `hazards()`.<br>• **Movie *(previously missing reopen check!)*:** Reopen compiled bundle, verify exact row count, **exact float32 `start`/`end` timing parity**, exact round-trip text match, zero `hazards()`.<br>• **Post-Compile Completeness:** Verify zero leftover untranslated Japanese (`japanese()`, exempting emoticons `_FACE` & protected spans) and zero accidentally blanked translated slots. |
| **QA-03** | `core/story_qc.py` *(NEW)*, `core/story_worker.py`, `core/story_workflow.py`, `core/story_apply.py` | **Check 2 — Deterministic Quality Control Gate (Linebreak Compliance & Anti-"Penggundulan" / Stripping — ZERO False Positives):**<br>**Hard Rejects (100% unambiguous violations → rejected & quarantined in `isolation.json`, never installed):**<br>1. **Illegal break hacks in reply:** Reject `<br>`, `<br/>`, `<br />`, raw `\n`/`\r`, literal `\\n`, or standalone `/n` inside any slot.<br>2. **Multi-line box slot duplication:** In a multi-line box (`len(field["ids"]) >= 2`), reject if an Agent duplicates identical text across 2+ distinct JP slots inside the same box.<br>3. **Post-compile linebreak stripping ("tanpa linebreak sama sekali"):**<br>&nbsp;&nbsp;• For ANY family, if the original JP field had `K >= 1` native linebreaks (`BREAK.findall(orig)`), verify the **compiled bundle text** still contains `>= K` native linebreaks.<br>&nbsp;&nbsp;• For ADV when `word_wrap=ON`, verify that long compiled dialogue/narration boxes (measured width `> 1.15 × 54d` with wrappable spaces) actually contain linebreaks (never stripped/bypassed into a single overflowing 100+ char line!).<br>4. **Indisputable extreme stripping ("penggundulan"):**<br>&nbsp;&nbsp;• **Single-slot gutting:** ONLY when JP slot has **`>= 25` actual kana/kanji** (never short phrases/greetings!) AND restored EN has **`< 15` visible alphanumeric chars**.<br>&nbsp;&nbsp;• **Multi-sentence deletion:** ONLY when JP slot has **`>= 3` JP sentences** (`。`/`！`/`？`) totaling **`>= 35` JP chars** AND restored EN has **`< 20` visible chars**.<br>&nbsp;&nbsp;• **Whole-episode gutting:** ONLY on episodes with `>= 15` dialogue lines and `>= 400` total JP chars where total EN visible chars `< 0.55 × total JP chars` (normal JP→EN is `1.8×–3.2×`).<br>**Non-Blocking Review Flags (never false-positive reject):** Borderline shortness (`0.55–1.0×`), PA-04 hazard-blocked `>3`-line boxes, `third_person_name` persona drift, and `word_wrap=OFF` long single-line inputs are logged to `<sid>.review.json` only! |
| **QA-04** | `core/story_qc.py` *(NEW)*, `core/story_workflow.py` | **Scriptable CLI Gate (`story.bat verify-run --run <run> [--json]`):** Runs **Check 1 (Compiled Health on scratch rebuild)** + **Check 2 (QC: Linebreak + Anti-Stripping)** across all ready/returned episodes of a run *without installing* (dry-run compilation into temp scratch), printing a per-episode report (or strict machine-readable JSON with `--json`) and deterministic exit codes (`0` = all pass, `1` = Health failure, `2` = QC failure). Also executed automatically inside `collect` / `apply` before any bundle is installed! |

---

## Pre-Install Validation Pipeline (Check 1 + Check 2)

```mermaid
flowchart LR
    REP["Returned Episode Reply\n(.txt / .json)"] --> QC_PRE["Check 2a — Pre-Compile QC\n• Exact slots, tags, masks, ruby, no JP\n• No <br> / \\n / /n hacks\n• No intra-box duplicate slots\n• Anti-penggundulan (0% false-positive thresholds)"]
    QC_PRE -->|"FAIL"| ISO["REJECT & QUARANTINE\n(isolation.json with exact slot reason)\nNEVER installed!"]
    QC_PRE -->|"PASS"| BUILD["Compile Scratch .unity3d\n(inject + 54d wrap + PA-04 auto-box)"]
    BUILD --> HEALTH["Check 1 — Compiled Health Gate\n(ADV + LipSync + Movie)\n• Reopen scratch UnityFS\n• Asset/binary/layout/timing parity\n• Zero hazards & zero JP/empty leaks"]
    HEALTH -->|"FAIL"| ISO
    HEALTH -->|"PASS"| QC_POST["Check 2b — Post-Compile Linebreak QC\n• Compiled breaks >= original native breaks\n• Wrap=ON long boxes actually wrapped\n• PA-04 split boxes non-empty & valid"]
    QC_POST -->|"FAIL"| ISO
    QC_POST -->|"PASS"| INST["publish_file_atomic()\nInstall to Auto/Misora/ + write receipt"]
```

---

## User Review Required

> [!WARNING]
> **Reminder about `ImaterialC/Misora-Reference` overlap**
> Your `misora_config.json` currently sets both `work_dir = D:\Reference\Misora-Reference` and `web_repo = ImaterialC/Misora-Reference`. Even with fast ~10s Git push, pushing 8,025 episodes will commit ~7,760 packet files to `main` of `ImaterialC/Misora-Reference`. We recommend pointing `web_repo` to a dedicated board repo (e.g. `ImaterialC/Misora-Board`), and Misora will show a clear non-blocking warning whenever an overlap is detected.

---

## Proposed File Changes

1. **[NEW] `core/story_qc.py`** — Pure-Python (zero Tkinter, Rule 22 compliant) 2-gate validation engine:
   - `check_translation_qc(packet, restored, addresses, *, family)` (Check 2a: pre-compile linebreak/hack/duplicate/anti-stripping QC)
   - `check_compiled_bundle_health(scratch, family, sid, binding, addresses, restored, *, wrap_enabled, auto_insert_box, expected_layout, expected_binary, expected_timings)` (Check 1 + Check 2b: post-compile UnityFS reopen health across ADV/LipSync/Movie + compiled linebreak compliance)
   - `QCFinding` / `QCReport` dataclasses with JSON serialization for `story.bat verify-run --run <run> [--json]`.
2. **[MODIFY] `core/story_apply.py`** — Call `story_qc.check_compiled_bundle_health(...)` inside `rebuild()` for **ADV, LipSync, AND Movie** (capturing pristine Movie float32 timings + expected texts before saving) so NO corrupted or linebreak-stripped `.unity3d` can ever be installed.
3. **[MODIFY] `core/story_web.py`** — Managed Bare Git Board (`git commit-tree` + `git push --progress`, 3× rebase retry, empty-repo support, `preflight_git_board`, `detect_git_remote_slug`, `_collect_managed_git`), 1 shared `WORKER_RULES.md` at run root, resumable `publish_web()`, plus Mimi-parity inline-tree REST API fallback & subtree Collect.
4. **[MODIFY] `core/story_dispatch.py`** — Local-first commit before remote push (`Ctrl+C` safe), `assert_whole_episode_partition()` invariant, Hybrid CLI `--batch-size` segment fix, ultra-lean prompts.
5. **[MODIFY] `core/story_worker.py`** — Per-speaker staleness refresh (`_SPEAKER_STALE_STEPS = 12`) + `spk_pin`, smart tail-absorption windowing (`150` lines / `7500` chars), `<br>`/`/n` break-hack guard (standalone, zero `core.*` imports), English `prev` speaker names, lean `BATCH_RULE`.
6. **[MODIFY] `core/story_workflow.py`** — Wire `story_qc.check_translation_qc()` into `review()` (so QC rejections cleanly quarantine into `isolation.json` instead of installing!), add `verify_run(run, *, as_json=False)` + CLI `verify-run` action, parallelize `prepare()` replay & skip redundant post-dispatch replay, silent MD5 auto-verification of official empty CDN holds, truncated `remove()` output.
7. **[MODIFY] `core/story_reset.py`** — Include `web_cache` in `work`/`all`, preserve `cdn_non_translatable.json` in `scope="work"`, refresh/clear stale `latest_dashboard.html`.
8. **[MODIFY] `core/story_launcher.py`** — Compact Main Menu (`Web board`, honest `Master DB`, deduplicated `Hld/I`, repo-overlap warning, `D` & `W`), delete obsolete budget/`#N` wizard prompt, unified Pre-Flight Summary Card (GitHub default **ON**, 1-sec `git ls-remote` preflight), Settings loop with instant connectivity test, consistent Option 2 & non-spammy Option 9, read-only rescan avoidance, Enter pause after summaries, thread-safe `_live_views()`, multi-run `handoff()`.
9. **[MODIFY] `core/story_dashboard.py` & `ui/dialogs/options_tabs/paths_tab.py`** — Per-run Dashboard UI state persistence across live refreshes, honest unpublished vs unset GitHub labels + header pill, clarified Desktop Options labels.

---

## Verification Plan

### Automated Tests (`py -3.12 -B -W error::SyntaxWarning`)
- Expand `tests/test_story_cli_resilience_and_ui.py` with targeted tests for ALL 30 items, explicitly including:
  - **Whole-episode integrity:** Verify `partition_episodes_by_tokens` & `partition_nested_hybrid` never split an episode even when single episode exceeds budget (`oversized=True`).
  - **Check 1 (Compiled Health):** Verify ADV, LipSync, AND Movie post-compile reopen checks catch corrupted scratch bundles, timing drift (Movie), row mismatch (LipSync), empty PA-04 continuation boxes, and leftover JP.
  - **Check 2 (QC — Zero False Positives):**
    - **Must REJECT:** `<br>` / `\\n` / `/n` hacks, intra-box duplicate slots, stripped compiled linebreaks (`orig_breaks >= 1` → `compiled_breaks == 0`), unwrapped 120-char ADV box when `wrap=ON`, single-slot gutting (35 JP chars → `"Okay."`), multi-sentence gutting, whole-episode gutting (`< 0.55×`).
    - **Must PASS (ZERO false positives):** Short natural EN translations (`"おはようございます！"` → `"Morning!"`, `"分かりました"` → `"Got it."`, `"えっ…！"` → `"Huh?!"`), legit emoticons (`(>_<)`), legit `[[G_...]]` masks, intentional `wrap=OFF` long single-line inputs, and borderline lines (logged as non-blocking flags only!).
  - **Scriptable CLI:** Verify `story.bat verify-run --run <run> --json` returns exit `0` on clean run, `2` on QC-rejected run, and structured JSON without modifying `RedirectedResources/`.
  - **Git-First + Local-First + UX + Token Efficiency:** Real local bare-remote push & collect, 3× rebase retry, `Ctrl+C` preserving local Agent+ZIP, API inline-tree fallback (0 `/git/blobs`), speaker staleness refresh, tail-absorption windowing, honest Main Menu & Dashboard state persistence.
- Exact verification commands:
  ```powershell
  py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_story_cli_resilience_and_ui tests.test_story_workflow_headless_contract tests.test_story_family
  py -3.12 -B -W error::SyntaxWarning -m py_compile core/story_qc.py core/story_web.py core/story_dispatch.py core/story_workflow.py core/story_worker.py core/story_apply.py core/story_launcher.py core/story_dashboard.py core/story_reset.py ui/dialogs/options_tabs/paths_tab.py
  ```
- Rule 22 guard (`story_qc.py`, `story_web.py`, `story_dashboard.py`, `story_parallel.py`, `story_worker.py` zero `tkinter`; `story_worker.py` zero `core.*`) + symbol index check.

### Manual Verification
1. Launch `story.bat` → check compact Main Menu, `Web board [OK · Git push]`, honest `Master DB`, Settings loop.
2. Start a Hybrid run → confirm 1 Pre-Flight Card (no budget/#N prompt, GitHub ON) → confirm silent empty-CDN verification, local save first, and ~5–15s Git push.
3. Run `story.bat verify-run --run <run> --json` on a translated run → confirm Check 1 (Health) + Check 2 (QC) report cleanly and reject synthetic stripped/no-linebreak replies into `isolation.json` without touching `Auto/Misora/`.
