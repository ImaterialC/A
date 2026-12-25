# Leave-it-to-Mimi — PR 7 Final Implementation Plan: Multi-Worker Agent, 4-Mode Hybrid Dispatch, 3-Prompt Dashboard & Safe Incremental Collection

**Date:** 2026-12-25  
**Status:** Final Plan (Ready for Owner Review & Approval)  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `ae7246b2507452ebd6cb7073ca658207ec4feddc`  
**Target Branch (once approved):** `feat/multi-worker-agent-hybrid-p7`  
**Supersedes / Finalizes:** `Mimi/Plans/2026-12-25_MIMI_PR7_MultiWorker_Agent_Dashboard_And_Incremental_Collect_Plan.md`

---

## 1. Goal Description

PR 6A/6B proved that a bounded Agent worker (`~1,000–1,200` ordinary entries + `~180` `clauses_v2` skills) delivers near-zero error rates (`250/251` complete packs, `179` `.NET`-verified skills, `0` flagged, `0` soft-warning, `1` held). However, three structural bottlenecks remain:

1. **Dispatch-wide truncation in Agent mode:** `auto_start --mode agent` applies the per-session budget to the *entire dispatch* (creating only `w01`) instead of *per worker* (`w01`, `w02`, ...), forcing ~44 sequential `Start -> Collect -> Start` cycles.
2. **Rigid single-lane lock-in vs. asymmetric Agent/Web AI throughput:** Operators cannot currently mix high-throughput local Agents (working top-down on large ~1,000-entry segments) with Web AI sessions (working bottom-up from the tail on smaller ~150–320-entry ZIP or GitHub MCP segments), nor freely choose which of the 3 lanes (Agent, ZIP, GitHub MCP) executes a given segment.
3. **Unsafe multi-worker collection & live truncation friction:** `auto_collect_apply()` currently closes the entire dispatch on any committed Agent work (killing active sibling workers), runs `observe()` across all workers concurrently (colliding with live checkpoint writes in sibling folders), uses a non-blocking `operation_lock`, and occasionally pauses on `WINDOW_MAX_WIRE_BYTES = 9000` stdout truncation.

**PR 7 delivers:**
- **4-mode dispatch (`1. Agent`, `2. GitHub MCP`, `3. ZIP`, `4. Hybrid`)** governed by portable `ops` configuration (`config/default_config.json`, overridable in `local_config.json` and CLI flags).
- **Config-driven multi-worker Agent waves** (`w01..wN`, default `5` workers/wave) preserving character-cohort cohesion and interleaved unit skills.
- **Hybrid mode with asymmetric head/tail partitioning:** large Agent-tier workers at the head (`w01..w04`) + the tail slice pre-partitioned into smaller Web-AI-friendly sub-workers (`w05..w08`), all published across config-enabled lanes (`agent`, `zip`, `github`) so any segment can be executed via Agent, ZIP, or GitHub MCP (honoring the owner's trust assumption that any worker with ZIP access is also trusted to edit remotely).
- **3-prompt `worker_dashboard.html`:** every Hybrid worker card exposes one-click **Copy Agent Prompt**, **Copy ZIP Prompt**, and **Copy GitHub Prompt** buttons (plus lane availability/completion badges and cross-lane collected state).
- **Drift-free incremental multi-worker & multi-lane `auto-collect-apply`:** worker-scoped auto-apply (`--worker w01 --lane agent`), bounded lock wait (`wait_seconds=30`), live-write sibling tolerance, strict `verify_pending()` safety (no premature partial-pack mutation while `PARTIAL`), explicit `--finalize-partial` recovery/close, and `materialize_literals()` gated strictly on `dispatch_closed`.
- **Live-run polish:** `WINDOW_MAX_WIRE_BYTES = 7500`, explicit truncation recovery in `PROMPT.txt` / `AGENTS.md` / `BATCH_RULE`, and `clause_en`-only assembly support in `check_response()` so ZIP/GitHub Web AI workers also get PR 6B deterministic skill assembly.

---

## 2. Empirical Measurements (Live Read-Only DB)

Measured directly against `D:\Leave-it-to-Mimi\data\mimi.db` (`238.69 MB`), `D:\Leave-it-to-Mimi\data\skill_effects\state.json`, and prior live run `20261225T035044Z_4eeeac4f2234`:

| Metric | Observed Value | Architectural Impact |
|---|---|---|
| Raw pending ordinary rows | `106,019` (`106,037` incl. drafts) | Deduplicates heavily by `key_collapsed_sha` |
| **Deduplicated ordinary representatives** | **`44,076`** (`12,741` unit-scoped across `364` units + `31,335` non-unit) | **~44 Agent-sized workers total** (not 90–100) |
| Total pending ordinary JP chars | `1,511,079` (`501,146` unit + `1,009,933` non-unit) | Avg ~`34.3` JP chars/rep; median unit has `47` reps |
| Pending `skill_effects` groups | **`1,205`** (`1,127` single-unit + `78` shared; `1` held) | ~`100–105` skill packs (`pack_size=12`) |
| Estimated ordinary packs (`standard` 50/4500) | **`2,076` packs** (`1,373` unit-scoped @ **9.2 reps/pack**, `703` non-unit @ **44.6 reps/pack**) | **Critical finding:** unit-scoped cohorts create many small packs (`~231` ord packs per 1,000 entries!) |
| Live 1-worker run (`w01`: `1,015` ord + `180` skills) | `251` packs (`231` ord + `20` skill), `54,436` JP chars, `812 KB` packets, `355.8 KB` `manifest.json`, `52.6 KB` HTML, `256` files in `out/w01/` | 1 Agent worker ≈ `251` pack files; `44` workers ≈ `~8,700+` `fsync` writes + `~15 MB` manifest |
| `zip_bundle.py` hard limits | `MAX_MEMBERS = 500`, `MAX_TOTAL = 64 MiB` | `251 + 3 = 254 <= 500` fits comfortably per worker |
| `github.py` hard limits | **`3,000` published files/run**, **`4,000` total files on `walk()`** | **Critical finding:** 44 workers (`~4,400+` files w/ responses) **exceeds GitHub's hard ceiling!** A bounded wave of `4–5` Agent-equivalents (`~1,100–1,250` packs = `~2,200–2,500` total files) stays safely inside both limits. |

---

## 3. Critique of Owner's Proposal & Resolution of Open Questions 1–6

The owner's core proposal — **4 selectable modes (`1 Agent`, `2 GitHub MCP`, `3 ZIP`, `4 Hybrid`), config-governed Agent limits, bottom-tail splitting into smaller Web AI batches, and 3 prompts per worker assuming ZIP-capable workers can also edit remotely** — is architecturally strong because it matches real Agent vs. Web AI capacity asymmetry and naturally avoids overlap (Agents work top-down; Web AI works bottom-up).

### Five Technical Contradictions & Hazards Resolved

1. **Same-slot race / receipt conflict if Agent and Web AI overlap inside one worker:**
   - `collector.inventory()` (`src/mimi/ops/collector.py:92`) hard-fails with `"delivered response conflicts with its committed receipt"` (or `"conflicting versions were delivered"`) if two lanes return non-identical translations for the same pack.
   - **Resolution:** Partition the wave into **disjoint frozen worker slots** (`w01..w04` Agent-tier at the head; `w05..w08` Web-tail pre-sliced from the bottom slice). Every slot still exposes all 3 prompts, and once ANY lane delivers a slot and it is collected, the dashboard marks that slot **`Collected (via <lane>)`** and collapses its prompts so another lane will not duplicate it.
2. **`reset.py` and `zip_bundle.py` require `w\d{2,}` worker IDs:**
   - `src/mimi/ops/reset.py:29` enforces `_WORKER_DIR_RE = re.compile(r"^w\d{2,}$")` and `zip_bundle.py:48` builds `worker_{wid[1:]}.zip`.
   - **Resolution:** Keep all worker IDs strictly `w01`, `w02`, ..., `w08` (never `w05a` or `web01`), and tag each worker record in `manifest.json` with `"tier": "agent" | "web"` + `"lanes": [...]` so `reset.py`, `zip_bundle.py`, `github.py`, and `agent_job.py` stay 100% compatible.
3. **GitHub MCP file-count explosion on unit-scoped Agent workers (Open Question #1 & #5):**
   - Unit-scoped packs average `9.2` entries/pack (`~251` pack files per 1,000-entry Agent worker). A bounded wave (`4` Agent + `4` Web tail ≈ `1,100–1,250` packs) fits under GitHub's `3,000`-file publish / `4,000`-file walk ceiling, whereas full-backlog (~44 workers) or large waves (`10+` Agent workers) would crash `github.py` and trigger `~8,700+` slow Windows NTFS `os.fsync()` writes.
   - **Resolution:** Default to bounded waves (`5` Agent workers in `agent` mode; `4` Agent + `4` Web tail in `hybrid` mode), and expose `ops.hybrid.github_scope` (`"all"` | `"web_tail"`) with a strict `<= 1,800` GitHub-published packs preflight check. Even with `github_scope: "all"`, a Web AI that receives `worker_XX.zip` and also has GitHub remote-edit access can read the ZIP and commit `runs/<run>/responses/<wid>/<pack>.response.json` to branch `worker/<run>/<wid>` for seamless `github.Board.observe()` verification.
4. **Incompatible `rules_path` / `rules_sha256` across Agent, ZIP, and GitHub:**
   - `protocol.py:1032` already accepts `rules_name in {"README_WORKER.md", "WORKER_RULES.md"}`.
   - **Resolution:** In `hybrid` mode, freeze ONE unified `WORKER_RULES.md` (`HYBRID_RULES` / `HYBRID_SKILL_RULES` / `HYBRID_MIXED_RULES`) across all workers in the run, and update `agent_job.py` and `zip_bundle.py` to copy `job["rules_path"]` instead of hardcoding `"README_WORKER.md"`. Pure `agent`, `zip`, and `github` modes remain 100% backward compatible.
5. **Incremental collection drift, cross-worker shared keys, `materialize_literals()`, & concurrent writes (Open Questions #2, #3, #4):**
   - **Cross-worker shared keys:** Verified in `src/mimi/workpack/splitter.py:456` — `split_workpacks()` deduplicates globally by `key_collapsed_sha` across the entire generation and `manifest.verify_generation()` asserts disjoint `all_targets & targets == empty`, so sibling workers `w01..wN` have **strictly disjoint `target_ids` and `key_collapsed_sha`**.
   - **Incremental `verify_pending()` safety:** Complete packs receive `ops_receipt`s and are skipped by `verify_pending()` on subsequent collects. Partial (incomplete/held) packs MUST NOT be committed while a multi-worker wave stays `PARTIAL` (otherwise `UNTRANSLATED -> REVIEWED` mutation without a receipt causes `linked target drift` on the next collect). Default multi-worker `auto-collect-apply` therefore commits **all complete packs** (even from a worker with 1 held pack, e.g. `250/251`), keeps the wave `PARTIAL`, and reserves partial/held pack recovery for `--finalize-partial` (which closes the wave cleanly).
   - **`materialize_literals()` boundary:** Remains strictly gated on `dispatch_closed and not manifest.get_pointer(cfg).get("active")`, guaranteeing zero drift on uncollected sibling workers while `PARTIAL`.
   - **Concurrent multi-worker auto-apply:** Multi-worker `PROMPT.txt` / `AGENTS.md` emit worker-scoped `auto-collect-apply --dispatch-id <run> --worker <wid> [--lane agent]` (never scanning sibling `results/` folders!), paired with bounded `lock(path, wait_seconds=30)` retry in `protocol.py` so simultaneous worker completions serialize cleanly. Unscoped `observe()` also retries live writes twice (`150ms` backoff) and skips actively-writing untargeted siblings cleanly instead of aborting.
6. **Live-run truncation & `clauses_v2` Web AI parity (Open Question #6):**
   - Tighten `WINDOW_MAX_WIRE_BYTES = 7500` (from `9000`) and explicitly instruct immediate `py -3.12 worker.py batch` recovery on stdout truncation in `PROMPT.txt`, `AGENTS.md`, `BATCH_RULE`, and `SKILL_BATCH_RULE`.
   - Extend `protocol.check_response()`, `build_return()`, and `collector.py` to accept `{"id": "...", "clause_en": [...]}` for `clauses_v2` skill packs (auto-assembling `"en"` via `assemble_popup_v2`), bringing PR 6B deterministic cast-time/bullet/metric assembly to ZIP and GitHub Web AI workers too.

---

## 4. User Review Required

> [!IMPORTANT]
> **Please confirm these 3 recommended defaults before implementation starts:**
> 1. **Default `ops.hybrid.github_scope`:** Default to **`"all"`** (every Hybrid card `w01..w08` publishes to Agent + ZIP + GitHub subject to `<= 1,800` packs preflight and renders all 3 active prompt buttons), with `"web_tail"` supported in config for faster GitHub pushes or larger waves.
> 2. **Default Hybrid wave shape (`ops.hybrid`):** `agent_workers: 4` (`~1,000` ord + `180` skills each) + `web_tail_workers: 4` (`~250` ord / `<= 12` packs / `<= 36` skills each) = **8 worker cards** (~`5,000` ord + `864` skills per wave), with `require_github_board: false` so Hybrid degrades cleanly to Agent + ZIP when GitHub board is not enrolled yet.
> 3. **Launcher submenu ordering:** `1. Agent`, `2. GitHub (MCP)`, `3. ZIP`, `4. Hybrid` (matching owner's requested order).

---

## 5. Architecture & State Machine

```mermaid
stateDiagram-v2
    [*] --> PREPARED: auto-start (agent | github | zip | hybrid)
    PREPARED --> PUBLISHED: publish enabled lanes (Agent dirs / ZIPs / GitHub board)
    PUBLISHED --> PARTIAL: auto-collect-apply (complete packs collected, siblings pending/running)
    PARTIAL --> PARTIAL: incremental collect (--worker wXX or Option 2 across all lanes)
    PARTIAL --> RECEIVED: len(receipts) == total_packs -> release pointer -> materialize_literals()
    PUBLISHED --> RECEIVED: single-pass full completion -> release pointer -> materialize_literals()
    PARTIAL --> CLOSED: auto-collect-apply --finalize-partial (recover partial/held) OR explicit Close
    PUBLISHED --> CLOSED: explicit Close (untouched or abandoned)
    RECEIVED --> [*]
    CLOSED --> [*]
```

```mermaid
flowchart LR
    Wave["auto-start --mode hybrid"] --> Split["split_workpacks() (1 generation, disjoint key_collapsed_sha)"]
    Split --> Head["Head: w01..w04 (Agent Tier: ~1,000 ord + 180 skills each)"]
    Split --> Tail["Tail: w05..w08 (Web Tier: ~250 ord / <=12 packs / <=36 skills each)"]
    Head --> Pub["Publish Enabled Lanes (immutable WORKER_RULES.md + ASSIGNMENT.json)"]
    Tail --> Pub
    Pub --> L1["Agent: <agent_jobs_dir>/<run>/wXX/"]
    Pub --> L2["ZIP: out/worker_XX.zip -> inbox/"]
    Pub --> L3["GitHub: ImaterialC/Mimi runs/<run>/ (when enrolled)"]
    L1 --> Dash["worker_dashboard.html (3 Prompt buttons per card + lane status)"]
    L2 --> Dash
    L3 --> Dash
    Dash --> Col["auto-collect-apply (complete packs only while PARTIAL; --worker scoped or all lanes)"]
    Col --> Exp["0_MasterDB/ export + dashboard refresh"]
```

---

## 6. Module-by-Module Implementation Plan

### 6.1 Configuration (`src/mimi/config.py`, `config/default_config.json`)
- Add `AgentWaveConfig` and `HybridConfig` dataclasses on `OpsConfig`:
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
      "agent_workers": 4,
      "web_tail_workers": 4,
      "web_max_packs": 12,
      "web_soft_ordinary_entries": 250,
      "web_hard_ordinary_entries": 320,
      "web_max_skill_groups": 36,
      "web_max_jp_chars": 24000,
      "web_max_packet_bytes": 1000000,
      "github_scope": "all",
      "require_github_board": false
    }
  }
  ```
- Strictly validate all bounds (`hard >= soft`, `workers_per_wave >= 1`, `agent_workers + web_tail_workers >= 1`, `lanes` non-empty subset of `("agent", "zip", "github")`, `github_scope in ("all", "web_tail")`, `"hybrid"` accepted in `pilot_verified_modes` and `auto_batch_packs`).

### 6.2 Partitioning (`src/mimi/ops/capacity.py`)
- Add `partition_agent_workers(...)`: groups packs by character cohort (`unit_id`) under per-worker budgets (`soft/hard` ordinary entries, `180/200` skills, `120k` JP chars, `2.5 MB` packet bytes, plus `<= 495` packs safety cap when ZIP lane is active) up to `max_workers`.
- Add `partition_hybrid_workers(...)`: allocates up to `agent_workers` large `"agent"` tier slots from the head, then partitions the tail slice into up to `web_tail_workers` compact `"web"` tier slots (`<= web_max_packs`, `web_soft/hard` ordinary entries, `web_max_skill_groups`, `web_max_jp_chars`).
- Keep `agent_capacity()` intact for backward compatibility with `mimi dispatch --mode agent`.

### 6.3 Dispatch & Auto-Flow (`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`)
- `auto_start(...)`:
  - Supports `mode in ("agent", "zip", "github", "hybrid")`, plus `--workers`, `--agent-workers`, `--web-workers`, `--lanes`.
  - Computes wave entry/skill ceilings upfront before calling `split_workpacks()` so a 5-worker wave only splits/verifies the packs needed for that wave (keeping `auto-start` fast and avoiding unnecessary NTFS `fsync` writes).
  - Resolves Hybrid lanes with GitHub board check (`require_github_board` toggle + `<= 1,800` GitHub-published packs preflight).
  - Auto-opens `worker_dashboard.html` for all multi-worker Agent runs (`len(workers) > 1`) and all Hybrid runs; preserves clipboard copy for single-worker Agent runs (`len(workers) == 1`).
- `auto_collect_apply(...)`:
  - Adds `--worker wXX`, `--lane {agent,zip,github}`, and `--finalize-partial`.
  - Acquires `lock(manifest.operation_lock(cfg), wait_seconds=30)`.
  - Uses `include_partial = finalize_partial or (run["mode"] == "agent" and len(run["workers"]) == 1)`.
  - Keeps multi-worker/Hybrid dispatches in `PARTIAL` while `0 < len(receipts) < total_packs`, auto-closes to `RECEIVED` only when `len(receipts) == total_packs` (zero cleanup pending, zero parse errors), and runs `materialize_literals()` strictly when `dispatch_closed`.
  - Re-renders `worker_dashboard.html` after every collect so collected workers flip immediately to `Collected (via <lane>)`.
- `run_launcher(cfg)`:
  - Updates Option 1 mode picker to `1. Agent`, `2. GitHub (MCP)`, `3. ZIP`, `4. Hybrid`.
  - Prints per-worker status lines after Option 2 (`Collect & Apply`) and hints `--finalize-partial` when only holds/incomplete workers remain.

### 6.4 Manifest & Multi-Lane Publishers (`manifest.py`, `wizard.py`, `agent_job.py`, `zip_bundle.py`, `github.py`)
- `manifest.freeze(...)`: accepts pre-partitioned `(tier, group)` lists + `lanes` + `github_scope`; freezes unified `WORKER_RULES.md` in `hybrid` mode; records `"lanes"` on manifest and `"tier"` / `"lanes"` on each worker; emits `helper.py` and `AGENTS.md` (with `total_workers` context) for all Agent-enabled workers.
- `wizard.publish(...)`: idempotently publishes all enabled Hybrid lanes (`agent` -> `zip` -> `github`), recording `published_lanes`, `artifacts`, and `publication_sha` in `state.json`.
- `agent_job.py`: reads `job["rules_path"]`; adds `worker_ids` scoping and `tolerate_live_writes` (2 retries × `150ms`, then graceful `"busy"` skip for untargeted siblings); updates `agents_md()` and `prompt()` for worker-scoped auto-apply (`--worker <wid> [--lane agent]`) and truncation recovery.
- `zip_bundle.py`: reads `job["rules_path"]`; owns `zip_bundle.prompt(...)` with `clauses_v2` guidance and optional remote-PR delivery note when GitHub lane is active.
- `github.py`: adds concise `clauses_v2` `clause_en` note and optional attached-ZIP hint in `github.prompt(...)` for Hybrid mode.

### 6.5 Collector (`src/mimi/ops/collector.py`)
- Supports `worker_ids`, `lanes`, and `tolerate_live_writes`.
- For `mode == "hybrid"`, observes all active lanes, merges candidates by `workpack_id` (enforcing canonical digest agreement across lanes in `inventory()`), attributes per-pack DB/skill `origin` as `worker_agent` / `worker_zip` / `worker_github`, and assembles `clause_en`-only skill submissions deterministically via `assemble_popup_v2()`.

### 6.6 Standalone Protocol (`src/mimi/ops/protocol.py`)
- Remains 100% Python 3.12 stdlib-only with zero `mimi.*` imports.
- `WINDOW_MAX_WIRE_BYTES = 7500`.
- Adds `HYBRID_RULES`, `HYBRID_SKILL_RULES`, `HYBRID_MIXED_RULES`.
- Updates `BATCH_RULE` / `SKILL_BATCH_RULE` with stdout truncation recovery (`py -3.12 worker.py batch` ONCE).
- Adds optional `wait_seconds=0.0` retry parameter to `lock()`.
- Accepts `{"id", "clause_en"}` in `check_response()` and normalizes to `{"id", "en", "clause_en"}` in `build_return()`.

### 6.7 HTML Dashboard (`src/mimi/ops/dashboard.py`)
- Filter bar (`All`, `Remaining`, `Agent Tier`, `Web Tail`, `Collected`) + wave summary counts.
- Per-worker cards with Tier badge (`Agent Tier` / `Web Tail`), Scope badge, live per-lane progress & `Collected (via <lane>)` state.
- **3 Prompt buttons** on Hybrid cards (`Copy Agent Prompt`, `Copy ZIP Prompt`, `Copy GitHub Prompt`), plus `Copy codex --cd` / `Copy job path` / `Copy ZIP path` / branch & PR links, and collapsible `<details>` viewer for all prompts.
- GitHub live-status refresh panel enabled for both pure `github` and Hybrid runs with an active `board`.

---

## 7. Verification & Smoke Plan (for Chores Agent)

### Automated Gates
```powershell
py -3.12 -m ruff check src tests
py -3.12 -m pytest -q
```

New test suite `tests/test_pr7_multiworker_hybrid.py` covering:
1. `ops.agent_wave` & `ops.hybrid` config defaults and strict validation errors.
2. `partition_agent_workers()` & `partition_hybrid_workers()` cohort cohesion, skill interleaving, pack ceilings (`<= 495`), and `^w\d{2,}$` ID invariant.
3. Hybrid freeze + publish (Agent + ZIP + mocked GitHub) with unified `WORKER_RULES.md`, 3-prompt `worker_dashboard.html` output, and graceful unenrolled-GitHub fallback.
4. Incremental multi-worker collection (`w01` Agent -> `PARTIAL`, `w02` ZIP -> `PARTIAL`, `w03` GitHub -> `RECEIVED` + `materialize_literals()`), verifying zero `verify_pending()` drift and per-lane `origin` values.
5. Held-pack incremental collection (complete packs collected while held pack stays untouched in `PARTIAL`) + `--finalize-partial` recovery & close.
6. Cross-lane conflicting-translation fail-closed rejection (zero DB writes).
7. `lock(wait_seconds=...)` contention retry + `tolerate_live_writes` sibling skip.
8. `WINDOW_MAX_WIRE_BYTES == 7500`, truncation recovery wording, zero `mimi.*` imports in `protocol.py`, and `clause_en`-only ZIP/GitHub skill assembly.

### Live Disposable Smoke (Non-Production Copy)
1. Copy `data/mimi.db` + `data/skill_effects/state.json` to a temporary workspace.
2. Run `mimi auto-start --mode agent --workers 3 --no-open` and record wall-clock time, pack counts, and `manifest.json` size.
3. Run `mimi auto-start --mode hybrid --agent-workers 2 --web-workers 2 --lanes agent,zip`, inspect rendered `worker_dashboard.html`, collect 1 worker via Agent and 1 via ZIP incrementally, verify untouched siblings stay valid, and verify `mimi reset --scope jobs --dry-run` detects all worker folders cleanly.
4. Once all verification gates are 100% green, Chores Agent commits, merges to `main`, and pushes directly.
