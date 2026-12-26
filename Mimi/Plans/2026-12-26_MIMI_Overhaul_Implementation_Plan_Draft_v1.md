# Mimi Master Overhaul Roadmap & Implementation Blueprint — Draft v2 (Aligned with Wishlist Rev 3 & Kyouka v1.0.144)

- **Date:** 2026-12-26
- **Status:** Draft v2 (Research-aligned Lead AI Roadmap — handed to Smart Agent `/plan` for empirical MasterDB/codebase sharpening & multi-pass critique before Wave B/C coding)
- **Baseline Repo:** `ImaterialC/Leave-it-to-Mimi` `main` @ `eec252f588ad02737d70c255b06fa0f9f843000b` (PR #35 merged — Post-PR 9 GPT Audit `F-01`..`F-05` & `H-01` **DONE**)
- **Authoritative Upstream References:**
  - Master Wishlist (Rev 3): `Mimi/Plans/2026-12-26_MIMI_Token_Efficiency_And_Deterministic_Decomposition_Wishlist.md` (`ImaterialC/A@261b8583`)
  - Kyouka Auto-Sync Plan: `Mimi/Plans/2026-12-26_MIMI_Kyouka_Auto_MasterDB_Sync_Plan.md` (`ImaterialC/A@aee9e526`)
  - Confirmed Kyouka CLI Contract: `Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md` (`ImaterialC/A@fc7fb6cd`)
  - Shipped Kyouka Upstream CLI: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `cf4348af` (`v1.0.145`; headless `--update-master-db --json` landed in PR #199 `v1.0.144` @ `d3edce99`)

---

## 1. Completed Baseline (Do Not Redo)

- **PR #34 (`e485bd2f`):** Zero-quota conflict rescue CLI (`src/mimi/ops/rescue.py`), Gate 4 `WIRE_ECHO_LEAK` guard (`validator.py`), shared-key literal skip in `splitter.py`, expanded Dimension Fault Shadow deterministic rules (1–6 units).
- **PR #35 (`eec252f5`, merged 2026-12-26):** Closed all confirmed Post-PR 9 GPT audit defects (`#6`):
  - `F-01` [P1]: Blocked combining `--finalize-partial` with `--worker`/`--lane` on multi-batch/multi-worker dispatches (`auto_flow.py`).
  - `F-02`/`F-03` [P2]: Threaded `deep=True` through `_inspect_db_readonly()` and `_load_skill_status_index_cached()` to bypass `_SKILL_STATE_CACHE`; exposed `deep`/`cache_mode` in health reports; added `clear_health_caches()` (`health.py`).
  - `F-04` [P3]: Rejected escaped lone surrogates in `health._loads_strict()` (`health.py`).
  - `F-05` [P2]: Added durable `flush + os.fsync + os.replace + POSIX _fsync_dir` in `_durable_write_bytes()` for `_atomic_write_json()` and retirement backups while preserving 2-arg `_atomic_write_bytes()` (`archiver.py`).
  - `H-01`: Included `extraction_schema_sha256` in `compute_global_import_fingerprint()` (`global_masterdb.py`, `auto_flow.py`).

---

## 2. Sequenced Overhaul Waves (Remaining Wishlist Items #1–#5, #7–#9)

| Wave | PR | Wishlist Scope | Rigor Tier | Notes |
|---|---|---|---|---|
| **Wave A2** | **PR #36** | **#8 Kyouka Headless Local MasterDB Auto-Sync** | Standard | Uses confirmed `kyouka_sync` config (`aee9e526`) + shipped Kyouka `v1.0.144` `--update-master-db --json` (`fc7fb6cd`, `d3edce99`). |
| **Wave A3** | **PR #37** | **#7 Worker Wire & Prompt Bloat Cleanup** | Standard | Suppress `["rule", ...]` on steady-state `step` turns, mirror `WIRE_ECHO_LEAK` into `protocol.py`, compact `["sec", ...]` / stderr `#N:`, relative `worker.py finish`, tune `WINDOW_MAX_WIRE_BYTES`. |
| **Wave A4** | **PR #38** | **#9 Repo Hygiene: Extract 382.8 MB `GlobalMasterData/` Binaries (`A-1`)** | Standard | Move RAR/ZIP archives out of git tracking (keep local untracked + SHA-256 manifest / Release asset). |
| **Wave B1** | **PR 10** | **#4 Whole-DB Pattern & Sub-Clause Miner (`mimi mine-patterns`)** | High | Read-only 0-token miner over all 345 extracted tables classifying candidates into Classes 1–5 ranked by exact JP-char & turn savings. |
| **Wave B2** | **PR 11** | **#1 Five-Class Engine (Classes 1–4) + #2 Dedicated `config/mimi_lexicon.json` + Zero-Leak Proof Harness** | **Critical (Multi-Pass)** | Formal separation of Class 1 (Numeric), Class 2 (MasterDB Entities incl. 17+ enemy Shadow tables), Class 3 (Compositional Atoms via `mimi_lexicon.json`), Class 4 (Recursive/Multi-Entity Chains). |
| **Wave B3** | **PR 12** | **#3 Boss Description Structural Decomposer (Class 5)** | **Critical (Multi-Pass)** | Build-time Python splitter + corpus-wide Lore/Bullet dedup + deterministic `format_boss_description_en()` reassembly into **100% literal `Key=Value`** `0_MasterDB/Enemies.txt` (`PriconneBossDescFixup Rev 4`). |
| **Wave C** | **PR 13** | **#5 3-Stage Auto-Repair, Auto-Rescue & Error Isolation (Never Fail Empty)** | **Critical (Multi-Pass)** | Stage 1 built-in deterministic auto-repair/rescue (pre-mutation backup), Stage 2 per-entry isolation & safe skip on collect/export (plus worker-step partial-commit retry), Stage 3 `mimi retry-isolated`. |

---

## 3. Research Findings & Key Questions for Smart Agent `/plan` Sharpening

### Verified Upstream Facts (Kyouka `v1.0.144` / `v1.0.145`)
- Kyouka CLI (`py -3.12 kyouka_asset_explorer.py --update-master-db --json`) is **already merged on `ImaterialC/Kyouka-Asset-Explorer-Beta` `main`** (`d3edce99` / `cf4348af`).
- Emits a single 17-key UTF-8 JSON object (`schema_version = 1`) on `stdout` (including on `error`/`cancelled`), logs strictly on `stderr`, supports `--force`, `--check-only`, `--lock-timeout 30`, requires only `requests` + `cryptography` (no `lz4`, `tkinter`, or `UnityPy`), and enforces `.master_cdb_derived.db.update.lock`.
- Windows constraint: Mimi MUST invoke Kyouka **before** opening any SQLite connection to `master_cdb_derived.db` so `os.replace()` succeeds cleanly.

### Areas Requiring Empirical MasterDB / Live-Workspace Sharpening (Smart Agent `/plan`)
1. **Live Corpus Census First:** Inspect live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (380 tables) and `D:\Leave-it-to-Mimi\data\mimi.db` read-only to quantify real pending volume across Classes 1–5 (especially `Enemies`, `Talent`, `Abyss`, `Dimension`, `Caravan`, `Items`, `Equipment`, `Missions`, `Minigames`) so every proposed wave targets verified high-leverage savings rather than guesswork.
2. **Exact Wave Decomposition & Dependency Order:** Evaluate whether Wave A2 (`kyouka_sync`), Wave A3 (`protocol.py` wire cleanup), and Wave B1 (`mimi mine-patterns`) should execute in this exact order, or whether any coupling (e.g., between `protocol.py` wire cleanup and Wave C per-slot partial-commit retry, or between `mine-patterns` and Classes 1–5 design) argues for a cleaner grouping.
3. **Critical Risk Areas for `[RIGOR: CRITICAL]` Waves (B2, B3, C):**
   - **Zero-leak proof harness:** Concrete mechanical proof strategy for Classes 1–5 + `config/mimi_lexicon.json` non-overlap with Universal Glossary v4.
   - **Class 5 Boss Decomposer (`Enemies.txt`):** Exact AST boundary (which boss layouts decompose cleanly vs fall back whole), Lore vs Mechanic Bullet deduplication boundaries, and how partially-resolved bosses stay isolated without emitting half-translated JP.
   - **3-Stage Error Isolation (Never Fail Empty):** Safe boundary between recoverable entry-level conflicts/validation defects (isolate & ship valid work + `mimi retry-isolated`) vs fatal DB/binding/snapshot corruption (must still fail closed); plus worker-step partial-commit semantics (`exit 0` vs `exit 5`, idempotent replay interaction).
   - **Kyouka Sync Edge Cases:** Interpreter resolution (`python_executable` vs `.venv` vs `sys.executable`), cold-start when `master_cdb_derived.db` does not exist yet, and ensuring `mimi.bat` startup-only sync never stalls menu redraws.
