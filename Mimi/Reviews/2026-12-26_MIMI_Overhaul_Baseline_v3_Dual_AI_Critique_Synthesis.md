# Dual-AI Independent Critique Synthesis — Mimi Master Overhaul Baseline v3 (`d79e4e4a`) & Shipped PR #36 (`3635bee0`)

- **Date:** 2026-12-26
- **Synthesized By:** Lead Project AI (Tier 1)
- **Reviewed Artifacts:**
  - Approved Planning Baseline v3: `ImaterialC/A@d79e4e4a` (`Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md`)
  - Authoritative Wishlist Rev 3: `ImaterialC/A@261b8583`
  - Shipped `Leave-it-to-Mimi` `main` @ `3635bee0` (PR #35 `#6` + PR #36 `#8` merged)
- **Independent Peer Reviews Synthesized:**
  - **Reviewer A (Qwen — Other Web AI):** Read-only source + plan audit (0 P0, 5 P1, P2 overengineering/edges).
  - **Reviewer B (ChatGPT — Other Web AI):** Read-only source + plan audit (4 P0, 6 P1, 3 P2).

---

## 1. Executive Verdict

Both independent models confirmed that Baseline v3's **re-sequencing (Measure -> Contain Defects -> Prove Generation -> Reduce Boss Traffic -> Tune)** and **literal-only `Enemies.txt` (`Rev 4`)** are architecturally right. However, both models independently uncovered **convergent P0/P1 invariants in Slice 2 (`#5`/`#7`)**, **overengineering / negative-ROI traps in Slices 1, 3, and 4**, and **concrete runtime/concurrency bugs in shipped PR #36 (`3635bee0`)**.

- **Shipped PR #36 bugs:** Fixed immediately via remote GitHub MCP in **PR #37 (`fix/kyouka-sync-hardening`)** — 0% local Agent quota.
- **Baseline v3 -> v3.1 revision required before coding Slice 2 (`#5`/`#7`), Slice 3 (`#1`/`#2`), and Slice 4 (`#3`):** All converged P0/P1/P2 deltas below should be folded into Baseline v3.1 in one short Smart Agent `/plan` pass (with full peer freedom to push back or refine).

---

## 2. Converged Findings & Triage Decisions

### A. Shipped PR #36 (`#8` Kyouka Auto-Sync @ `3635bee0`) — **CONFIRMED -> FIXED IN PR #37 (Remote MCP)**

| ID | Reviewers | Finding | Action |
|---|---|---|---|
| **K-01 [P1]** | A + B | **Extraction active-dispatch TOCTOU:** `auto_sync()` rechecks the dispatch pointer under `operation_lock` for Kyouka, releases the lock, checks `has_active`, and later acquires `operation_lock` again for `extract_derived_db()` without rechecking the pointer inside the extraction lock. | **Fix in PR #37:** Re-check active dispatch pointer inside the extraction `operation_lock` before `extract_derived_db()` (and verify on-disk `db_sha` against Kyouka's reported `sha256` when paths match, warning on handoff drift). |
| **K-02 [P1]** | A + B | **Unreadable pointer handling & startup Ctrl-C traceback:** `_read_active_dispatch_id_safe()` warns `"skipping Kyouka update"` even when `kyouka_sync.enabled=False`, and `run_launcher()` catches only `except Exception` around startup `auto_sync()`, letting exit-130 `KeyboardInterrupt` leak a raw traceback. | **Fix in PR #37:** Only emit Kyouka skip warning when Kyouka check is active; catch `KeyboardInterrupt` cleanly around startup `auto_sync()` in `run_launcher()`. |
| **K-03 [P1]** | A + B | **`_resolve_python_executable()` symlink/reparse break:** Rejecting symlinks/reparse points on `python_executable` & `.venv` breaks POSIX `.venv/bin/python` (always a symlink) and Windows Store/Scoop/pyenv shims, while `shutil.which()` behaved inconsistently. | **Fix in PR #37:** Keep strict `_is_reparse_or_symlink()` on `kyouka_root` and `kyouka_asset_explorer.py`, but allow resolved regular executable files for `python_executable` / `.venv` (and guard against 0-byte WindowsApps stub files). |
| **K-04 [P2]** | A + B | **Strict UTF-8 stdout + 17-key schema + surrogate guard:** `subprocess.run(..., text=True, errors="replace")` allows corrupted `stdout` to pass as `U+FFFD`; 5 of 17 `MasterDbUpdateResult` fields and escaped lone surrogates (`\ud800`) were unchecked. | **Fix in PR #37:** Capture raw bytes, decode `stdout` with `errors="strict"` (`stderr` with `errors="replace"`), validate all 17 contract fields + lone surrogates, and document `--force-kyouka-update` one-shot opt-in explicitly. |

---

### B. Slice 2 (`#5` Auto-Repair / Worker Isolation / Mixed-Success Export & `#7` Wire) — **CONFIRMED P0/P1 (MUST LOCK IN BASELINE v3.1)**

1. **Single Atomic Per-Slot Store + Pure Crash-Recovery Replay + `ops_receipt` v2 Convergence (`B: P0-1`, `A: P1-1, P2-Overeng`):**
   - **Defect:** Persisting isolated slots in a separate worker-side disposition file breaks `pending_batch` crash recovery (dual-store split-brain), re-runs wall-clock 250ms `.NET` validators on replay (risking poisoned batches under load), and deadlocks `agent_job.observe()` / `collector.inventory()` because a pack with 1 isolated slot never reaches `len(answers) == len(entries)` (trapping it in `ops_partial_receipt` forever).
   - **Locked direction:** Store isolated slots in the **same atomic per-slot `results/<hash>.json` namespace** (`{"isolated": {"reason": ..., "prior_attempt": ...}}`, parallel to `"hold"`), record per-slot verdicts in `pending_batch` so crash-recovery replay is **pure** (never re-runs timed validators on already-written checkpoints), and allow `ops_receipt` v2 to close a pack cleanly when every target is accounted for as valid or isolated (`hold` stays blocking).
2. **Split Tooling Failures from Entry Defects + Freeze Collapse Evaluation (`A: P1-2`):**
   - **Defect:** If `powershell.exe`/`.NET` is missing (`VALIDATOR_UNAVAILABLE`), naive isolation would quarantine the entire skill backlog with exit 0. Also, `detect_batch_collapse()` depends on window size (`len(distinct_jp)*2 >= eligible`), so isolating slots shrinks the denominator and can flip verdicts on sibling subsets.
   - **Locked direction:** Keep `VALIDATOR_UNAVAILABLE` as batch-pending / fail-closed (exit 5), separate from per-slot `VALIDATOR_REJECTED` (isolate). Evaluate window-level collapse on the **original frozen window** once and record the verdict; never re-judge siblings on a shrunk subset.
3. **Explicit Worker Provenance Rank & Monotonic Guard Inside Importer Fan-Out (`B: P0-2`, `A: P1-3`):**
   - **Defect:** Stage 1 precedence omitted fresh-worker rank, and `importer.py` can currently downgrade non-human current-source `REVIEWED` rows to `FLAGGED` on a bad submission; furthermore, unconditional omission of an isolated key could unpublish an `APPROVED` human sibling sharing the same key.
   - **Locked direction:** State fresh-worker rank explicitly; enforce a monotonic persistence guard **inside** the shared-key propagation loop (isolation/defective submissions may NEVER overwrite or downgrade any existing valid current-source `REVIEWED`/`APPROVED` row); and scope mixed-success omission strictly to effective keys that have no valid authoritative winner after Stage 1 resolution.
4. **Fix 3 Confirmed `exporter.py` / `archiver.py` Mixed-Success Bugs & Drop Redundant Pending Export Receipt (`B: P0-3, P1-3`, `A: P1-4, P2-F05, P2-Preflight`):**
   - Check `all_isolated` (`plans == []` due to isolation) **before** `compute_managed_orphans()` so an all-isolated export never wipes all 411 managed files; return `outcome="all_isolated", applied=False`.
   - Treat a preserved/protected single-entry file whose sole key was isolated (including stricter `--min-status` or manual edit) as a **blocked retirement** (never silently report `applied=True` as if removed).
   - Fix `--reconcile-missing` + already-missing single-entry orphan so `managed_files` deletes cleanly and saves `prev_updated_at` for exact undo parity.
   - Flush `prev_managed`/`removed_managed` backups with `_durable_write_bytes()` **before** flushing the `IN_PROGRESS` manifest (closing residual power-loss F-05 gap).
   - **Simplify:** Drop the separate "pending export receipt" file — hold `operation_lock` across collect -> pointer release -> export, define explicit `recover_interrupted_apply` precedence on any pre-existing `IN_PROGRESS` manifest, and persist the host-side isolation ledger atomically inside SQLite (same `BEGIN IMMEDIATE` transaction as `importer.py`/`rescue.py`, preserving `SCHEMA_VERSION = "2"` or documenting exact additive schema safety).
5. **`#7` Wire Echo Guard & `ptype` Transition Rule (`B: P0-4`):**
   - Fix `_detect_wire_echo_leak()` in both `validator.py` and `protocol.py` to match actual JSON array syntax (`["<kw>", ...]` incl. `"glossary"`, `"status"`, `"partial"`, `"sec"`, and `[<int>, ...]`) and remove the `not jp.strip().startswith("[")` bypass (which fails on NGUI `[FF0000]` sources).
   - Re-emit `["rule", ...]` during `worker.py step` whenever `ptype` switches (`ordinary` <-> `skill_effects`).

---

### C. Overengineering Cuts & Higher-ROI Refinements (Slices 1, 3, 4)

| Slice | Reviewers | Overengineering / Risk Caught | Agreed Lean Cut for Baseline v3.1 |
|---|---|---|---|
| **Slice 1 (`#4` Miner)** | A + B | O(N) leave-one-out counterfactual dispatch replay is too heavy before `#5`/`#7` change the wire. | Ship Slice 1 lean: read-only 380-table physical census + 4,525-rep post-deferral inventory + whole/sub-clause pattern miner + **one** baseline window count via `protocol._build_turn_window()`. Defer counterfactual A/B replay to Slice 5. |
| **Slice 3 (`#1`/`#2` Lexicon & 5-Class)** | A + B | Current queue has `Talent=0`, `Abyss=2`, `Items=3`, `Missions=10`, `Shadow=0 missing`, and only 14 existing-rule hits (`プロピーナ岬 62-N`). Also, context-dependent short/long lexicon forms (`P.ATK` vs `Physical Attack`) can cross-contaminate across the 4,277 multi-field literal key groups. | Start `config/mimi_lexicon.json` lean (v1 = ~40 boss headings + role tags + atoms consumed by Slice 4 / measured families); expand strictly when `mine-patterns` proves pending volume. Hard invariant: context-specific short/long forms only inside distinct compound templates, never as standalone cross-field literals; Zero-Leak Harness checks **all active owners of `effective_ksha`** (after `strip_lhs_newlines`). Fix `_shadow_effect` directly (longest-known-name tokenizer + strict separator validation + test `AのシャドウとBのシャドウが追加される`). |
| **Slice 4 (`#3` Boss Decomposer)** | A + B | Fragmenting 485 bosses into 1,525–1,767 items inflates wire framing on singleton bullets and risks breaking boss-level coreference (`上記`, custom buff names). Also `format_boss_description_en()` misclassifies standalone `[...]` continuations (`【回帰の薔薇】`) as headers and `_passes_parity_guard()` fails open. | 1) First mine verified exact `(heading, jp_bullet) -> en_bullet` pairs from the **2,204 already-`REVIEWED` `Enemies.txt` rows** (0 AI tokens, 0 fragmentation). 2) Deduplicate/dispatch separately **only repeated** lore/bullets (`count >= 2` or `>= 3`), keeping **singleton bullets bundled inside their parent boss** (with pre-resolved clauses fixed/substituted). 3) Fix `ownership.py:678` strict `is True`, protect indented `[...]` continuations in `boss_desc.py`, make `_passes_parity_guard()` fail-closed on assembly, and enforce `MaxCharactersPerTranslation` (2,000 chars). |

---

## 3. Recommended Execution Order From Here

1. **Immediate (Tier 1 Remote MCP — PR #37):** Land Kyouka auto-sync hardening (`K-01`..`K-04`) directly on `Leave-it-to-Mimi` (0% local Agent quota).
2. **Next (Smart Agent `/plan` — 1 Fast Revision Pass):** Revise Baseline v3 (`d79e4e4a`) -> **Baseline v3.1 (Final Execution Contract)** folding in §2B & §2C above (inviting Smart Agent pushback on any point, especially SQLite ledger storage under `SCHEMA_VERSION = "2"` and `boss_desc.py` parent-bundled singleton reuse).
3. **Then Begin Coding Slice-by-Slice:**
   - **Slice 1 (Lean `#4` `mimi mine-patterns`)** -> **Slice 2 (`#5` + `#7` Defect Containment & Wire)** -> **Slice 3 (Lean `#1`/`#2` + Zero-Leak Harness)** -> **Slice 4 (Parent-Safe `#3` Boss Decomposer)** -> **Slice 5 (Tune & Release)**.
