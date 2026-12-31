# Kyouka Asset Explorer v2 — Complete Planning & Prompt Review Package

**Package Version:** `KAE-UNIFY-004` v1.1 (Post-Phase 0 / 0b Verified)  
**Date:** 2026-11-30  
**Purpose:** Self-contained architecture master plan, Phase 0/0b verified ground truth, shared engineering contracts, traceability matrix, and complete standalone execution prompts for **Phases 1 through 6**.  
**Audience:** Independent AI reviewers (for holistic upfront audit) and local coding agents (Codex / Antigravity) executing Phases 1–6 sequentially.

---

## 1. Why This Package Exists
Instead of planning "on the go" phase by phase, this archive freezes the **entire Phase 1–6 blueprint and every execution prompt upfront** using verified facts from Phase 0 and Phase 0b. Reviewers can audit cross-phase consistency, schema contracts, concurrency safety, scope boundaries, and test coverage in a single pass before Phase 1 coding begins.

---

## 2. Package Contents

| File Path | Role |
| :--- | :--- |
| `00_README_FOR_REVIEWERS.md` | Package index + copy-paste Evaluation Prompt for independent AI reviewers. |
| `01_MASTER_PLAN_KAE_UNIFY_004.md` | Complete Master Architecture & Scope Lock (post-Phase 0b updated). |
| `02_PHASE0_VERIFIED_BASELINE.md` | Verified empirical ledger from Phase 0 & Phase 0b (live probes, 2-hash proof, Unity 6 proof, DB probe, archive proof, owner sign-offs). |
| `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` | Binding guardrails (G1–G8), amendments (A1–A7), canonical `state.sqlite` DDL, config schemas, module contracts, and exit report template. |
| `04_CROSS_PHASE_TRACEABILITY_AND_RISK_MATRIX.md` | Requirement-to-Phase-to-Test traceability and technical risk register for fast auditing. |
| `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` | Standalone Codex prompt: Repo cleanup, clean scaffold, single-writer `state.sqlite`, A2 version finder, 2-hash manifest parser, atomic snapshots, virtual tree, Catalog Search. |
| `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` | Standalone Codex prompt: Immutable `master.db` reader, hardened `roboninon.win` updater, background FTS5 `trigram` index, A1 verified DB -> CDN resolver, Context Drawer engine. |
| `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` | Standalone Codex prompt: Hardened streaming downloader (`col2` URL, `col1` MD5), MD5 cache, Dry-Run preflight, Stop-Stage pipeline with `ProcessPoolExecutor` isolation, offline reprocessing, `D1` Misora RAW `.unity3d` handoff. |
| `prompts/PHASE_4_DELTA_ENGINE_REPORTS.md` | Standalone Codex prompt: Bundle-level CDN delta, manual `acknowledged_at` baseline, mass-change warning, independent `master.db` row-level delta, A7 pre-load tests, MD/CSV/JSON reports. |
| `prompts/PHASE_5_PYSIDE6_GUI_AND_P1_CLI.md` | Standalone Codex prompt: PySide6 3-panel desktop window (17%/63%/20% + Queue dock), P1 read-only Raw DB Export, P1 Local Extracted Text FTS5 search, P1 BepInEx guard badge, P1 minimal CLI. |
| `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` | Standalone Codex prompt: Opt-in P2 Movie/Audio external tool wrappers, LGPL-compliant PySide6 onedir Windows packaging, final English docs, English-only compliance audit, final 12-item acceptance QA. |

---

## 3. Copy-Paste Evaluation Prompt for Fresh AI Reviewer Chats

Paste the prompt below into any new AI chat along with this ZIP archive:

```text
You are invited to perform a holistic, end-to-end technical audit of the complete planning & prompt suite for **Kyouka Asset Explorer v2** (a desktop datamining and context explorer for *Princess Connect! Re:Dive* JP), contained in this ZIP archive (`Kyouka_v2_MasterPlan_and_All_Phase_Prompts.zip`).

### Already-Locked Owner Decisions (DO NOT Reopen Unless You Find a Blocking Technical Defect)
1. **Datamine-only scope:** Translation editors, CAT exports (`*_translation`), translation carry-over, `reinject-db`, and bundle repacking UI are permanently CUT. `Misora-Editor` owns story `.unity3d` editing/repacking directly on raw bundles (`D1` handoff = RAW `.unity3d` only, configurable `workspace/handoff/`, exact CDN filename preserved, zero renaming/redirection).
2. **Locked Stack:** Single runtime — Python 3.12 (`>=3.11,<3.15`) + `PySide6` (Qt 6, LGPL onedir) + `UnityPy==1.25.x` (`FALLBACK_UNITY_VERSION = "6000.0.58f2"`) + `requests` + `Pillow` + `sqlite3`. Do NOT propose C#, Rust, Tkinter, or async `httpx`.
3. **Phase 0 & Phase 0b Are Complete:** Treat `02_PHASE0_VERIFIED_BASELINE.md` as empirical ground truth from live probes on `TruthVersion 10071800`, `roboninon.win`, and local `master.db`.
4. **Owner Sign-Offs Locked:** `O1 = D1`, `O2 = PARKED workflow gap`, `T5 bulk 2.23 GB story index preset = PARKED`, `T8 legacy cleanup = APPROVED` (tag `legacy-v1-archive` + verified external zip already created).
5. **Strict English Standard:** All UI, comments, logs, docstrings, and docs in Kyouka v2 must be English.

### Audit Instructions
Read `01_MASTER_PLAN_KAE_UNIFY_004.md`, `02_PHASE0_VERIFIED_BASELINE.md`, `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`, `04_CROSS_PHASE_TRACEABILITY_AND_RISK_MATRIX.md`, and ALL six prompts in `prompts/PHASE_1_*.md` through `prompts/PHASE_6_*.md`.

Evaluate the entire sequence holistically for:
1. **Cross-Phase Contract Drift:** Do table schemas, column names (`md5_hash` vs `url_hash`), module paths, function interfaces, and config keys match 100% across Phases 1–6?
2. **Concurrency & Windows Pitfalls:** Check `state.sqlite` WAL + single-writer queue, `master.db` `mode=ro&immutable=1` close-before-`os.replace()`, `ThreadPoolExecutor(4)` downloads, `ProcessPoolExecutor(spawn)` extraction + `freeze_support()`, and Qt thread safety.
3. **Hidden Edge Cases & Ordering Bugs:** Are any Phase N tasks accidentally depending on modules not created until Phase N+1? Check `story_codec` preservation during Phase 1 cleanup, `PySide6` installation before Phase 5 tests, and `resolver-rule-table.md` alignment in Phase 2.
4. **Scope Creep or Missing Requirements:** Verify zero CUT features leaked into any prompt, and verify every P0/P1/P2 requirement and acceptance criterion is explicitly tested.
5. **Codex Execution Clarity:** Identify any ambiguous wording that could cause a coding agent to stall, improvise, or burn excessive token quota.

### Required Output Format
- Group findings strictly by severity: `BLOCKER`, `CONTRACT MISMATCH`, `EDGE-CASE GAP`, `MINOR POLISH`.
- For every finding, cite the exact file and section in the ZIP, and provide a concrete, copy-pasteable fix.
- Conclude with an explicit verdict: `READY FOR PHASE 1 EXECUTION` or `REVISE BEFORE PHASE 1` (with exact patch list).
```
