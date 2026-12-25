# Leave-it-to-Mimi — PR 9 Implementation Plan (Unbounded Single-Agent Mode, Full-Backlog Parallel Hybrid/ZIP, Empirical Token Math, Fast Publish/Collect & Scalable Dashboard)

**Date:** 2026-12-26  
**Authors:** Lead Project AI (initial draft `@524aba77`) + Smart Agent `/plan` Empirical Audit & Redesign  
**Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `35655eefda7f706348ffa67d0ec37c3a2f882508` (post PR 8A + 8B + 8C)  
**Target Branch (once approved):** `feat/full-backlog-dispatch-p9`

---

## 1. Clear Mode Separation (Eliminating `agent` vs. `hybrid` Redundancy)

Previously, `agent` and `hybrid` overlapped heavily because both enforced wave/batch caps and both truncated waiting batches out of the dashboard. PR 9 gives all four modes **distinct, non-redundant roles** while guaranteeing that **the HTML dashboard ALWAYS displays 100% of remaining work (completed, running, error/attention, and waiting)** with zero hidden queue truncation:

| Mode | Intended Workflow | Partitioning & Defaults | HTML Dashboard Coverage |
| --- | --- | --- | --- |
| **`agent`** | **1 autonomous Agent runs the entire backlog start-to-finish** (no artificial splitting, no restarting from 0) | **Completely unbounded by default:** `1` single job folder `w01` covering **100% of remaining pending work** (ordinary + interleaved skills). `worker.py` handles lazy 7.5 KB turn windows, atomic per-entry checkpoints, and seamless compaction resume. Mid-run Option 2 (`Collect & Apply`) collects completed packs and applies to `0_MasterDB/` **without closing `w01`** until `all_done` or `--finalize-partial`. Opt-in `--workers N` splits 100% of selected packs across `N` balanced workers; opt-in `--max-packs N` filters pack count. | Displays `w01` covering 100% of backlog + opens live dashboard & copies `w01` prompt to clipboard. |
| **`hybrid`** | **Parallel multi-Agent (`b01..bM`) + optional Web AI assist (`w01..wN` ZIP / GitHub)** | **100% of remaining pending work** partitioned into parallel Agent batches (`b01..bM`) and nested Web segments (`w01..wN`). **Zero wave truncation (`batches_per_wave: null` by default).** Sizing rules control *chunk size only*, NEVER *how many batches appear in the dashboard*. | **ALWAYS displays ALL batches `b01..bM`** (completed, running, attention/error, and waiting) in one searchable, filterable HTML dashboard. |
| **`zip`** | **Pure Web AI Upload/Download (parallel Web chats)** | **100% of remaining pending work** partitioned into Web-sized ZIPs (`w01..wN`, using `web_segment` sizing, `<= 40` packs / `MAX_MEMBERS=500` / `MAX_TOTAL=64 MiB`). Zero 12-pack cap. | **ALWAYS displays ALL `w01..wN` ZIP cards** (completed, error, waiting) in one dashboard. |
| **`github`** | **Pure GitHub Private Board PRs** | Remaining backlog partitioned into Web-sized PRs up to GitHub's hard board API ceiling (`<= 1,800` packs, `<= 3,000` publish files, `<= 4,000` walk files), trimming with an explicit warning ONLY when the backlog exceeds GitHub's API ceiling (never silently truncating to 5 packs). | Displays all published PR workers up to GitHub's board limit. |

---

## 2. Empirical Token Math & Live Workspace Benchmarks (Read-Only)

Measured on a disposable temp copy of `D:\Leave-it-to-Mimi\data\mimi.db` (`247.3 MB`) and `data\skill_effects\state.json` (`8.3 MB`) — live source files verified SHA-256 unchanged (`mimi.db`: `fdde3645…`, `state.json`: `e17cbf92…`).

### 2.1 Live Pending Backlog Shape

| Metric | Live Value | Notes |
| --- | ---: | --- |
| Ordinary pending rows (raw) | `102,269` | Across 36 categories (`85,010` done, `310` drafts, `18` manual-review deferred) |
| Ordinary deduplicated representatives | `35,585` | `95,049` linked targets; `4,959` derivative rows cleanly deferred |
| Pending `skill_effects` groups | `760` | (`761` pending minus `1` held; `624` done) |
| Full-backlog workpacks (`standard` 50/4500) | **`1,686`** | `1,610` ordinary (`12.94 MB`) + `76` skill_effects (`1.46 MB`) = **`14.40 MB`**, `0` pack ID collisions |
| Single unbounded `agent` (`w01` = 100% backlog) | **`1` job (`w01`)** | `w01/ASSIGNMENT.json` = `3.14 MB`, `manifest.json` = `9.45 MB` (limit `64 MB`), `worker.py batch` = **`754 ms`** (`7,134 B`), `_results_dir_fingerprint(20k files)` = **`50 ms`** |

### 2.2 Exact Post-PR6/7/8 Agent Token Calculation (Empirical Wire Output, Zero Paranoia)

Mimi's current Agent workflow (`worker.py` Protocol v2.1 + `@batch/@1/@end` block format + `[[1]]` wire aliases + Skill Clauses v2 + silent-between-batches rule) is **far leaner** than the old pre-PR6 JSON workflow that produced the legacy `1,000` ord / `180` skill / `120k` JP chars / `2.5 MB` limits.

**Measured actual `worker.py` turn windows sampled across the live backlog (`n=125` ordinary, `n=20` skills):**
- **Ordinary turn:** mean **`31.5` entries/turn**, **`5,839` wire bytes/turn** (`1,277` JP chars/turn, max `7,496 B <= 7,500 B`).
  - Wire input: `1,277` JP chars (~1,050–1,200 tok) + ~2,000 ASCII JSONL metadata (~550 tok) ≈ **`~1,700` tok**.
  - `_out.txt` English block output: ~2,200–2,800 ASCII chars ≈ **`~700` tok**.
  - Tool call + `["ok",...]` wrapper (silent between turns) ≈ **`~350` tok**.
  - **Exact conversation context growth:** **`~2,750` tok/turn** → **`~87` tokens per ordinary entry**.
- **Skill turn:** mean **`10.9` skill groups/turn**, **`4,526` wire bytes/turn** (`772` JP chars/turn).
  - Wire input (~1,400 tok) + clause block output (~400 tok) + wrapper (~200 tok) ≈ **`~2,000` tok/turn** → **`~183` tokens per skill group**.

**Resulting Hybrid Parent Batch Sizing Sensitivity (Full Backlog, 100% Visible in HTML):**

| Hybrid Parent Batch Size (`soft/hard` ord, `max_skill_groups`) | Turns / Batch | Context Growth (Ord-only / Mixed) | Fits `200k` Window (0 compact) | Fits `400k` Window (0 compact) | Live Backlog Batches / Segments |
| --- | ---: | --- | :---: | :---: | ---: |
| Legacy `1,000 / 1,200` ord, `180` sk | `32–48` | `~87k` / `~120k` tok (under-utilized!) | ~44–60% full | ~22–30% full | `35` batches / `142` segs |
| `1,500 / 1,800` ord, `250` sk | `48–71` | `~130k` / `~175k` tok | ~65–88% full | ~33–44% full | `24` batches / `143` segs |
| **Recommended: `2,000 / 2,400` ord, `300` sk** | **`63–91`** | **`~174k` / `~229k` tok** | **Ord fits 0 compact; Mixed <= 1** | **~44–57% full!** | **`18` batches / `140–144` segs** |
| `3,000 / 3,600` ord, `400` sk | `95–132` | `~261k` / `~335k` tok | 1–2 compactions | ~65–84% full | `12` batches / `140` segs |
| Unbounded `agent` (`w01` = 100%) | `~1,200` | Auto-compacts cleanly via `worker.py` | Unlimited via auto-compact | Unlimited via auto-compact | **`1` job `w01`** |

**Why `2,000 / 2,400` ord + `300` skill groups (`320` skill-only) is the sweet spot for Hybrid:**
- Legacy `1,000` ordinary entries only used `~87k` tokens — less than half a `200k` window and under a quarter of a `400k` Codex/Gemini window, artificially inflating the dashboard from `18` to `35` batches.
- `2,000 / 2,400` halves the number of Agent sessions to launch (`35 → 18`) while still giving `18` parallel batch slots (`b01..b18`) for running multiple Agents concurrently AND `~140–144` nested Web segments (`~7–8` per batch) for Web AI helpers.
- `max_packet_bytes` (`2.5 MB` / `750 KB`) **never triggered once** across the entire backlog (max `965 KB` batch / `325 KB` segment) → 100% dead weight, set to `null`.
- `agent_wave.max_jp_chars` (`120k`) is redundant because `worker.py` already windows turns to `3,500` JP chars / `7,500 B` → set to `null`.

**Exact Token Math for Nested Web AI Segments (`ops.hybrid.web_segment`, no `worker.py` windowing):**
- Median segment (`258` ord entries, `7,697` JP chars, `88 KB` packets): `~18k–22k` input tok + `~6k–8k` output tok → fits easily in 1–2 Web AI responses.
- `p95` segment (`15,514` JP chars): `~25k` input + `~12k` output → fits cleanly.
- **Single empirical outlier (`Enemies` boss descriptions):** Without `web_segment.max_jp_chars`, 3 segments reach `73.8k` / **`93.6k`** / `80.5k` JP chars (`~110k` input + `~65k` output tok, exceeding single-turn Web AI output limits by 4–8×).
- **Recommended `web_segment.max_jp_chars: 60000` (with `max_packet_bytes: null`):**
  - Empirically tested on the live DB: leaves **97%+ of the backlog 100% untouched** and adds only **`+2` segments** across the entire 102k-row DB (`142 → 144` segments, max `59,997` JP chars / `210 KB`), strictly preventing Web AI output truncation on multi-paragraph boss descriptions **without hiding or truncating any batch in HTML**.

### 2.3 Before vs. After Performance Benchmarks (Full 1,686-Pack Backlog)

| Operation | Baseline (`main` @ `35655eef`) | Draft PR 9 (`sync=False` + input hash cache only) | Refined PR 9 (`read()` fix + `sync=False` + header-only publish + 4 stat caches) | Speedup |
| --- | ---: | ---: | ---: | ---: |
| `split_workpacks` (full backlog) | `6.40 s` | `6.40 s` | `6.4–9.9 s` | — |
| `verify_generation` (1,610 packs) | `28.02 s` | `28.02 s` | `~24 s` | `~1.2×` |
| `manifest.freeze` (Hybrid / Agent `w01`) | `~18.4 s` (`sync=True`) | `7.09 s` | **`6.51 s` (Hybrid) / `4.09 s` (Agent `w01`)** | **`2.8–4.5×`** |
| `collector.batch_assignments` (in publish) | `21.59 s` | `21.59 s` | **`0.28 s`** (header-only) | **`77×`** |
| `collector.assignments` (in publish) | `25.27 s` | `25.27 s` | **`0.96 s`** (header-only) | **`26×`** |
| **Total Hybrid Publish (freeze + pub + render)** | **`~122.6 s`** | `72.89 s` | **`~30.5 s`** | **`4.0×`** |
| **Incremental `--worker b01 --lane agent` load** | **`~93.7 s`** (loads ALL segs + batches twice!) | `~93.7 s` (missed in draft!) | **`~65 ms` batch load + `< 250 ms` health** | **`> 100×`** |
| `manifest.load_run` (`18.97 MB`, cold) | `~730 ms` | `~730 ms` | **`233 ms`** (warm: `0 ms`) | **`3.1×`** |
| `GET /api/health` (cold / warm) | `3,721 ms` / `3,721 ms` | `3,721 ms` / **`2,886 ms`** (missed `<500 ms`!) | `2,639 ms` / **`245 ms`** | **`15.2×` warm** |
| `1,600× protocol.read()` micro-bench | `4,838 ms` | `4,838 ms` | **`50 ms`** | **`97×`** |

---

## 3. Critical Bugs Found in Existing Code (Must Fix in PR 9)

1. **`partition_nested_hybrid()` silently broke `--unlimited` (`capacity.py:165`):**
   - `n_batches = hybrid_cfg.batches_per_wave if max_batches is None else max_batches` silently replaced `max_batches=None` (passed by `--unlimited`) with `4`, discarding 31 of 35 batches!
   - **Fix:** `max_batches=None` ALWAYS means unlimited (never substituting `hybrid_cfg.batches_per_wave`).
2. **`ops.auto_batch_packs` silently defeated `--unlimited` (`auto_flow.py:621-626`), and `--unlimited` allowed contradictory `--workers`/`--batches` flags:**
   - **Fix:** Single linear cap-precedence rule; `--unlimited` explicitly overrides all config caps and rejects `--max-packs`/`--workers`/`--batches`.
3. **Single-worker `agent` mode prematurely closed the entire dispatch on mid-run Collect (`auto_flow.py:1125-1157`):**
   - `want_partial = finalize_partial or (is_agent and not multi_worker)` caused Option 2 (`Collect & Apply`) on a single-worker `w01` Agent job to mark the run `CLOSED` after collecting partial progress — killing the autonomous Agent's active job!
   - **Fix:** `want_partial = finalize_partial` and `tolerate_live_writes = not finalize_partial` for ALL modes! Mid-run Option 2 collects all completed packs and exports to `0_MasterDB/` while keeping `w01` `PARTIAL` (OPEN) until `all_done` (`len(receipts) == total_packs`) or explicit `--finalize-partial` / Option 1 → `X` Close.
4. **`zip` mode would silently re-impose `capacity.assign()`'s 12-pack / 24k-char cap (`auto_flow.py:944`):**
   - **Fix:** Partition `zip` mode explicitly with `partition_bounded_workers(..., web_segment)` + `_interleave_agent_skills(...)` and pass `worker_groups` to `manifest.freeze(...)`.
5. **`protocol.read()` / `_read_child()` / `zip_bundle.read_member()` `97×` over-allocation bug (`protocol.py:378, 1228`, `zip_bundle.py:114`):**
   - Calling `source.read(limit + 1)` with `limit = 16–64 MiB` triggers per-file `VirtualAlloc`/`VirtualFree` on Windows (`4.838 s → 0.050 s` for 1,600 reads when changed to `min(before.st_size + 1, limit + 1)` / `info.file_size + 1`).
6. **`wizard.publish()` (`46.86 s`) & scoped `collector.collect()` (`~94 s`) wasted full-run packet decoding:**
   - `wizard.publish()` decoded 3,372 pack JSONs into `_`; `collector.collect(..., worker_ids=["b01"], lanes=["agent"])` decoded ALL 142 segments + ALL 35 batches twice!
7. **Health check bottleneck was `_inspect_db_readonly` (`2,503 ms`) + `manifest.load_run` (`~730 ms × 2`), NOT file hashing (`57 ms` saved):**
   - Plus for unbounded `agent` `w01` with 20,000+ checkpoints in `results/`, `_inspect_agent_unit` would re-parse all 20,000 checkpoints on every health click without a stat-keyed `_CHECKPOINT_CACHE`.
8. **GitHub board limit check missed the `4,000`-file `walk()` ceiling (`1 + workers + 2*packs <= 4000`) & ran network `verify()` too early:**
   - **Fix:** Check exact `_exceeds_github_board_limit(packs, workers)` (`<= 1800` packs, `1 + w + p <= 3000`, `1 + w + 2*p <= 4000`) and defer `github.Board.verify()` in Hybrid until after partitioning confirms `"github"` fits.

---

## 4. Considered & Rejected Alternatives (Anti-Over-Engineering)

| Alternative Considered | Measured Benefit | Cost / Risk | Verdict |
| --- | --- | --- | --- |
| **Deduplicate `out/bXX/packs/` & `out/wXX/packs/` into shared `out/packs/` + `out/helper.py`** | Saves `~49 MB` disk and `~3–4 s` on `manifest.freeze` | Breaks standalone `load_job(out/<id>)`; touches 6 modules + pre-PR9 backward compat. Hardlinks/symlinks forbidden (`st_nlink != 1` & `safe_path()`). | **REJECTED** — `~6.5 s` freeze and `~155 MB` disk are trivial; keep `out/<id>/` self-contained. |
| **Deduplicate `target_ids` between `manifest["workers"]` and `manifest["batches"]`** | Shrinks `manifest.json` from `18.97 MB → ~10 MB` | Breaking `manifest.json` schema change across `collector`/`health`/`dashboard`; `manifest.load_run` is already `233 ms` cold / `0 ms` warm. | **REJECTED** — unnecessary schema churn. |

---

## 5. Module-by-Module Implementation Plan

### 5.1 Configuration (`config/default_config.json`, `src/mimi/config.py`)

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
    "soft_ordinary_entries": 2000,
    "hard_ordinary_entries": 2400,
    "max_skill_groups": 300,
    "skill_only_max_groups": 320,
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
      "max_jp_chars": 60000,
      "max_packet_bytes": null,
      "max_packs": 40
    },
    "require_github_board": false,
    "auto_open_dashboard": true
  }
}
```

- **`src/mimi/config.py`:** Type `workers_per_wave`, `batches_per_wave`, `max_jp_chars`, `max_packet_bytes` as `int | None`; add `_require_optional_int_setting(raw, name, *, minimum=1)` keeping 100% backward compatibility with integer overrides in `local_config.json`.

### 5.2 Partitioning (`src/mimi/ops/capacity.py`)
- Update `partition_bounded_workers(...)` to accept `max_jp_chars: int | None = None` and `max_packet_bytes: int | None = None` (skipping char/byte checks when `None`).
- Fix `partition_nested_hybrid(...)`: `max_batches: int | None = None` ALWAYS passes `max_workers=max_batches` directly (never falling back to `hybrid_cfg.batches_per_wave`).
- Add `partition_even_workers(packs, worker_count)` helper for opt-in `agent --workers N` so explicitly requesting `--workers 3` splits **100% of selected packs** evenly across 3 character-cohort-cohesive workers (`w01..w03`) without truncating the queue!

### 5.3 Dispatch, Auto-Flow & CLI (`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`, `src/mimi/ops/agent_job.py`)
1. **Delete dead constants/helpers:** Remove `DEFAULT_AUTO_BATCH_PACKS`, `_auto_batch_limit`, `AGENT_AUTO_*`, `AGENT_JOB_*`, `_trim_packs_to_budget`, `_select_agent_ordinary_packs`, and the pre-partition `wave_max_chars`/`wave_max_bytes` double-trimming pass.
2. **Parameterize `_interleave_agent_skills(..., pack_size=AGENT_SKILL_PACK_SIZE, absorb_tail=True)`** and share it across `agent`, `hybrid`, `zip`, and `github`.
3. **Clean mode dispatch in `auto_start()`:**
   - Reject `--unlimited` combined with `--max-packs`, `--workers`, or `--batches`.
   - **`agent` mode (default: 100% unbounded single job `w01`):**
     - Split all pending ordinary (unless `--max-packs` or `auto_batch_packs["agent"]` caps pack count), interleave all pending skills.
     - Default (`workers is None` and `wave_cfg.workers_per_wave is None`, or `--unlimited`): `worker_groups = [selected_packs]` → **1 single job `w01` covering 100% of remaining work**!
     - Opt-in `--workers N` (or explicit `workers_per_wave: N` in `local_config.json` without `--unlimited`): split 100% of selected packs across up to `N` cohort-cohesive workers via `partition_even_workers(selected_packs, N)`.
     - Always open the live dashboard when `open_browser=True` (in addition to copying `w01` prompt to clipboard when single-worker).
   - **`hybrid` mode (default: 100% backlog across `b01..bM` & `w01..wN`):**
     - Default (`batches is None` and `hybrid_cfg.batches_per_wave is None`, or `--unlimited`): split all pending ordinary + all pending skills, interleave, and partition with `partition_nested_hybrid(selected_packs, agent_cfg=wave_cfg, hybrid_cfg=hybrid_cfg, max_batches=None)` — **NEVER passing `max_packs_per_batch=495`**.
     - Opt-in `--batches N` (or explicit `batches_per_wave: N`): cap cleanly to `N` parent batches.
     - **GitHub decoupling:** Defer `github.Board(...).verify()` until after partitioning. Check `_exceeds_github_board_limit(len(selected_packs), len(all_segments))`. If exceeded:
       - If `hybrid_cfg.require_github_board` or `active_lanes == ["github"]`: fail closed with actionable `ValueError`.
       - Else: auto-disable ONLY `"github"` for this run with a clear warning, set `board = None`, and publish 100% of Agent batches + ZIP segments.
   - **`zip` mode (default: 100% backlog across `w01..wN`):**
     - Split all pending (with `zip_preset`, or capped if `pack_limit` set), interleave skills, partition with `partition_bounded_workers(..., web_segment)` (`max_workers=None`), and pass `worker_groups=worker_groups` explicitly to `manifest.freeze(...)`.
   - **`github` mode:**
     - Split pending (or capped if `pack_limit` set), interleave skills, partition with `web_segment` sizing; if exceeding `_exceeds_github_board_limit`, trim cleanly at the largest fitting worker prefix with a clear warning (never silently truncating to 5 packs).
4. **Non-destructive mid-run `auto_collect_apply()`:**
   - Set `want_partial = finalize_partial` and `tolerate_live_writes = (worker_id is None and not finalize_partial)` for ALL modes (including single-worker unbounded `agent` `w01`!), so Option 2 collects completed packs & applies to `0_MasterDB/` while keeping `w01` `PARTIAL` (OPEN) until `all_done` or `--finalize-partial`.
   - After a scoped collect (`worker_id` or `lane`), refresh static `worker_dashboard.html` using `health.inspect_dispatch_health(cfg)` instead of re-running `collector.assignments()` + `collector.observe()` over all batches.
5. **Launcher & Handoff UX:** Print clear range summaries (`b01..b18 (18 Agent batches, 144 Web segments)` / `w01 (1,686 packs, 36,345 items)`).

### 5.4 Fast I/O, Publish, Worker Scan & Scoped Collect (`protocol.py`, `manifest.py`, `wizard.py`, `agent_job.py`, `zip_bundle.py`, `collector.py`)
1. **`src/mimi/ops/protocol.py` (strictly zero `mimi.*` imports preserved!):**
   - Fix `read()` & `_read_child()` over-allocation: `source.read(min(before.st_size + 1, limit + 1))`.
   - Optimize `decode()`: guard surrogate re-encode with `if b"\\u" in raw: encode(parsed)`.
   - Add `sync: bool = True` to `atomic(path, raw, *, sync=True)`.
   - Eliminate duplicate `checkpoint_name_for()` hashing loop in `_scan_agent_index()` (compute once per entry, cutting `w01` scan from `346 ms → ~175 ms`!).
2. **`src/mimi/ops/zip_bundle.py`:** Fix `read_member()` (`source.read(info.file_size + 1)`) and use `atomic(path, raw, sync=False)` for generated `worker_XX.zip`.
3. **`src/mimi/ops/manifest.py` & `src/mimi/ops/agent_job.py`:**
   - Use `atomic(..., sync=False)` ONLY for immutable bulk payload files written before `sync=True` commit barriers (`manifest.json`, `state.json`, `.mimi.db.ops.json`, `ASSIGNMENT.json`, `worker_dashboard.html`, `.collected_packs.json`, checkpoints, events).
   - Add `manifest.frozen_worker_header()` / `manifest.frozen_batch_header()` (verifying header + rules SHA-256 without JSON-decoding pack files).
4. **`src/mimi/ops/wizard.py` & `src/mimi/ops/collector.py`:**
   - `wizard.publish()` uses header-only assignments for `agent_job.publish()`, `zip_bundle.publish()`, and `github.Board.publish()`.
   - `collector.collect()` / `collector.observe()` resolve `target_segs`/`target_batches` FIRST and ONLY call `frozen_batch()` / `frozen_worker()` for the targeted batches/segments/active lanes!

### 5.5 Fast Live Health & Scalable Full-Queue Dashboard (`health.py`, `dashboard.py`)
1. **`src/mimi/ops/health.py`:**
   - Add four bounded, thread-safe, strictly stat-invalidated in-memory caches (all bypassed on `deep=True` / `?deep=1`):
     - `_INPUT_HASH_CACHE` (immutable `out/<id>/*` & `jobs/<id>/*` inputs; symlink/reparse/`st_nlink == 1`/size checks still run every call).
     - `_CHECKPOINT_CACHE` (validated `results/*.json` checkpoints keyed by `(path, (st_size, st_mtime_ns, st_ino), assignment_id)` — keeps health `< 250 ms` warm even for single unbounded `w01` with 20,000+ checkpoints!).
     - `_MANIFEST_CACHE` (keyed by manifest/state stat sigs + pointer `manifest_sha256`, shared with `dashboard.render_live_html`).
     - `_DB_HEALTH_CACHE` (keyed by DB stat + SQLite header change-counter `[24:28]` + WAL stat + WAL salts `[8:16]` + skill state stat + `manifest_sha` + `state_status` + `is_active`).
   - Support `?deep=1` on `/api/health` and `deep: bool = False` on `inspect_dispatch_health()`.
   - Share loaded `(directory, run, state, receipts)` context with `dashboard.render_live_html()` to eliminate duplicate manifest/SQLite reads.
2. **`src/mimi/ops/dashboard.py`:**
   - Always render ALL batches/workers (completed, running, attention/error, waiting) — never hiding waiting items.
   - Collapse `Nested Web AI Segments` `<details>` by default when `view.batches.length > 6`, with an `Expand All` / `Collapse All` button.
   - Add `#search-filter` input next to filter pills (`All`, `Remaining`, `Running`, `Attention / Error`, `Collected`), composed with `activeFilter`, matching batch ID, segment IDs, scope label, and pack IDs/categories.
   - Fix PR 7B live-patch quirk: track `ref.promptNodes` on batches, segments, and flat workers so `applyHealth()` hides/shows prompt bars and prompt `<details>` live when transitioning to/from `collected` (no `F5`).
   - Support `Shift+Click` on `Check Batch Health` for `?deep=1` cold re-hash.

### 5.6 Docs & Legacy Test Sync
- Update `docs/USAGE_GUIDE.md`, `docs/README.md`, and `docs/ledger/SYSTEM_LEDGER.md` to document unbounded single-agent `agent` mode (`w01`), full-backlog parallel `hybrid` (`2000/2400` batches, `60k`-JP Web segments, `batches_per_wave: null`), full-backlog `zip`, non-destructive mid-run `Collect & Apply`, and GitHub auto-skip.
- Update legacy helper tests in `tests/test_pr6a_worker_protocol.py:178-179` and `tests/test_worker_protocol_v2.py:457-495` to test `capacity.partition_bounded_workers`.

---

## 6. Verification Plan

1. **New Regression Suite (`tests/test_pr9_full_backlog_dispatch.py`):**
   - Config defaults (`workers_per_wave is None`, `batches_per_wave is None`, `soft=2000/hard=2400`, `max_skill_groups=300`, `web_segment.max_jp_chars=60000`, `max_packet_bytes=None`) + backward compat with integer overrides.
   - `partition_nested_hybrid(..., max_batches=None)` returns all batches even when `hybrid_cfg.batches_per_wave` is an integer.
   - `agent` mode creates **1 single unbounded `w01` covering 100% of backlog** by default; `--workers 3` distributes 100% across `w01..w03` without truncation; mid-run `auto_collect_apply` collects completed packs while keeping `w01` `PARTIAL` (OPEN) until `all_done` or `--finalize-partial`.
   - `hybrid` & `zip` dispatch 100% of backlog in one dashboard by default; opt-in `--batches 2` / `--max-packs 3` cap cleanly; `--unlimited` overrides config caps and rejects conflicting flags.
   - GitHub `1,800`-pack / `3,000`-publish / `4,000`-walk decoupling: Hybrid auto-skips ONLY `github` when `require_github_board=False`, fails closed when `require_github_board=True` or `lanes=["github"]`; standalone `github` trims cleanly with warning.
   - `protocol.read()` / `decode()` / `atomic(..., sync=False)` / `_scan_agent_index()` correctness + zero `mimi.*` imports.
   - Scoped `collector.collect(..., worker_ids=["b01"], lanes=["agent"])` loads ONLY `b01` (verified by spy).
   - `health.py` 4-tier caches (`_INPUT_HASH_CACHE`, `_CHECKPOINT_CACHE`, `_MANIFEST_CACHE`, `_DB_HEALTH_CACHE`): warm speedup, immediate tamper/DB-write invalidation, and `?deep=1` bypass.
   - `dashboard.py`: all batches rendered, collapsed segments when `> 6` batches, search + filter pill composition, Expand/Collapse All, and live `applyHealth()` toggling `promptNodes` on `collected`.
2. **Quality & Safety Gates:**
   - Scoped `ruff check` (0 findings) + full Windows Python 3.12 `pytest -q` (100% PASS).
   - Disposable full-backlog live-copy smoke testing BOTH `mode="agent"` (single `w01`, 1,686 packs) AND `mode="hybrid"` (`b01..b18`, `w01..w144`, 1,686 packs), warm `GET /api/health < 500 ms`, `worker.py batch`, and SHA-256 proof that live `data/mimi.db`, `state.json`, `master_cdb_derived.db`, and `PriconneRe-TL` are untouched.
