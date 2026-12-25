# Leave-it-to-Mimi — Session Handover (Post-PR 8A/8B/8C & PR 9 Full-Backlog Overhaul)

**Date:** 2026-12-26  
**Role:** Lead Project AI (`ImaterialC/Leave-it-to-Mimi`, Mimi-only scope; Misora design/config belongs to Lead Misora)  
**Working Contract & Owner Preferences:**
- **Quota & Execution Hierarchy:** Lead Web AI (remote GitHub MCP ops, doc updates, `ImaterialC/A` commits, PR audits/merges) -> Other Web AI (dual-AI GPT + Qwen audits & sandbox repros) -> Chores Agent (local disk, regression tests, Ruff/pytest/disposable smoke, commit/merge/push on 100% green) -> Smart Agent (core logic & GUI only, peer-respectful prompts with room for critique/pushback, mandatory stop after coding + `py_compile`).
- **Plan Discipline (CRITICAL Owner Preference):** Whenever a feature/overhaul needs a Plan, **Lead AI MUST draft the complete concrete technical Implementation Plan in `ImaterialC/A` first**, and THEN send Smart Agent `/plan` to stress-test, critique, empirically measure, and refine Lead's plan (never hand Smart Agent an empty skeleton of open questions to design from scratch).
- **UX & Anti-Overengineering Rule:** Never silently truncate Agent/Hybrid/ZIP dispatches or layer overlapping undocumented wave/token caps across modes. Keep GitHub board limits strictly isolated to the GitHub lane.
- **Workspace Safety:** Python 3.12 stdlib-only runtime, `SCHEMA_VERSION = "2"`, zero `mimi.*` imports in `src/mimi/ops/protocol.py`, portable empty machine paths in `config/default_config.json`, 100% glossary-independent `mimi undo`, preserve all untracked/gitignored local files (`local_config.json`, `data/`, `workspace/`, `D:\Mimi\jobs\...`, `GlobalMasterData/`, `C:\[Gacha]\PriconneRe-TL`). Never use `rm -rf` or `mktemp`.

---

## 1. Exact Pinned Repository & Data State

| Asset | Ref / Path | Exact Verified SHA / State |
|---|---|---|
| **Mimi Main Repo** | `ImaterialC/Leave-it-to-Mimi` `main` | `c125507f59b35f4070f7f9214f4de566cbe10204` (clean, all feature branches merged & deleted) |
| **Mimi AI Slices (for Qwen)** | `ImaterialC/Leave-it-to-Mimi` `ai-slices` | `0176926aa62a4ca5edebd51f07a1f9b274c469b7` (Riri slices synced to `c125507f`) |
| **Coordination Repo** | `ImaterialC/A` `main` | Latest PR 9 verification @ `d7c053139a90ebd118451d321ddcd9f2d734b920` |
| **Target TL Repo** | `ImaterialC/PriconneRe-TL` `master` | `f25e2bd275b63e45acfe746dbea75a2e4e4318d8` (+4,763 lines across 85 files; units `100101`–`119901` populated, `120001+` pending next translation runs) |
| **MasterDB (Read-Only)** | `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | TruthVersion `v10071910`, SHA-256 `de49cfe1...`, 345/380 curated tables, 490 fields, native Glossary v4 (`490/490` context parity) |
| **Live Workspace DB** | `D:\Leave-it-to-Mimi\data\mimi.db` | SHA-256 `fdde36456d11f5f48ba5cd6547fda90ad908e872500fde829f9102486331d9` (untouched by smokes) |
| **Live Skill State** | `D:\Leave-it-to-Mimi\data\skill_effects\state.json` | SHA-256 `e17cbf92542c69210626e596d629f58d3504ae8b9881596214f91967c854016e` (untouched by smokes) |
| **Active Test Suite** | Windows Python 3.12 + `.NET` host | **330 passed**, Ruff **0 findings**, `protocol.py` **0 `mimi.*` imports** |
| **Remaining Live Backlog** | Verified in PR 9 disposable smoke | **1,686 packs** total (Agent: 1 unbounded `w01`; Hybrid: **18 batches `b01..b18` / 143 segments `w01..w143`**) |

---

## 2. Completed & Merged Milestones (Do Not Redo)

1. **PR 7A (`8aa36926`) & PR 7B (`e9dca395`):**
   - 4-mode dispatch (`1. Agent`, `2. GitHub`, `3. ZIP`, `4. Hybrid`), single-folder nested `b01..bM` + `--segment wXX`, `.collected_packs.json` convergence, `WINDOW_MAX_WIRE_BYTES = 7500`, `clause_en`-only Web AI skill assembly, 3-prompt `worker_dashboard.html`, and strictly read-only loopback `DashboardHealthServer` (`127.0.0.1`, `GET`-only, `X-Mimi-Token`, strict `Host`/`Sec-Fetch-Site`, CSP, offline fallback).
2. **Skill Receipt Lockout Fix (`6ffa7d13`) & `MIMI-EXTRACT-001` (`5b5bbf53`) + `MIMI-DOC-001` (`e4f8180f`):**
   - Fixed unsorted `skill_effects` `target_ids` receipt lockout (recovered live run `20261225T142542Z_d8b306477ad4`), canonicalized `clause_en` digests, prevented menu/close lockout.
   - Added field-level `preserved_optional_fields` across `extractor.py`, `readonly_snapshot.py`, `splitter.py`, `materialize.py`.
3. **Dual-AI 4-Segment Adversarial Audit & 3-PR Hardening Wave (Synthesis: `ImaterialC/A@6d43ba1e`):**
   - **PR 8A (`30f26606`, `ImaterialC/A@59d03e2c`):** Fixed Global MasterDB shared-key exclusion/drift bypass & stale reverts; hardened Glossary v4 `ResolvedUnitsSnapshot` cache payload hash, nested deserialization, WAL/immutable DB open, staged revision self-heal & `pinned_revision`; fixed 8 false-positive `target_count=99` AoE range rows (retaining 1,012 genuine AoE ranges; kept `SKILL_NUMBER_CAPTURE = r"(\d+)"` per empirical 772/772 parity); made `clause_v1` balance-patch reassembly retryable across `.NET` outages (`reassembly_pending`); fixed exact cross-group duplicate regex collisions, `$$N` escape validation, `:g` float rounding, header punctuation, suffix-aware `_insert_metric_tags`, mixed JP duration contradictions, LF-divergent cluster coverage, `Counter` placeholder multiplicity, and `audit_skill_state`/`reset_bad_skill_groups`.
   - **PR 8B (`96238f35`, `ImaterialC/A@63446dfb`):** Added atomic `ops_partial_receipt:v1:` convergence (solving `PARTIAL` `verify_pending()` deadlock without schema bump); fixed Turkish `İ`/`ı` `KeyError` in `_apply_glossary_auto_swap` + per-item normalization error attribution; aligned `_PROTECTED_NORM_SPLIT_RE` (`[url]`, `[rub]`, `<rub>`, `[size]`); single-pass `dashboard.render_html()` fixing `LIVE_CONFIG` sentinel collision; fail-closed `.collected_packs.json` parity + `cleanup_pending`; decoupled `last_batch` idempotent replay from counts-cache/sibling writes; keyed `saved_by_eid` by `(workpack_id, entry_id)`; added `--segment` to `save`/`save-pack`; fixed `None | set` in `collector.observe()`.
   - **PR 8C (`35655eef`, `ImaterialC/A@548d75ae`):** Added crash-resumable write-ahead `UNDO_IN_PROGRESS` full undo & `recover_interrupted_apply()` support; separated `recreated_managed_files` on `--reconcile-missing` to preserve `managed_files` DB rows on undo; Phase 2 fail-closed local `Assignment` loading + 4-digest & `speaker`/`confirmed_mentions`-aware canonical ledger verification + `assignment_sha256`; rejected lossy literal uppercase `%3D` + exporter `strip_dotnet_whitespace`-aware round-trip guard; token-aware 4-tuple `pattern_specificity_key()`; `warning_review` display digest verification; propagated `audit_unmasked_avoid` errors & added `contains_japanese()` to `_validate_glossary_free_row()`.
4. **PR 9 (`c125507f`, `ImaterialC/A@d7c05313` — Full-Backlog Dispatch, Fast I/O & Scalable Health/Dashboard):**
   - Removed wave truncation defaults & dead constants (`workers_per_wave: None`, `batches_per_wave: None`, `max_jp_chars: None`, `max_packet_bytes: None`; Agent batch defaults `2000/2400` ord + `300/320` skills; Web segment `max_jp_chars: 60000`, `max_packs: 40`).
   - Mode behavior: `agent` = 1 unbounded `w01` (100% backlog, opt-in `--workers N` via `partition_even_workers`), `hybrid` = 100% backlog across `b01..bM` & `w01..wN` (GitHub auto-skipped cleanly when >1,800 packs / >3,000 publish / >4,000 walk files and `require_github_board=False`), `zip` = 100% backlog via `web_segment`, `github` = cleanly bounded to board limits.
   - Mid-run `auto_collect_apply()` keeps unbounded `w01` `PARTIAL` (open) until `all_done` or `--finalize-partial`.
   - Fixed 97x `VirtualAlloc` over-allocation in `protocol.py` `read()`/`_read_child()` & `zip_bundle.read_member()`, guarded surrogate re-encode in `decode()`, added `atomic(..., sync=False)` for bulk immutable payload files (commit barriers stay `sync=True`), header-only `frozen_worker_header()`/`frozen_batch_header()`, scoped collector loading.
   - Added 4-tier stat-invalidated caches in `health.py` (`_INPUT_HASH_CACHE`, `_CHECKPOINT_CACHE`, `_MANIFEST_CACHE`, `_DB_HEALTH_CACHE`, bypassed via `?deep=1` / `Shift+Click`) achieving **198 ms warm** on 18 batches / 1,686 packs.
   - Added dashboard `#search-filter`, auto-collapsed segments (`> 6` batches) + `Expand/Collapse All`, live prompt hiding on `collected`.
   - Synced `docs/USAGE_GUIDE.md`, `docs/README.md`, and `docs/ledger/SYSTEM_LEDGER.md`.

---

## 3. Immediate Next Actions

1. **Receive & Cross-Compare Dual-AI Post-PR 9 Audit Reports** (prompts already given to user at end of previous session):
   - **GPT Web report target:** `ImaterialC/A` `Mimi/Reviews/2026-12-26_Audit_Post_PR9_Stability_Overengineering_GPT.md`
   - **Qwen report:** inline text block from `ai-slices @ 0176926a`
   - **Audit focus:** (a) adversarial verification of all PR 8A–PR 9 changes (especially PR 9's `sync=False` crash boundaries, 4-tier `health.py` caches / SQLite change-counter invalidation, `protocol.py` `read()`/`decode()` fast paths, unbounded `w01` mid-run collect, and PR 8C undo/Assignment/`%3D` invariants), AND (b) brutal overengineering/dead-code audit + high-leverage practical innovations for finishing the remaining **1,686 packs** (`~44k` reps / `1,200` skills) faster.
2. **Triage Findings:** Separate confirmed real defects vs. high-value simplifications vs. non-actionable churn. If any real bug or worthwhile cleanup emerges, draft the concrete Implementation Plan in `ImaterialC/A` first, then run Smart Agent `/plan` -> code -> Chores verification.
3. **Production Translation Rollout:** Once the post-PR 9 audit is green/clean, user is ready to run `.\mimi.bat` (`1 -> 4 Hybrid` for 18 batches `b01..b18` / 143 segments, or `1 -> 1 Agent` for 1 unbounded `w01`) and translate the remaining 1,686 packs with zero wave-restart friction.
