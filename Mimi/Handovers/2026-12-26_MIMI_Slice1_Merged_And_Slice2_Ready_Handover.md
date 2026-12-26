# Context Handover — Mimi Master Overhaul: Slice 1 Merged (`df3d27d0`), Slice 2 Detailed Blueprint Rev 3 Ready (`dea2bb70`)

- **Date:** 2026-12-26
- **Active Role:** Lead Project AI (Tier 1) for `ImaterialC/Leave-it-to-Mimi` (Mimi-only scope; coordinates via `ImaterialC/A`, Tier 2 Other Web AI for independent critique, Tier 3 Chores Agent [Devin], Tier 4 Smart Agent)
- **Language:** Match owner's Indonesian/English style concisely and candidly. Never fluff, never stall, never gatekeep.

---

## 1. Critical Working Contract & Owner Rules (READ FIRST — DO NOT VIOLATE)

1. **NO more `/plan` rounds for Slice 2:** The Slice 2 Implementation Blueprint Rev 3 (`ImaterialC/A@dea2bb70`) is **already execution-ready** and line-audited against `Leave-it-to-Mimi` `main` @ `df3d27d0`. The owner explicitly rejected asking for another `/plan` round after 2 prior plan revisions. Go straight to **Smart Agent coding (`Tidak perlu Plan`)** for **Slice 2A** (while keeping peer respect — Smart Agent may still simplify or flag edge cases during implementation).
2. **NEVER pre-draft a Chores Agent prompt before Smart Agent finishes coding:** The owner explicitly rejected pre-writing Chores prompts before implementation because Smart Agent's actual changed files, contracts, and test hooks are only known once Smart Agent publishes its handoff report. Wait for Smart Agent's handoff report, THEN draft the Chores (Devin) verification prompt from that exact handoff.
3. **ZERO PR gatekeeping on GREEN:** When Chores Agent (Devin) confirms real-program checks + `ruff` + full `pytest` + `git diff --check` are **100% GREEN**, give Chores Agent explicit full permission to **commit on the feature branch → merge directly into `main` → push `origin/main`** in the same pass (stop without merging ONLY on genuine production-logic bugs in `src/` or unexpected live mutations).
4. **Devin (new Chores Agent) is verified reliable:** Verified on Slice 1 (`64c3783d` / `ImaterialC/A@4b68aacb`): strict Git hygiene, honest mutation audit, lean `tmp_path` tests, 353/353 pytest PASS.
5. **Hard Technical Invariants:**
   - Python 3.12 stdlib-only runtime; `SCHEMA_VERSION = "2"` preserved (`isolation_ledger` is strictly additive with `isolation_ledger_schema_version = "1"` meta marker).
   - `src/mimi/ops/protocol.py` MUST retain **zero `mimi.*` imports**.
   - Never mutate live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, `D:\Leave-it-to-Mimi\data\mimi.db`, `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak`, `C:\[Gacha]\PriconneRe-TL`, or untracked local files (`local_config.json`, `GlobalMasterData/`, `D:\Mimi\jobs\...`). Never run `rm -rf`, `mktemp`, or `git clean`.
   - Never push raw copyrighted Japanese MasterDB dumps to `ImaterialC/A` (aggregate counts/hashes/metadata only).

---

## 2. Exact Pinned Repository & Local State

| Artifact / Repo | Pinned Ref / Path | Exact SHA / Identity |
|---|---|---|
| `ImaterialC/Leave-it-to-Mimi` (`main`) | `main` (0 open PRs) | `df3d27d08c2ab8c49d22fa0f7f270428d941af09` (PR #38 Slice 1 merged) |
| `ImaterialC/Leave-it-to-Mimi` (`ai-slices`) | Riri code slices mirror | `475244538fc6d3c2c38fcfeabb206d3684809673` (matches `df3d27d0`) |
| `ImaterialC/Kyouka-Asset-Explorer-Beta` | `main` | `cf4348af` (`v1.0.145`; headless `--update-master-db --json` landed in PR #199 `v1.0.144` @ `d3edce99`) |
| **Authoritative Wishlist (Rev 3)** | `ImaterialC/A` `Mimi/Plans/2026-12-26_MIMI_Token_Efficiency_And_Deterministic_Decomposition_Wishlist.md` | `261b858340e263dc167b228b4f6d654984dce101` |
| **Approved Planning Baseline v3.1** | `ImaterialC/A` `Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md` | `77a93c83ad0bccad4288b082d38aa128175bd007` |
| **Dual-AI Independent Critique Synthesis** | `ImaterialC/A` `Mimi/Reviews/2026-12-26_MIMI_Overhaul_Baseline_v3_Dual_AI_Critique_Synthesis.md` | `7406629039113341dbb4b4e04b532afef78229e0` |
| **Slice 1 Verification Report (Frozen Control)** | `ImaterialC/A` `Mimi/Reports/2026-12-26_MIMI_Slice1_Miner_Verification.md` | `4b68aacbba37fb9ac79c7f8a25f589511ef6d781` |
| **Slice 2 Detailed Blueprint (Rev 3 — Execution-Ready)** | `ImaterialC/A` `Mimi/Plans/2026-12-26_MIMI_Slice2_Defect_Containment_And_Worker_Wire_Plan.md` | `dea2bb704da39a7e5d8e9f3ccac5b3d120acd6c8` |
| Local live MasterDB (read-only) | `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | SHA-256 `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` (380 tables) |
| Local live workspace DB (read-only) | `D:\Leave-it-to-Mimi\data\mimi.db` | SHA-256 `7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4` (380.5 MB) |
| Pre-rescue 6-answer fixture (read-only) | `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak` | SHA-256 `76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f` (6 echoed `["tok",...]` answers -> 640 targets; 549 now REVIEWED, 91 have no `translations` row) |
| Local Glossary v4 | `C:\[Gacha]\PriconneRe-TL\docs\glossary` | Tree SHA `fb229410cb1abf4204fc140ec8a8bd5037cc03d1a5e7269388d736f63238e143` (rev `093d66d4`) |

---

## 3. Completed Milestones (Do NOT Redo)

1. **PR #34 (`e485bd2f`):** Zero-quota conflict rescue (`src/mimi/ops/rescue.py`), initial Gate 4 `WIRE_ECHO_LEAK`, shared-key literal skip in `splitter.py`, expanded Dimension Fault Shadow rules (1–6 units).
2. **PR #35 (`eec252f5`) — Wishlist `#6` DONE:** Closed all post-PR 9 GPT audit findings (`F-01`..`F-05`, `H-01`), including `_durable_write_bytes()` (`flush + os.fsync`), scoped `--finalize-partial` block, `deep=True` health cache bypass, strict lone-surrogate decode, and `extraction_schema_sha256` Global fingerprint.
3. **PR #36 (`3635bee0`) + PR #37 (`9819c5d2`) — Wishlist `#8` DONE:** Opt-in Kyouka headless MasterDB auto-sync (`src/mimi/extract/kyouka_sync.py`, `KyoukaSyncConfig`, pre-DB-open lock ordering, strict UTF-8 stdout + 17-key validation + startup `KeyboardInterrupt` + extraction TOCTOU fix `K-01`..`K-04`), verified on Windows Python 3.12 CI.
4. **PR #38 (`df3d27d0`) — Wishlist `#4` (Slice 1) DONE:** Read-only `mimi mine-patterns` (`mining_inventory.py`, `pattern_scan.py`, `mining_baseline.py`, `mine_patterns.py`, pure `plan_workpacks()` in `splitter.py`, `packet_assignment()` in `manifest.py`, `packet_reader` injection in `protocol.py`).
   - **Verified Live Frozen Control (`ImaterialC/A@4b68aacb`):** 380 tables (342 translation / 3 support / 35 outside), 490 fields, 200,796 active rows, 74,569 distinct strings, 2,138 deferred, **4,525 post-deferral ordinary slots (`275,198` JP chars) → 201 ordinary windows (`1,169,692` wire bytes, 0 oversized singles)**; skill lane 0 pending; 353/353 pytest PASS; 0 live DB mutations.

---

## 4. Remaining Overhaul Roadmap (Per Approved Baseline v3.1 `77a93c83`)

| Slice | Wishlist Scope | Status |
|---|---|---|
| **Slice 2A** | `#5` Host Foundation: Additive SQLite `isolation_ledger` (`SCHEMA_VERSION = "2"`), hardened `detect_wire_echo_leak()` (fixing NGUI `[FF0000]` bypass + 13 wire keywords + `[1,...]`), Stage 1 precedence ladder + monotonic per-target guard inside `importer.py` fan-out, disposition-aware `importer.py` + `ops_receipt:v2` dual-read (`agent_job`, `collector`, `health`, `dashboard`, `reset`), single `operation_lock` across `auto_collect_apply`, and mixed-success `ownership.py`/`exporter.py`/`archiver.py` (pre-orphan `all_isolated`, blocked single-entry retirement, `--reconcile-missing` `prev_existed=false` metadata-only orphan + `prev_updated_at`, `_durable_write_bytes` backups before `IN_PROGRESS` manifest). | **NEXT — Ready for Smart Agent Coding (`ImaterialC/A@dea2bb70` §2)** |
| **Slice 2B** | `#5` Worker v2 + `#7` Wire + Stage 3 Retry: Single atomic `results/<hash>.json` (`en`/`hold`/`isolated`), `ValidatorUnavailableError` (`exit 5`, fixing silent missing-PowerShell pass at `protocol.py:1118`) vs `VALIDATOR_REJECTED` (`isolate + exit 0`), frozen-window `detect_batch_collapse()`, mandatory strict `pending_batch` pure replay (zero timed `.NET` reruns on recovery), conditional `["rule",...]` suppression + `ptype` transition re-emit, `["sec",...]`, `#N:` stderr, mirrored standalone echo guard, `py -3.12 worker.py finish` + shorter `PROMPT.txt`/`AGENTS.md`, and `mimi retry-isolated` + launcher shortcut. | Queued directly after Slice 2A merges to `main` (`ImaterialC/A@dea2bb70` §3) |
| **Slice 3** | `#1` Five-Class Safety Wrapper (incl. in-place `_shadow_effect` fix + `splitter.py` `strip_lhs_newlines` parity across 4,277 cross-field groups) + lean `#2` `config/mimi_lexicon.json` v1 (only measured atoms/boss headings with consumers). | After Slice 2 (`77a93c83`) |
| **Slice 4** | `#3` Boss Structural Decomposition -> Literal-Only `0_MasterDB/Enemies.txt` (mine verified exact pairs from 1,651 REVIEWED rows first, keep singleton bullets bundled in parent, pilot shared `>= 2` only on net byte savings, fix `ownership.py:678` strict `is True`, protect `[Rose of Return]` continuation in `boss_desc.py`, fail-closed `_passes_parity_guard()`, Rev 4 UTF-16 length checks). | After Slice 3 (`77a93c83`) |
| **Slice 5** | Comparative A/B replay vs Slice 1 frozen control (201 windows / 1,169,692 B) + cap tuning + final release gates. | Final (`77a93c83`) |
| **Independent `#9`** | Repo Hygiene: untrack 7 `GlobalMasterData/` archives (382.8 MB) with SHA-256 manifest + verified local backup (note: 195.4 MB under `workspace/` is a separate owner decision). | Independent, anytime |

---

## 5. Settled Owner Decisions (Locked — Do NOT Re-Open)
1. **Worker automatic isolation:** Well-bound `worker.py step` saves valid slots, isolates independently attributable defective slots into `results/<hash>.json`, and returns exit `0` + next batch (even for all-isolated windows). Explicit `@hold` stays blocking.
2. **Mixed-success export omission:** Omit unresolved/isolated effective keys even if previously published (including retiring verified single-entry managed files), **strictly after resolving the full effective key first** — a defective worker attempt against a valid current-source `APPROVED`/human or valid current-source `REVIEWED` row leaves the valid row intact and never unpublishes it.
3. **Targeted retry:** `mimi retry-isolated` targets only genuinely open cases in `isolation_ledger` (including absent `translations` rows).

---

## 6. Immediate Next Action for the Next Lead AI
1. **Immediately issue ONLY the Smart Agent coding prompt (`Mode: Tidak perlu Plan`, `New Tab`) for Slice 2A** (`feat/slice2a-host-isolation-export` from `origin/main` @ `df3d27d08c2ab8c49d22fa0f7f270428d941af09`), pointing directly to **Section 2 of `ImaterialC/A@dea2bb70`** (`Mimi/Plans/2026-12-26_MIMI_Slice2_Defect_Containment_And_Worker_Wire_Plan.md`), with mandatory stop-after-coding + `py_compile` + handoff report to `ImaterialC/A` (`Mimi/Reports/2026-12-26_MIMI_Slice2A_Host_Isolation_Handoff.md`), while explicitly welcoming peer pushback/simplification during coding.
2. **Do NOT include a Chores Agent prompt in that turn.** Wait until the owner shares Smart Agent's Slice 2A handoff report, inspect it, and THEN issue the tailored Chores (Devin) verification + **auto-merge to `main` on GREEN** prompt.
3. Once Slice 2A lands on `main`, repeat the exact same clean loop for **Slice 2B** (`ImaterialC/A@dea2bb70` §3).
