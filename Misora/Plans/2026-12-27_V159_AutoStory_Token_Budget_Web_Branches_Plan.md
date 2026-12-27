# Implementation Plan (Execution-Ready — Deep Seam & Hole Audit) — `v1.5.9`: Auto Story Phase 4 (Configurable Token-Budget Batching Across Hybrid/ZIP/Web, Zero-Conflict/Zero-Merge Web Worker Branches, Direct Block `.txt` Replies, & Ready-to-Paste Full-Queue Dashboard)

- **Author:** Lead Web AI (Gemini) — **Audited directly against live `ImaterialC/Misora-Editor` @ `main@050813f5` (`v1.5.8`, PR #79) with 8 concrete holes identified and closed upfront so Smart Agent (Astra) can implement directly (`Mode: Tidak perlu Plan`) without extra rotation.**
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main@050813f56e4101a85d2d9bca72c301484c98d0b4` (`v1.5.8`, PR #79 merged, 43 Hosted CI suites).
- **Target Version (`DEC-31`):** **`1.5.9`** (`__init__.py`; compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **Auto Story Evolution:**
  - `v1.5.6` (`52e933f5`): Kyouka `v1.0.148` CDN sync/download + `AUD-05` durable receipts + `AUD-22`/`AUD-12` hardening.
  - `v1.5.7` (`4c00e48b`): Mimi-style `@batch/@<id>/@hold/@end` block worker protocol, job-local `AGENTS.md`, `WIRE_ECHO_LEAK`, per-slot/episode isolation + `retry-isolated`, auto-wrap font fix.
  - `v1.5.8` (`050813f5`): 4-mode dispatch (`Agent / Hybrid / ZIP / Web`), flat episode-count Hybrid batches, non-destructive mid-run collect/apply, and full-queue HTML dashboard.
  - **`v1.5.9` (THIS PLAN — Operational Polish & Scale Hardening):** Eliminates every remaining real-world friction point discovered when scaling to dozens/hundreds of parallel workers across Hybrid, ZIP, and Web.

---

## 1. Real-World Friction & Holes Found in `v1.5.8` (All 8 Closed Here)

| # | Hole / Friction in `v1.5.8` | Root Cause in Live Code (`050813f5`) | Exact Fix in `v1.5.9` |
|---|---|---|---|
| **H1** | **Fixed episode count (`--batch-size 10`) ignores episode length → causes token decomposition / context compaction** | `partition_episodes()` counts episodes only; a 350-line boss/climax episode and a 15-line intro are weighted identically. No token-budget config exists. | Add deterministic stdlib `estimate_episode_tokens(packet)` + arc-preserving `partition_episodes_by_tokens()` driven by configurable `misora_config.json["story_workflow"]` budgets (`hybrid_batch_tokens=45000`, `zip_batch_tokens=30000`, `web_batch_tokens=25000`, valid `4000..500000`). **Agent** remains 100% single prompt / single session. |
| **H2** | **Single oversized episode could break or get dropped if `> batch_tokens`** | Naive budget partitioning would error or split an episode if 1 episode alone exceeds `batch_tokens`. | Never drop or split an episode: place any single episode exceeding `batch_tokens` into its own dedicated 1-episode batch (`oversized=True` metadata badge on dashboard) so completing all batches is **guaranteed 100% complete** without starting over. |
| **H3** | **`Web` and default `ZIP` do not auto-batch by token budget** | In `v1.5.8`, `via == "web"` never batched (1 huge folder), and `via == "zip"` without `--batch-size` emitted 1 huge archive. | Auto-batch **`hybrid`**, **`zip`**, and **`web`** by their respective config token budgets so **all 4 modes display 100% of batches on one HTML dashboard**. Preserve backward-compatible single-archive/single-folder paths when a small `zip`/`web` run fits in 1 batch! |
| **H4** | **Parallel Web workers collide on `main` (409 race) AND opening PRs would force hundreds of manual Merge clicks** | `v1.5.8` instructs every Web worker to commit directly to `main`, and `_web_results()` only reads `HEAD` of `main` via `git pull --ff-only`. | Assign every Web/Hybrid batch its own dedicated remote branch **`misora/<run>/<bid>`** (branched from `main`, single `push_files` commit, **NO PR required**, zero 409 push collisions across 100+ parallel workers). `collect` automatically runs `git fetch` on `refs/heads/misora/<run>/*` AND `refs/heads/main`, reading results directly from Git refs — **zero manual merge clicks!** |
| **H5** | **Dirty `D:\A` checkout blocks `collect` from reading Web results** | `Library.web()` calls `_validate_web_repo()` which rejects uncommitted changes (`git status --porcelain`) or non-`main` branch even during read-only `collect`. | Split Web repo validation: keep strict clean-`main` check for `send` / `publish-web` (write), while **`collect` uses read-only Git object reads** (`git fetch` + `git ls-tree -r -l -z <ref>` + `git show <ref>:<path>`) that NEVER touch the working tree, index, or `HEAD`! Also check blob size (`<= LIMIT`) and reject symlinks (`120000`) BEFORE reading bytes. |
| **H6** | **Web AI & No-Python ZIP workers forced to write raw JSON (breaks easily on dialogue quotes `"..."`)** | `DIRECT` prompt requires `{"version":4,"lines":{"1":"..."}}`; `parse_block_reply()` requires `@batch <8-hex>` which Web/No-Python workers never see. | Add `parse_direct_block_reply()` + `decode_episode_reply()` in standalone `core/story_worker.py` supporting direct `.txt` episode replies (`@v4` / `@<id>` / `@hold <id>` / `@end`, `@@` escape) alongside v4 `.json` (100% backward-compatible). Update `_read_zip()`, `_web_results()`, and `_import_reply()` to accept both `.txt` and `.json`, rejecting conflicting `.txt`+`.json` pairs for the same episode. |
| **H7** | **Dashboard cards lack ready-to-paste `Copy Web Prompt` & `Copy ZIP Prompt` buttons, and lose track of dispatched batches across reloads** | `v1.5.8` stores only 1 `prompt` per batch (Agent prompt) and emits bare `Copy Web URL` / `Copy ZIP Path`. | Generate exact, 1-click ready-to-paste **`Copy Agent Prompt`**, **`Copy ZIP Prompt`**, and **`Copy Web Prompt`** dynamically in `handoff()` (keeping `.local/<run>.json` tiny even at 500+ batches!), plus secondary path copy buttons, per-batch `~Nk tok` badge, batch filter (`All / Action needed / Done`), and browser `localStorage` `Dispatched` toggle so you always know which of 100 batches have already been sent. |
| **H8** | **Hybrid `--web-publish` defaults to `N` and cannot be enabled later if skipped or if `D:\A` was dirty at dispatch time** | Launcher asks `[y/N]` defaulting to No; forgetting means full resend. | Default Hybrid Web publishing to **ON** whenever `web_repo_dir` is configured (with `--no-web-publish` opt-out; launcher prompt `[Y/n]`). If auto-enabled Web publish hits a dirty/offline `D:\A`, warn clearly and still succeed with local Agent + ZIP batches! Add **`publish-web --run <id>`** so any existing Hybrid run can publish its batches to Web later without disturbing live Agent folders/checkpoints. |

---

## 2. Settled Product & Governance Decisions (D1–D10)

- **D1 (Version & Scope):** Bump `__init__.py` to `"1.5.9"`. Touch ONLY `core/story_worker.py`, `core/story_workflow.py`, `core/story_dashboard.py`, `tests/test_story_workflow_headless_contract.py`, and docs/N-4. Zero edits to `misora.py`, `ui/**`, `core/story_ast.py`, `core/adv_*`, `core/story_kyouka.py`, `core/story_apply.py`, `core/glossary_v4/**`, `assets/icons/**`, or `story.bat`.
- **D2 (Core Mode Invariants — Never Violated):**
  - **`agent`:** ALWAYS 100% of selected episodes in **1 prompt, 1 folder, 1 session**. Reject `--batch-size` and `--batch-tokens` on `--via agent`.
  - **`hybrid`:** Breaks the Agent workload into parallel sessions by `hybrid_batch_tokens` (default `45000`) to avoid token decomposition/compaction. Emits **100% of batches (`b01..bNN`)** on one dashboard with paired Agent folder + ZIP + Web (auto-enabled when `web_repo_dir` is set unless `--no-web-publish`).
  - **`zip`:** Batches by `zip_batch_tokens` (default `30000`). If 1 batch suffices and `--batch-size` is unset, keeps single `<run>-<hex>.zip` (backward-compatible); if 2+ batches, emits `zips/<run>/b01.zip..bNN.zip` with **100% of batch cards** on one dashboard.
  - **`web`:** Batches by `web_batch_tokens` (default `25000`). If 1 batch suffices and `--batch-size` is unset, keeps `Misora/<run>/<nonce>/` (backward-compatible) with branch `misora/<run>/b01`; if 2+ batches, emits `Misora/<run>/<nonce>/b01..bNN/` in ONE commit on `main`, each with its own branch `misora/<run>/<bid>`, and **100% of batch cards** on one dashboard.
- **D3 (Configurable Token Budgets):**
  - Persist optional keys inside `misora_config.json["story_workflow"]` (preserved automatically by `misora.py:_save_user_prefs`):
    - `hybrid_batch_tokens` (default `45000`)
    - `zip_batch_tokens` (default `30000`)
    - `web_batch_tokens` (default `25000`)
  - Validated strictly as `type(v) is int and 4000 <= v <= 500000` (`MIN_BATCH_TOKENS = 4000`, `MAX_BATCH_TOKENS = 500000`).
  - Expose via `story.bat config --hybrid-batch-tokens N --zip-batch-tokens N --web-batch-tokens N`, per-run `--batch-tokens N` override (mutually exclusive with `--batch-size`), and interactive launcher `5. Settings / Paths -> Token budgets`.
- **D4 (Deterministic Pure-Stdlib Token Estimator):**
  - Add `estimate_episode_tokens(packet: Mapping[str, Any]) -> int` in `core/story_workflow.py` (pure stdlib, zero external tokenizer dependencies):
    - For every line in `packet["lines"].values()`: count CJK/kana chars (`>= 0x3000`) at `1.0` token each + ASCII/other chars at `0.25` tokens each, multiplied by `2.2` (covering source prompt + English reply + slot markup).
    - Add context payload overhead (`speakers`, `terms`, `term_rules`, `tokens`, `meta`, `arc_overview`) estimated as `len(worker.encode(ctx_part)) // 3`.
    - Add fixed per-episode framing (`300` tokens), minimum `500` tokens per episode.
  - Add `BATCH_OVERHEAD_TOKENS = 1500` subtracted/accounted when packing episodes into a batch budget (effective capacity `max(1000, batch_tokens - BATCH_OVERHEAD_TOKENS)`).
  - Store `est_tokens` per batch in `record["batches"][bid]` so the dashboard displays `~Nk tok` without re-reading packet files.
- **D5 (Zero-Conflict Web Worker Branch Protocol — No PRs, No Manual Merge):**
  - Target branch per batch: `f"misora/{run}/{bid}"` (or `f"misora/{run}/b01"` for single-batch `web`).
  - Web prompt instructs the Web AI explicitly:
    1. Read `packets/*.json` on `main` at `<prefix>`.
    2. Create branch `misora/<run>/<bid>` from `main` (never commit directly to `main`, never open a PR!).
    3. Write one UTF-8 `.txt` block reply per episode under `<prefix>/results/<id>.txt` using `@v4`, `@1` + English line, ..., `@end` (or `.json` v4) and commit all results in **one `push_files` call** on branch `misora/<run>/<bid>`.
  - `collect` fetches BOTH `refs/heads/main:refs/remotes/origin/main` AND `refs/heads/misora/<run>/*:refs/remotes/origin/misora/<run>/*` (handling 0 matching worker branches cleanly without error!) and reads committed blobs via `git ls-tree -r -l -z` + `git show <ref>:<rel>` **strictly read-only** (works even when `D:\A` has uncommitted local edits or is checked out on another branch!).
  - Backward-compatible fallback: `_web_results()` ALSO inspects `refs/remotes/origin/main` so any worker that committed directly to `main` (or legacy `v1.5.8` runs/tests) still collects seamlessly!
  - Divergence guard: if BOTH `origin/misora/<run>/<bid>` and `origin/main` contain a reply for the same episode with **different bytes**, check `git merge-base --is-ancestor origin/main origin/misora/<run>/<bid>` — if worker branch descends from `main`, prefer the worker branch; if `origin/main` descends from worker branch, prefer `main`; if they truly diverged with differing content, fail closed on that episode (`"conflicting web results across main and worker branch"`) without halting healthy episodes!
- **D6 (Direct Block `.txt` Episode Replies for Web & No-Python ZIP):**
  - Extend standalone `core/story_worker.py` (keeping 0 `core.*` imports!) with:
    - `parse_direct_block_reply(text: str) -> dict`: accepts optional `@v4` header, then `@<id>` + 1 non-empty line or `@hold <id>` + 1 non-empty reason line, terminated by required `@end` (with `@@` -> `@` unescaping, rejecting bare CR/NUL, `@batch`, duplicate IDs, multi-line bodies, missing `@end`, or trailing non-whitespace after `@end`). Returns `{"version": 4, "lines": {...}}` (plus `"hold": {...}` when holds are present).
    - `decode_episode_reply(data: bytes) -> dict`: size-bounded `<= LIMIT`; dispatches to `decode(data)` if first non-whitespace byte is `{`, else `parse_direct_block_reply(data.decode("utf-8"))`.
  - When a direct block reply contains `"hold"`, `_import_reply()` routes it cleanly into `rejected[sid]` (`audit_partial` salvages all valid lines into `isolation.json` with hold reasons as hints, never installing a partial episode!).
  - Both `_read_zip()` and `_web_results()` accept `results/<file>.txt` and `results/<file>.json` (rejecting conflicting `.txt` + `.json` for the same file unless canonically identical).
- **D7 (Dynamic Ready-to-Paste Prompts & Compact Run State):**
  - Do NOT duplicate 3 full prompt strings into every batch entry of `.local/<run>.json` (which would bloat run JSON at 200+ batches).
  - Add pure helper `_batch_prompts(run, family, *, folder=None, zip_path=None, web_slug=None, web_prefix=None, web_branch=None)` called by `send()` (when writing `PROMPT.txt` into folders/ZIPs/Web) AND by `handoff()` (when rendering `story_dashboard.html`).
  - Keep `record["batches"][bid]` compact: `{"ids", "est_tokens", "oversized", "agent_hash", "zip_hash", "folder", "zip", "web_prefix", "web_branch", "web_url"}`.
- **D8 (`publish-web --run <id>` & Safe Hybrid Default Web Publish):**
  - Add `"publish-web"` to CLI `action` choices (also accessible from launcher Option `1` active-run action menu `W Publish batches to Web`).
  - On an existing `hybrid` run that was created without Web batches (or where auto Web publish was skipped because `D:\A` was dirty/offline), `publish-web --run <id>` publishes all unfinished batches to `Misora/<run>/<nonce>/<bid>/` in ONE commit on `main`, updates `record["exchange"]` and per-batch `web_prefix`/`web_branch`/`web_url`, and refreshes `story_dashboard.html` — touching **zero** local `exchange/<run>/<bid>/` Agent files or `.ckpt_*` checkpoints!
  - On `new`/`resume`/`retry-isolated` with `--via hybrid`:
    - `--web-publish`: required (fail closed if `web_repo_dir` missing/dirty/offline).
    - `--no-web-publish`: skip Web publish.
    - Neither flag + `web_repo_dir` configured: attempt Web publish automatically; if `_validate_web_repo` or push fails due to dirty repo/offline, print warning + continue cleanly with Agent + ZIP batches (`publish-web` remains available later).
- **D9 (Dashboard Polish — Zero Caps, Ready-to-Paste & `Dispatched` Tracking):**
  - Every batch card shows: batch ID (`b01`), episode count + ID range, `~Nk tok` pill (plus amber `Oversized` pill if single episode exceeded budget), per-batch status pills (`Installed / Ready / Pending / Isolated / Held`), **`Dispatched` toggle** (auto-marked when clicking any `Copy * Prompt` button, persisted in `localStorage` under `misora_sent_<run>` with `try/catch` safety), **1-click `Copy Agent Prompt` / `Copy ZIP Prompt` / `Copy Web Prompt`** (never locked!), secondary `Copy Folder` / `Copy ZIP Path` / `Copy Web URL`, and collapsible prompt preview (switching cleanly or showing active lane prompts).
  - Batch filter buttons (`All batches`, `Action needed`, `Done`) + existing episode status filters & search.
- **D10 (43-Suite Lock, Rule 22 & Standalone Worker):**
  - Keep Hosted CI pinned at **43 suites** (add all new tests in `tests/test_story_workflow_headless_contract.py`).
  - Preserve Rule 22 (`import core; import core.story_worker; import core.story_dashboard; import core.story_workflow` loads neither `tkinter` nor `UnityPy`).
  - Keep `core/story_worker.py` 100% standalone pure stdlib (zero `core.*` imports).

---

## 3. Concrete File-by-File Implementation Guide

### 3.1 `[MODIFY]` `core/story_worker.py` (Standalone Pure Stdlib — Zero `core.*` Imports)

- Add `parse_direct_block_reply(text: str) -> dict`:
  - Strips UTF-8 BOM, normalizes `\r\n` -> `\n`, rejects bare `\r` or `\0`.
  - Scans first non-blank line:
    - If `row.rstrip(" \t") == "@v4"`: consume header.
    - Reject `@batch ...` explicitly (`"expected direct @v4 episode reply, not @batch"`).
    - Otherwise treat the first non-blank line as the first `@<id>` / `@hold <id>` marker.
  - Loop lines until `@end`:
    - `@end`: reject any non-blank trailing lines; return `{"version": 4, "lines": lines}` (plus `"hold": holds` if `holds` is non-empty).
    - `@(hold )?([1-9][0-9]*)[ \t]*`: reject duplicate IDs across `lines`/`holds`; read next line as body; reject empty or unescaped single `@`; unescape `@@` -> `@`.
  - Missing `@end` -> `raise ValueError("missing @end")`.
- Add `decode_episode_reply(data: bytes) -> dict`:
  - Reject `len(data) > LIMIT`.
  - If `data.removeprefix(b"\xef\xbb\xbf").lstrip().startswith(b"{")`: return `decode(data)`.
  - Else: return `parse_direct_block_reply(data.decode("utf-8"))`.
- Keep `parse_block_reply()`, `decode_reply()`, `read_reply()`, `audit()`, `audit_partial()`, and `run_worker()` 100% backward-compatible.

### 3.2 `[MODIFY]` `core/story_workflow.py`

1. **Config & Token Budget Constants:**
   - `DEFAULT_HYBRID_BATCH_TOKENS = 45000`, `DEFAULT_ZIP_BATCH_TOKENS = 30000`, `DEFAULT_WEB_BATCH_TOKENS = 25000`.
   - `MIN_BATCH_TOKENS = 4000`, `MAX_BATCH_TOKENS = 500000`, `BATCH_OVERHEAD_TOKENS = 1500`.
   - `_TOKEN_BUDGET_KEYS = ("hybrid_batch_tokens", "zip_batch_tokens", "web_batch_tokens")`.
   - `validate_batch_tokens(value: int, *, field: str = "batch_tokens") -> int`.
   - Add `hybrid_batch_tokens`, `zip_batch_tokens`, `web_batch_tokens` fields (with defaults) to `WorkflowPaths`, `normalize_workflow_config()`, `save_workflow_config()`, and `resolve_workflow_paths()`.
   - Add `Token budgets` submenu inside `_settings()` so users can edit all 3 token budgets interactively from `story.bat` Option `5`.

2. **Token Estimator & Arc-Preserving Partitioner:**
   - `estimate_episode_tokens(packet: Mapping[str, Any]) -> int` (deterministic pure-stdlib calculation per D4).
   - `partition_episodes_by_tokens(ids, family, token_map, *, batch_tokens) -> list[tuple[str, list[str], int, bool]]` returning `[(bid, batch_ids, est_tokens, oversized), ...]`:
     - Effective episode budget `cap = max(1000, batch_tokens - BATCH_OVERHEAD_TOKENS)`.
     - Group sorted `ids` by `_group_key(sid, family)`.
     - Pack complete arcs when they fit in current batch or a fresh batch; if an arc exceeds `cap`, pack episodes sequentially into consecutive batches; if any single episode has `tok > cap`, give it its own 1-episode batch marked `oversized=True` (`est_tokens = tok + BATCH_OVERHEAD_TOKENS`).
     - Guarantee: `[sid for _, b, _, _ in out for sid in b] == sorted(ids)` (100% coverage, zero truncation!).
   - Keep existing `partition_episodes(ids, family, *, batch_size=10)` intact for `--batch-size` override & existing test compatibility.

3. **Prompt Builders (`_batch_prompts` & Direct Block `DIRECT_BLOCK`):**
   - Update `DIRECT` prompt for Web & No-Python ZIP to recommend clean `.txt` block replies (`@v4` / `@1` / English / `@end`, `@@` escape, `@hold <id>` for blocking questions) while noting v4 `.json` remains accepted!
   - Add `_web_prompt(base_prompt, slug, prefix, branch)`:
     ```text
     Read packets in ASSIGNMENT.json order from {slug} branch main at {prefix}.
     Create branch {branch} from main (do NOT commit to main and do NOT open a PR).
     Commit one UTF-8 file per episode at {prefix}/results/<id>.txt in ONE push_files call:
     @v4
     @1
     English translation
     @end
     (Use @hold <id> + short reason for blocking questions; escape leading @ as @@; v4 .json also accepted.)
     ```
   - Add `_batch_prompts(...)` returning `{"agent": ..., "zip": ..., "web": ...}` dynamically for `send()`, `publish_web()`, and `handoff()`.

4. **Read-Only Web Collection Across Worker Branches (`_validate_web_repo`, `_web_results`):**
   - Add `require_clean_main: bool = True` to `_validate_web_repo(...)` and `Library.web(*, write: bool = True)`:
     - When `write=True` (`send`, `publish_web`): keep strict clean working tree, `main` branch, `_sync_web_repo()`, and `0` unpushed commits check.
     - When `write=False` (`collect`): verify `web_repo_dir` is a valid non-reparse Git repo not overlapping protected roots with a valid `origin` remote — **do NOT require clean working tree or `HEAD == main`!**
   - Update `_web_results(self, run, names)` to yield `(name, blob_bytes, source_ref)` purely from Git objects:
     1. Run `_git(repo, "fetch", "origin", "refs/heads/main:refs/remotes/origin/main", timeout=60)`.
     2. Run `_git(repo, "fetch", "origin", f"refs/heads/misora/{run}/*:refs/remotes/origin/misora/{run}/*", timeout=60)` (catching non-zero only if zero refs match — verify via `for-each-ref`!).
     3. Enumerate candidate refs: `refs/remotes/origin/main` + any fetched `refs/remotes/origin/misora/<run>/<bid>`.
     4. For each ref, run `_git(repo, "ls-tree", "-r", "-l", "-z", ref, "--", prefix)` and parse `(mode, obj_type, sha, size_str, relative)` strictly:
        - Accept only `mode in ("100644", "100755")`, `obj_type == "blob"`, `0 < size <= worker.LIMIT`.
        - Accept only `results/<stem>.txt` or `results/<stem>.json` where `<stem>.json` is in `names` and matches the folder's batch (`bid`).
        - Enforce worker-branch scoping: `origin/misora/<run>/<bid>` may only contribute to batch `<bid>` (or single-batch `b01`).
     5. Read blob bytes via `_git_bytes(repo, "show", f"{ref}:{relative}")` (raw bytes helper without UTF-8 lossy coercion!).
     6. Resolve `.txt` vs `.json` and `worker-branch` vs `main` cleanly per D5/D6!

5. **4-Mode `send()`, `publish_web()`, `_read_zip()`, `_import_reply()`, & CLI/Launcher:**
   - Update `_dispatch_options(via, batch_size, batch_tokens, web_publish, no_web_publish)`:
     - Reject `batch_size is not None and batch_tokens is not None`.
     - Reject `(batch_size is not None or batch_tokens is not None)` when `via == "agent"`.
     - Reject `web_publish and no_web_publish`.
     - Reject `(web_publish or no_web_publish)` when `via != "hybrid"`.
   - In `Library.send()`:
     - For `hybrid` / `zip` / `web`, compute `token_map = {sid: estimate_episode_tokens(packet_obj)}` and partition by explicit `batch_size` OR configured/explicit `batch_tokens` (`hybrid_batch_tokens` / `zip_batch_tokens` / `web_batch_tokens`).
     - Keep single-ZIP / single-Web compatibility when `via in ("zip", "web")` and `len(groups) == 1` and `batch_size is None`; otherwise emit full `batches` (`b01..bNN`) on `record`.
     - For `hybrid`: auto-enable Web when `self.paths.web_repo_dir` is set and not `no_web_publish`; if auto-enabled (not explicit `--web-publish`) and Web preflight/push fails, warn and continue with local Agent + ZIP!
   - Add `Library.publish_web(run)`: publishes unfinished batches of an existing `hybrid` run to `Misora/<run>/<nonce>/<bid>/` in one commit without touching `exchange/<run>/`, updates `record`, and calls `handoff(run)`.
   - Update `_read_zip()` to accept both `results/<file>.json` and `results/<file>.txt` (and `results/.ckpt_<file>.json`), rejecting conflicting `.json`+`.txt` for the same episode unless canonically identical.
   - Update `_import_reply()` to use `worker.decode_episode_reply(data)`, routing any `"hold"` entries from a direct `.txt` block reply cleanly into `rejected[sid]` (quarantine with preserved valid lines) instead of installing!
   - CLI `main()`: add `"publish-web"` action, `--batch-tokens`, `--no-web-publish`, `--hybrid-batch-tokens`, `--zip-batch-tokens`, `--web-batch-tokens`.
   - Launcher `_choose_dispatch()` & `_menu()`: show current token budget default in prompt (`Token budget [default 45000] >`), default Web publish `[Y/n]` to `Y` in Hybrid when `web_repo_dir` is set, and add `W Publish batches to Web` to active-run menu when a Hybrid run has no Web batches yet.

### 3.3 `[MODIFY]` `core/story_dashboard.py`

- Keep strict CSP, zero external requests, zero `innerHTML`, `<`/`>` JSON escaping, and minimal-snapshot backward compatibility.
- Add batch filter controls (`All batches`, `Action needed`, `Done`) above `#batches`.
- Render per-batch `~Nk tok` badge, `Oversized` warning badge (when `b.oversized`), and `Dispatched` pill + toggle backed by `localStorage` (`misora_sent_<run>`, wrapped in `try/catch`).
- Render distinct, always-unlocked prompt copy buttons per batch:
  - `Copy Agent Prompt` (uses `b.agent_prompt || b.prompt`, marks `Dispatched`)
  - `Copy ZIP Prompt` (uses `b.zip_prompt`, marks `Dispatched`)
  - `Copy Web Prompt` (uses `b.web_prompt`, marks `Dispatched`)
  - Secondary path buttons: `Copy Folder`, `Copy ZIP Path`, `Copy Web URL`
  - Expandable `View prompts` showing available Agent / ZIP / Web prompts cleanly.
- Keep full-queue episodes table (100% of episodes, zero cap) with status filter buttons and instant search.

---

## 4. Verification Matrix (Keep Hosted CI Pinned at 43 Suites)

All new tests live in **`tests/test_story_workflow_headless_contract.py`**:
1. **Token Estimation & Config Persistence:**
   - `estimate_episode_tokens()` scales monotonically with JP/EN dialogue length and glossary/speaker context.
   - `hybrid_batch_tokens`, `zip_batch_tokens`, `web_batch_tokens` persist cleanly in `misora_config.json`, validate `4000..500000`, reject `bool`/`float`/out-of-range, and work via `config` CLI.
   - `partition_episodes_by_tokens()` keeps arcs intact when they fit, splits oversized arcs cleanly, places a single oversized episode in its own 1-episode `oversized=True` batch with **zero episodes dropped**, and handles `--batch-tokens` vs `--batch-size` mutual exclusion + `--via agent` rejection.
2. **Direct Block `.txt` Replies (Web & No-Python ZIP):**
   - `parse_direct_block_reply()` / `decode_episode_reply()`: `@v4` + `@1..@N` + `@@` unescaping + `@end`; rejects `@batch`, missing `@end`, duplicates, bare CR/NUL; routes `@hold <id>` into `isolation.json` while preserving healthy lines; rejects conflicting `.txt`+`.json` pairs.
3. **Zero-Conflict Web Worker Branches + Dirty-Checkout `collect`:**
   - Bare-git E2E test with 2-batch Web/Hybrid run (`b01`, `b02`):
     - Push `results/1000001.txt` on branch `misora/<run>/b01` and `results/1000002.txt` on branch `misora/<run>/b02` **without merging either branch into `main`**.
     - Dirty the local `web_repo` checkout (uncommitted file + checked out on an unrelated branch `scratch`).
     - Run `collect --run <run>`: verifies BOTH episodes collect directly from `origin/misora/<run>/b01` & `b02` and install cleanly (`exit 0`), leaving the dirty working tree & `scratch` branch 100% untouched!
     - Test branch-vs-main fallback (commit on `main` still collected) and diverged conflicting content (fail-closed without blocking healthy episodes), plus symlink/oversized blob rejection via `ls-tree -l`.
4. **All 4 Modes 100% Full-Queue + `publish-web`:**
   - Multi-batch `web` (via `--batch-tokens`) emits `b01..bNN` in 1 commit on `main` + all batch cards on dashboard.
   - Multi-batch `zip` (via `--batch-tokens`) emits `b01.zip..bNN.zip` + all batch cards with `Copy ZIP Prompt`.
   - Hybrid auto-Web fallback when `web_repo_dir` is dirty (warns, still creates Agent+ZIP batches) followed by `publish-web --run <id>` after cleaning repo (adds Web URLs/prompts without touching live Agent `_out.txt`/`.ckpt_*`).
5. **Dashboard Full-Queue & Ready-to-Paste Controls:**
   - Verifies `Copy Agent Prompt`, `Copy ZIP Prompt`, `Copy Web Prompt`, `~Nk tok`, `Oversized`, `Dispatched` (`localStorage`), batch filters, 100% of batches & episodes (zero cap), `<`/`>` XSS escaping, minimal-snapshot compatibility, standalone `core/story_worker.py` (0 `core.*` imports), and Rule 22 fresh-process import isolation.
