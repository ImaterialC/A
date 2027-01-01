# Misora/Reviews/v169_audit/2027-01-01_Seg13_AutoStory_Workflow_Dispatch_Web_Qwen.md

**Auditor:** Qwen · **Date:** 2027-01-01 · **Target:** `ImaterialC/Misora-Editor` @ `main` `8ced16c5a67a0bab8b144685a136009941e8a8e9` (declared `v1.6.9`; tag itself not independently verified)
**Segment:** 13 — AutoStory Workflow / Dispatch / Web (+ parallel / reset / resilience / progress)
**Commit context (PROVEN-IN-SANDBOX):** `8ced16c "update"` on parent `6ec7f0a "Commit (#86)`; repo `pushed_at=2026-12-31T23:42:56Z`, size ≈ 19,075 KB (GitHub API).

---

## 0. COVERAGE & INTEGRITY LEDGER (read this before weighting any finding)

**Verdict banner: PARTIAL AUDIT.** Sandbox tool quota was exhausted during environment provisioning (flaky egress: `raw.githubusercontent.com` connection-resets, stalled large git fetches, one full sandbox state wipe). All seven target files were eventually materialized and **hash-verified**, but **line-by-line reading completed only for `story_reset.py` L1–180**, plus a full static import-scan of all seven files. **None of the three behavioral probe families were executed.** There are therefore **zero `PROVEN-IN-SANDBOX` behavioral findings** in this report; that label is used only for structural facts actually computed in-sandbox on verified bytes. Absence of P0/P1 below is **not** evidence of their absence in the unread ~94% of scope.

| File | Bytes | Lines | Blob SHA-1 vs git tree @8ced16c5 | Read coverage |
|---|---:|---:|---|---|
| `core/story_parallel.py` | 18,615 | 473 | MATCH | import-scan only |
| `core/story_reset.py` | 17,110 | 361 | MATCH | **L1–180 read** (49.9%) |
| `core/story_resilience.py` | 12,099 | 341 | MATCH | import-scan only |
| `core/story_progress.py` | 10,832 | 302 | MATCH | import-scan only |
| `core/story_web.py` | 65,286 | 1,450 | MATCH (`a79ab8bf72…`) | import-scan + verified index |
| `core/story_dispatch.py` | 70,827 | 1,498 | MATCH (`e23dcdcd53…`) | import-scan + verified index |
| `core/story_workflow.py` | 100,261 | 1,839 | MATCH (`ce4ba66200…`) | import-scan + verified index |

**PROVEN-IN-SANDBOX (structural):**
- All 7 files re-hashed as `sha1("blob <len>\0"+content)` and matched against `git ls-tree 8ced16c5 core/` — no transport tampering, no drift.
- The three monolith blobs are **byte-identical** between slice commit `83794b7d0d3e` and audit commit `8ced16c5` (`git rev-parse <sha>:<path>` equality). Therefore every symbol/line-span in the Riri slice indexes is **valid for the audit commit**; index-derived citations below are trustworthy as to *location and size*, not as to *behavior*.
- Static import-scan of all 7 files: **zero direct third-party imports** (no UnityPy, no requests) in the audited files themselves; UnityPy can only enter via out-of-scope deps (`bundle_io`, `story_packet`, `installed_bundles`, …). The "no UnityPy" probe constraint is satisfiable by stubbing those leaves.
- `story_progress.py` imports only `shutil/sys/threading/time/contextlib`; `story_resilience.py` only stdlib (`ctypes/sqlite3/threading/…`) + `.story_files`. Both are clean leaves.

**NOT AUDITED (behavioral register — carried to next segment):**
- Probe 1: Git-First bare push, API fallback, remote GitHub cleanup on Reset, stale-dashboard guard, push/fetch race & conflict recovery (`story_web` L239–406, L819–928, L1117–1450; `story_reset` L181–361).
- Probe 2: `aXX`/`wXX` budget decoupling, Hybrid/Agent/ZIP/Web dispatch, dry-run collect, retry isolation, partial-reply preservation on cancel/reset, prompt/worker token bloat (`story_dispatch` L63–381, L687–888, L891–1498; `story_parallel` bodies).
- Probe 3: `send/collect/apply/remove/reset` transitions, corrupted reply/ZIP/Git-blob handling, non-destructive mid-run collection (`story_workflow` L718–864, L978–1556; `story_resilience`, `story_progress` bodies).

---

## 1. BUG (P0/P1/P2)

No P0/P1 observed **within read coverage**. All findings below are from `story_reset.py` L1–180 (the planning half); the locked-execution half (L181–361) was not read, so downstream impact is stated conditionally and marked as such.

### S13-B1 · P2 · SOURCE-OBSERVED — Corrupted active-run record silently drops the run from Reset scope; warning escapes the structured channel
- **Where:** `core/story_reset.py:153–167` `active_runs`; esp. L161–164 (`read_record` → `except (ValueError, OSError, StoryError, KeyError, TypeError)` → `print(...)` → `continue`), L165 (`version == 4 and active is True`).
- **Evidence:** An unreadable/corrupted `.local/<run>.json` record is skipped with a bare `print()` warning. The run then never appears in the `scope="active"` selection. `ResetPreview` carries structured `warnings` (L52) and `remote_warnings` (L55) fields, but this warning is emitted out-of-band to stdout and is not captured there.
- **Impact (conditional on unread L181–361):** if remote cleanup selection (`ResetPreview.remote_runs`, L54; `story_web.prune_remote_misora_runs`, index L1334–1450) is keyed on `active_runs()`, a corrupted record for a genuinely active run means its work entries and remote GitHub run refs survive Reset — orphaned remote state, and the operator gets no signal in the preview object that anything was skipped. A CLI/UI consumer rendering only `ResetPreview` sees a clean plan.
- **Fix:** route the skip into `ResetPreview.warnings` (or a dedicated `skipped_records` field); offer a fail-closed mode for `scope="active"` when any v4-shaped record is unreadable; consider quarantining the corrupt record instead of ignoring it.

### S13-B2 · P2 · SOURCE-OBSERVED — One anomalous workspace entry bricks the entire Reset plan (fail-closed DoS of the recovery path)
- **Where:** `core/story_reset.py:134–150` `_tree` (L137–138 type assertion; L147–148 `Protected file in job folder` raise) and `core/story_reset.py:174–180` `_work_entries` (L176–177 `_SINGLE_ZIP.fullmatch` → `_tree(directory=False)`; L178 `path.name in (*_RUN_FOLDERS, "inbox")` → `_tree(directory=True)`).
- **Evidence:** Any of the following raises `ValueError` and aborts the whole preview: a *file* named `jobs`/`zips`/`exchange`/`dashboards`/`inbox`; a *directory* named like `RUN-xxxxxx.zip`; any file named `DEFAULT_CONFIG_FILENAME` inside a run folder (L147–148). There is no per-entry error collection — planning is all-or-nothing.
- **Impact:** Fail-closed is the right safety default, but a single planted or accidentally-corrupt entry (e.g., a stray `jobs` file dropped by a crashed worker, or an adversary with work-dir write access) makes Reset — the *recovery* tool — unplannable for the entire scope until manual filesystem surgery. The error names the path but offers no quarantine/skip path.
- **Fix:** collect per-entry anomalies into `warnings` + a `blocked` list; keep hard-abort only for protected-name collisions (L147–148) and identity/type mismatches on *selected* targets; let the operator proceed on the clean subset.

### S13-B3 · P2 · SOURCE-OBSERVED (conditional) — Windows default-CDN protection hardcodes `D:\CDN`
- **Where:** `core/story_reset.py:96–102` `_roots`; L101–102 `if os.name == "nt": protected.append(Path(r"D:\CDN"))`.
- **Evidence:** The protected-path matrix correctly includes configured `paths.cdn_root` (L96), but the *unconfigured/default* safety net assumes the CDN lives on `D:`. The overlap guard (L103–110) is otherwise bidirectional and sound.
- **Impact (conditional):** only matters when `paths.cdn_root` is unset/misconfigured **and** the real asset root is not `D:\CDN` (e.g., `E:\CDN`, custom mount). Then a `work_dir` pointing at the real CDN root passes planning. This is a defense-in-depth gap, not a primary-guard failure — hence P2, conditional.
- **Fix:** derive the default from config/env or enumerate fixed drives; drop the drive-letter assumption (also flagged in OPINION as an environment-coupling smell).

### S13-B4 · P2 (minor) · SOURCE-OBSERVED — `bundles=True` selection asymmetries: hidden files deleted, hidden dirs preserved; empty bundle dirs never reclaimed
- **Where:** `core/story_reset.py:139–146` `_tree`.
- **Evidence:** The hidden/ignored-name skip (L140) sits inside the `if item.directory:` branch, so a hidden *file* like `.cache.unity3d` in a visible directory is yielded for deletion (L145–146) while everything under `.hidden/` is preserved. In bundles mode only `.unity3d` files are ever yielded — directories are never enumerated for removal, so installed-scope Reset leaves the empty directory skeleton behind.
- **Impact:** inconsistent hidden-artifact policy (surprising deletions vs surprising survivals); leftover-tree hygiene after `scope="installed"`. Low severity; no data-loss path observed (deletion of a hidden bundle is arguably intended).
- **Fix:** apply the hidden-name policy uniformly to files and directories; add a post-pass that removes now-empty bundle directories via the same identity-checked `_entry` machinery.

**Hypothesis register (NOT findings — for the next probe session):**
- H1: `_entry` directory identity is only `(dev, ino)` (L124, comment L123). A file *added* to a reviewed directory between preview and execute is absent from the postorder deletion list; if the executor unlinks only enumerated paths, the parent dir removal fails non-empty → possible mid-execution abort/partial reset. Verify against L181–361 (`_Undo`/journal interplay).
- H2: `_roots` L113 `checked(work/".local"/".lock")` discards its return; `checked()` semantics (validate-only vs create) live in unread `story_config`. Usage at L131/L180 (`checked(p).exists()`) suggests validate-only, which would make this a benign pre-check — confirm.
- H3: push/fetch race & conflict recovery between `_git_push_with_progress` (web L257–313) and `_fetch_web_refs` (web L848–873); non-fast-forward retry semantics unverified.
- H4: partial-reply preservation on cancel/reset via `sync_collected_episodes` (dispatch L1190–1228) and `_collect_dry_run` (L1305–1420) non-destructiveness — unverified.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

Locations below are from the Riri slice indexes @83794b7d, whose blob-identity to 8ced16c5 is **PROVEN-IN-SANDBOX**; sizes/spans are facts, behavioral verdicts are deferred where bodies were not read.

### S13-O1 · God-functions dominate the hot paths
`SOURCE-OBSERVED (index; blob-identity proven)`

| Symbol | Location | Span |
|---|---|---:|
| `send` | `core/story_dispatch.py:891–1187` | 297 L |
| `Library._apply_prepared` | `core/story_workflow.py:1146–1423` | 278 L |
| `Library.main` | `core/story_workflow.py:1590–1830` | 241 L |
| `Library.scan` | `core/story_workflow.py:257–495` | 239 L |
| `Library.dispatch` | `core/story_workflow.py:718–864` | 147 L |
| `_publish_packets` | `core/story_web.py:953–1088` | 136 L |
| `recover_isolations_stage0` | `core/story_dispatch.py:687–817` | 131 L |
| `_web_results` | `core/story_web.py:1159–1276` | 118 L |
| `prune_remote_misora_runs` | `core/story_web.py:1334–1450` | 117 L |
| `_collect_dry_run` | `core/story_dispatch.py:1305–1420` | 116 L |

For a stdlib-only, effectively single-maintainer codebase, 100–300-line functions on the *recovery and apply* paths are review-hostile and make exactly the probe families requested here (cancel/reset mid-run, conflict recovery) hard to reason about. `send` already contains nested writers (`_prepare_one`, `_write_agent_batch`, `_write_segment_zip`) — extract the per-mode branches into named stage functions with explicit state contracts.

### S13-O2 · Two full transport stacks with mirrored semantics in `story_web.py`
`SOURCE-OBSERVED (index)`

Git-First plumbing and REST fallback each reimplement publish/list/delete/read/refs:

| Capability | Git plumbing | REST (`GitHubBoard`) |
|---|---|---|
| publish | `_publish_managed_git` L316–406 (+`_git_push_with_progress` L257–313) | `publish_files` L549–574 (+`_create_tree_chunks` L507–547) |
| list runs | `_git_list_misora_runs` L1279–1293 | `list_misora_runs` L613–624 |
| delete runs | `prune_remote_misora_runs` L1334–1450 | `delete_misora_runs` L626–678 |
| read blob | `_web_blob` L895–908 | `read_blob` L703–710 |
| worker refs | `_fetch_web_refs` L848–873 | `worker_branch_refs` L712–725 |

Plus a reconciliation layer (`_select_transport` L919–928, `_publish_packets` L953–1088, `publish_web` L1091–1114, `_collect_git_results` L1117–1156, `_web_results` L1159–1276). That is ~1,000 lines of transport machinery whose two halves must stay semantically identical (chunking, auth redaction, run-name GC). The feature is requested, so it is not scope creep — but **five mirrored capability pairs with no shared contract test is a divergence factory**. Recommendation: one transport protocol interface + per-pair contract tests, and a usage counter to learn whether the API fallback is ever actually exercised before investing further in it.

### S13-O3 · Facade indirection + cross-module symbol collisions make the call graph grep-hostile
`SOURCE-OBSERVED (index) + PROVEN-IN-SANDBOX (import scan)`

`Library.send` (workflow L1496–1502, 7 L), `collect` (L1517–1518, 2 L), `apply` (L1136–1144), `web` (L1425–1440), `retry_isolated` (L1442–1447), `_retry_seed` (L1449–1450), `_publish_packets`/`publish_web`/`_web_results`/`_import_reply` (L1504–1515, 2–3 L each) are thin delegators into `story_dispatch`/`story_web`, which define **same-named** symbols (`send`, `collect`, `retry_isolated` dispatch L820–866, `_retry_seed` L869–888, `publish_web` web L1091–1114, …). The import scan additionally shows late/local import blocks of `_config/_dispatch/_web/_interactive/continuation_box` inside `story_workflow.py`. Thin facades are fine; eight colliding names across three modules plus deferred imports mean a reviewer cannot follow `send → collect → apply` without an index. Rename the facade methods (`lib_send`/`dispatch_send`) or document the delegation table in-module.

### S13-O4 · A "read-only plans" module imports the entire web/dispatch/worker stack at module load
`PROVEN-IN-SANDBOX (import scan) + SOURCE-OBSERVED (story_reset.py:10,15)`

`story_reset.py` L10 imports `story_web` at module level; L15 `story_dispatch`. Scan-verified chain: `story_reset → story_web → story_dispatch → story_parallel → story_worker/bundle_io/story_packet/lipsync_others/glossary_v4`. Merely importing the reset *planner* (docstring L1: "Read-only Story reset plans…") executes module-level code of the whole parallel/worker/bundle stack — heavy for preview-only CLI use and an enlarged import-time side-effect surface. Defer `story_web` into the remote-cleanup branch (the `ResetPreview.remote_*` fields, L53–55, show remote intent is already segregated).

### S13-O5 · Scattered function-local re-imports signal circular-dependency pressure
`PROVEN-IN-SANDBOX (import scan)`

`story_parallel.py` imports `FAMILIES` **three times**, `inspect_lipsync_bundle` twice, `opened` twice, and has a late block importing `continuation_box/story_apply/story_worker/installed_bundles/SimpleNamespace` — i.e., the same symbols re-imported in different function scopes. This is the classic symptom of cycles between `parallel ↔ apply ↔ dispatch ↔ worker`. It works, but it hides the true dependency graph and defeats static layering checks. Introduce an explicit layering (leaves: `progress`, `resilience`, `files` → `packet/worker` → `parallel/dispatch` → `web/workflow/reset`) and one import per symbol.

### S13-O6 · Five-function token-partition stack — complexity hotspot, verdict deferred
`SOURCE-OBSERVED (index)`

`_check_batch_size` (dispatch L170–172), `estimate_episode_tokens` (L201–210), `partition_episodes_by_tokens` (L213–262), `assert_whole_episode_partition` (L265–305), `partition_nested_hybrid` (L308–381). Whether nested-hybrid partitioning earns its keep versus a single token-aware whole-episode packer cannot be judged without reading bodies and running Probe 2 (budget decoupling, token bloat). Flagged as the first place to measure, not yet condemned.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

**What is genuinely good (verified):**
1. **Stdlib-only audited core** — zero third-party imports across all seven files (scan-proven). For a $0-budget, long-lived editor this is a deliberate, defensible constraint, and `story_progress`/`story_resilience` are clean stdlib leaves.
2. **Reset planner hardening is above-average:** identity tuples `(dev, ino[, size, mtime_ns])` with `st_nlink != 1` rejection (L117–127), postorder enumeration so "no recursive delete can absorb an unreviewed addition" (L135), bidirectional protected-path overlap matrix (L103–110), home/repo/drive-root refusal (L77–83), `None`-vs-empty selection invariant (L171), undo receipts (`_Undo`, L37–41). This is real adversarial thinking, not theater.
3. Slice indexes are accurate and blob-stable across commits — the Riri indexing investment is paying off for auditability.

**Kritik:**
1. **Warning channels are inconsistent:** `print()` in `active_runs` (L163) vs structured `ResetPreview.warnings/remote_warnings` (L52–55). Pick one; stdout is not an API.
2. **`ValueError`-as-control-flow** for workspace anomalies (B2) turns the recovery tool into a single-point-of-failure. Fail-closed ≠ fail-total.
3. **Environment coupling:** hardcoded `D:\CDN` (L102) and the `redirectedresources/glossary` name-parts ban (L111) encode one machine's layout into safety logic. Derive from config; keep the ban as a configurable policy.
4. **Docstring vs reality:** "Read-only … plans" (L1) sits above a module-level import of the full web/worker stack (O4). Either make the import lazy or soften the promise.
5. **Naming discipline:** eight colliding symbols across three modules (O3) will eventually cause a mis-wired delegation that no test catches because both names exist.

**Saran / next-segment probe plan (designed, NOT executed — quota exhausted):**
- **Probe 1 (web+reset):** `git init --bare /tmp/remote.git` as fake origin; drive `_publish_managed_git`/`_git_push_with_progress` against it; force a non-fast-forward by advancing the bare ref between fetch and push to test conflict recovery; stub `GitHubBoard.request` to exercise `_select_transport` fallback; call `prune_remote_misora_runs` with a planted stale `misora/run/*` ref and assert GC; plant a stale dashboard file and assert the guard; then `story_reset` scope=work/all with a corrupted active record (B1) and a planted `jobs` file (B2).
- **Probe 2 (dispatch+parallel):** stub `story_worker`/`bundle_io`/`story_packet` leaves (no UnityPy needed — scan-proven); build synthetic episode records; assert `aXX`/`wXX` budget independence via `partition_episodes_by_tokens`/`partition_nested_hybrid`; run `send` in all four modes with `_collect_dry_run` and assert zero workspace mutation (hash tree before/after); cancel mid-`collect` and assert partial-reply preservation via `sync_collected_episodes`; measure prompt sizes from `_web_prompt`/`_batch_prompts`/`render_agents_md` for token bloat.
- **Probe 3 (workflow+resilience+progress):** drive `Library` through `send→collect→apply→remove→reset` on a temp work dir; corrupt a reply ZIP, a Git blob, and a run record at each stage; assert quarantine (`_quarantine` workflow L1092–1134) not deletion; assert mid-run `collect` is non-destructive; verify `verify_holds`/`verify_run` gates.
- **Operational notes for reproducibility (PROVEN-IN-SANDBOX):** sandbox egress resets `raw.githubusercontent.com` intermittently and stalls large git fetches indefinitely (set `http.lowSpeedLimit/http.lowSpeedTime`); `cdn.jsdelivr.net/gh/<owner>/<repo>@<sha>/<path>` served all seven files byte-perfectly and is the recommended fetch path; `git clone --bare --filter=blob:none` + per-blob lazy `cat-file` works for small blobs; one sandbox recycle wiped `/tmp` — provision under `$HOME` and keep a `boot.py` re-materializer; keep every tool call < ~15 s and kill git process *groups* on timeout (orphaned `git-remote-https` children hold pack locks and hang subsequent fetches).

**Bottom line:** the reset *planner* shows disciplined safety engineering with four real P2-grade hygiene/robustness gaps; the monolith trio's structure (god-functions, dual transport stacks, colliding facades) is the dominant maintainability risk. Behavioral verdicts on races, budgets, dry-run safety, and corruption handling are **deferred, not cleared** — Segment 13 must be re-run with probe budget before any Feature-Freeze-style sign-off cites it.