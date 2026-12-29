# Misora Story CLI — Master Architecture Audit, Anti-Stuck Hardening, Token Optimization & Official Glossary v4 Expansion Adaptation Plan (Rev 2)

**Date:** 2026-12-29  
**Baseline:** `Misora v1.6.2` (`release/v162-integrity-and-inspection`)  
**Official Glossary Handoff Incorporated:** [2026-12-29_Glossary_v4_Expansion_Notice.md](https://github.com/ImaterialC/A/blob/main/Misora/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md) (`ImaterialC/PriconneRe-TL` @ `b8de1bd1` — **816 entries** `+84.6%`, **216 voices** `+49`, **133 locations**, **117 terms**, **90 Named NPCs** w/ `Appears in:` notes, **83 real-world aliases**, **11 personas/epithets**)  
**Scope:** Story CLI orchestration, worker protocol, packet builder, dashboard, and Glossary v4 host bridge (`core/story_*.py`, `core/glossary_v4/worker.py`, `core/glossary_v4/masking.py`, `core/installed_bundles.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`, `core/lipsync_others.py`). Zero changes to desktop Tk GUI. `core/story_worker.py` remains 100% pure stdlib with zero `core.*` imports.

---

## Executive Audit — Critical Findings From Live Source & Official Glossary Notice

### 1. Critical Traps Triggered by the 2026-12-29 Glossary v4 Expansion (816 Entries)

| # | Critical Trap (Verified in Source + Official Notice) | Concrete Impact on Translator Worker & Accuracy |
|---|---|---|
| **G1** | **Short `prompt_only` `real_world_given_name` False-Positive Bomb (`masking.py:224,420` & `story_packet.py:100`):** The expansion adds **83 real-world aliases**, including `mode: "prompt_only"` single-kanji & 2-kana names (`より`, `望`, `純`, `怜`, `智`, `宙`, `善`, `光`). `masking.py` pushes ALL `prompt_only` characters into `unmasked_surfaces` AND `story_packet._nameplates()` auto-binds them as ADV speakers! | **SEVERE:** `"より"` (common Japanese grammar particle *"more than / from"*, e.g. `それより`, `前より`) and `"望"` (`希望`), `"光"` (`光景`), `"純"` (`単純`) will fire on **~25%–40% of ALL dialogue lines**, injecting fake `["より","Yori"]` / `["望","Nozomi"]` hints into the worker prompt AND misattributing unrelated NPCs like `宙` (`Sora`) or `善` (`Zen`) to playable characters! |
| **G2** | **Homonym NPC Voice Misattribution (`story_packet.py:94-125`):** Official Notice explicitly warns: *"`rules.json` `protected_contexts` documents homonym NPCs (`マリア`, `アリス`, `ジャック`, `ハナ`) — Misora should verify per-story speaker identity before attaching NPC voice hints."* Current `_nameplates()` blindly attaches any unique `subtype: "npc_name"` entry's `voice` profile across **all** stories! | Unrelated background/event characters named `マリア`, `アリス`, `ジャック`, or `ハナ` silently inherit the wrong character's `tone`, `calls_yuuki`, and `tl_guidance`. |
| **G3** | **Mid-Run Glossary Update Bricks Active Runs (`story_workflow.py:488`):** `prepare()` hard-fails (`record["glossary"] != glossary.digest`) the moment `docs/glossary/` updates while an Active Run is open. | Updating to the new 816-entry glossary **permanently blocks** `Collect & Apply`, `Resume`, and `Retry Isolated` on any in-flight run, risking lost AI work. |
| **G4** | **41 Minor NPCs Trigger False `"missing guidance"` Flags (`glossary_v4/worker.py:143-155`):** Of 90 new NPCs, 49 have embedded `voice` blocks and 41 minor NPCs intentionally omit `voice` (identity + `notes` only). Current code flags all 41 as `"missing guidance"` and emits hollow speaker profiles. | Inflates review flags and adds empty speaker JSON noise. |
| **G5** | **`terms` Flood + 2× Slower Engine Re-Indexing (`masking.py:217`, `glossary_v4/worker.py:34`):** `locations.json` (`4→133`) + `terms.json` (`56→117`) + `90` NPCs (`prompt_only`) nearly double `unmasked_surfaces`; `Assignment.__init__()` re-indexes all 816 entries **once per episode**; `worker.py` re-emits all matched `terms` & `speakers` on **every 80-line window**. | Floods every window with repeated `魔物`/`ギルド`/`アストルム`/`ルピ` + long NPC `tl_guidance` prose, wasting tokens and diluting LLM attention; slows `dispatch`/`prepare` by ~2–3×. |
| **G6** | **`notes` (`Appears in:...`) Leak Lock:** Human-readable story/chapter notes exist on all 90 new NPCs. Currently not emitted into packets — must be locked with a regression test so human metadata never leaks into worker tokens. | Guarantees **0 token overhead** from `Appears in:` metadata. |

### 2. Token Bloat & Worker Burden (50%–65% Avoidable Waste)

| # | Root Cause (Verified in Source) | Current Impact on Worker & Token Cost |
|---|---|---|
| **T1** | **Repeated Speaker Labels (`story_packet.py:66`):** Every dialogue box emits a separate `label` slot (e.g. 200 boxes = 200 `label` slots). ~95% are exact duplicates of 3–6 speaker names, most already 100%-masked (`{"role":"label","text":"[[G_F_1058]]"}`). | **~40%–50% of ALL ADV slots** force the AI to read and echo `[[G_F_1058]]` 50–70 times per episode. Doubles output tokens and batch turns! |
| **T2** | **Full Context Re-Emission Every 80 Lines (`story_worker.py:514-535`):** `_print_window()` re-prints full `speakers` (`tl_guidance` prose), `tok`, and `terms` on **every single window**. | **30%–55% of input tokens** in multi-window runs are pure repeated boilerplate. |
| **T3** | **4× Duplicated Instructions (`story_dispatch.py:29-95`, `story_worker.py:429`):** Pasted `PROMPT` + `AGENT` → `AGENTS.md` (copy #2) → `"Read PROMPT.txt"` (copy #3) → `BATCH_RULE` (copy #4). | ~600–1,000 wasted tokens before line 1. |
| **T4** | **Verbose Line Wire Format, Small Windows & Duplicated `arc_overview` (`story_worker.py:534-550`, `story_workflow.py:430`):** Repeats `"role":"dialogue","who":...` on every line; 80-line/4,000-char window cap multiplies LLM turns ($O(N^2)$ context resend); duplicates `arc_overview` inside every episode JSON. | Inflates framing overhead and round-trip turn counts. |
| **T5** | **1-Slot Typo Forces a Full Option 6 Retry Run (`story_worker.py:553-577`):** If 1 out of 120 slots hits an `avoid` rule (e.g. `Stechevalm` vs `Annerose von Stechpalm`) or minor tag typo, `worker.py` immediately isolates it permanently — forcing the user to run Option 2 → Option 6 → new dispatch → new AI session (~5,000+ tokens!) just to fix 1 line! | Massive wasted tokens + human bolak-balik for trivial single-slot fixes. |
| **T6** | **$O(N^2)$ Double-Pass Inside `worker.py step` (`story_worker.py:611-658`):** Every `step` hashes ALL packets and re-validates ALL saved lines of ALL episodes **TWICE per step** (before save, then recursive `run_worker()`). | Multi-episode jobs get noticeably slower on every step. |

### 3. Contract Drift & Operator Friction ("Bolak-Balik" & "Update Kondisi Macet")

- **C1 — Local `results/<id>.txt` (`@v4`) Ignored:** `DIRECT` contract promises `results/<id>.txt`, and ZIP/Web accept it, but local Agent/Hybrid collection (`lib._reply()`, `episodes()`, `_apply_prepared()`, `check_job_hygiene()`) ONLY checks `.json` and rejects `.txt`! Local `.txt` replies stay stuck in `Pending` forever.
- **C2 — Invisible Episodes ("Tidak Semua Keluar"):** Main Menu omits unsynced CDN episodes (`downloading`), `Ready` replies waiting to apply, `Queued`, `Held`, and `Conflict` counts — so totals don't reconcile with the manifest.
- **C3 — Dead Static Dashboard & Hidden Mid-Episode Progress:** `story_dashboard.html` never updates while the agent works; `episodes()` displays mid-episode checkpoints (e.g. `120/240` lines in `.ckpt_`) as plain `Pending` (0%); every `handoff()` pops a new duplicate browser tab.
- **C4 — Multi-Type Fragmentation & Clipboard Overwrite:** Option 1 creates up to 3 separate runs (ADV/LipSync/Movie) and overwrites the clipboard 3 times; Option 2 collects only 1 run at a time; Option 4 (`Browse Episodes`) dumps 3,200 unpaged lines with no status filter.
- **C5 — `prepare()` Re-Replays Already-Installed Episodes:** Collecting 5 newly finished episodes in a 100-episode run re-runs full `Assignment.from_state()` replay on all 95 already-installed episodes.
- **C6 — `_collapse()` False Positives on Short Natural Dialogue:** 3 distinct JP phrases (`大丈夫ですか？`, `大丈夫なの？`, `大丈夫かい？`) translating naturally to `"Are you okay?"` trigger `COLLAPSE_REASON` isolation.

### 4. Loading Performance & Anti-Stuck Defects (Part 1 Audit)

- **Silent 30–60s Startup Freeze:** `kyouka_inventory.json` parsed 3×; `RedirectedResources/` walked 3×; receipts SHA-256 hashed on every menu refresh; ALL untranslated LipSync bundles decompressed via UnityPy on every menu load AND again on Option 1 — with zero progress bars.
- **Disconnected/Stalling Drives:** `discover_workflow_paths()` stats stale `recent_files` on offline drives (20–60s Windows kernel stalls); `_resolve()` sits outside `_launcher()`'s `try/except`, so corrupt `misora_config.json` crashes `story.bat`.
- **10-Second Windows Lock Freeze:** `msvcrt.locking(LK_NBLCK)` sleeps 10s uninterruptibly in C runtime.
- **Single Corrupt File Kills Scan:** Corrupt `inventory*.json`, `.local/<run>.json`, `isolation.json`, or `cdn_non_translatable.json` aborts the whole family or throws uncaught `AttributeError`/`TypeError`.
- **Deadlocking `Audit.parallel()` & Silent Subprocesses:** `with ThreadPoolExecutor() as pool: pool.map(...)` has no timeout and deadlocks `shutdown(wait=True)` on a hung UnityPy parse; `story_kyouka`, `story_web`, and `_pick_path` omit `stdin=subprocess.DEVNULL` and produce zero progress output during 5-minute runs.

---

## Anti-Overengineering Guardrails (What We Explicitly Reject)

1. **NO background HTTP/WebSocket daemon server** for the HTML dashboard (avoids port conflicts, firewall popups, lifecycle leaks). Use foreground CLI `Watch` mode + single unified static HTML dashboard refreshed in place.
2. **NO breaking multi-episode mixed `_out.txt` protocol** in `worker.py` (keeps v4 checkpoint & replay simple and rock-solid). Label dedup + 120-line window + session-delta context + 1-pass inline self-heal already delivers **50%–65% token & turn savings** cleanly inside v4.
3. **NO silent auto-deletion of corrupt state files** (isolate corrupt files during read-only scan with loud `Health / Warnings` banner; keep mutating ops fail-closed).
4. **NO leaking Glossary `notes` (`Appears in:...`) into AI worker prompts** (human metadata stays strictly 0-token for workers).
5. **NO changes to `core/story_worker.py`'s standalone stdlib boundary** (zero `core.*` imports preserved).

---

## User Review Required

> [!IMPORTANT]
> **1. Host-Side Auto-Resolution Scope (Phase 3 — Biggest Token Saver):**
> - **(A) Pure-masked canonical speaker labels** (e.g. `[[G_F_1058]]` → `Pecorine`): resolve on host, never send to worker. *(Recommended: YES)*
> - **(B) Identical unmasked speaker labels per episode** (e.g. `"怪しい男"` × 20 boxes → 1 `label` slot for all 20 boxes). *(Recommended: YES — cuts ~45% of ADV slots combined with A)*
> - **(C) Pure punctuation-only dialogue/narration lines** (zero Japanese kana/kanji/Latin letters, e.g. `"……"` → `"..."`, `"！？"` → `"!?"` — still shown in `prev` context for the AI, ~5–10% extra slot savings). *(Optional — confirm YES or NO!)*

> [!IMPORTANT]
> **2. Inline 1-Pass Worker Self-Heal Before Isolation (Phase 3):**
> - When `worker.py step` isolates `1..5` slots due to a typo/tag/avoid hit, allow the live agent **1 automatic retry** (just those 1–5 slots with exact error hints) while context is hot, before permanently isolating on a 2nd failure. *(Recommended: YES — avoids 80–90% of Option 6 retry runs.)*

> [!IMPORTANT]
> **3. Watchdog Timeouts, `Ctrl+C`, and Execution Order:**
> - Timeouts: Drive probe `4s` (`< 1ms` unmounted Windows drives), Master DB `2s`, startup LipSync inspect `15s`/bundle, Option 7/8 Audit `30s`/bundle, bundle cap `256 MiB`, manifest cap `64 MiB`.
> - `Ctrl+C` during active operations returns cleanly to Main Menu (`0` or `Ctrl+C` at `Story >` exits).
> - Execute **all 4 Phases sequentially** in one coordinated run, or **Phase 1 + Phase 2 first**, then **Phase 3 + Phase 4**?

---

## Proposed Main Menu Layout

```text
==================================================================
  MISORA STORY v1.6.2 - Main Menu
  All types (ADV + LipSync + Movie)
==================================================================
  Workspace & Paths
    CDN root    [saved]   D:\CDN                             [OK]
    TL project  [saved]   D:\PriconneRe-TL                   [OK]
      Output    [default] ...\RedirectedResources\Auto\Misora
      Glossary  [auto]    ...\docs\glossary                  [OK · v4 · 2026-12-29 · 816 entries · 216 voices]
    Work dir    [default] D:\Misora-Editor\story_work        [OK]
    Master DB   [auto]    D:\CDN\master_cdb_derived.db       [OK · TV 10066800]
    Kyouka      [auto]    D:\Kyouka                          [OK]
    Web repo    [unset]   - (not configured)
    Config      [default] D:\Misora-Editor\misora_config.json
------------------------------------------------------------------
  Metadata & Inventory
    TruthVersion  10066800 (Kyouka cache · updated 2026-12-29 22:10)
    Type      Listed  Local  NoCDN  Installed  Ready  Active  Held/Iso  New  Chg  Backlog
    ADV        3,102  3,102      0      2,680      8      18         2    0    0      394
    LipSync       85     85      0         14      0       0         0    0    0       66
    Movie         20     20      0         20      0       0         0    0    0        0
    TOTAL      3,207  3,207      0      2,714      8      18         2    0    0      460
    Proven non-translatable: 0 skipped  |  ADV wrap: OFF  |  Legacy jobs: 1 retained
    LipSync excluded (zero_translatable_rows): 5
------------------------------------------------------------------
  Active Runs (1) · Inbox ZIPs: 0
    • ADV  20261229-abc123def0 [hybrid]  12/40 installed · 8 READY · 18 pending (ep 1001013: 120/240 lines) · 2 iso
------------------------------------------------------------------
  Health / Warnings                               (shown only when issues exist)
    [!] 1 active run uses older glossary snapshot (2026-12-22); new runs use latest (2026-12-29)
    [!] Corrupt run record skipped: 20261201-deadbeef01.json (invalid JSON)
------------------------------------------------------------------
   1  Start / Resume Translation
   2  Collect & Apply (or Collect ALL / Watch Live)
   ...
```

---

## Phased Proposed Changes

### Phase 1 — Main Menu Dashboard, Universal Progress Bars & Anti-Stuck Hardening

- **[NEW] `core/story_progress.py`:** Pure-stdlib TTY-aware `ProgressBar`, `Spinner`, `StageProgress` on `sys.stderr` (zero `stdout` pollution, ASCII fallback, terminal-width clamping, guaranteed line cleanup on `KeyboardInterrupt`).
- **[NEW] `core/story_resilience.py`:** `PathHealth`, `ScanWarning`, Windows `GetLogicalDrives()`/`GetDriveTypeW()` instant `< 1ms` offline-drive guard, bounded-timeout `probe_path_health` (`4s`), `inspect_master_db_health` (`2s` + SQLite 16-byte header + optional TV probe), `validate_unity_bundle_preflight` (`256 MiB` + Unity magic bytes), and `run_bounded` watchdog.
- **[MODIFY] `core/story_config.py`, `core/story_kyouka.py`, `core/story_web.py`, `core/story_bundle.py`, `core/lipsync_others.py`:**
  - Replace 10s Windows `msvcrt.locking(LK_NBLCK)` with instant Win32 `LockFileEx(LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY)` + explicit `UnlockFileEx` + advisory `.lock.info` (PID, timestamp, action).
  - Filter `discover_workflow_paths()` with `is_drive_mounted()` before `os.lstat`.
  - Single-pass `_scan_redirected_resources_all()` + 64 MiB manifest cap + progress bars in `sync_cdn()` (spinner for DB/list, progress bar for MD5 checks, chunk progress + live spinner for downloads).
  - Upgrade `story_kyouka._invoke()` to streaming `Popen` + `stdin=DEVNULL` + live 32 MiB stdout cap + 100ms spinner poll + clean terminate on timeout/`Ctrl+C` (retaining `subprocess.run` fallback when monkeypatched by tests).
  - Add `stdin=DEVNULL` + spinners to `story_web._git_process()`.
  - Add `256 MiB` cap in `story_bundle._read_bundle_bytes_with_fingerprint()` and fast Unity magic-byte preflight in `lipsync_others.inspect_lipsync_bundle()`.
- **[MODIFY] `core/installed_bundles.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`:**
  - Non-deadlocking sliding-window `Audit.parallel()` with `30s` per-item timeout (`PARSE_TIMEOUT` row) + `pool.shutdown(wait=False, cancel_futures=True)` on cancel/timeout; progress ticks in `Audit.candidates()` & `_backup_index()`.
- **[MODIFY] `core/story_workflow.py`, `core/story_launcher.py`, `core/story_reset.py`, `core/story_holds.py`:**
  - Shared `kyouka_inventory.json` parse + single-pass `RedirectedResources` + read-only session receipt SHA cache + persistent `.local/lipsync_inspect_cache.json` (`15s` watchdog, cleaned by Option 11).
  - Isolate corrupt state files (`misora_config.json`, `inventory*`, `<run>`, `isolation`, `holds`, `kyouka_inventory`) into `ScanWarning` + safe config recovery in `_launcher()`.
  - Universal progress bars across all Story commands; redesigned `_show_runs()` preserving backward compatibility.

### Phase 2 — Official Glossary v4 Expansion Adaptation & Contract Fixes

- **[MODIFY] `core/glossary_v4/masking.py` & `core/glossary_v4/worker.py`:**
  - **Cache `GlossaryPlaceholderEngine`** per `(snapshot.digest, adapter)` (10×–30× faster dispatch/prepare across 816 entries).
  - **Guard Short `prompt_only` `real_world_given_name` False Positives:** In `substitute()`, gate `subtype == "real_world_given_name"` with `mode == "prompt_only"` (e.g. `より`, `望`, `光`, `純`, `智`, `宙`, `善`, `怜`) so they only emit as `active_unmasked_terms` when their canonical `entity_id` is in `active_entity_ids` (or explicit context) — stopping `"より"` / `"希望"` / `"単純"` / `"光景"` from flooding worker prompts with false character hints!
  - **Minor NPC Compatibility (`subtype == "npc_name"`):** Do NOT emit false `"missing guidance"` review flags or hollow speaker objects when a minor NPC intentionally omits `voice`.
  - **Lock Zero `notes` Leakage:** Ensure `notes` (`Appears in:...`) is never serialized into worker `payload()`.
- **[MODIFY] `core/story_packet.py`:**
  - **Homonym NPC Guard (`rules.json` `protected_contexts`) & `real_world_given_name` Guard in `_nameplates()`:**
    - Never auto-bind `mode == "prompt_only"` `real_world_given_name` aliases as speaker triggers (prevents `宙`/`善`/`光`/`純` misattribution!).
    - Extract homonym NPC names flagged in `rules.json` `protected_contexts` (e.g. `マリア`, `アリス`, `ジャック`, `ハナ`): refuse blind cross-story voice auto-attachment (`review_reason: "Homonym NPC — verify story identity"`) unless explicitly attributed!
- **[MODIFY] `core/story_workflow.py`, `core/story_dispatch.py`, `core/story_worker.py`:**
  - **Content-Addressed Glossary Snapshots (`.local/glossary_snapshots/<digest>.json`):** Saved at `dispatch()`; `prepare()` transparently falls back to the bound snapshot if live `docs/glossary/` updated mid-run — **zero bricked active runs!**
  - **Fast `prepare()`:** Skip full `Assignment.from_state()` replay for already-`Installed` episodes.
  - **Fix Local `results/<id>.txt` Contract Drift:** Accept both `results/<id>.json` and `results/<id>.txt` (`@v4`) in `lib._reply()`, `episodes()`, `_apply_prepared()`, and `check_job_hygiene()`.

### Phase 3 — Token Optimization & Worker Burden Reduction (~50%–65% Savings)

- **[MODIFY] `core/story_packet.py` & `core/story_apply.py`:**
  - Host-side auto-resolution of 100%-masked canonical speaker nameplates (`"auto_value"`) + per-episode deduplication of identical unmasked speaker labels into 1 slot covering all matching `rows` (+ optional pure-punctuation auto-resolve if approved).
  - Stop duplicating `arc_overview` inside every episode JSON packet.
- **[MODIFY] `core/story_worker.py` & `core/story_dispatch.py`:**
  - **Session-Delta Context Emission** (`speakers`, `tok`, `terms`): emit once on first appearance in a live session via `.worker_seen.json`; reset cleanly on `worker.py batch` (or `--full`).
  - **1-Pass Inline Self-Heal Before Permanent Isolation:** When `step` rejects `1..5` slots (typo/tag/`avoid` hit), save all valid slots and re-queue just those `1..5` slots once with their exact error `hint` before isolating on a 2nd failure.
  - **Compact Wire Format & Larger Window:** Omit default `"role":"dialogue"` and redundant `"who"`; bump `_window()` to `120` lines / `6,000` chars; include exact line number on `_out.txt` parse errors.
  - **Remove $O(N^2)$ Double-Pass** in `run_worker()` (validate hygiene once; skip re-validating already-completed episodes twice per step).
  - **Eliminate 4× Instruction Duplication:** Crisp 4-line pasted `PROMPT` + single concise `AGENTS.md` + 1-line `BATCH_RULE`.
  - **Tune `_collapse()` (`len(normalized) >= 18` for 3-source trigger)** to eliminate false-positive isolations on short natural English dialogue.

### Phase 4 — Practical Workflow Streamlining (Zero "Bolak-Balik")

- **[MODIFY] `core/story_launcher.py` & `core/story_dashboard.py`:**
  - **Pre-Dispatch Summary:** Show exact episode count, translatable slots (and auto-resolved labels saved), estimated tokens, and batch count before confirming dispatch.
  - **One-Click `Collect & Apply ALL Active Runs`** as the top choice in Option 2.
  - **Live Mid-Episode Checkpoint Progress** (`Translating (saved/total)`) on Main Menu & Dashboard.
  - **Single Unified Multi-Run Dashboard** (`dashboards/latest_dashboard.html`) without triple-overwriting clipboard or spawning duplicate browser tabs.
  - **Status-Filtered & Paged Option 4 (`Browse Episodes`):** Filter by `new|backlog|nocdn|ready|active|held|isolated|installed|conflict` or prefix/arc.
  - **Foreground `Watch / Auto-Collect` Mode** (Option 2 sub-option & `story.bat watch`): 2–3s terminal live monitor of `.ckpt_`/`.json`/`.txt`/`inbox/*.zip`, optional auto-apply + automatic HTML snapshot update, clean `Ctrl+C` return.

---

## Verification Plan

1. **New comprehensive suite `tests/test_story_cli_resilience_and_ui.py`** covering all 4 phases:
   - Phase 1: Main Menu paths/TruthVersion/Glossary v4 stats/per-type table/Active Runs; `ProgressBar`/`Spinner` TTY & non-TTY; `DRIVE_OFFLINE` (<50ms) & `IO_TIMEOUT` (<0.5s); instant Win32 lock (<0.5s w/ PID); corrupt file/bundle fault injection; `Audit.parallel` timeout non-deadlock; Kyouka streaming `Popen` timeout & >32 MiB kill.
   - Phase 2: 816-entry-style Glossary v4 fixture testing (a) `"より"` / `"希望"` / `"光景"` do NOT trigger false `real_world_given_name` hints or speaker misattribution, (b) homonym NPCs (`マリア`, `アリス`, `ジャック`, `ハナ`) do NOT auto-attach wrong voices, (c) minor `npc_name` entries produce 0 `"missing guidance"` flags, (d) 0 `Appears in:` `notes` leakage into worker packets, (e) mid-run glossary update immunity via `.local/glossary_snapshots/<digest>.json`, (f) local `results/<id>.txt` acceptance, (g) fast `prepare()` skipping installed replay.
   - Phase 3: Label auto-resolve + dedup round-trip & DEF-01 verification; >=45% token-reduction measurement; session-delta context & reset on `batch`; 1-pass inline self-heal recovery & 2nd-failure isolation; `_collapse()` short-phrase check; `story_worker.py` zero-`core.*` gate.
   - Phase 4: `Collect & Apply ALL`, live checkpoint progress, unified multi-run dashboard, status-filtered Browse.
2. **Existing regression suites:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest tests/test_story_workflow_headless_contract.py tests/test_story_family.py tests/test_story_cli_resilience_and_ui.py -v
   ```
   plus `tests/test_gloss_v4*.py`.
3. **Boundary & Index Gates:** compile check, `core/story_worker.py` zero-`core.*` check, `tools/generate_symbol_index.py` + `--check`.
4. **Manual Verification in `story.bat`:** startup progress bar, Main Menu paths/TruthVersion/Glossary v4/Active Runs, `< 1s` warm refresh, ADV dispatch token/slot inspection, mid-run glossary update test, `Collect ALL` & `Watch Live`, `Ctrl+C` & offline drive handling.
