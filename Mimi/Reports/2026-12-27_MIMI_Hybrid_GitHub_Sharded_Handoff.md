# Handoff Report — Hybrid Multi-Shard GitHub Lane + `@GitHub MCP Server` Prompt & Dashboard Clarity

- **Date:** 2026-12-27
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi`
- **Branch:** `fix/hybrid-github-sharded-publish` (branched from `origin/main` @ `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`, uncommitted working changes in `src/mimi/ops/` ready for Chores Agent verification, commit, merge, and push)
- **Plan Reference:** [`2026-12-27_MIMI_Hybrid_GitHub_Sharded_Publish_Plan.md`](https://github.com/ImaterialC/A/blob/ecfe90859f7ce3334fd52ec0ef48119eddd30cfc/Mimi/Plans/2026-12-27_MIMI_Hybrid_GitHub_Sharded_Publish_Plan.md)

---

## Changes

- [`src/mimi/ops/github.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/d8872f3432a99fbadfeda4413b44b9e61cb2f4e1/src/mimi/ops/github.py):
  - Added canonical per-shard ceiling constants (`SHARD_MAX_PACKS = 1500`, `MAX_PUBLISH_FILES = 3000`, `MAX_WALK_FILES = 4000`, `TREE_BATCH_MAX_ENTRIES = 300`) and helpers `exceeds_shard_limit()`, `plan_shards()`, `_resolve_shard_plan()`, `is_published()`, `worker_shard_info()`, and `git_blob_sha()`.
  - Updated `Board.publish()` with `_publish_root()` so single-shard dispatches keep the exact unsharded `runs/<run_id>/` layout while larger dispatches automatically shard into contiguous `runs/<run_id>/g01`, `runs/<run_id>/g02`, ... commits with idempotent, crash-resumable per-shard state updates (`shard_state`, `on_shard_update`).
  - Updated `Board.observe()` with `_observe_root()` to support both legacy/unsharded `runs/<run_id>/` runs and sharded `runs/<run_id>/gXX/` runs (validating shard directory containment under `runs/<run_id>/`, per-shard `publication_sha` ancestry, and skipping untouched shards when `target_worker_ids` is specified).
  - Updated `verify_inputs()` to verify frozen input blobs locally against tree entry `mode`/`type`/`size`/`sha` via `git_blob_sha(raw)` instead of issuing one `/git/blobs/<sha>` HTTP GET per input file (prevents exhausting GitHub's 5,000 req/hr limit on 2,358-pack dispatches while keeping full `Board.blob()` + `check_response()` validation for all worker responses).
  - Updated `Board.request()` to use a 60s timeout for `POST`/`PATCH` writes (15s for `GET`) and batched `POST /git/trees` uploads by both 4 MB payload size and 300-entry chunks.
  - Updated `prompt()` to prepend `@GitHub MCP Server\n`, accept optional `shard_id`, and emit exact `runs/<run_id>/<shard_id>/...` (or `runs/<run_id>/...` when unsharded) paths alongside `worker/<run_id>/<worker_id>` at the shard's pinned commit.
- [`src/mimi/ops/wizard.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/d8872f3432a99fbadfeda4413b44b9e61cb2f4e1/src/mimi/ops/wizard.py):
  - Added `_publish_github_lane()` and a shared mutable `state_box` inside `publish()` for both `hybrid` and standalone `github` modes so partial shard progress (`github_shards`, `worker_github_shards`, `publication_attempts`) is preserved when saving `BLOCKED` on mid-shard failure and `publication_error` is cleared upon successful resume.
- [`src/mimi/ops/auto_flow.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/d8872f3432a99fbadfeda4413b44b9e61cb2f4e1/src/mimi/ops/auto_flow.py):
  - Aligned `GITHUB_SAFE_MAX_PACKS`, `GITHUB_MAX_PUBLISH_FILES`, `GITHUB_MAX_WALK_FILES`, and `_exceeds_github_board_limit()` to `github.py` as single source of truth.
  - Removed the GitHub lane auto-skip/error in `hybrid` mode and the pack-trimming cap in standalone `github` mode so full-backlog dispatches (>1,800 packs) publish all segments via sharding whenever the board is enrolled and reachable.
  - Exposed `github_shards` (and `publication_sha` in standalone `github` mode) in `auto_start()` return metadata when present.
- [`src/mimi/ops/collector.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/d8872f3432a99fbadfeda4413b44b9e61cb2f4e1/src/mimi/ops/collector.py):
  - Switched Hybrid GitHub observation check to `github.is_published(state)` and preserved optional `github_shard` in `_merge_hybrid_progress()`.
- [`src/mimi/ops/health.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/d8872f3432a99fbadfeda4413b44b9e61cb2f4e1/src/mimi/ops/health.py):
  - Switched `has_github` check to `github.is_published(state)` so sharded and unsharded runs both flow cleanly through `github.Board.observe()`.
- [`src/mimi/ops/dashboard.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/d8872f3432a99fbadfeda4413b44b9e61cb2f4e1/src/mimi/ops/dashboard.py):
  - Wired per-worker shard resolution (`github.worker_shard_info()`) into `build_view()` for Hybrid and standalone GitHub prompts (`github.prompt(..., shard_id=...)`), Hybrid ZIP fallback instructions (`zip_bundle.prompt(..., github_root=...)`), `githubEnabled`, and `githubShard`.
  - Renamed nested segment buttons to `Copy Local Agent Prompt (Codex PC)`, `Copy Web AI ZIP Prompt`, and `Copy Web AI GitHub MCP Prompt`, with disabled fallback `GitHub (Run: mimi dispatch --setup-board)`.
  - Updated nested prompt details labels, added optional `GitHub gXX` badge on sharded workers, updated the in-browser read-only GitHub refresh panel to traverse `runs/<run>/<shard>/responses/<worker>` when sharded (or `runs/<run>/responses/<worker>` when unsharded), and extended live fetch timeout to 60s when `Include GitHub PRs` is toggled on.
- [`src/mimi/ops/zip_bundle.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/d8872f3432a99fbadfeda4413b44b9e61cb2f4e1/src/mimi/ops/zip_bundle.py):
  - Added optional `github_root=None` parameter to `prompt()` (defaulting to `runs/{run}`) so Hybrid ZIP prompts' optional GitHub fallback matches the worker's exact shard path.
- **Untouched:** `src/mimi/ops/protocol.py` (`SCHEMA_VERSION = "2"`, zero `mimi.*` imports), live DBs, `PriconneRe-TL`, and all local workspace/report files.

---

## Shard Layout & `state.json` Contract

### Remote Board Layout (`ImaterialC/Mimi`)
- **Single-shard / unsharded (`not exceeds_shard_limit(total_packs, total_workers)`):**
  - Root: `runs/<run_id>/` (`WORKER_RULES.md`, `assignments/<wXX>.json`, `packs/<pid>.workpack.json`, `responses/<wXX>/<pid>.response.json`)
  - Branch: `worker/<run_id>/<wXX>` (correction: `worker/<run_id>/<wXX>-correction`)
- **Multi-shard (`exceeds_shard_limit(total_packs, total_workers)`):**
  - Contiguous batches (in Hybrid mode, falling back to contiguous workers if a single batch exceeds shard limits) are partitioned into `g01`, `g02`, ... such that every shard satisfies:
    - `packs <= 1500`
    - `1 + workers + packs <= 3000`
    - `1 + workers + 2 * packs <= 4000`
  - Shard root: `runs/<run_id>/gXX/` (`WORKER_RULES.md`, `assignments/<wXX>.json`, `packs/<pid>.workpack.json`, `responses/<wXX>/<pid>.response.json`)
  - Branch: `worker/<run_id>/<wXX>` (globally unique per run; branched from shard `gXX`'s `publication_sha`).

### `state.json` Fields
- **Unsharded:** Unchanged (`publication_sha`, `publication_attempts`, no `github_shards` key).
- **Sharded:**
  - `publication_sha`: final shard's landed commit SHA on `main` (all earlier shard commits are ancestors).
  - `publication_attempts`: flat append-only list of attempted shard commits (for backward-compatible inspection).
  - `github_shards`: dict keyed by shard ID (`"g01"`, `"g02"`, ...), each storing:
    - `shard_id`, `root` (`"runs/<run_id>/gXX"`), `worker_ids`, `pack_count`, `publication_attempts`, `publication_sha`.
  - `worker_github_shards`: dict mapping each `worker_id` (`"w01"`, ...) to its `shard_id` (`"g01"`, ...).

---

## Deviations, Simplifications & Edge Cases Flagged

1. **`verify_inputs()` Git Blob SHA Optimization (`github.py`):**
   - Replaced per-file `board.blob(paths[path])` HTTP GETs with local Git blob SHA-1 + `mode`/`type`/`size` verification (`git_blob_sha(raw)`). On a 2,358-pack run this eliminates ~2,530 HTTP GETs per `publish()` and per `observe()` (which would otherwise burn half of GitHub's 5,000 req/hr quota on every check). Any mock tests for `Board.publish()` / `Board.observe()` should populate realistic tree entries with `mode="100644"`, `type="blob"`, `size=len(raw)`, and `sha=github.git_blob_sha(raw)`.
2. **Existing PR9 Auto-Skip Tests Need Updating (`tests/test_pr9_full_backlog_dispatch.py`):**
   - `test_github_board_limit_helper_catches_walk_file_ceiling` currently asserts `not _exceeds_github_board_limit(1686, 144)` (the old 1,800 limit; now `SHARD_MAX_PACKS = 1500`).
   - `test_auto_start_zip_full_backlog_and_hybrid_github_autoskip` currently tests the old Hybrid auto-skip/error when `_exceeds_github_board_limit` returns `True`; that behavior was intentionally replaced by sharded publishing so >1,800-pack dispatches never disable the GitHub lane.
3. **172-Segment `delivery_pr()` Latency Note (`github.py` / `health.py`):**
   - `Board.observe()` still issues 1 `GET /pulls?head=ImaterialC:worker/<run>/<wXX>` per targeted worker when `target_worker_ids=None` (172 requests for a full-backlog health check). Dashboard live fetch timeout was bumped to 60s when `Include GitHub PRs` is checked, and targeted `collect --worker ...` skips non-targeted shards, but a future optimization could list open/merged PRs in bulk pagination if full-run GitHub health checks grow slower on large backlogs.
4. **Oversized Single Worker (`github.py`):**
   - If a single worker by itself exceeds `1500` packs or `4000` walk files (only possible with custom manual `--packs-per-worker > 1500`), `plan_shards()` fails closed with `BoardError`.

---

## Verification Performed & Unverified Scope

- **Verified:** `py -3.12 -m py_compile` passed (exit 0) on all 7 modified files:
  `src/mimi/ops/{github.py,auto_flow.py,wizard.py,collector.py,dashboard.py,health.py,zip_bundle.py}`.
- **Unverified (left for Chores Agent):** Unit/integration test updates and additions, full `pytest`, `ruff`, commit, merge `--no-ff` into `main`, and push of `ImaterialC/Leave-it-to-Mimi`.

---

## Test Focus & Remaining Chores (for Chores Agent)

### Test Focus
1. **Sharding Partition & Limits (`github.plan_shards` / `exceeds_shard_limit`):**
   - Single-shard (`<= 1500` packs and `1 + segs + 2 * packs <= 4000`) returns `[(None, workers)]` (unsharded layout).
   - Full-backlog Hybrid (e.g. 2,358 packs across 22 batches / 172 segments) splits cleanly into contiguous batch shards `g01`, `g02` with every shard `<= 1500` packs, `<= 3000` publish files, `<= 4000` walk files.
   - Segment-heavy edge case (1,500 packs across 1,500 1-pack workers -> exceeds 4,000 walk files) splits into 2 safe shards.
   - Oversized single worker (>1,500 packs) fails closed with `BoardError`.
2. **Idempotent & Crash-Resumable Multi-Shard `Board.publish()` + `wizard.publish()`:**
   - Shard `g01` lands (`C1`), shard `g02` fails mid-publish -> `state.json` becomes `BLOCKED` while preserving `github_shards["g01"]["publication_sha"] == C1` and `publication_attempts`.
   - Re-running `wizard.publish()` / `Board.publish()` verifies `g01` without re-uploading or corrupting it, lands `g02` (`C2`), clears `publication_error`, and sets `status = "PUBLISHED"` with `publication_sha == C2`.
   - Crash between `remember` (pre-PATCH) and saving `g01.publication_sha` after PATCH still resumes cleanly via `publication_attempts`.
3. **Sharded & Backward-Compatible Unsharded `Board.observe()`, `collector.py`, `health.py`:**
   - Sharded run collects merged PRs from `runs/<run>/g01/responses/wXX/...` and `runs/<run>/g02/responses/wYY/...`; targeted `target_worker_ids` skips untouched shards.
   - Legacy/unsharded run (`state.json` with `publication_sha` only, no `github_shards`) continues to observe and collect `runs/<run>/responses/wXX/...` identically.
   - Stray directories under `runs/<run>/` or tampered input blob SHAs fail closed with `BoardError`.
4. **`auto_flow.auto_start()` Full-Backlog Hybrid & Standalone GitHub:**
   - >1,800-pack Hybrid dispatch keeps `"github"` active whenever the board is enrolled & reachable (never skips due to pack count), and only disables GitHub when board is unconfigured/unreachable and `require_github_board=False`.
   - Standalone `mode="github"` publishes all packs via shards without trimming/capping.
5. **Prompts & Dashboard Labels (`github.prompt`, `zip_bundle.prompt`, `dashboard.py`):**
   - Every `github.prompt()` starts with `@GitHub MCP Server` and points to `runs/<run>/gXX/...` (sharded) or `runs/<run>/...` (unsharded) and `worker/<run>/<wXX>` at the shard's exact `publication_sha`.
   - Hybrid `zip_bundle.prompt()` fallback note points to the worker's exact shard path and commit.
   - `worker_dashboard.html` renders `Copy Local Agent Prompt (Codex PC)`, `Copy Web AI ZIP Prompt`, `Copy Web AI GitHub MCP Prompt`, and shows `GitHub (Run: mimi dispatch --setup-board)` ONLY when the GitHub board is unavailable/unconfigured.

### Remaining Chores
- Update affected PR9 tests in `tests/test_pr9_full_backlog_dispatch.py` and add comprehensive tests covering the scenarios above.
- Run `ruff check` and full `pytest` suite (`py -3.12 -m pytest`).
- Confirm zero mutation to `src/mimi/ops/protocol.py`, live DBs, `PriconneRe-TL`, and unrelated workspace files.
- Commit cleanly on `fix/hybrid-github-sharded-publish`, merge `--no-ff` into `main`, and push `origin/main` on 100% GREEN.
