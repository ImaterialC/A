# Leave-it-to-Mimi — PR 7 Final Implementation Plan (Rev 3): Nested Multi-Lane Hybrid Dispatch, Single-Folder Segment Architecture, 3-Prompt Auto-Open Dashboard & Live Batch Health Checker

**Date:** 2026-12-25  
**Status:** Final Plan Rev 3 (Ready for Owner Review & Approval)  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `ae7246b2507452ebd6cb7073ca658207ec4feddc`  
**Target Branch (once approved):** `feat/multi-worker-agent-hybrid-p7`  
**Supersedes / Finalizes:** `Mimi/Plans/2026-12-25_MIMI_PR7_MultiWorker_Agent_Dashboard_And_Incremental_Collect_Plan.md` (and Rev 1/2)

---

## 1. Goal Description

PR 6A/6B proved that a bounded Agent worker (`~1,000–1,200` ordinary entries + `~180` `clauses_v2` skills) achieves near-zero error rates (`250/251` complete packs, `179` `.NET`-verified skills, `0` flagged, `0` soft-warning, `1` held). PR 7 extends this to full multi-worker & multi-lane flexibility:

1. **4-mode dispatch (`1. Agent`, `2. GitHub MCP`, `3. ZIP`, `4. Hybrid`)** governed by portable `ops` config (`config/default_config.json`, overridable in `local_config.json` and CLI flags).
2. **Nested Hybrid Hierarchy (`Agent Batch b01..bM` -> `Web AI Segments w01..wN`) with Single-Folder Storage:**
   - Every Agent-sized parent batch (`b01..bM`, e.g. `~1,000` ord + `180` skills) is partitioned internally into disjoint Web-AI-sized child segments (`w01..wN`, e.g. `~250` ord + `45` skills).
   - **Key Rev 3 Improvement (Single Source of Truth):** Instead of duplicating `packs/` across both `b01..b04/` and `w01..w16/` (20 Agent folders), Hybrid creates **only `b01..bM/` on disk for Agent mode** (4 folders instead of 20 — 50% fewer files/fsyncs, 5x faster health/observe scans, zero `b01` vs `w01` split-brain!).
   - Inside `b01/`:
     - Running **Full Batch Agent** executes `py -3.12 worker.py batch` / `step _out.txt` across all remaining segments `w01 -> w02 -> w03 -> w04`.
     - Running **Single-Segment Agent** executes `py -3.12 worker.py batch --segment w04` / `step _out_w04.txt --segment w04` inside the **same `b01/` folder** (using per-segment `.worker.counts.w04.json` + `_out_w04.txt` + `b01/.worker.lock` with bounded wait). Because both share `b01/results/`, work completed on `--segment w04` is **instantly visible** to `b01` with zero duplicate translation!
     - Running **Web AI ZIP** uses `out/worker_04.zip`; running **Web AI GitHub MCP** uses branch `worker/<run>/w04`.
     - Whenever `w04` is collected via ZIP or GitHub, `auto-collect-apply` writes `w04`'s collected `workpack_id`s into `b01/.collected_packs.json`, so `b01`'s Agent automatically skips `w04` (even mid-run!) with zero wasted tokens and zero receipt conflicts!
3. **Immediate HTML Auto-Open + Nested 3-Prompt Dashboard (`worker_dashboard.html`):**
   - Running `4. Hybrid` (or multi-worker `1. Agent`) **immediately opens the dashboard in the browser**.
   - Each parent batch `b01` renders as an expandable card with a top-level **`Copy Full Batch Agent Prompt (b01)`** button and nested sub-segment rows (`w01..w04`), each exposing **3 prompt buttons (`Agent`, `ZIP`, `GitHub`)** plus live lane/overlap badges.
4. **Built-In Live Batch Health Checker:**
   - **Live mode (automatic inside `mimi.bat` + `mimi dashboard --serve`):** A tiny stdlib-only, **strictly read-only loopback server (`127.0.0.1:<ephemeral_port>`)** secured with a per-launch random `X-Mimi-Token` header and strict `Host` check. Clicking **`Check Batch Health`** in the browser inspects live SHA-256 integrity, job hygiene (no stray scripts), checkpoint activity & `.worker.lock` running state, inbox ZIP validity, read-only `mimi.db` drift/flags/conflicts, and optional GitHub PR state in `< 500ms`.
   - **Static offline fallback (`file://.../worker_dashboard.html`):** Always written to disk with the latest health snapshot embedded (`auto-start`, `auto-collect-apply`, `mimi auto-status`), so opening the HTML offline still displays complete health diagnostics and a one-click command to start live health checks.
5. **Drift-free incremental multi-worker collection & truncation polish:** Worker/batch-scoped auto-apply (`--worker b01 --lane agent`), `lock(..., wait_seconds=30)`, live-write sibling tolerance, complete-pack-only incremental collection while `PARTIAL`, explicit `--finalize-partial`, `materialize_literals()` gated strictly on `dispatch_closed`, `WINDOW_MAX_WIRE_BYTES = 7500`, and `clause_en`-only assembly for ZIP/GitHub `clauses_v2` skills.

---

## 2. Empirical Measurements (Live Read-Only DB)

Measured directly against `D:\Leave-it-to-Mimi\data\mimi.db` (`238.69 MB`), `D:\Leave-it-to-Mimi\data\skill_effects\state.json`, and prior live run `20261225T035044Z_4eeeac4f2234`:

| Metric | Observed Value | Design Impact |
|---|---|---|
| Raw pending ordinary rows | `106,019` (`106,037` incl. drafts) | Deduplicates heavily by `key_collapsed_sha` |
| **Deduplicated ordinary representatives** | **`44,076`** (`12,741` unit-scoped across `364` units + `31,335` non-unit) | **~44 Agent-sized batches total** |
| Pending `skill_effects` groups | **`1,205`** (`1,127` single-unit + `78` shared; `1` held) | ~`100–105` skill packs (`pack_size=12`) |
| Ordinary packs (`standard` 50/4500) | **`2,076` packs** (`1,373` unit-scoped @ **9.2 reps/pack**, `703` non-unit @ **44.6 reps/pack**) | Unit cohorts average `9.2` reps/pack (~`231` ord packs per 1,000 entries) |
| 1 Agent batch (`1,015` ord + `180` skills) | `251` packs, `54,436` JP chars, `812 KB` packets, `1.1 MB` on disk | Rev 3 single-folder layout: `4` batches = only `4` Agent folders (~`4.4 MB`) + `16` ZIPs (~`4.4 MB`) = `~9 MB` total |
| `zip_bundle.py` hard limits | `MAX_MEMBERS = 500`, `MAX_TOTAL = 64 MiB` | Each Web segment (`~25–40` packs) is `~200 KB` ZIP (`<< 500` members) |
| `github.py` hard limits | **`3,000` published files/run**, **`4,000` total files on `walk()`** | `4` Agent batches (`~1,000` packs = `~2,000` total files incl. responses) fit safely inside GitHub's ceiling |

---

## 3. Architectural Critique & Trade-Offs

1. **Why Rev 3 Single-Folder (`b01..bM` + `--segment wXX`) beats Duplicate Folders (`b01..bM` + `w01..wN`):**
   - Separate `w01..w16/` Agent folders alongside `b01..b04/` duplicate every pack JSON twice on disk and create two separate `results/` directories that can conflict if an operator runs both.
   - Keeping **one `b01/` folder per parent batch** and adding `--segment wXX` to `worker.py` cuts disk writes by 50%, speeds up health/observe scans 5x, guarantees a single checkpoint source of truth (`b01/results/`), and still gives every nested segment its own isolated Agent, ZIP, and GitHub prompt.
2. **GitHub MCP per-file friction on unit-scoped packs (`9.2` entries/pack):**
   - A `250`-entry unit-scoped segment contains `~25–30` tiny `.workpack.json` files (1 per `(category, unit_id)`). Trivial in a single `worker_XX.zip`, slower via single-file GitHub MCP commit calls.
   - **Recommendation:** Default `ops.hybrid.web_segment.max_packs = 40` (~4–6 segments per 1,000-entry batch) and let GitHub-heavy users lower `max_packs` to `10–12` in `local_config.json` without changing the immutable per-category workpack binding schema.
3. **Static `file://` vs. `127.0.0.1` Live Health Server:**
   - Browsers forbid `file://` pages from scanning local folders or SQLite directly. Running the read-only `127.0.0.1` server automatically inside `mimi.bat` solves this with zero friction, while static `worker_dashboard.html` keeps full offline snapshot diagnostics after `mimi.bat` exits.
4. **Optional PR Staging (Single PR 7 vs. PR 7A + PR 7B):**
   - Total scope (~1,100–1,400 LOC) is cleanly deliverable as one cohesive **PR 7**, or optionally split into **PR 7A** (4-mode Nested Hybrid + `--segment` + `.collected_packs.json` + safe incremental collect + static health snapshot) and **PR 7B** (live `127.0.0.1` `DashboardHealthServer` + `mimi dashboard --serve`).

---

## 4. User Review Required

> [!IMPORTANT]
> **Please confirm before implementation starts:**
> 1. **Delivery cadence:** Implement as **one cohesive PR 7** (Recommended) or split into **PR 7A (core + static health)** -> **PR 7B (live `127.0.0.1` health server)**?
> 2. **Default Nested Hybrid Wave (`ops.hybrid`):**
>    - `batches_per_wave: 4` (parent `b01..b04` using `ops.agent_wave`: `1,000/1,200` ord + `180` skills each)
>    - `web_segment`: `soft_ordinary_entries: 250`, `hard_ordinary_entries: 320`, `max_skill_groups: 45`, `max_jp_chars: 30000`, **`max_packs: 40`** (lowerable to `12` in `local_config.json` for smaller GitHub PRs)
>    - `lanes: ["agent", "zip", "github"]`, `require_github_board: false`.
> 3. **Launcher Menu Order (Option 1):** `1. Agent`, `2. GitHub (MCP)`, `3. ZIP`, `4. Hybrid`.

---

## 5. Architecture: Single-Folder Nested Hybrid, Convergence & Health Checking

```mermaid
flowchart TD
    Start["auto-start --mode hybrid"] --> Split["split_workpacks() (1 generation, disjoint key_collapsed_sha)"]
    Split --> P1["Partition into Parent Batches: b01..b04 (~1,000 ord + 180 skills each)"]
    P1 --> P2["Sub-partition EACH bK into Atomic Web Segments: b01 -> [w01..w04]"]
    P2 --> Pub["Publish Enabled Lanes (unified WORKER_RULES.md)"]
    Pub --> AgB["4 Agent Folders ONLY: jobs/<run>/b01..b04/ (full batch OR --segment wXX)"]
    Pub --> ZipW["16 Segment ZIPs: out/worker_01.zip..worker_16.zip"]
    Pub --> GhW["16 GitHub Branches: worker/<run>/w01..w16 (when enrolled)"]
    AgB & ZipW & GhW --> Open["Auto-Open Dashboard (http://127.0.0.1:<port>/ in mimi.bat OR file:// fallback)"]
    Open --> Health["Live 'Check Batch Health' -> Read-Only /api/health (integrity, checkpoints, locks, inbox, DB drift)"]
    Health --> Col["auto-collect-apply -> Commits complete packs + writes bXX/.collected_packs.json"]
    Col --> Skip["b01 Agent automatically skips any segment already collected via ZIP/GitHub!"]
```

```mermaid
stateDiagram-v2
    [*] --> PREPARED: auto-start (agent | github | zip | hybrid)
    PREPARED --> PUBLISHED: publish enabled lanes -> auto-open dashboard
    PUBLISHED --> PARTIAL: incremental collect (complete packs only + sync .collected_packs.json)
    PARTIAL --> PARTIAL: collect next batch/segment (--worker b01/w04 or Option 2)
    PARTIAL --> RECEIVED: all packs collected -> release pointer -> materialize_literals()
    PUBLISHED --> RECEIVED: full wave collected -> release pointer -> materialize_literals()
    PARTIAL --> CLOSED: --finalize-partial (recover partial/held) OR explicit Close
    PUBLISHED --> CLOSED: explicit Close (untouched or abandoned)
    RECEIVED --> [*]
    CLOSED --> [*]
```

---

## 6. Module-by-Module Implementation Plan

### 6.1 Configuration (`src/mimi/config.py`, `config/default_config.json`)
- Add `AgentWaveConfig`, `WebSegmentConfig`, and `HybridConfig` on `OpsConfig`:
  ```json
  "ops": {
    "github_preset": "standard",
    "zip_preset": "bulk-zip",
    "agent_preset": "standard",
    "agent_jobs_dir": null,
    "board_id": null,
    "credential_name": "Mimi.PrivateWorkerBoard",
    "pilot_verified_modes": [],
    "agent_wave": {
      "workers_per_wave": 5,
      "soft_ordinary_entries": 1000,
      "hard_ordinary_entries": 1200,
      "max_skill_groups": 180,
      "skill_only_max_groups": 200,
      "max_jp_chars": 120000,
      "max_packet_bytes": 2500000
    },
    "hybrid": {
      "lanes": ["agent", "zip", "github"],
      "batches_per_wave": 4,
      "web_segment": {
        "soft_ordinary_entries": 250,
        "hard_ordinary_entries": 320,
        "max_skill_groups": 45,
        "max_jp_chars": 30000,
        "max_packet_bytes": 750000,
        "max_packs": 40
      },
      "require_github_board": false,
      "auto_open_dashboard": true
    }
  }
  ```

### 6.2 Nested Partitioning (`src/mimi/ops/capacity.py`)
- `partition_bounded_workers(...)`: character-cohort-cohesive partitioning under ordinary/skill/JP-char/byte/pack ceilings.
- `partition_nested_hybrid(...)`: partitions wave packs into `batches_per_wave` parent Agent batches (`b01..bM`), then partitions each `bK`'s exact pack list into disjoint child Web segments (`w01..wN`) with zero dropped packs (`union(bK.segments) == bK.packs`).

### 6.3 Standalone Protocol (`src/mimi/ops/protocol.py`)
- 100% Python 3.12 stdlib-only with zero `mimi.*` imports.
- Adds `".collected_packs.json"` to `_PROTECTED_JOB_FILES` (and allows `.worker.counts.<segment>.json`).
- Adds optional `--segment <wXX>` to `batch` and `step` (filtering `job["packs"]` by `spec.get("segment_id")`, using per-segment cache file `.worker.counts.<segment>.json`, sharing `results/` with full-batch `bXX` runs!).
- `_scan_agent_index()` and `_step_agent()` skip any `workpack_id` in `.collected_packs.json` (including mid-window race between `batch` and `step`).
- Tightens `WINDOW_MAX_WIRE_BYTES = 7500`, updates `BATCH_RULE` / `SKILL_BATCH_RULE` for truncation recovery, adds `HYBRID_RULES` / `HYBRID_SKILL_RULES` / `HYBRID_MIXED_RULES`, adds `lock(path, wait_seconds=0.0)`, and accepts `{"id", "clause_en"}` in `check_response()` / `build_return()`.

### 6.4 Frozen Manifest & Multi-Lane Publishers (`manifest.py`, `wizard.py`, `agent_job.py`, `zip_bundle.py`, `github.py`, `reset.py`)
- `manifest.freeze(...)`: in `hybrid` mode, stores atomic segments in `manifest["workers"]` (`w01..wN`) and parent Agent batches in `manifest["batches"]` (`b01..bM`), freezing unified `WORKER_RULES.md` across `out/bXX/` (pack specs tagged with `segment_id`) and `out/wXX/`.
- `wizard.publish(...)`: publishes **only `b01..bM/`** Agent folders, `out/worker_01.zip..worker_NN.zip`, and `ImaterialC/Mimi/runs/<run>/...`.
- `agent_job.py`: reads `job["rules_path"]`; adds `sync_collected_packs()`; supports `prompt(..., segment_id=...)` (full batch `b01` vs single segment `--segment w04` with `_out_w04.txt`); observes `b01..bM/` mapping candidates back to canonical `wXX` IDs; adds `tolerate_live_writes=True`.
- `zip_bundle.py`, `github.py`, `reset.py`: read `job["rules_path"]`, add `clauses_v2` `clause_en` & ZIP-to-remote-PR prompt guidance, and update `_WORKER_DIR_RE = re.compile(r"^[wb]\d{2,}$")`.

### 6.5 Collector, Auto-Flow & CLI (`collector.py`, `auto_flow.py`, `cli.py`)
- `collector.py`: expands `--worker b01` to child segments; merges multi-lane candidates with canonical digest verification; records per-pack `worker_agent` / `worker_zip` / `worker_github` provenance; auto-assembles `clause_en`-only skill submissions; syncs `.collected_packs.json`.
- `auto_flow.py` & `cli.py`: bounded wave split; immediate dashboard auto-open; `lock(..., wait_seconds=30)`; `PARTIAL` incremental lifecycle + `--finalize-partial`; `materialize_literals()` gated strictly on `dispatch_closed`; `mimi.bat` auto-starts `DashboardHealthServer`; Option 1 ordered `1. Agent`, `2. GitHub (MCP)`, `3. ZIP`, `4. Hybrid`; adds `mimi dashboard [--serve] [--open]` and `mimi auto-status`.

### 6.6 Batch Health Engine & 3-Prompt Dashboard (`src/mimi/ops/health.py` [NEW], `src/mimi/ops/dashboard.py`)
- `health.py`: read-only `inspect_dispatch_health(cfg, *, check_github=False)` (SHA-256 integrity, job hygiene, live `bXX/results/` per-segment breakdown & mtime, `.worker.lock` probe, `inbox/` ZIP check, read-only `mimi.db` drift/flags/conflicts, overlap detection) + stdlib `127.0.0.1` `DashboardHealthServer` (`GET`-only, `X-Mimi-Token`, strict `Host`, no wildcard CORS).
- `dashboard.py`: Health summary banner + filter pills + live **`Check Batch Health`** button (with graceful `file://` static fallback) + optional 30s auto-refresh; expandable `b01..bM` cards (`Copy Full Batch Agent Prompt`) containing nested `w01..w04` rows, each with **3 Prompt Buttons (`Agent`, `ZIP`, `GitHub`)** and live overlap/collection badges.

---

## 7. Verification & Smoke Plan

### Automated Gates
```powershell
py -3.12 -m ruff check src tests
py -3.12 -m pytest -q
```

New test suite `tests/test_pr7_multiworker_hybrid.py`:
1. Config validation & nested partitioning (`union(bK.segments) == bK.packs`, `^[wb]\d{2,}$` reset recognition).
2. Single-folder Hybrid freeze/publish (`b01..bM/` only, unified `WORKER_RULES.md`, nested 3-prompt HTML, unenrolled GitHub fallback).
3. `--segment wXX` + `.collected_packs.json` convergence (shared `b01/results/`, per-segment `.worker.counts.wXX.json`, mid-window skip race).
4. Drift-free incremental collection (`PARTIAL` -> `RECEIVED` + `materialize_literals()`), `--finalize-partial`, per-lane `origin`, cross-lane conflict fail-closed, `lock(wait_seconds=...)`, `tolerate_live_writes`.
5. `inspect_dispatch_health()` read-only detection (tamper, stray `.py`, broken ZIP, active lock, held items, DB drift) + `DashboardHealthServer` security & `/api/health`.
6. `WINDOW_MAX_WIRE_BYTES == 7500`, zero `mimi.*` imports in `protocol.py`, `clause_en`-only assembly.

### Live Disposable Smoke (Non-Production Copy)
1. Run `mimi.bat` on disposable DB copy -> `1` -> `4 (Hybrid)` -> verify auto-open to `http://127.0.0.1:<port>/?token=...`, nested `b01..b04` -> `w01..w16`, 3 prompts per segment, only 4 Agent folders on disk.
2. Click **`Check Batch Health`** -> verify `< 500ms` live health report.
3. Complete `w04` via ZIP + `Option 2` -> click **`Check Batch Health`** -> confirm `w04` flips to `Collected (via ZIP)` and `b01` skips `w04`.
4. Inject dummy `.py` into `b02/` -> click **`Check Batch Health`** -> confirm 🔴 Hygiene Error surfaces immediately, then remove -> 🟢 Healthy.
