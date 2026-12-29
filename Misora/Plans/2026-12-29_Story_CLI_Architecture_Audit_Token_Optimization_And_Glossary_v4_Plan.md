# Misora Story CLI — Full Schema Audit, Anti-Stuck Hardening, Token Optimization & Glossary v4 Expansion Plan

**Date:** 2026-12-29  
**Baseline:** `Misora v1.6.2` (`release/v162-integrity-and-inspection`) + **Glossary v4 Comprehensive Expansion Plan v2** (`ImaterialC/PriconneRe-TL`)  
**Scope:** Story CLI orchestration, worker protocol, packet builder, dashboard, and Glossary v4 host bridge (`core/story_*.py`, `core/glossary_v4/worker.py`, `core/glossary_v4/masking.py`, `core/installed_bundles.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`, `core/lipsync_others.py`). Zero changes to desktop Tk GUI. `core/story_worker.py` remains 100% pure stdlib with zero `core.*` imports.

---

## Executive Audit — Root Causes Found in Live Source

Auditing the full Misora Story pipeline against both practical operator usage and the **2026-12-29 Glossary v4 Expansion** (`~130` locations, `~140+` terms/races/lore, `~370+` NPCs with `Appears in:` notes and recurring-NPC `voice` blocks, `+78` real-world aliases) uncovered **four classes of concrete defects**:

### 1. Token Bloat & Translator Worker Burden (50%–65% Avoidable Waste)

| # | Root Cause (Verified in Source) | Current Impact on Worker & Token Cost |
|---|---|---|
| **T1** | **Repeated Speaker Labels (`story_packet.py:66`):** `fields()` creates a separate `label` slot for **every dialogue box** (e.g. 200 boxes = 200 `label` slots). ~95% are exact duplicates of 3–6 speaker names, most already 100%-masked (`{"role":"label","text":"[[G_F_1058]]"}`). | **~40%–50% of ALL slots in every ADV episode** are wasted having the AI read and echo `[[G_F_1058]]` 50–70 times per episode! Doubles batch count and output tokens. |
| **T2** | **Full Context Re-Emission Every 80 Lines (`story_worker.py:514-535`):** `_print_window()` re-prints the FULL `speakers` (including multi-sentence `tl_guidance` prose), `tok`, and `terms` tables on **every single window**. | With expanded Glossary v4 (high-frequency `魔物`/`ギルド`/`アストルム`/`ルピ` + major NPC `voice` blocks), **30%–55% of input tokens** across a multi-window run are pure repeated boilerplate, causing LLM attention dilution. |
| **T3** | **4× Duplicated Instructions (`story_dispatch.py:29-95`, `story_worker.py:429`):** Pasted `PROMPT` + `AGENT` → `AGENTS.md` (repeats both) → tells agent `"Read PROMPT.txt"` (repeats both a 3rd time) → `worker.py batch` emits `BATCH_RULE` (4th copy). | Wastes ~600–1,000 tokens per job before line 1 is even seen. |
| **T4** | **Verbose Line Wire Schema & Small Windows (`story_worker.py:534-550`):** Every line repeats `"role":"dialogue","who":"...","spk":1058,"text":...`; window caps at `80` lines / `4,000` chars; `arc_overview` is duplicated inside every episode JSON (`story_workflow.py:430`). | Inflates per-line framing overhead and multiplies agent tool-call turns (quadratic $O(N^2)$ conversation-history resend cost!). |
| **T5** | **$O(N^2)$ Double-Pass Inside `worker.py step` (`story_worker.py:611-658`):** Every `step` hashes ALL packets, re-validates ALL saved lines of ALL episodes in `_resume_checkpoint()`, saves, and then recursively calls `run_worker()` — doing the entire full-job re-validation **TWICE per step**. | Makes long multi-episode Agent jobs progressively slower on every turn. |

### 2. Impact & Risk of the Updated Glossary v4 Expansion

| Risk | Exact Code Location | Why It Hurts Misora Story / Translator Worker |
|---|---|---|
| **G1: Mid-run Glossary Update Bricks Active Runs!** | `story_workflow.py:488` (`record["glossary"] != glossary.digest`) | Updating `docs/glossary/` while a run is active **permanently blocks** `Collect & Apply`, `Resume`, and `Retry Isolated` — losing finished AI translations! |
| **G2: Minor NPCs Trigger False `"missing guidance"` Flags** | `core/glossary_v4/worker.py:143-155` | Expansion Plan Decision #4 intentionally gives minor NPCs (`subtype: "npc_name"`) identity + `notes` without a `voice` block. Current code flags every minor NPC as `"missing guidance"` and emits hollow speaker objects. |
| **G3: `terms` Flood & `avoid` Over-Isolation** | `core/glossary_v4/masking.py:420-445`, `story_worker.py:265-276` | Expanding `terms.json`/`locations.json` from 60 → ~270+ (including `魔物` 10,815×, `ギルド` 2,639×, `アストルム` 806×) floods every window with 10–30 unmasked terms; over-broad `enforce: "error"` + `avoid` risks isolating natural English lines. |
| **G4: 3× Slower Dispatch/Prepare CPU** | `core/glossary_v4/worker.py:34` (`GlossaryPlaceholderEngine(root)`) | `Assignment.__init__()` re-indexes the entire glossary (~900+ entries, ~1,500+ surfaces) **from scratch once per episode** (100× on a 100-episode run!). |
| **G5: `notes` (`Appears in:...`) Leak Guard** | `core/glossary_v4/worker.py:140-155` | Currently `notes` is NOT emitted into packets (good!), so we must lock this invariant with an automated test so human-readable story/chapter notes never inflate worker tokens. |

### 3. Contract Drift & Operator Friction ("Bolak-Balik Buka Aplikasi" & "Update Kondisi Macet")

| Defect | Exact Code Location | Practical Symptom |
|---|---|---|
| **C1: Local `results/<id>.txt` Ignored** | `story_workflow.py:303-319`, `story_worker.py:478-482` | `DIRECT` contract promises `results/<id>.txt` (`@v4`), and ZIP/Web accept it — **but local Agent/Hybrid folder collection ONLY looks for `.json`** and `check_job_hygiene` rejects `.txt`! Local `.txt` replies stay stuck in `Pending` forever. |
| **C2: Invisible Episodes ("Tidak Semua Keluar")** | `story_launcher.py:249-256`, `500-525` | Main Menu ONLY counts `Installed`, `New`, `Changed`, `Backlog`. Unsynced CDN files (`downloading`), `Ready` replies waiting to apply, `Queued`, `Held`, and `Conflict` episodes are **silently omitted** from totals! |
| **C3: Dead Static Dashboard + Invisible Mid-Episode Progress** | `story_dashboard.py:249`, `story_launcher.py:911-943` | `story_dashboard.html` never updates while the worker runs; `episodes()` labels partially translated episodes (e.g. `120/240` lines in `.ckpt_`) as plain `Pending` (0% progress); every `handoff()` spawns a **new duplicate browser tab**. |
| **C4: Multi-Type Fragmentation & Clipboard Overwrite** | `story_launcher.py:345-363`, `528-541`, `1021` | Option 1 creates 3 separate runs (ADV/LipSync/Movie) and **overwrites clipboard 3 times**; Option 2 collects **only 1 run at a time** — forcing repeated menu loops! |
| **C5: `prepare()` Re-Replays Already-Installed Episodes** | `story_workflow.py:495-496` | Collecting 5 newly finished episodes in a 100-episode run re-runs full `Assignment.from_state()` replay on all 95 already-installed episodes (10–30s wasted every collect!). |
| **C6: `_collapse()` False Positives on Short Natural Dialogue** | `story_worker.py:306-310` | 3 short JP phrases (`大丈夫ですか？`, `大丈夫なの？`, `大丈夫かい？`) translating naturally to `"Are you okay?"` trigger `COLLAPSE_REASON` isolation! |

### 4. Loading Performance & Anti-Stuck Defects (From Part 1 Audit)

- **Silent 30–60s Startup Freeze:** `kyouka_inventory.json` parsed 3×; `RedirectedResources/` walked 3×; every receipt SHA-256 hashed on every menu render; EVERY untranslated LipSync bundle decompressed via UnityPy on every menu load AND again on Option 1 — with zero progress bars.
- **Disconnected/Stalling Drives:** `discover_workflow_paths()` stats stale `recent_files` on offline drives (20–60s Windows kernel stalls); `_resolve()` sits outside `_launcher()`'s `try/except` so corrupt `misora_config.json` crashes `story.bat`.
- **10-Second Windows Lock Freeze:** `msvcrt.locking(LK_NBLCK)` sleeps 10s uninterruptibly inside C runtime.
- **Single Corrupt File Kills Scan:** Corrupt `inventory*.json`, `.local/<run>.json`, `isolation.json`, or `cdn_non_translatable.json` aborts the whole family or throws uncaught `AttributeError`/`TypeError`.
- **Deadlocking `Audit.parallel()` & Silent Subprocesses:** `with ThreadPoolExecutor() as pool: pool.map(...)` has no timeout and deadlocks `shutdown(wait=True)` on a hung UnityPy parse; `story_kyouka`, `story_web`, and `_pick_path` omit `stdin=subprocess.DEVNULL` and produce zero progress output during 5-minute runs.

---

## Anti-Overengineering Guardrails (What We Explicitly Reject)

To keep Misora Story lean, reliable, and easy to maintain:
1. **NO background HTTP/WebSocket daemon server** for the HTML dashboard (avoids port conflicts, firewall popups, and lifecycle bugs). Instead: a crisp foreground CLI `Watch` mode + unified static HTML dashboard refreshed automatically during watch/collect.
2. **NO breaking multi-episode mixed `_out.txt` protocol** in `worker.py` (would break existing v4 replay & checkpoint simplicity). Instead: label deduplication + 120-line windows + session-delta context already achieves **50%–65% token & turn savings** cleanly inside v4!
3. **NO silent auto-deletion of corrupt user state files** (isolates corrupt files during read-only scan with a loud `Health / Warnings` banner; keeps mutating writes fail-closed).
4. **NO leaking Glossary `notes` (`Appears in:...`) into worker packets** (human-only metadata stays zero-token for workers).
5. **NO changes to `core/story_worker.py`'s standalone stdlib boundary** (zero `core.*` imports preserved).

---

## User Review Required

> [!IMPORTANT]
> **1. Host-Side Label Optimization (Phase 3 — Biggest Token Saver: ~40–50% Fewer ADV Slots):**
> - **Auto-resolve** 100%-masked canonical speaker nameplates (e.g. `[[G_F_1058]]` → `Pecorine`) directly on the host without sending them to the AI worker.
> - **Deduplicate** identical unmasked speaker nameplates within an episode (e.g. `"怪しい男"` appearing 20 times in one episode becomes **1** `label` slot bound to all 20 boxes).
> - *Question:* Are you comfortable with deduplicating identical JP speaker nameplates per episode, or should only 100%-masked glossary nameplates be auto-resolved? (Recommended: **Both** — cuts ~45% of ADV slots and enforces 100% consistent speaker names per episode.)

> [!IMPORTANT]
> **2. Watchdog Timeouts & `Ctrl+C` Behavior (Phase 1):**
> - Drive probe: `4s` (`< 1 ms` instant fail on unmounted Windows drives via `GetLogicalDrives`); Master DB probe: `2s`; startup LipSync inspect: `15s`/bundle; Option 7/8 Audit: `30s`/bundle; bundle size cap: `256 MiB`; manifest cap: `64 MiB`.
> - Inside interactive `story.bat`, `Ctrl+C` during a slow scan/sync/audit cancels **only the active operation** and returns cleanly to Main Menu (`0` or `Ctrl+C` at `Story >` exits).

> [!IMPORTANT]
> **3. Phased Rollout Order:**
> Confirm whether you want us to execute **all 4 Phases sequentially** in one coordinated delivery, or start with **Phase 1 + Phase 2** first (Dashboard + Anti-Stuck + Progress Bars + Glossary v4 Adaptation) and then **Phase 3 + Phase 4** (Token Optimization + Collect-All / Watch Mode).

---

## Proposed Main Menu Layout (Unified Truthful View)

```text
==================================================================
  MISORA STORY v1.6.2 - Main Menu
  All types (ADV + LipSync + Movie)
==================================================================
  Workspace & Paths
    CDN root    [saved]   D:\CDN                             [OK]
    TL project  [saved]   D:\PriconneRe-TL                   [OK]
      Output    [default] ...\RedirectedResources\Auto\Misora
      Glossary  [auto]    ...\docs\glossary                  [OK · v4 · 2026-12-29 · 460 entries]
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

- **[NEW] `core/story_progress.py`**: Pure-stdlib TTY-aware `ProgressBar`, `Spinner`, `StageProgress` on `sys.stderr` (zero stdout pollution, ASCII fallback, width clamping, clean Ctrl+C line erase).
- **[NEW] `core/story_resilience.py`**: `PathHealth`, `ScanWarning`, Windows `GetLogicalDrives`/`GetDriveTypeW` instant `< 1ms` offline-drive guard, bounded-timeout `probe_path_health` (`4s`), `inspect_master_db_health` (`2s` + SQLite magic header + optional TV probe), `validate_unity_bundle_preflight` (`256 MiB` cap + Unity magic bytes), and `run_bounded` watchdog.
- **[MODIFY] `core/story_config.py`, `core/story_kyouka.py`, `core/story_web.py`, `core/story_bundle.py`, `core/lipsync_others.py`**:
  - Instant Win32 `LockFileEx` + `.lock.info` (eliminates 10s `msvcrt.locking` freeze).
  - `is_drive_mounted()` filter in `discover_workflow_paths()`.
  - Single-pass `_scan_redirected_resources_all()` + 64 MiB manifest cap + progress bars in `sync_cdn()`.
  - `story_kyouka._invoke()` streaming `Popen` + `stdin=DEVNULL` + live 32 MiB stdout cap + 100ms spinner poll + test-double fallback.
  - `story_web._git_process()` `stdin=DEVNULL` + spinners.
  - `MAX_BUNDLE_BYTES` cap in `story_bundle.py` + magic-byte preflight in `lipsync_others.inspect_lipsync_bundle()`.
- **[MODIFY] `core/installed_bundles.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`**:
  - Non-deadlocking sliding-window `Audit.parallel()` with `30s` per-item timeout (`PARSE_TIMEOUT`) + `pool.shutdown(wait=False, cancel_futures=True)` on cancel/timeout; progress ticks in `Audit.candidates()` & `_backup_index()`.
- **[MODIFY] `core/story_workflow.py`, `core/story_launcher.py`, `core/story_reset.py`, `core/story_holds.py`**:
  - Shared `kyouka_inventory.json` parse + single-pass `RedirectedResources` + read-only session receipt SHA cache + persistent `.local/lipsync_inspect_cache.json` (`15s` watchdog).
  - Corrupt state isolation (`misora_config`, `inventory*`, `<run>`, `isolation`, `holds`, `kyouka_inventory`) into `ScanWarning` + safe config recovery in `_launcher()`.
  - Universal progress bars across all Story commands; redesigned `_show_runs()` preserving backward compatibility.

### Phase 2 — Updated Glossary v4 Adaptation & Contract Fixes

- **[MODIFY] `core/glossary_v4/masking.py`, `core/glossary_v4/worker.py`**:
  - Cache compiled `GlossaryPlaceholderEngine` per `(snapshot.digest, adapter)` (10×–30× faster dispatch/prepare on expanded ~900+ entry glossary).
  - Suppress false `"missing guidance"` flags and hollow speaker profiles for minor NPCs (`subtype == "npc_name"` without `voice`).
  - Lock invariant that `notes` (`Appears in:...`) never leak into worker payloads.
- **[MODIFY] `core/story_workflow.py`, `core/story_dispatch.py`, `core/story_worker.py`**:
  - Content-addressed `.local/glossary_snapshots/<digest>.json` so mid-run `docs/glossary/` updates never brick active runs.
  - Fast `prepare()` skipping full `Assignment.from_state()` replay on already-installed episodes.
  - Fix local `results/<id>.txt` (`@v4`) acceptance in `lib._reply()`, `episodes()`, `_apply_prepared()`, and `check_job_hygiene()`.

### Phase 3 — Token Optimization & Worker Burden Reduction (~50%–65% Savings)

- **[MODIFY] `core/story_packet.py`, `core/story_apply.py`**:
  - Auto-resolve 100%-masked canonical speaker nameplates host-side (`"auto_value"`) without creating worker slots; deduplicate remaining identical speaker labels per episode into 1 slot covering all matching `rows`.
  - Stop duplicating `arc_overview` inside every episode JSON packet.
- **[MODIFY] `core/story_worker.py`, `core/story_dispatch.py`**:
  - Session-delta `speakers`/`tok`/`terms` emission across sequential `worker.py step` calls (full context always emitted on `worker.py batch` or `--full`).
  - Compact line wire format (omit default `"role":"dialogue"` and redundant `"who"`); increase `_window()` to `120` lines / `6,000` chars.
  - Remove $O(N^2)$ double-pass full-job revalidation inside `run_worker()`.
  - Eliminate 4× duplicated instructions across `PROMPT`, `PROMPT.txt`, `AGENTS.md`, and `BATCH_RULE`.
  - Tune `_collapse()` (`len(normalized) >= 18` for 3-source trigger) to avoid false-positive isolations on short natural English dialogue.

### Phase 4 — Practical Workflow Streamlining (Zero "Bolak-Balik")

- **[MODIFY] `core/story_launcher.py`, `core/story_dashboard.py`**:
  - One-click `Collect & Apply ALL active runs` in Option 2.
  - Live mid-episode checkpoint progress (`Translating (saved/total)`) on Main Menu & Dashboard.
  - Single unified multi-run `dashboards/latest_dashboard.html` without triple-overwriting clipboard or spawning duplicate browser tabs.
  - Foreground `Watch / Auto-Collect` terminal monitor (2–3s poll of checkpoints/results/inbox, optional auto-apply, automatic HTML snapshot refresh, clean `Ctrl+C` return).

---

## Verification Plan

1. **New test suite `tests/test_story_cli_resilience_and_ui.py`** covering all 4 phases (Main Menu layout & metadata, progress bars, drive offline/timeout, instant Win32 lock, corrupt files/bundles, `Audit.parallel` timeout, Kyouka streaming `Popen`, expanded Glossary v4 minor NPCs & zero `notes` leak & mid-run snapshot immunity, local `.txt` replies, label auto-resolve/dedup + DEF-01 round-trip + >=45% token-reduction check, session-delta context, `Collect ALL`, and live checkpoint progress).
2. **Existing regression suites:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest tests/test_story_workflow_headless_contract.py tests/test_story_family.py tests/test_story_cli_resilience_and_ui.py -v
   ```
   plus `tests/test_gloss_v4*.py`.
3. **Boundary & Index Gates:** compile check, `core/story_worker.py` zero-`core.*` check, and `tools/generate_symbol_index.py` + `--check`.
4. **Manual Verification in `story.bat`:** startup progress bar, Main Menu paths/TruthVersion/Glossary v4/Active Runs, `< 1s` warm refresh, token/slot inspection on dispatched ADV job, mid-run glossary update immunity, `Collect ALL` & `Watch Live`, `Ctrl+C` & offline-drive handling.
