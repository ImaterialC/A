# Implementation Plan — Hybrid Multi-Shard GitHub Lane + `@GitHub MCP Server` Prompt & Dashboard Clarity

- **Date:** 2026-12-27
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi`
- **Target Branch:** `fix/hybrid-github-sharded-publish` (branched from `origin/main` @ `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`)

---

## 1. Problem Statement (Verified in Production)

On a full-backlog Hybrid dispatch (e.g. cold-start 22 batches `b01..b22`, 172 nested Web AI segments `w01..w172`, 2,358 packs):
1. **`auto_flow.py` kills the entire GitHub lane:** `_exceeds_github_board_limit(len(selected_packs), seg_count)` compares the *total* dispatch pack/segment count against the single-run GitHub board ceiling (`GITHUB_SAFE_MAX_PACKS = 1800`, `GITHUB_MAX_PUBLISH_FILES = 3000`, `GITHUB_MAX_WALK_FILES = 4000`). Because 2,358 > 1,800, Mimi disables the `github` lane completely for all 172 nested segments (`GitHub lane skipped for this run`), defeating the core purpose of nested Web AI segments.
2. **Missing `@GitHub MCP Server` trigger in GitHub prompts:** Web AI sessions rely on `@GitHub MCP Server` being present in the copied GitHub prompt so the Web AI activates its GitHub MCP toolset immediately.
3. **Confusing button labels in `worker_dashboard.html`:** Inside `Nested Web AI Segments`, `Copy Agent Prompt` copies a local PC path (`D:\Mimi\jobs\...\b22` + `worker.py batch --segment w171`), which fails with `Blocked — environment access` if pasted into a Web AI when the GitHub button is disabled.

---

## 2. Design & Required Outcomes

### A. Multi-Shard GitHub Board Publishing (`src/mimi/ops/github.py`, `auto_flow.py`, `wizard.py`, `collector.py`, `health.py`)
- **Partition workers into safe GitHub shards** whenever the total dispatch exceeds the per-shard board ceiling (e.g. max `<= 1,500` packs and `1 + segs + 2 * packs <= 4,000` files per shard, grouping contiguous segments/batches cleanly into `g01`, `g02`, ...; single-shard runs stay 100% backward-compatible with existing `runs/<run_id>/` layout).
- **Shard-aware `github.Board.publish()` & `observe()`:**
  - Each shard publishes to its own isolated root prefix (e.g. `runs/<run_id>/g01/...`, `runs/<run_id>/g02/...` or shard-specific run ref/branch) while staying strictly under GitHub's 3,000-publish / 4,000-walk file limits per shard.
  - Persist the shard mapping cleanly in `state.json` (e.g. per-worker `github_shard` / shard metadata) so `collector.py`, `health.py`, and `dashboard.py` know the exact remote path/branch/PR for every segment `w01..wN`.
  - Keep `github.Board.publish()` idempotent and crash-safe (if shard `g01` already published and `g02` fails, retrying resumes cleanly without corrupting `g01`).
  - Keep standalone `--mode github` and single-shard runs 100% backward-compatible (and remove the unnecessary cap/skip in `auto_flow.py` for both `hybrid` and `github` modes when sharding handles any backlog size cleanly).

### B. `@GitHub MCP Server` Prompt Attribute (`src/mimi/ops/github.py`, `src/mimi/ops/dashboard.py`)
- Update `github.prompt()` so every generated GitHub prompt explicitly includes `@GitHub MCP Server` (at the top of the prompt) and points to the exact shard path/branch for that segment `wXX`.
- Ensure every nested segment `w01..wN` in Hybrid mode gets its live `githubPrompt` populated whenever the GitHub board is enrolled and reachable.

### C. Clear Dashboard Button Labels (`src/mimi/ops/dashboard.py`)
- Rename nested segment buttons unambiguously:
  - `Copy Local Agent Prompt (Codex PC)`
  - `Copy Web AI ZIP Prompt`
  - `Copy Web AI GitHub MCP Prompt`
- Keep disabled state ONLY when the GitHub board is genuinely unconfigured/unreachable (never because of >1,800 packs), with a clear hint (`Run: mimi dispatch --setup-board`).

---

## 3. Hard Constraints

- Python 3.12 stdlib-only runtime; `SCHEMA_VERSION = "2"` preserved.
- `src/mimi/ops/protocol.py` MUST retain **zero `mimi.*` imports** (leave untouched unless strictly needed).
- Preserve full backward compatibility for existing unsharded `runs/<run_id>/` dispatches in `collector.py`, `health.py`, and `dashboard.py`.
- Never mutate live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, `D:\Leave-it-to-Mimi\data\mimi.db`, `C:\[Gacha]\PriconneRe-TL`, or untracked local files. Never run `rm -rf`, `mktemp`, or `git clean`.

---

## 4. Handoff & Verification Contract

- **Smart Agent:** Implement the sharded GitHub lane, `@GitHub MCP Server` prompt header, and clear dashboard labels cleanly on `fix/hybrid-github-sharded-publish` from `origin/main` @ `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`; stop after coding + `py -3.12 -m py_compile` and publish `Mimi/Reports/2026-12-27_MIMI_Hybrid_GitHub_Sharded_Handoff.md` to `ImaterialC/A`.
- **Chores Agent (Devin — after handoff):** Add focused tests (including >1,800-pack sharded Hybrid publish/observe/collect, backward-compatible unsharded collect, `@GitHub MCP Server` prompt check, and dashboard labels), run Ruff + full pytest + zero-mutation check, and on **100% GREEN** commit, merge `--no-ff` into `main`, and push `origin/main`.
