# Implementation Plan (Execution-Ready — Live-Source Verified) — `v1.5.8`: Auto Story Phase 3 (4-Mode Job Dispatch `Agent / Hybrid / ZIP / Web`, Full-Queue Zero-Truncation HTML Dashboard, Non-Destructive Mid-Run Collect/Apply & `AUD-12`/Web Test Parity)

- **Author:** Lead Web AI (Gemini) — **Verified directly against live `ImaterialC/Misora-Editor` @ `main@4c00e48b` (`v1.5.7`, PR #78) and `ImaterialC/Leave-it-to-Mimi` PR 9 (`c125507f`) so Smart Agent (Astra) can implement directly (`Mode: Tidak perlu Plan`) without an extra `/plan` rotation.**
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main@4c00e48b367c52f0d9a282b9ffc1e299f5ef13cc` (`v1.5.7`, PR #78 merged, 43 Hosted CI suites).
- **Target Version (`DEC-31`):** **`1.5.8`** (`__init__.py`; compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **Auto Story Overhaul Sequence (Final Phase 3 of 3):**
  - `v1.5.6` (COMPLETE — `52e933f5`): Kyouka `v1.0.148` CDN sync/download + `AUD-05` durable receipts + `AUD-22`/`AUD-12` hardening.
  - `v1.5.7` (COMPLETE — `4c00e48b`): Mimi-style `@batch/@<id>/@hold/@end` block worker protocol, job-local `AGENTS.md`, `WIRE_ECHO_LEAK` guard, per-slot/episode isolation + `retry-isolated`, and bundled `assets/fonts/Nunito-Bold.ttf` wrap fix.
  - **`v1.5.8` (THIS EXECUTION — Phase 3):** 4-mode job dispatch (`Agent` single unbounded queue, `Hybrid` parallel Agent+ZIP(+optional Web) batches, `ZIP`, `Web`), full-queue zero-truncation interactive HTML dashboard, non-destructive mid-run `Collect & Apply`, plus restoring the 16 clipped `AUD-12` literal-`\n` wrap test lines and adding a dedicated E2E Web partial-collect test.

---

## 1. Live-Source Seam Audit (`main@4c00e48b`)

| Seam | Live Source Finding (`main@4c00e48b`) | Exact Implementation Consequence |
|---|---|---|
| **1. `core/story_dashboard.py` (94 lines)** | Currently renders one static `header`, one `actions`/`prompt` block, and one flat `table` with zero status filters, zero search, no `.Isolated` badge CSS, and no multi-batch (`Hybrid`) panel. Existing test `test_dashboard_escapes_snapshot_and_rule22_imports` passes minimal keys `{"family", "run", "mode", "db", "path", "prompt", "episodes", "complete"}`. | Upgrade `core/story_dashboard.py` while staying 100% backward-compatible with minimal snapshots (treat new keys `batches`, `wrap`, `open_isolations`, `counts` as optional defaults). Keep strict CSP (`default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'`), safe `<` -> `\u003c` JSON escaping, zero network/Tk/UnityPy, and render 100% of batches & episodes (zero hidden cap). |
| **2. `core/story_workflow.py` single-directory `exchange(run)` & `result(run, sid)`** | Currently `exchange(run)` returns `self.root / "exchange" / run` and `result(run, sid)` resolves directly under `exchange(run) / "results"`. | Preserve single-directory layout 100% unchanged for `agent`, `zip`, and `web`. For `hybrid`, partition episodes into balanced arc-preserving batches `b01`, `b02`, ... where each batch gets its own isolated directory `exchange/<run>/<batch_id>/` (with its own `ASSIGNMENT.json`, `worker.py`, `AGENTS.md`, `PROMPT.txt`, `packets/`, `results/`) AND a matching `zips/<run>/<batch_id>.zip` (same `ASSIGNMENT.json` / `zip_hash`!). Add optional `batch_id` parameter to `exchange(run, batch_id=None)` and have `result(run, sid)` look up `binding.get("batch")` automatically. |
| **3. `core/story_worker.py` (zero complexity creep!)** | `core/story_worker.py` is already standalone pure stdlib with per-slot isolation, sparse checkpoints, and `AGENTS.md` verification. | Because each Hybrid batch lives in its own isolated `exchange/<run>/<batch_id>/` folder with its own `ASSIGNMENT.json`, **`core/story_worker.py` needs ZERO changes**! Multiple local Agents can run `b01` and `b02` concurrently while a user uploads `b03.zip` to a Web AI with zero lock or filename collision. |
| **4. `Library.collect()` & `_collect_now()` mid-run non-destructiveness** | Currently `collect()` requires either a single `--zip` or `web`, and `apply()` handles `agent`. In Hybrid mode, completed results may arrive piecemeal from local Agent folders (`exchange/<run>/b01/results/`), returned ZIPs in `inbox/`, and/or Web. | Allow `apply --run <id>` and `collect --run <id>` (and launcher Option 2 `_collect_now`) on a `hybrid` run to non-destructively gather ready results from all lanes (`exchange/<run>/b*/results/`, optional `--zip` or matching `inbox/*.zip` archives, and optional Web prefix), install every ready healthy episode immediately, quarantine any finished isolated episodes, leave still-running batches (`_out.txt` / in-progress `.ckpt_*`) untouched, keep the run `active=True` until every episode is installed/superseded, and re-render `story_dashboard.html`! |
| **5. `tests/test_story_workflow_headless_contract.py` audit carryover** | Commit `364f8eef` accidentally clipped the last 16 lines (`story_apply.inject()` -> `to_binary()` -> `from_binary()` literal-`\n` wrap assertions) of `test_numeric_and_blank_meta_nameplates_warning_and_literal_wrap_roundtrip`, and the `v1.5.7` report noted no dedicated E2E Web partial-collect test. | Restore those exact 16 `AUD-12` assertions and add a dedicated bare-git E2E Web partial-collect test alongside the new `v1.5.8` Phase 3 tests inside `tests/test_story_workflow_headless_contract.py` (keeping Hosted CI pinned at **43 suites**). |

---

## 2. Settled Product & Governance Decisions (D1–D10)

- **D1 (Version & Scope):** Bump `__init__.py` to `"1.5.8"`. Touch ONLY `core/story_dashboard.py`, `core/story_workflow.py`, `tests/test_story_workflow_headless_contract.py`, and docs/N-4. Zero edits to `misora.py`, `ui/**`, `core/story_ast.py`, `core/adv_commands.py`, `core/adv_edits.py`, `core/ruler_tiers.py`, `core/story_kyouka.py`, `core/story_worker.py`, `core/story_apply.py`, `core/glossary_v4/**`, `assets/icons/**`, or `story.bat`.
- **D2 (Four Clear Job Modes):**
  1. **`agent` (Single Unbounded Queue):** Zero truncation cap; puts 100% of selected episodes into `exchange/<run>/` (exact `v1.5.7` contract).
  2. **`hybrid` (Parallel Batches — Agent + ZIP + Optional Web):** Zero truncation cap; partitions 100% of selected episodes into arc-grouped batches `b01`, `b02`, ... (default `--batch-size 10`, valid `1..500`). Each batch produces both an isolated local Agent directory `exchange/<run>/<batch_id>/` AND an uploadable ZIP `zips/<run>/<batch_id>.zip` (plus optional GitHub Web publish under `Misora/<run>/<nonce>/<batch_id>/` when `--web-publish` is passed and `web_repo_dir` is configured).
  3. **`zip` (Uploadable Archive):** Zero truncation cap; preserves single `<run>-<hex>.zip` when `len(ids) <= batch_size` (or `--batch-size` omitted and `<= 25`), or emits `<run>-b01.zip`, `<run>-b02.zip`, ... cleanly when explicitly batched with `--batch-size` so large queues never exceed Web chat upload limits — all ZIPs listed on the single HTML dashboard.
  4. **`web` (GitHub MCP Exchange):** Zero truncation cap; preserves existing `Misora/<run>/<nonce>/` layout (exact `v1.5.7` contract).
- **D3 (Arc-Preserving Batch Partitioning):** Add pure helper `partition_episodes(ids, family, *, batch_size=10) -> list[tuple[str, list[str]]]` returning `[("b01", [...]), ("b02", [...]), ...]`. Keep episodes sharing the same group key (`sid[:4]` for ADV, `sid.removeprefix("movie_")[:4]` for Movie, `sid.split("_")[0]` for LipSync) contiguous and avoid splitting small arcs across batches when possible without exceeding `batch_size` (split only if a single arc exceeds `batch_size`, keeping deterministic sorted order).
- **D4 (Zero Hidden Caps — Full-Queue Honesty):** Never silently truncate `ids`, `batches`, or `episodes` in `create()`, `send()`, `handoff()`, or `story_dashboard.html`. Remove or keep only interactive confirmation prompts (never silent dropping!). In the interactive launcher `_start()`, keep the `> 12` y/N confirmation as an explicit user confirmation (never silent truncation).
- **D5 (Full-Queue Interactive HTML Dashboard — `core/story_dashboard.py`):**
  - Strictly offline, pure stdlib, zero external URLs/CDN/fonts, strict CSP header (`default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'`), XSS-safe JSON embedding (`<` -> `\u003c`).
  - Header shows family, run ID, mode badge, DB badge, ADV Wrap badge (`Wrap ON` / `Wrap OFF`), Glossary v4 badge, and overall progress bar (`installed / total`).
  - KPI strip shows live counts for `Total`, `Installed`, `Ready`, `Pending`, `Isolated`, `Held`, and `Review Flags` (plus explicit `retry-isolated` callout banner when `Isolated > 0` or `open_isolations > 0`).
  - **Batches section (rendered whenever `data.batches` is non-empty):** Shows **100% of batches** (`b01..bNN`) as compact cards with batch ID, episode range/count, status pills, **Copy Agent Prompt**, **Copy Folder**, **Copy ZIP Path**, optional **Copy Web URL**, and expandable `View prompt`.
  - **Episodes section:** Renders **100% of episodes** (zero row cap!) with instant client-side status filter buttons (`All`, `Installed`, `Ready`, `Pending`, `Isolated`, `Held`) and instant search input (filtering by episode ID, title, batch ID, or reason).
  - High-contrast WCAG badges for `.Installed`, `.Ready`, `.Pending`, `.Isolated`, and `.Held`.
- **D6 (Non-Destructive Mid-Run Collect & Apply):**
  - On `hybrid` (and `agent`) runs, running `apply` or `collect` mid-run:
    - Installs every ready, host-verified episode immediately into `RedirectedResources/Auto/Misora/`.
    - Quarantines any finished isolated episode into `isolation.json` (preserving healthy lines).
    - Leaves every still-running batch's `_out.txt`, in-progress `.ckpt_<sid>.json`, and `packets/` **100% untouched**.
    - Never marks the run `completed` while any episode remains `queued` / `held` / `isolated` (only closes `active=False, phase="completed"` once `installed + already_installed + superseded == len(bindings)`).
    - Updates `dashboards/<run>/story_dashboard.html` automatically after every `apply` / `collect`!
  - In Hybrid `collect`: if `--zip` is given, import that ZIP (identifying matching episodes across any batch); in interactive `_collect_now()` for `hybrid`, automatically scan `inbox/*.zip` for any returned ZIPs (importing and archiving accepted ZIPs to `inbox/archive/`), optionally pull Web results if the run has published `web_prefix` batches, AND run `apply(run)` over all local Agent batch folders in one seamless action!
- **D7 (Hybrid Resend & Retry Safety):**
  - `retry-isolated` supports all 4 `--via` modes (`agent`, `hybrid`, `zip`, `web`) and pre-seeds sparse `.ckpt_<sid>.json` in every relevant Hybrid batch folder AND its paired batch ZIP!
  - On `cancel` / `clear`: `remove()` cleans results/checkpoints across all Hybrid batch directories cleanly (using `self.result(run, sid)` which already routes via `binding.get("batch")`).
- **D8 (CLI Flags & Backward Compatibility):**
  - Extend `--via` choices to `["agent", "hybrid", "zip", "web"]`.
  - Add `--batch-size` (`type=int`, optional, validated `1..500`; reject if passed with `--via agent` or non-dispatch actions other than `new`/`resume`/`retry-isolated`).
  - Add `--web-publish` (`action="store_true"`, valid only with `--via hybrid` to also publish Hybrid batches to `web_repo_dir`).
  - Keep all existing `v1.5.6` / `v1.5.7` CLI commands, flags, config keys, and single-directory `agent`/`zip`/`web` artifacts 100% backward-compatible.
- **D9 (Test Coverage Repairs & 43-Suite Lock):**
  - Keep Hosted CI pinned at **43 suites** (all new & restored tests live in `tests/test_story_workflow_headless_contract.py`).
  - Restore the 16 clipped `AUD-12` literal-`\n` wrap assertions in `test_numeric_and_blank_meta_nameplates_warning_and_literal_wrap_roundtrip`.
  - Add a dedicated bare-git E2E Web partial-collect test (1 healthy episode installs + 1 defective episode quarantined to `isolation.json` with preserved lines).
  - Preserve **Rule 22** (`import core; import core.story_dashboard; import core.story_workflow` loads neither `tkinter` nor `UnityPy`).
- **D10 (Final Auto Story Milestone Polish):**
  - Update `CHANGELOG.md`, `PROJECT_STATE.md` (`<= 15,360 B`), `docs/project/MILESTONES.md`, `docs/specs/TECHNICAL_SPEC.md`, and `docs/architecture/ARCHITECTURE.md` marking the 3-phase Auto Story overhaul (`v1.5.6`–`v1.5.8`) complete.

---

## 3. Concrete Implementation Blueprint (File by File)

### 3.1 `[MODIFY]` `core/story_dashboard.py` (Pure Stdlib, Offline CSP HTML)

- Keep `copy_to_clipboard(text)`, `open_dashboard(path, enabled=True)`, and `render(snapshot)` signatures 100% backward-compatible.
- `render(snapshot)`:
  - Serializes with `json.dumps(snapshot, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c").replace(">", r"\u003e")` (hardening against `</script>` and HTML injection).
  - Embeds compact, clean, responsive CSS + vanilla JS inside `_PAGE`:
    - Header: `data.family + " / " + data.run`, badges (`data.mode`, audit badge, `"Glossary v4"`, `data.db`, optional `data.wrap` if present).
    - Progress & KPI bar: `Total`, `Installed`, `Ready`, `Pending`, `Isolated`, `Held`, `Flags` computed live from `data.episodes` (never truncated!). If `isolatedCount > 0 || data.open_isolations > 0`, show a clear rose callout banner (`Run 'story.bat retry-isolated' or Option 6 to retry isolated episodes`).
    - Top primary action bar: for non-hybrid (`!data.batches || !data.batches.length`), renders `Copy Agent Prompt` / `Copy Prompt` + `Copy Job/ZIP/Web Path` + collapsible `View prompt` (matching existing UX!).
    - **Hybrid Batches grid (`#batches`, shown when `Array.isArray(data.batches) && data.batches.length`):**
      - Renders **every** batch `b` in `data.batches` (zero cap!): badge `b.id` (`b01`), episode count & ID span (`b.first_id`–`b.last_id` or `b.count` eps), mini status summary (`Installed/Ready/Pending/Isolated/Held`), action buttons (`Copy Agent Prompt`, `Copy Folder`, `Copy ZIP` if `b.zip`, `Copy Web URL` if `b.web`), and collapsible `View prompt`.
    - **Full-Queue Episodes table (`#rows`, zero cap!):**
      - Filter bar: status buttons (`All`, `Installed`, `Ready`, `Pending`, `Isolated`, `Held` showing exact counts) + live search input (`#search`, matching `id`, `title`, `batch`, `status`, `reason`).
      - Columns: `Episode`, `Batch` (shown when any episode has `e.batch`), `Title`, `Lines`, `Voices`, `Status` (with `.Installed`/`.Ready`/`.Pending`/`.Isolated`/`.Held` pill + reason), `Flags`.
      - Uses safe DOM creation (`document.createElement` + `textContent`, zero `innerHTML`!).

### 3.2 `[MODIFY]` `core/story_workflow.py`

1. **Batch Partitioning Helper (`partition_episodes(ids, family, *, batch_size=10)`):**
   - Validate `type(batch_size) is int and 1 <= batch_size <= 500`.
   - Group sorted `ids` by arc/category key (`sid.split("_")[0]` for `LIPSYNC`, `sid.removeprefix("movie_")[:4]` for `MOVIE`, `sid[:4]` for `ADV`).
   - Pack arc groups sequentially into batches of at most `batch_size` episodes (if a single arc has `> batch_size` episodes, slice it sequentially into chunks of `batch_size`; if adding the next arc would exceed `batch_size` and current batch is non-empty, start a new batch so small arcs stay intact).
   - Label batches `f"b{idx:02d}"` (`b01`, `b02`, ..., `b100`).

2. **Per-Batch Exchange & Result Routing on `Library`:**
   - `exchange(self, run, batch_id=None)`:
     - If `batch_id`: validate `re.fullmatch(r"b[0-9]{2,}", batch_id)` and return `checked(self.root / "exchange" / run / batch_id)`.
     - Else: return `checked(self.root / "exchange" / run)`.
   - `result(self, run, sid)`:
     - Look up `binding = self.current(run)["bindings"][sid]`, `name = binding["file"]`, `batch_id = binding.get("batch")`.
     - Return `checked(self.exchange(run, batch_id) / "results" / (name + ".json"))`.
   - `prepare(self, run, ...)`:
     - If `record.get("batches")` (Hybrid run): validate each batch directory `self.exchange(run, bid)` that exists via `worker.check_job_hygiene(folder, allowed=batch_names, expected=bmeta.get("agent_hash"))`.
     - Else: preserve exact existing single-directory `check_job_hygiene()` call!

3. **4-Mode `Library.send(run, via, *, no_db=False, batch_size=None, web_publish=False)`:**
   - Support `via in ("agent", "hybrid", "zip", "web")`.
   - When `via == "hybrid"`:
     - Compute `size = batch_size if batch_size is not None else 10`.
     - Partition `ids` via `partition_episodes(ids, self.family, batch_size=size)`.
     - Create `zip_dir = ensure_safe_directory(checked(self.root / "zips" / run))` and `ensure_safe_directory(self.root / "inbox")`.
     - If `web_publish`: validate `repo, slug = self.web()` once up front, allocate single `web_base = f"{_WEB_PREFIX}/{run}/{secrets.token_hex(5)}"`.
     - For each `(bid, batch_ids)`:
       - Build `batch_files` (`packets/<file>.json` for `batch_ids`, `worker.py`, `AGENTS.md` via `render_agents_md(run, self.family, via="hybrid")` / `"agent"`).
       - Build `batch_job` (`version=4`, `run=run`, `batch=bid`, `family=...`, `ids=batch_ids`, `hashes=...`, `dispatch=secrets.token_hex(8)`) -> `ASSIGNMENT.json` -> `job_hash`.
       - Attach any retry seed checkpoints (`seeds[file]`) into `batch_files[f"results/.ckpt_{file}.json"]` (both Agent folder AND batch ZIP!).
       - Write local Agent directory `exchange/<run>/<bid>/` atomically (with `PROMPT.txt` pointing literally to `exchange/<run>/<bid>`).
       - Write paired uploadable ZIP `zips/<run>/<bid>.zip` (with ZIP-appropriate `PROMPT.txt` supporting both Python worker & direct JSON).
       - If `web_publish`: stage `batch_files` (with Web `PROMPT.txt`) under `repo / web_base / bid /` (committed & pushed once across all batches at the end of the loop!).
       - Stamp `record["bindings"][sid]["batch"] = bid` for each `sid` in `batch_ids` and record `batches[bid] = {"ids": batch_ids, "agent_hash": job_hash, "zip_hash": job_hash, "folder": str(batch_dir), "zip": str(batch_zip), "prompt": agent_prompt, "web_url": ..., "web_prefix": ...}`.
     - Persist `record.update(via="hybrid", batches=batches, destination=str(self.exchange(run)), prompt="", outstanding=ids)` and call `self.handoff(run)`.
   - When `via == "zip"` with explicit `batch_size` (and `len(ids) > batch_size`):
     - Partition into `zips/<run>/<bid>.zip` (same `batches` metadata with `zip` + `zip_hash` + `prompt`, no local Agent folders unless Hybrid) so 100% of large ZIP queues stay uploadable with zero cap; when `batch_size is None` or `len(ids) <= batch_size`, keep the exact existing single `<run>-<hex>.zip` path for 100% backward compatibility!

4. **Non-Destructive Mid-Run `apply()`, `collect()`, `episodes()`, `handoff()`, & `scan()`:**
   - **`Library.scan()`:** Check per-batch `agent_hash` (`bmeta["agent_hash"]` when `binding.get("batch")` else `record.get("agent_hash")`) so in-progress Hybrid checkpoints report `Isolated` / `queued` accurately.
   - **`Library.episodes(run)`:** Include `"batch": binding.get("batch", "")` on each episode row and inspect `checkpoint_details` using the batch's `agent_hash` for both `agent` and `hybrid` runs!
   - **`Library.apply(run, *, rejected=None)`:**
     - Use batch `agent_hash` (`record["batches"][bid]["agent_hash"]` for `hybrid` else `record.get("agent_hash")`) when reading `.ckpt_<file>.json`!
     - Never delete or modify in-progress `_out.txt` or unfinished `.ckpt_*` files on any batch!
     - Return `0` when all installed, `2` when some episodes remain `queued`/`held`/`isolated` (mid-run partial progress is normal & non-destructive!), `1` on hard install error.
   - **`Library.collect(run, archive)`:**
     - Support `via == "hybrid"` alongside `zip` and `web`:
       - If `archive` (Path or sequence of Paths) is passed: validate ZIP entries against all outstanding episodes in `record`, checking `.ckpt_` against the matching batch's `zip_hash` (or `record["zip_hash"]`).
       - If `archive is None` and `via == "hybrid"`: if `record` has published `web_prefix` batches, pull any available `results/*.json` from committed Web batch folders cleanly (ignoring batches whose `results/` folder doesn't exist yet so mid-run Web collection works!), then delegate to `self.apply(run, rejected=rejected)` which ALSO picks up all completed local Agent batch results!
   - **`Library.handoff(run, *, present=True)`:**
     - Populate full-queue `view` for `story_dashboard.render(view)` including:
       - `episodes`: 100% of `rows` (zero truncation!),
       - `batches`: for every `(bid, bmeta)` in `record.get("batches", {}).items()`, build `{id, count, first_id, last_id, folder, zip, web_url, prompt, counts: {Installed, Ready, Pending, Isolated, Held}}`,
       - `wrap`: `"Wrap ON"` / `"Wrap OFF"` (for ADV),
       - `open_isolations`: `len(self.isolations)`.
     - Always write `dashboards/<run>/story_dashboard.html` atomically; in `hybrid` mode, print dashboard path + batch count + summary instead of copying a single prompt.

5. **CLI & Launcher Menu Wiring:**
   - CLI `main()`:
     - `--via` choices: `["agent", "hybrid", "zip", "web"]`.
     - `--batch-size` (`type=int`, optional, `1..500`; reject if used with `--via agent` or actions outside `new`/`resume`/`retry-isolated`).
     - `--web-publish` (`action="store_true"`; require `--via hybrid`).
     - Pass `batch_size=args.batch_size, web_publish=args.web_publish` to `send()` / `retry_isolated()`.
   - Launcher `_start()`, `_menu()` Option 6, and `_collect_now()`:
     - Present all 4 modes: `1 Agent (single unbounded)`, `2 Hybrid (parallel batches: Agent + ZIP)`, `3 ZIP`, `4 Web`.
     - When `Hybrid` is chosen in launcher, prompt optional batch size (`Batch size [default 10] >`).
     - In `_collect_now(lib, run)` for `hybrid`: automatically scan `inbox/*.zip` for any returned ZIPs matching the run (collecting & archiving each accepted ZIP without prompting unless unmatched), then run `lib.collect(run, None)` (if web-published) or `lib.apply(run)` so one click collects ZIP + Web + local Agent batches non-destructively!

---

## 4. Verification Matrix (Keep Hosted CI Pinned at 43 Suites)

All new & restored tests live inside **`tests/test_story_workflow_headless_contract.py`**:
1. **Restore 16 clipped `AUD-12` lines** in `StoryPacketHardeningTests::test_numeric_and_blank_meta_nameplates_warning_and_literal_wrap_roundtrip` (`doc.break_char == "\\n"`, `story_apply.inject()`, `to_binary()`, `from_binary()`, zero physical LF).
2. **Add E2E Web partial-collect test** (real bare-git repo: 2 episodes sent via `web`, 1 healthy + 1 wire-echo defect returned in `results/`, `collect --run` installs healthy episode, quarantines defective episode to `isolation.json` with preserved lines, returns exit `2`).
3. **4-Mode & Arc-Preserving Partitioning tests:**
   - `partition_episodes()` keeps arcs intact, splits oversized arcs cleanly, rejects bad `batch_size` (`0`, `-1`, `501`, `True`), zero truncation on large lists (e.g., 35 episodes -> `b01..b04`, sum == 35).
   - `--via hybrid` CLI dispatch creates isolated `exchange/<run>/b01/`, `b02/`, ... (each with `ASSIGNMENT.json`, `worker.py`, `AGENTS.md`, `PROMPT.txt`, `packets/`, `results/`) AND paired `zips/<run>/b01.zip`, `b02.zip`, ... (plus `--web-publish` bare-git test).
   - Multi-ZIP `--via zip --batch-size 2` partitions without truncation while default single-ZIP path stays backward-compatible.
   - `retry-isolated --via hybrid` pre-seeds `.ckpt_<sid>.json` in the Hybrid batch folder and paired ZIP.
4. **Non-Destructive Mid-Run Collect & Apply test (Hybrid):**
   - 2-batch Hybrid run (`b01`: ep 1; `b02`: ep 2):
     - Agent completes `b01` (`results/1000001.json`); `b02` has an active in-progress `_out.txt` and partial `.ckpt_1000002.json` (not finished).
     - Mid-run `apply` installs `1000001` cleanly (`exit 2`), keeps run `active=True`, preserves `b02/_out.txt` and `b02/results/.ckpt_1000002.json` byte-identical, and updates `story_dashboard.html` showing `b01` Installed and `b02` Pending!
     - Returning `b02` via ZIP `collect --zip` installs `1000002` (`exit 0`) and marks run `completed`!
5. **Full-Queue Zero-Truncation HTML Dashboard tests (`core/story_dashboard.py`):**
   - Renders 100% of 50+ episodes & all Hybrid batches (zero truncation), escapes `<script>` / `</script>` safely, includes filter controls (`All`/`Installed`/`Ready`/`Pending`/`Isolated`/`Held`) + search input + batch copy actions, stays backward-compatible with minimal snapshots, and passes fresh-process Rule 22 (`core`, `core.story_dashboard`, `core.story_workflow` load neither `tkinter` nor `UnityPy`).
