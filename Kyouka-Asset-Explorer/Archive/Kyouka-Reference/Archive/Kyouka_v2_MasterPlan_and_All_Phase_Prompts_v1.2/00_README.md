# Kyouka Asset Explorer v2 — Master Plan & All Phase Prompts (v1.2)

**Package Version:** `v1.2` (Post-4-AI Audit Release — Ready for Phase 1 Execution)
**Spec Baseline:** `KAE-UNIFY-004` + Phase 0 / 0b Verified Empirical Ground Truth + Consolidated 4-AI Audit Patches (Gemini, Qwen, ChatGPT, Claude)
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer` (`D:\Kyouka-Asset-Explorer`)
**Target Runtime:** Windows 64-bit, Python `3.12` (`>=3.11, <3.15`), `PySide6` (LGPL onedir), `UnityPy>=1.25.0,<1.26.0`, `requests`, `Pillow`, `sqlite3`

---

## 1. What Changed in `v1.2` (Summary of 4-AI Audit Resolution)

All four independent technical audits returned `REVISE BEFORE PHASE 1`, confirming that the core architecture, single-runtime Python stack, strict Kyouka vs. Misora-Editor separation (`O1 = D1`), and 2-hash CDN contract (`md5_hash = col1`, `url_hash = col2`) are sound with zero CUT-feature leakage. `v1.2` closes every Blocker, Contract Mismatch, and Edge-Case Gap identified across the four reviews:

- **Blockers Closed (A1–A8):**
  1. **Dynamic Resolver Table Parsing:** Removed all hardcoded rule counts (`6/7` vs `7/6`). Phase 2 reads `docs/audit/resolver-rule-table.md` dynamically at runtime, splits `kind="cdn_mapping"` vs `kind="context_only"`, keeps unresolved rules `enabled=False`, and asserts 1:1 parity in tests.
  2. **Runnable Package Entrypoint (`__main__.py` + CLI Dispatch):** Added `src/kyouka/__main__.py` and `src/kyouka/main.py` stub in Phase 1; Phase 5 dispatches `len(sys.argv) > 1` (including `--help`, `-h`, `--version`) to `cli.py` *without* importing `PySide6` and calls `multiprocessing.freeze_support()` first.
  3. **Green-Every-Commit Phase 1 Sequence & Data Safety:** Reordered Phase 1 commits (Commit 1: archive gate + anchored `.gitignore` + `pyproject.toml` + skeleton -> Commit 2: pure-codec `story_codec.py` whitelist with zero `UnityPy` imports + `glossary.json` + migrated tests -> Commit 3: tracked-only `git rm` cleanup with untracked user-file stop guard -> Commit 4+: core catalog & state store).
  4. **Thread-Safe `MasterDB` Reader Lease & Windows Atomic Swap:** Replaced single shared connection with short-lived per-`reader()` `immutable=1` connections + `threading.Condition` reader counter + `exclusive(timeout=30)` maintenance lock, same-drive staging in `target_db_path.parent`, and `core/fsutil.py:replace_with_retry()`.
  5. **Complete Shared Contracts (`03_` §5 & §6):** Added full Amendments `A1–A7` (resolving the `A3`/`A4` numbering collision) and the standardized `G8` Exit Report template.
  6. **Sub-Manifest Deduplication & No-Op Sync Guard:** Deduplicates overlapping `(pool, logical_path)` rows with specific-manifest precedence over `all2_assetmanifest`, normalizes hashes to lowercase, and skips duplicate snapshot inserts when deterministic `manifest_set_hash` is unchanged.
  7. **`ProcessPoolExecutor` `BrokenProcessPool` Attribution:** Replays affected futures one-by-one in throwaway 1-worker pools on `BrokenProcessPool` so only the crashing bundle is marked `FAILED`. Centralizes Unity 6 version config in `pipeline/_unity_env.py`.
  8. **`db_versions` Seeding, `archive_path`, & `UNIQUE(sha256)` Safety:** Seeds pre-existing active `master.db` on startup (silent baseline if empty), updates prior row's `archive_path` on swap, and uses `INSERT ... ON CONFLICT(sha256) DO UPDATE`.
- **Contract & Edge-Case Hardening:** Single DDL owner in Phase 1 (all 7 SQLite tables + `PRAGMA user_version=1`), zero Phase 2 -> Phase 4 or circular dependencies, per-thread `requests.Session`, in-flight download deduplication, dual-directory disk preflight, Windows-safe extracted filenames, atomic FTS5 rebuild, SQLite `ATTACH` DB delta with 10k-row cap, GUI folder-only tree + paginated table + ordered `closeEvent()` teardown, T5-safe CLI presets (`config/presets.json`), dual-EXE onedir PyInstaller spec, and non-circular Phase 6 version/hygiene gates.

---

## 2. Pre-Flight Owner Action Before Running Phase 1

1. **Sync `docs/audit/resolver-rule-table.md` to GitHub:** Verify that your local Phase 0b copy of `D:\Kyouka-Asset-Explorer\docs\audit\resolver-rule-table.md` (with the 7 verified rules from Phase 0b) is committed/pushed to `ImaterialC/Kyouka-Asset-Explorer` so local and remote agree before Phase 1 begins.
2. **Confirm `master.db` Backup:** Phase 1 is strictly forbidden from deleting or modifying your local `D:\Kyouka-Asset-Explorer\master.db`, and its cleanup commit only touches git-tracked legacy paths.

---

## 3. Package Contents & Execution Order

| File | Purpose |
| :--- | :--- |
| `00_README.md` | This package overview, `v1.2` changelog, and execution guide. |
| `01_MASTER_PLAN_KAE_UNIFY_004.md` | Self-contained v1.2 Master Architecture Blueprint (`KAE-UNIFY-004`). |
| `02_PHASE0_VERIFIED_BASELINE.md` | Locked empirical ground truth from Phase 0 & Phase 0b probes. |
| `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` | Binding Codex guardrails (`G1–G8`), Amendments (`A1–A7`), SQLite DDL, JSON config schemas, module boundaries, and G8 Exit Report template. |
| `04_CROSS_PHASE_TRACEABILITY_AND_RISK_MATRIX.md` | Requirement-to-phase traceability, risk register, and v1.2 audit closure matrix. |
| `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` | Codex prompt: Archive verification, safe cleanup, scaffold, `StateStore`, A2 version finder, 2-hash manifest sync, virtual tree, catalog search. |
| `prompts/PHASE_2_CONTEXT_ENGINE_DB_INTEGRATION.md` | Codex prompt: `MasterDB` reader lease, hardened `roboninon.win` updater, background FTS5 `trigram`, dynamic A1 resolver + reverse index, glossary annotator. |
| `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` | Codex prompt: Thread-safe streaming downloader, hash cache, dual-path preflight, `PipelineRunner` + `BrokenProcessPool` recovery, offline reprocessing, `D1` Misora handoff. |
| `prompts/PHASE_4_UNIFIED_DELTA_CENTER.md` | Codex prompt: Silent baseline, manual `acknowledged_at`, mass-change guard, `change_kind` CDN delta, SQLite `ATTACH` DB delta, unified "What's New" summary, MD/CSV/JSON exports. |
| `prompts/PHASE_5_GUI_COMPLETION_P1_CLI.md` | Codex prompt: 3-panel PySide6 GUI, paginated center table, Context Drawer, Delta Center, Queue dock, ordered teardown, P1 raw DB export, P1 local extracted FTS5, P1 BepInEx badge, P1 CLI. |
| `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` | Codex prompt: P2 opt-in USM (`UsmToolkit` + `ffmpeg`) & audio (`vgmstream`), dual-EXE onedir PyInstaller spec, `THIRD_PARTY_NOTICES.md`, frozen smoke test, English-only & release QA. |

---

## 4. How to Run with Local Codex (Low-Quota Discipline)

1. Execute strictly **one phase per session** (`PHASE_1` -> verify G8 Exit Report & green tests -> `PHASE_2` -> ... -> `PHASE_6`).
2. Keep `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` and the current `prompts/PHASE_N_*.md` in context; avoid loading raw CDN manifests, `D:\Misora-Editor\misora.py`, or archived legacy scripts into context.
3. Never advance to Phase `N+1` if any exit gate in Phase `N` fails or reports unapproved deviations.
