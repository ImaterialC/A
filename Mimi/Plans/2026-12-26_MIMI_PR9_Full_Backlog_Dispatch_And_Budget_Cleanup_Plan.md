# Leave-it-to-Mimi — PR 9 Implementation Plan (Full-Backlog Dispatch by Default, Budget & Bug Cleanup, Fast Publish/Collect & Scalable 35+ Batch Dashboard)

**Date:** 2026-12-26  
**Authors:** Lead Project AI (initial draft `@524aba77`) + Smart Agent `/plan` Empirical Audit & Refinement  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `35655eefda7f706348ffa67d0ec37c3a2f882508` (post PR 8A + 8B + 8C)  
**Target Branch (once approved):** `feat/full-backlog-dispatch-p9`

---

## 1. Empirical Benchmark on Live Workspace Copy (Read-Only)

Measured on a disposable temp copy of `D:\Leave-it-to-Mimi\data\mimi.db` (`247.3 MB`) and `data\skill_effects\state.json` (`8.3 MB`) — source SHA-256 verified unchanged (`mimi.db`: `fdde3645…`, `state.json`: `e17cbf92…`).

### 1.1 Live Pending Backlog Shape

| Metric | Live Value | Notes |
| --- | ---: | --- |
| Ordinary pending rows (raw) | `102,269` | Across 36 categories (`85,010` done, `310` drafts, `18` manual-review deferred) |
| Ordinary deduplicated representatives | `35,585` | `95,049` linked targets; `4,959` derivative rows cleanly deferred |
| Pending `skill_effects` groups | `760` | (`761` pending minus `1` held; `624` done) |
| Full-backlog workpacks (`standard` 50/4500) | **`1,686`** | `1,610` ordinary (`12.94 MB`) + `76` skill_effects (`1.46 MB`) = **`14.40 MB`**, `0` pack ID collisions |
| Full-backlog Hybrid batches / segments (PR 9 clean) | **`35` batches / `142` segments** | `b01..b35` (`19–174` packs/batch, med `24`), `w01..w142` (`3–40` packs/seg, med `6`) |
| Full-backlog Hybrid batches / segments (old `120k`/`30k` JP caps) | `36` batches / `150` segments | Only `+1` batch / `+8` segments difference (all in `b13` `Enemies` boss descriptions) |
| Full-backlog flat ZIP (PR 9 `web_segment` sizing) | **`134` segments** | Max `40` packs/ZIP (vs `MAX_MEMBERS = 500`), max `338 KB` (vs `MAX_TOTAL = 64 MiB`) |
| `manifest.json` / `worker_dashboard.html` | `18.97 MB` / `0.85 MB` | Well within `64 MiB` limit; HTML loads fast |
| Max batch `ASSIGNMENT.json` / max worker ZIP | `158.2 KB` / `499.5 KB` | Well within `64 MiB` limit |
| Total disk footprint (`out/` + `assignments/` + `jobs/`) | `7,551` files / `155.9 MB` | `out/`: `4,080` files (`97.7 MB`); `assignments/`: `1,610` (`15.9 MB`); `jobs/`: `1,861` (`22.6 MB`) |
| `worker.py batch` latency on full `b01` (`107` packs) | **`347 ms`** | Output `7,133 B` (`<= 7,500 B` `WINDOW_MAX_WIRE_BYTES`) |

### 1.2 Before vs. After Optimization Timings (Full 35-Batch / 142-Segment / 1,686-Pack Hybrid Run)

| Operation | Baseline (`main` @ `35655eef`) | Draft PR 9 (`sync=False` + input hash cache only) | Refined PR 9 (`read()` fix + `sync=False` + header-only publish + 3 stat caches) | Speedup |
| --- | ---: | ---: | ---: | ---: |
| `split_workpacks` (full backlog) | `6.40 s` | `6.40 s` | `6.4–9.9 s` | — |
| `verify_generation` (1,610 packs) | `28.02 s` | `28.02 s` | `24.38 s` (cold Defender) | `~1.2×` |
| `manifest.freeze` | `~18.4 s` (`sync=True` extrap.) | `7.09 s` | **`6.51 s`** | **`2.8×`** |
| `collector.batch_assignments` (in publish) | `21.59 s` | `21.59 s` | **`0.28 s`** (header-only) | **`77×`** |
| `collector.assignments` (in publish) | `25.27 s` | `25.27 s` | **`0.96 s`** (header-only) | **`26×`** |
| `agent_job.publish` (35 batches) | `~32.3 s` (`sync=True` extrap.) | `9.98 s` | **`~10–11.8 s`** | **`~3×`** |
| `zip_bundle.publish` (142 ZIPs) | `~25.0 s` (`sync=True` extrap.) | `8.89 s` | **`~9–10.8 s`** | **`~2.5×`** |
| **Total Publish (freeze + publish + render)** | **`~122.6 s`** | `72.89 s` | **`~30.5 s`** | **`4.0×`** |
| **Incremental `--worker b01 --lane agent` load overhead** | **`~93.7 s`** (loads ALL 142 segs + ALL 35 batches twice!) | `~93.7 s` (not fixed in draft!) | **`~65 ms` batch load + `< 250 ms` health** | **`> 100×`** |
| `manifest.load_run` (`18.97 MB`, cold) | `~730 ms` | `~730 ms` | **`233 ms`** (warm: `0 ms`) | **`3.1×`** |
| `GET /api/health` (cold / warm) | `3,721 ms` / `3,721 ms` | `3,721 ms` / **`2,886 ms`** (missed 500 ms target!) | `2,639 ms` / **`245 ms`** | **`15.2×` warm** |
| `1,600× protocol.read()` micro-bench | `4,838 ms` | `4,838 ms` | **`50 ms`** | **`97×`** |

---

## 2. Critical Review of Existing Code & Draft PR 9 Plan (Bugs & Flaws Found)

Auditing the code + benchmarking empirically surfaced **six major findings** that were missing or misdiagnosed in the initial PR 9 draft:

### 2.1 Critical Bug in Existing Code: `partition_nested_hybrid()` Silently Broke `--unlimited`!
- **Location:** `src/mimi/ops/capacity.py:165` + `src/mimi/ops/auto_flow.py:926`.
- **Root Cause:** Even when the user explicitly ran `auto-start --mode hybrid --unlimited`, `auto_flow.py` passed `max_batches=None` into `partition_nested_hybrid()`, which executed:
  ```python
  n_batches = hybrid_cfg.batches_per_wave if max_batches is None else max_batches
  ```
  That silently substituted `4` back in and threw away **31 of 35 batches (1,185 of 1,686 packs)**!
- **Even with `batches_per_wave: null` by default**, if a user sets `batches_per_wave: 4` in `local_config.json` and passes `--unlimited`, this bug would STILL silently truncate to 4 batches unless fixed.
- **Fix:** `partition_nested_hybrid(..., max_batches=None)` MUST treat `None` as **truly unlimited** (never substituting `hybrid_cfg.batches_per_wave`); callers pass `max_batches=target_batches` explicitly.

### 2.2 Second Hidden Bug: `auto_batch_packs` Silently Defeated `--unlimited`, and `--unlimited` Allowed Contradictory Flags
- **Location:** `src/mimi/ops/auto_flow.py:621-626`.
- `use_wave_unlimited` checked `and not (cfg.ops.auto_batch_packs and mode in cfg.ops.auto_batch_packs)` — so any `ops.auto_batch_packs` entry in `local_config.json` silently overrode `--unlimited`!
- Also `--unlimited` did not reject `--workers` or `--batches` as mutually exclusive.
- **Fix:** Replace the 3-way boolean maze (`use_wave_budget` / `use_wave_unlimited` / `else`) with ONE linear precedence rule (Section 3.3), and reject `--unlimited` combined with `--max-packs`, `--workers`, or `--batches`.

### 2.3 Third Hidden Bug: `zip` Mode Would Silently Re-Impose `capacity.assign()`'s 12-Pack / 24k-Char Cap
- **Location:** `src/mimi/ops/auto_flow.py:944` + `src/mimi/ops/manifest.py:824`.
- Currently, `zip` mode never builds `worker_groups`, so `manifest.freeze()` falls back to `capacity.assign(packs, PRESETS["bulk-zip"])`, which enforces `12` packs / `24,000` JP chars per worker and ignores character cohorts.
- **Fix:** In `auto_start()` for `mode == "zip"`, interleave skills via `_interleave_agent_skills(...)`, partition via `partition_bounded_workers(...)` using `cfg.ops.hybrid.web_segment`, and pass `worker_groups=worker_groups` explicitly to `manifest.freeze(...)`.

### 2.4 Misdiagnosed Publish & Collect Bottleneck — The `97×` `protocol.read()` Bug & `46.86 s` Wasted Packet Decoding
- **What Draft PR 9 assumed:** `os.fsync()` alone caused the 2-minute publish.
- **What empirical profiling proved:**
  1. **`protocol.read()` (`protocol.py:378`), `_read_child()` (`protocol.py:1228`), and `zip_bundle.read_member()` (`zip_bundle.py:114`)** call `source.read(limit + 1)` where `limit = 16 MiB` (or `64 MiB` for `ASSIGNMENT.json` / `manifest.json`). On Windows Python 3.12, `BufferedReader.read(16 MiB + 1)` triggers a `16 MiB` `VirtualAlloc`/`VirtualFree` syscall **per tiny 5 KB file** — `4.838 s` vs `0.050 s` (`97×` slower!) for 1,600 reads! Fixing to `source.read(min(before.st_size + 1, limit + 1))` (and `source.read(info.file_size + 1)` in `zip_bundle.read_member`) keeps identical growth/tamper detection (`len(raw) > limit` + `after == before` stat check) while eliminating 25+ GB of wasted kernel allocations.
  2. **`wizard.publish()` wasted `46.86 s`** calling `collector.assignments()` (`25.27 s`) and `collector.batch_assignments()` (`21.59 s`) to JSON-decode all 3,372 pack files into Python dicts that `agent_job.publish()` and `zip_bundle.publish()` immediately discard (`for source, job, _ in assignments:`)! Adding header-only `manifest.frozen_worker_header()` / `manifest.frozen_batch_header()` (which verify `ASSIGNMENT.json`, `helper.py`, `AGENTS.md`, and `rules_path` SHA-256 without JSON-decoding packets) drops this from **`46.86 s -> 1.24 s`**.
  3. **Incremental `--worker b01 --lane agent` collection wasted `~94 s` per batch!** In `collector.py:406` and `auto_flow.py:1152`, even when collecting a single finished batch `b01`, `collector.collect()` decoded ALL 142 `frozen_worker`s + ALL 35 `frozen_batch`es, and `auto_collect_apply()` re-ran `collector.assignments()` + `collector.observe()` across all 35 batches just to refresh static `worker_dashboard.html`! Scoping `collector.collect()` / `collector.observe()` to load ONLY requested workers/batches/lanes and rendering the post-collect dashboard via `health.inspect_dispatch_health(cfg)` eliminates this completely.
  4. **`protocol.decode()` double-serialized `18.97 MB` `manifest.json`** unconditionally via `encode(parsed)` just to reject escaped lone surrogates. Since strict `raw.decode("utf-8")` already rejects raw surrogates and RFC 8259 only permits surrogates via `\uXXXX` escapes, guarding with `if b"\\u" in raw: encode(parsed)` preserves 100% identical rejection semantics while cutting `manifest.load_run` from `~730 ms -> 233 ms`.

### 2.5 Misdiagnosed Health Bottleneck — `_INPUT_HASH_CACHE` Alone Still Took `2,886 ms`!
- **What Draft PR 9 assumed:** Adding `_INPUT_HASH_CACHE` in `health.py` would bring `GET /api/health` under `300–500 ms`.
- **What empirical profiling proved:**
  - `_inspect_agent_unit` across all 35 batches only took `472 ms` cold -> `415 ms` warm (`_INPUT_HASH_CACHE` alone saved only `57 ms`, leaving warm `/api/health` at **`2,886 ms`**!).
  - **67% of the latency (`2,503 ms`) was `_inspect_db_readonly`** re-scanning `35,585` `workpack_items`, recomputing `compute_binding_sha256` across `95,049` linked targets, and running 190 SQLite `IN (500)` batches on every click — even when `mimi.db`, `mimi.db-wal`, and `state.json` had zero changes!
  - Another `~730 ms` (×2 in `dashboard.render_live_html`!) was re-parsing `18.97 MB` `manifest.json`.
- **Fix:** Use **three** strictly validated in-memory caches in `health.py` (all bypassed on `deep=True` / `?deep=1`):
  1. `_INPUT_HASH_CACHE` (keyed by resolved path + `(st_size, st_mtime_ns, st_ino)` for immutable inputs; symlink/reparse/`st_nlink == 1`/size checks still run every call).
  2. `_MANIFEST_CACHE` (keyed by manifest/state stat sigs + pointer `manifest_sha256`, shared with `dashboard.render_live_html` so `manifest.json` is never parsed twice).
  3. `_DB_HEALTH_CACHE` (keyed by `mimi.db` stat + 32-byte header change-counter `[24:28]`, `mimi.db-wal` stat + 32-byte header salts `[8:16]`, `state.json` stat, `manifest_sha`, `state_status`, and `is_active` — detects every SQLite commit, checkpoint, and WAL frame-reuse reset in `< 0.2 ms`!).
  - **Measured warm `/api/health` result:** **`245 ms`** (15× faster than baseline `3,721 ms`!).

### 2.6 Exact GitHub Transport Ceiling & Outlier `b13` (`Enemies` Boss Descriptions)
1. **GitHub Board Ceiling (`github.py`):**
   - `github.Board.publish()` caps inputs at `3,000` files (`1 + workers + packs`), and `github.Board.walk()` caps total run tree at `4,000` files (`1 + workers + 2 * packs` once responses land).
   - Checking only `len(packs) > 1800` misses runs with e.g. `1,790` packs across `450` workers (`1 + 450 + 3,580 = 4,031 > 4,000`).
   - **Fix:** Check `_exceeds_github_board_limit(pack_count, worker_count)` enforcing ALL three invariants: `pack_count > GITHUB_SAFE_MAX_PACKS or (1 + worker_count + pack_count) > 3000 or (1 + worker_count + 2 * pack_count) > 4000`. Also defer the `github.Board.verify()` network call in Hybrid mode until after partitioning confirms `"github"` fits!
2. **Real-World Outlier `b13` (`Enemies` Boss Descriptions) — Informed Design Choice:**
   - `max_packet_bytes` (`2.5 MB` / `750 KB`) **never triggered once** across all 35 batches (max `965 KB` batch / `325 KB` segment) → 100% dead weight, safely `null`.
   - `agent_wave.max_jp_chars` (`120,000`) triggered on only **1 batch (`b13`, `258,035` JP chars)**. Because Agent mode uses `worker.py` (`WINDOW_ORD_MAX_JP_CHARS = 3500`, `WINDOW_MAX_WIRE_BYTES = 7500`), every turn stays small → safely `null`.
   - **Open decision for user (`web_segment.max_jp_chars`):** Inside `b13`, 3 Web segments (`w51`–`w53`) reach **`73,768` / `93,633` / `80,493` JP chars** (~10–12× the `7.6k` median) because boss descriptions are multi-paragraph prose. Unlike Agent mode, Web AI ZIP/GitHub chats do NOT have `worker.py` windowing.
     - **Default in this plan:** `web_segment.max_jp_chars: null` (strictly single-layer entry/pack sizing: `142` segments, zero hidden secondary rules).
     - **Alternative if user uses Web AI on Boss Descriptions:** `web_segment.max_jp_chars: 45000` (only splits those 3–4 giant boss segments → `~146` segments, zero impact on the other 34 batches).

---

## 3. Considered & Rejected Alternatives (Anti-Over-Engineering)

| Alternative Considered | Measured Benefit | Cost / Risk | Verdict |
| --- | --- | --- | --- |
| **Deduplicate `out/bXX/packs/` & `out/wXX/packs/` into shared `out/packs/` + `out/helper.py`** | Saves `~49 MB` disk (`155.9 MB -> ~107 MB`) and `~3–4 s` in `manifest.freeze` | Breaks standalone `load_job(out/<id>)`; requires updating `manifest.py`, `protocol.py`, `agent_job.py`, `zip_bundle.py`, `github.py`, `health.py` + backward-compat dual-path logic for pre-PR9 runs. Note: NTFS hardlinks/symlinks are **impossible** because `protocol.read()` forbids `st_nlink != 1` and `safe_path()` forbids symlinks. | **REJECTED** — `~6.5 s` freeze and `155 MB` disk are already trivial; keep `out/<id>/` self-contained and simple. |
| **Remove `target_ids` duplication between `manifest["workers"]` and `manifest["batches"]`** | Shrinks `manifest.json` from `18.97 MB -> ~10 MB` | Breaking schema change to `manifest.json` (`batches[*].packs`); touches `collector.py`, `health.py`, `dashboard.py`. With `protocol.read` + `decode` + `_MANIFEST_CACHE`, load is already `233 ms` cold / `0 ms` warm. | **REJECTED** — unnecessary schema churn. |

---

## 4. Refined Module-by-Module Implementation Plan

### 4.1 Configuration Cleanup (`config/default_config.json`, `src/mimi/config.py`)
- Set default `ops.agent_wave.workers_per_wave = null`, `ops.agent_wave.max_jp_chars = null`, `ops.agent_wave.max_packet_bytes = null`.
- Set default `ops.hybrid.batches_per_wave = null`, `ops.hybrid.web_segment.max_jp_chars = null`, `ops.hybrid.web_segment.max_packet_bytes = null`.
- Keep `soft_ordinary_entries` (`1000` / `250`), `hard_ordinary_entries` (`1200` / `320`), `max_skill_groups` (`180` / `45`), `skill_only_max_groups` (`200`), and `web_segment.max_packs` (`40`, hard ceiling `<= 495`).
- In `src/mimi/config.py`:
  - Type optional fields as `int | None = None` on `AgentWaveConfig`, `WebSegmentConfig`, and `HybridConfig`.
  - Add `_require_optional_int_setting(raw, name, *, minimum=1) -> int | None` accepting `None` or positive `int >= minimum` (rejecting `bool`, `<= 0`, floats, strings) — 100% backward compatible with any user's `local_config.json` that still sets integers.

### 4.2 Single-Layer Partitioning (`src/mimi/ops/capacity.py`)
- Update `partition_bounded_workers(...)`:
  - Change defaults: `max_jp_chars: int | None = None`, `max_packet_bytes: int | None = None`.
  - Guard char/byte checks with `max_jp_chars is not None and ...` and `max_packet_bytes is not None and ...`.
- Fix `partition_nested_hybrid(...)`:
  - `max_batches: int | None = None` ALWAYS passes `max_workers=max_batches` directly to `partition_bounded_workers(...)` (never substituting `hybrid_cfg.batches_per_wave` when `max_batches is None`!).
  - Remove `max_packs_per_batch` cross-lane cap from `auto_flow.py` (ZIP packs child segments `wXX <= 40`, never parent batches `bXX`).

### 4.3 Dispatch, Auto-Flow & CLI Overhaul (`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`, `src/mimi/ops/agent_job.py`)
1. **Remove dead/redundant constants and double-trimming:**
   - Delete `DEFAULT_AUTO_BATCH_PACKS`, `_auto_batch_limit()`, `AGENT_AUTO_SOFT_ENTRIES`, `AGENT_AUTO_HARD_ENTRIES`, `AGENT_AUTO_MIXED_MAX_SKILLS`, `AGENT_AUTO_SKILL_ONLY_MAX_SKILLS`, `AGENT_JOB_SOFT_ORDINARY_ENTRIES`, `AGENT_JOB_HARD_ORDINARY_ENTRIES`, `AGENT_JOB_MAX_SKILL_GROUPS`, `AGENT_JOB_SKILL_ONLY_MAX_GROUPS`, `AGENT_JOB_MAX_JP_CHARS`, `AGENT_JOB_MAX_PACKET_BYTES`, `_trim_packs_to_budget()`, and `_select_agent_ordinary_packs()`.
   - Remove the pre-partition `wave_max_chars` / `wave_max_bytes` double-trimming pass in `auto_start()`.
   - Parameterize `_interleave_agent_skills(..., pack_size=AGENT_SKILL_PACK_SIZE, absorb_tail=True)` so `agent`, `hybrid`, `zip`, and `github` share ONE clean skill-interleaving pipeline.
2. **Single linear cap-precedence rule in `auto_start()`:**
   - Reject mutually exclusive flags: `if unlimited and (max_packs is not None or workers is not None or batches is not None): raise ValueError(...)`.
   - Resolve caps cleanly:
     - `pack_limit`: `None` if `unlimited`, else `max_packs` if set, else `cfg.ops.auto_batch_packs[mode]` if configured (unless `--workers`/`--batches` was explicitly passed on CLI).
     - `target_workers` (`agent`): `None` if `unlimited` or `pack_limit is not None`, else `workers if workers is not None else wave_cfg.workers_per_wave`.
     - `target_batches` (`hybrid`): `None` if `unlimited` or `pack_limit is not None`, else `batches if batches is not None else hybrid_cfg.batches_per_wave`.
   - **Full backlog by default:**
     - `agent`: split all pending (or `target_workers * soft/hard` when explicitly capped), interleave skills, partition with `partition_bounded_workers(..., max_workers=target_workers)`.
     - `hybrid`: split all pending (or `target_batches * soft/hard` when explicitly capped), interleave skills, partition with `partition_nested_hybrid(..., max_batches=target_batches)`.
     - `zip`: split all pending (using `zip_preset`, or capped if `pack_limit` set), interleave skills, partition with `partition_bounded_workers(..., max_workers=None, soft=ws.soft, hard=ws.hard, max_skill_groups=ws.max_skill_groups, skill_only_max_groups=ws.max_skill_groups, max_jp_chars=ws.max_jp_chars, max_packet_bytes=ws.max_packet_bytes, max_packs=ws.max_packs)`, and pass `worker_groups` explicitly to `manifest.freeze(...)`!
     - `github`: split pending (or capped if `pack_limit` set), interleave skills, partition with `web_segment` sizing; if total exceeds `_exceeds_github_board_limit(packs, workers)`, trim cleanly at the largest prefix that fits within GitHub's `1,800`-pack / `3,000`-publish / `4,000`-walk ceiling and append a clear warning (never silently truncating to 5 packs!).
3. **Decouple GitHub limit in Hybrid mode (`_exceeds_github_board_limit`):**
   - Defer `github.Board(...).verify(board)` in Hybrid until after partitioning confirms `"github"` fits!
   - If `"github"` in `active_lanes` and `_exceeds_github_board_limit(len(selected_packs), len(all_segments))`:
     - If `hybrid_cfg.require_github_board` is `True` or `active_lanes == ["github"]`: raise actionable `ValueError` advising `--batches N` or removing `github` from `--lanes`.
     - Otherwise: remove `"github"` from `active_lanes`, set `board = None`, emit a clear warning, and publish 100% of Agent batches + ZIP segments!
4. **Clean batch-range terminal summary (`run_launcher` & `agent_job.format_handoff`):**
   - Display concise range summary (`b01..b35 (35 batches, 142 segments under <jobs_dir>)`) instead of slicing `job_dirs[:4]` without context.

### 4.4 Fast Publish, Fast I/O & Fast Scoped Collect (`protocol.py`, `manifest.py`, `wizard.py`, `agent_job.py`, `zip_bundle.py`, `collector.py`, `auto_flow.py`)
1. **`src/mimi/ops/protocol.py` (strictly zero `mimi.*` imports preserved!):**
   - Fix `read()` and `_read_child()` over-allocation: change `source.read(limit + 1)` → `source.read(min(before.st_size + 1, limit + 1))`.
   - Optimize `decode()`: guard surrogate re-encode with `if b"\\u" in raw: encode(parsed)` (100% identical rejection semantics).
   - Add `sync: bool = True` keyword parameter to `atomic(path, raw, *, sync=True)`. Only call `os.fsync(output.fileno())` when `sync` is `True`.
2. **`src/mimi/ops/zip_bundle.py`:**
   - Fix `read_member()` over-allocation: `source.read(info.file_size + 1)` (since `info.file_size <= ceiling` is already verified).
   - Use `atomic(path, raw, sync=False)` for generated `worker_XX.zip` archives (written before `state.json` `sync=True` commit barrier).
3. **`src/mimi/ops/manifest.py` & `src/mimi/ops/agent_job.py`:**
   - Use `atomic(..., sync=False)` ONLY for immutable bulk payload files written before commit-barrier files (`out/<id>/packs/*.workpack.json`, `out/<id>/helper.py`, `out/<id>/<rules>`, `out/<id>/AGENTS.md`, `assignments/*.assignment.json`, `<jobs>/<id>/packs/*.workpack.json`, `<jobs>/<id>/worker.py`, `<jobs>/<id>/PROMPT.txt`, `<jobs>/<id>/AGENTS.md`).
   - Keep `sync=True` on ALL control/barrier files (`manifest.json`, `state.json`, `.mimi.db.ops.json`, `ASSIGNMENT.json`, `worker_dashboard.html`, `.collected_packs.json`, checkpoints, events).
   - Add `frozen_worker_header(directory, worker)` and `frozen_batch_header(directory, batch)` in `manifest.py` (verifying `ASSIGNMENT.json`, `helper.py`, `AGENTS.md`, and `rules_path` SHA-256 without JSON-decoding every pack file).
4. **`src/mimi/ops/wizard.py` & `src/mimi/ops/collector.py` & `src/mimi/ops/auto_flow.py`:**
   - In `wizard.publish()`: pass header-only assignments to `agent_job.publish()` and `zip_bundle.publish()` (and `github.Board.publish()` also only reads raw bytes from `out/<id>/` via `public_inputs()`!).
   - In `collector.collect()` / `collector.observe()`:
     - Resolve `target_segs, target_batches` BEFORE loading frozen assignments!
     - Only call `frozen_batch()` for batches in `target_batches` (if `"agent"` in `active_lanes`), and only call `frozen_worker()` for workers in `target_segs` when `"zip"` or `"github"` is in `active_lanes` (skip loading `workers` completely for `--lane agent`!).
   - In `auto_collect_apply()` (`auto_flow.py:1150`): after a scoped collect (`worker_id is not None or lane is not None`), render `worker_dashboard.html` using `health.inspect_dispatch_health(cfg, check_github=False)` instead of re-running `collector.assignments()` + `collector.observe()` across all 35 batches!

### 4.5 Sub-300 ms Live Health & Ergonomic 35+ Batch Dashboard (`health.py`, `dashboard.py`)
1. **`src/mimi/ops/health.py`:**
   - Add three thread-safe, bounded, stat-invalidated in-memory caches (all bypassed when `deep=True`):
     - `_INPUT_HASH_CACHE`: keyed by `(resolved_path, (st_size, st_mtime_ns, st_ino))` for immutable inputs in `out/<id>/` and `jobs/<id>/` (symlink/reparse/`st_nlink == 1`/size checks still execute on every call!).
     - `_MANIFEST_CACHE`: keyed by `(manifest_path, manifest_sig, state_path, state_sig, pointer_sha)` so `manifest.json` isn't re-parsed on every poll or twice during `render_live_html`.
     - `_DB_HEALTH_CACHE`: keyed by `(db_stat, db_header_change_counter, wal_stat, wal_header_salts, skill_stat, manifest_sha, state_status, is_active)` — catches every SQLite commit, checkpoint, and WAL reset in `< 0.2 ms`.
   - Add `deep: bool = False` parameter to `inspect_dispatch_health(cfg, *, check_github=False, deep=False)` and parse `?deep=1` in `/api/health`.
   - Expose `_inspect_dispatch_health_with_context(...)` (or attach internal context) so `dashboard.render_live_html()` reuses the loaded `(directory, run, state, receipts)` without a duplicate `manifest.load_run()` or duplicate SQLite query.
2. **`src/mimi/ops/dashboard.py`:**
   - Collapse `Nested Web AI Segments` `<details>` by default (`segWrap.open = false`) when `view.batches.length > 6`, and add an `Expand All` / `Collapse All` toggle button next to the filters when `view.mode === "hybrid" && view.batches.length > 6`.
   - Add a lightweight search input (`#search-filter`) next to the filter pills, combined with `activeFilter`, matching batch ID, child segment IDs, scope label, and pack IDs/categories.
   - Fix PR 7B live-patch quirk: always render prompt controls when prompts exist (for Hybrid batches, Hybrid segments, and flat workers), store them in `ref.promptNodes`, initialize `.hidden` when `health === "collected"`, and toggle `.hidden` inside `applyHealth()` on every health refresh (zero `F5` required).
   - Support `Shift+Click` on `Check Batch Health` to trigger `?deep=1` (full cold SHA-256 + DB re-scan on demand, zero toolbar clutter).

### 4.6 Documentation & Legacy Test Sync
- Update `docs/USAGE_GUIDE.md`, `docs/README.md`, and `docs/ledger/SYSTEM_LEDGER.md` to reflect full-backlog defaults (`workers_per_wave: null`, `batches_per_wave: null`), opt-in wave slicing (`--batches`, `--workers`, `--max-packs`), and GitHub 1,800-pack / 4,000-file auto-skip in Hybrid.
- Update the 2 obsolete legacy unit tests calling removed dead helpers:
  - `tests/test_pr6a_worker_protocol.py:178-179` (`_trim_packs_to_budget` → test `capacity.partition_bounded_workers(..., max_jp_chars=3)`).
  - `tests/test_worker_protocol_v2.py:457-495` (`_select_agent_ordinary_packs` → test `capacity.partition_bounded_workers(..., soft_ordinary_entries=250, hard_ordinary_entries=300)`).

---

## 5. Verification Plan

1. **New Regression Suite (`tests/test_pr9_full_backlog_dispatch.py`):**
   - Config defaults (`workers_per_wave is None`, `batches_per_wave is None`, `max_jp_chars is None`, `max_packet_bytes is None`) + backward compatibility with integer overrides + validation of invalid types (`bool`, `0`, `-1`).
   - `partition_nested_hybrid(..., max_batches=None)` truly returns all batches even when `hybrid_cfg.batches_per_wave` is set to an integer (regression test for the broken `--unlimited` bug!).
   - Full-backlog default in `agent`, `zip`, and `hybrid` (verifies zero silent truncation to 4/5/12 packs/batches; verifies `--batches 2`, `--workers 2`, `--max-packs 3` cap cleanly; verifies `--unlimited` overrides `local_config.json` `batches_per_wave` / `workers_per_wave` / `auto_batch_packs`; verifies mutual exclusion of `--unlimited` with `--max-packs`/`--workers`/`--batches`).
   - GitHub limit decoupling: Hybrid auto-skips ONLY `github` lane when pack/file counts exceed `1,800` packs / `3,000` publish / `4,000` walk (`require_github_board=False`), fails closed when `require_github_board=True` or `lanes=["github"]`; standalone `github` mode packs cleanly up to the exact board ceiling with a warning.
   - `protocol.read()` / `protocol.decode()` / `protocol.atomic(..., sync=False)` behavior: lone-surrogate rejection preserved, growth/tamper detection preserved, zero `mimi.*` imports in `protocol.py`.
   - Scoped incremental `collector.collect(..., worker_ids=["b01"], lanes=["agent"])` loads only `b01` (verified via monkeypatch/spy on `frozen_batch`/`frozen_worker`) and preserves full-wave receipts & dashboard rendering.
   - `health.py` 3-tier stat-keyed caches (`_INPUT_HASH_CACHE`, `_MANIFEST_CACHE`, `_DB_HEALTH_CACHE`): warm speedup, immediate invalidation on file tamper or SQLite write/checkpoint, and `deep=True` / `?deep=1` full cold bypass.
   - `dashboard.py`: collapsed nested segments when `> 6` batches, search input + filter pill composition, Expand/Collapse All toggle, and `applyHealth()` toggling `promptNodes` visibility live on transition to/from `collected`.
2. **Quality & Safety Gates:**
   - Scoped `ruff check` (0 findings).
   - Full Windows Python 3.12 `pytest -q` (100% PASS).
   - Disposable full-backlog live-copy smoke (`auto-start --mode hybrid`, `GET /api/health` cold + warm `< 500 ms`, `worker.py batch`, and SHA-256 proof that live `data/mimi.db`, `state.json`, `master_cdb_derived.db`, and `PriconneRe-TL` are untouched).
