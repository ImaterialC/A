# Leave-it-to-Mimi — PR 9 Implementation Plan (Full-Backlog Dispatch by Default, Elimination of Overlapping Wave/Token Caps, Fast Publish & Scalable 40+ Batch Dashboard)

**Date:** 2026-12-26  
**Author:** Lead Project AI (Initial Concrete Plan — open for Smart Agent `/plan` critique, empirical benchmarking on local `data/mimi.db`, simplification, and pushback)  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `35655eefda7f706348ffa67d0ec37c3a2f882508` (post PR 8A + 8B + 8C)  
**Target Branch (once approved):** `feat/full-backlog-dispatch-p9`

---

## 1. Problem Statement & Root-Cause Postmortem

During live production runs (`107k` raw pending rows / `~44k` deduplicated representatives / `~1,200` pending skills), `auto_start()` currently stacks **five overlapping, undocumented, and cross-coupled limits** that degrade human UX:

1. **Dispatch-wide wave truncation (`ops.hybrid.batches_per_wave = 4`, `ops.agent_wave.workers_per_wave = 5`, `DEFAULT_AUTO_BATCH_PACKS = {"agent": 4, "zip": 12, "github": 5, "hybrid": 4}`):**
   - Even though Hybrid and multi-worker Agent ALREADY partition work into safe, isolated per-session batches (`b01`, `b02`, ..., `bN`) and Web segments (`w01`, `w02`, ...), `auto_start()` artificially truncates the entire dispatch to 4–5 batches (or 12 ZIP packs / 5 GitHub packs) by default.
   - This forces the human operator to repeat `Start -> Collect -> Close -> Start` 8–11 times sequentially instead of seeing the full queue partitioned cleanly in one HTML dashboard.
2. **GitHub board limit leaking into non-GitHub modes:**
   - `github.py`'s `3,000`-file publish / `4,000`-file `walk()` ceiling (`GITHUB_SAFE_MAX_PACKS = 1800`) was used as justification to cap `batches_per_wave = 4` and `workers_per_wave = 5` globally — even when the user is running Agent-only or Hybrid with `GitHub lane disabled` (board not enrolled)!
3. **Redundant multi-axis token/size proxies applied twice:**
   - `auto_flow.py` still carries dead legacy constants (`AGENT_AUTO_SOFT_ENTRIES = 250`, `AGENT_AUTO_HARD_ENTRIES = 300`, `AGENT_AUTO_MIXED_MAX_SKILLS = 24`, `AGENT_JOB_*`) AND applies `max_jp_chars` / `max_packet_bytes` twice: once as `wave_max_chars = max_jp_chars * target_workers` + `_trim_packs_to_budget()` before partitioning, and a second time inside `partition_bounded_workers()`.
   - Meanwhile, per-turn LLM wire size is ALREADY enforced deterministically inside `worker.py` (`WINDOW_MAX_WIRE_BYTES = 7500`, `60` ord / `14` skills).
4. **Slow NTFS `os.fsync()` publish bottleneck & unscaled 40-batch health scan:**
   - The only legitimate local technical friction against full-backlog dispatch (~40–44 batches / ~2,180 packs) is that `manifest.freeze()` and `agent_job.publish()` call `os.fsync()` on every individual static pack JSON (~8,500+ fsyncs on Windows NTFS), and `health.py` re-hashes every immutable pack file across all 40+ batches on every `Check Batch Health` click.
   - Fix the **I/O bottleneck**, NOT the user's workflow!

---

## 2. Core Design Principles (PR 9)

1. **Full Backlog by Default (`agent`, `zip`, `hybrid`):**
   - Clicking `1 -> 1 (Agent)`, `1 -> 3 (ZIP)`, or `1 -> 4 (Hybrid)` in `mimi.bat` partitions **100% of remaining pending work** into bounded per-session batches (`b01..bM` / `w01..wN`) in **one dispatch and one dashboard**.
   - Wave truncation (`--batches N`, `--workers N`, `--max-packs N`, or explicit non-null `batches_per_wave` / `workers_per_wave` in `local_config.json`) becomes strictly **opt-in**, never forced by default.
2. **One Transparent Sizing Rule Per Layer (Zero Overlap):**
   - **Per-Agent Batch (`bXX` / `wXX` in Agent mode):** governed cleanly by `soft_ordinary_entries` (`1000`), `hard_ordinary_entries` (`1200`), `max_skill_groups` (`180`), and `skill_only_max_groups` (`200`) — preserving character cohorts and interleaved unit skills. Optional `max_jp_chars` / `max_packet_bytes` default to `null` (disabled unless explicitly configured) so no hidden secondary byte/char rule silently cuts batches short.
   - **Per-Web Segment (`wXX` in Hybrid/ZIP mode):** governed cleanly by `soft_ordinary_entries` (`250`), `hard_ordinary_entries` (`320`), `max_skill_groups` (`45`), and `max_packs` (`40`, hard ZIP safety floor `<= 495`). Optional `max_jp_chars` / `max_packet_bytes` default to `null` (hard `MAX_TOTAL = 64 MiB` ZIP protocol limit in `zip_bundle.py` remains the sole byte backstop).
   - **Per-Turn Worker Window (`protocol.py`):** unchanged (`WINDOW_MAX_WIRE_BYTES = 7500`, `60` ordinary / `14` skills) — keeps every single LLM turn crisp and truncation-free.
   - **Per-Lane Transport Limits Stay Strictly Inside Their Lane:**
     - `zip_bundle.py`: `MAX_MEMBERS = 500`, `MAX_TOTAL = 64 MiB` per ZIP (already satisfied by `max_packs <= 495`).
     - `github.py`: `GITHUB_SAFE_MAX_PACKS = 1800` applies **ONLY** when publishing to GitHub — NEVER truncates Agent or ZIP batches!
3. **Zero Regressions to PR 7A/7B/8A/8B/8C Invariants:**
   - Python 3.12 stdlib-only, `SCHEMA_VERSION = "2"`, `src/mimi/ops/protocol.py` strictly zero `mimi.*` imports, portable `config/default_config.json`, fail-closed local `Assignment` integrity, crash-resumable undo, and read-only `DashboardHealthServer`.

---

## 3. Module-by-Module Implementation Plan

### 3.1 Configuration Cleanup (`config/default_config.json`, `src/mimi/config.py`)

Update `ops.agent_wave` and `ops.hybrid` defaults so full-backlog dispatch is the clean default and redundant token/byte proxies are optional (`null`):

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
    "workers_per_wave": null,
    "soft_ordinary_entries": 1000,
    "hard_ordinary_entries": 1200,
    "max_skill_groups": 180,
    "skill_only_max_groups": 200,
    "max_jp_chars": null,
    "max_packet_bytes": null
  },
  "hybrid": {
    "lanes": ["agent", "zip", "github"],
    "batches_per_wave": null,
    "web_segment": {
      "soft_ordinary_entries": 250,
      "hard_ordinary_entries": 320,
      "max_skill_groups": 45,
      "max_jp_chars": null,
      "max_packet_bytes": null,
      "max_packs": 40
    },
    "require_github_board": false,
    "auto_open_dashboard": true
  }
}
```

- **`src/mimi/config.py`:**
  - Change `workers_per_wave: int | None = None`, `batches_per_wave: int | None = None`, `max_jp_chars: int | None = None`, `max_packet_bytes: int | None = None` on `AgentWaveConfig`, `WebSegmentConfig`, and `HybridConfig`.
  - Add `_require_optional_int_setting(raw, name, minimum=1)` so both `null` (unlimited / disabled) and positive integers (`>= 1`) validate cleanly, keeping full backward compatibility with any user's existing `local_config.json` that still sets integers!

### 3.2 Single-Layer Partitioning (`src/mimi/ops/capacity.py`)

- Update `partition_bounded_workers(...)` so `max_jp_chars=None` and `max_packet_bytes=None` skip char/byte checks cleanly (instead of comparing `int > None`).
- Keep `partition_nested_hybrid(...)` honoring `max_batches=None` (partition **all** parent batches `b01..bM`, each subdivided into `w01..wN`, guaranteeing exact conservation `flatten(bK["segments"]) == bK["packs"]`).
- Enforce `max_packs` per segment (`<= 495` when ZIP is active) and do **NOT** cap parent batch `bXX` at `max_packs_per_batch=495` unless ZIP is packing parent batches directly — **Wait: verify this!** In Hybrid mode, ZIP packs **child segments `wXX`** (each `<= 40` packs), NOT parent batches `bXX`! Removing the bogus `max_packs_per_batch=495` on parent batches in `auto_flow.py` eliminates another accidental cross-lane coupling!

### 3.3 Dispatch & Auto-Flow Overhaul (`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`)

1. **Delete dead/redundant constants and double-truncation logic:**
   - Remove dead constants `AGENT_AUTO_SOFT_ENTRIES`, `AGENT_AUTO_HARD_ENTRIES`, `AGENT_AUTO_MIXED_MAX_SKILLS`, `AGENT_AUTO_SKILL_ONLY_MAX_SKILLS`, `AGENT_JOB_SOFT_ORDINARY_ENTRIES`, `AGENT_JOB_HARD_ORDINARY_ENTRIES`, `AGENT_JOB_MAX_SKILL_GROUPS`, `AGENT_JOB_SKILL_ONLY_MAX_GROUPS`, `AGENT_JOB_MAX_JP_CHARS`, `AGENT_JOB_MAX_PACKET_BYTES`, and `_trim_packs_to_budget()` / `_select_agent_ordinary_packs()` (verify no external caller or active test imports them; keep minimal shim only if an active test requires it, otherwise clean tests too).
   - Remove the pre-partition `wave_max_chars` / `wave_max_bytes` double-trimming pass in `auto_start()`.
2. **Full backlog by default for `agent`, `zip`, and `hybrid`:**
   - **`agent` mode:**
     - `target_workers = None if unlimited else (workers if workers is not None else wave_cfg.workers_per_wave)`.
     - When `target_workers is None` (the new default!) and `max_packs is None` and `"agent"` not in `ops.auto_batch_packs`: split **all** remaining pending ordinary + skill_effects, interleave unit skills, and partition via `partition_bounded_workers(..., max_workers=None)` into `w01..wN`.
     - When `target_workers` is an explicit positive int (CLI `--workers N` or `local_config.json`): cap split/partition cleanly to `target_workers` workers.
   - **`hybrid` mode:**
     - `target_batches = None if unlimited else (batches if batches is not None else hybrid_cfg.batches_per_wave)`.
     - When `target_batches is None` (the new default!) and `max_packs is None` and `"hybrid"` not in `ops.auto_batch_packs`: split **all** remaining pending ordinary + skill_effects, interleave unit skills, and partition via `partition_nested_hybrid(..., max_batches=None)` into `b01..bM -> w01..wN`.
     - **Decouple GitHub limit completely:** If `"github"` is in `active_lanes` and `len(selected_packs) > GITHUB_SAFE_MAX_PACKS`:
       - If `hybrid_cfg.require_github_board` is `True`: raise clear `ValueError` advising `--batches N` or removing `github` from `--lanes`.
       - If `hybrid_cfg.require_github_board` is `False` (default): **auto-disable ONLY the `github` lane for this run** with a clear warning (`GitHub lane skipped: <N> packs exceed GitHub's 1,800-pack board limit; Agent/ZIP published full backlog. Pass --batches 6 to include GitHub.`), set `board = None`, and continue publishing ALL Agent batches + ZIP segments cleanly!
   - **`zip` mode:**
     - When `max_packs is None` and `"zip"` not in `ops.auto_batch_packs` (and not capped): split **all** remaining pending ordinary + skill_effects (interleaved) and partition into bounded Web-sized ZIPs (`w01..wN`) using `cfg.ops.hybrid.web_segment` sizing (`soft=250, hard=320, max_skill_groups=45, max_packs=40`), instead of truncating to 12 packs!
   - **`github` mode:**
     - Remains bounded safely inside `GITHUB_SAFE_MAX_PACKS = 1800` (using `max_packs` / `ops.auto_batch_packs["github"]` or full backlog up to `GITHUB_SAFE_MAX_PACKS` with a clear warning if remaining packs exceed GitHub's single-run board ceiling).
3. **Launcher & CLI UX (`run_launcher` in `auto_flow.py`, `cli.py`):**
   - Keep `--unlimited`, `--workers N`, `--batches N`, `--max-packs N`, `--lanes` working cleanly (`--unlimited` explicitly overrides any `workers_per_wave` / `batches_per_wave` / `auto_batch_packs` cap set in `local_config.json`).
   - Print clear summary on `auto_start()` completion showing exact batch/segment counts (`b01..b44 (44 Agent batches, 176 Web segments)` instead of truncating to `job_dirs[:4]` silently).

### 3.4 Fast Full-Backlog Publish Without Compromising Durability (`protocol.py`, `manifest.py`, `agent_job.py`, `zip_bundle.py`)

- **Root bottleneck:** `protocol.atomic(path, raw)` calls `os.fsync(output.fileno())` on every single file. Writing 44 batches × 50–60 packs across `out/bXX/`, `out/wXX/`, `assignments/`, and `<agent_jobs_dir>/<run>/bXX/` triggers ~8,500+ individual Windows NTFS `FlushFileBuffers` calls (~2–3 minutes!).
- **Safe optimization:**
  - Add an optional keyword parameter `sync: bool = True` to `protocol.atomic(path, raw, *, sync=True)` (default `True` preserves 100% existing durability for checkpoints, `state.json`, `manifest.json`, `.mimi.db.ops.json`, `.collected_packs.json`, `worker.py`).
  - Use `sync=False` **ONLY** for immutable bulk payload files written *before* the durable commit barrier (`out/<id>/packs/*.workpack.json`, `out/<id>/helper.py`, `out/<id>/<rules>`, `out/<id>/AGENTS.md`, `assignments/*.assignment.json`, `<jobs>/<id>/packs/*.workpack.json`, `<jobs>/<id>/worker.py`, `<jobs>/<id>/PROMPT.txt`, `<jobs>/<id>/AGENTS.md`, and `out/worker_XX.zip`).
  - Keep `sync=True` on all commit-barrier control files (`manifest.json`, `state.json`, `.mimi.db.ops.json`, `ASSIGNMENT.json`, `worker_dashboard.html`) — because `manifest.json` / `state.json` (`PUBLISHED`) are flushed with `fsync=True` *after* all payload files exist, crash safety and SHA-256 verification remain 100% intact while full-backlog publish drops from ~2–3 minutes to a few seconds!
  - **Also check `manifest.py` redundancy:** In Hybrid mode, `manifest.freeze()` currently writes every pack JSON to `out/wXX/packs/` AND again to `out/bXX/packs/` AND `agent_job.publish()` copies it to `jobs/bXX/packs/` AND `zip_bundle.publish()` zips it into `out/worker_XX.zip`. Evaluate in `/plan` whether `sync=False` alone already makes 44 batches finish in `< 15s`, or if deduplicating `out/bXX/` vs `out/wXX/` packs (or hard-linking/shared `out/packs/`) is even cleaner.

### 3.5 Scalable Live Health Checker & 40+ Batch Dashboard UX (`health.py`, `dashboard.py`)

1. **`src/mimi/ops/health.py`:**
   - Add a thread-safe in-memory stat-keyed SHA-256 cache `_INPUT_HASH_CACHE: dict[str, tuple[tuple[int, int, int], str]]` keyed by `(resolved_path, (st_size, st_mtime_ns, st_ino))` for read-only immutable input verification (`ASSIGNMENT.json`, `worker.py`, `AGENTS.md`, `WORKER_RULES.md`, `packs/*.workpack.json`).
   - Any file whose `(size, mtime_ns, ino)` changes (tamper, overwrite, replace) immediately misses the cache and re-hashes from disk; symlink/reparse/nlink checks STILL run on every scan!
   - Support `?deep=1` on `/api/health` (and `deep=False` parameter on `inspect_dispatch_health`) to bypass the stat cache and force a full cold SHA-256 re-hash on demand.
   - This keeps `Check Batch Health` `< 300–500 ms` even on a full 44-batch / 2,180-pack dispatch!
2. **`src/mimi/ops/dashboard.py`:**
   - When `len(view.batches) > 6` (or `len(view.workers) > 10` in flat mode), start each batch's `Nested Web AI Segments` `<details>` **collapsed** (`segWrap.open = false`) so all 44 parent batch cards `b01..b44` are scannable at a glance and expand in 1 click.
   - Add a lightweight client-side **search input** next to the filter pills (filtering cards by batch ID `b12`, segment ID `w48`, or pack/unit ID substring).
   - Fix the minor PR 7B live-patch quirk: when `applyHealth()` updates a batch or segment to `"collected"`, hide its `.prompt-bar` and prompt `<details>` in place (and re-show if ever non-collected) without requiring `F5`.

### 3.6 Documentation Sync (`docs/USAGE_GUIDE.md`)

- Update `docs/USAGE_GUIDE.md` so `local_config.json` examples and Section 3 (`auto-start`) accurately document:
  - Full-backlog dispatch by default in `agent`, `zip`, and `hybrid` (`workers_per_wave: null`, `batches_per_wave: null`).
  - Explicit opt-in wave slicing (`--batches N`, `--workers N`, `--max-packs N`).
  - Exact GitHub lane auto-skip behavior when full backlog exceeds 1,800 packs.

---

## 4. Verification & Benchmark Plan (Smart Agent `/plan` + Chores Agent)

1. **Empirical benchmark during `/plan` on read-only copy of live `data/mimi.db` (~44k pending reps + 1,200 skills):**
   - Measure actual batch count (`b01..bM`), segment count (`w01..wN`), total pack count, `auto-start --mode hybrid` wall-clock time (before vs. after `sync=False` bulk payload writes), `manifest.json` & `worker_dashboard.html` sizes, and cold/warm `GET /api/health` latency (`< 500 ms` warm target).
2. **Automated regression suite (`tests/test_pr9_full_backlog_dispatch.py`):**
   - Config defaults (`workers_per_wave is None`, `batches_per_wave is None`, `max_jp_chars is None`, `max_packet_bytes is None`) + backward compatibility when integer overrides are set in `local_config.json`.
   - Full-backlog default in `agent`, `zip`, and `hybrid` (verifies zero silent truncation to 4/5/12 batches when pending exceeds 1 wave; explicit `--batches 2` / `--workers 2` / `--max-packs 3` still cap cleanly).
   - GitHub >1,800-pack auto-skip in Hybrid (`require_github_board=False`) without truncating Agent/ZIP batches, vs. fail-closed when `require_github_board=True`.
   - `protocol.atomic(..., sync=False)` & `sync=True` behavior; zero `mimi.*` imports in `protocol.py`.
   - `health.py` stat-keyed input hash cache: warm speedup, immediate tamper detection when file content/mtime/size changes, and `deep=True` forced re-hash.
   - `dashboard.py`: collapsed nested segments when `> 6` batches, search filter, and live `applyHealth()` hiding prompt controls when transitioning to `collected`.
3. **Final gates:** Scoped `ruff` (0 findings), full Windows Python 3.12 `pytest -q` (100% PASS), disposable full-backlog live-copy smoke (proving live `data/mimi.db`, `state.json`, `master_cdb_derived.db`, and `PriconneRe-TL` SHA-256 unchanged).
