# Cross-Phase Traceability, Risk Register & v1.2 Audit Closure Matrix

**Spec Baseline:** `KAE-UNIFY-004` (`v1.2`)
**Purpose:** Guarantees every locked requirement, empirical Phase 0/0b finding, and 4-AI audit patch maps to an exact phase, module, and automated verification gate.

---

## 1. Requirement-to-Phase Traceability Matrix

| Req ID | Capability / Mandate | Target Phase | Primary Modules | Automated Verification Gate |
| :--- | :--- | :--- | :--- | :--- |
| `R-01` | Archive gate + safe tracked-only legacy cleanup | Phase 1 | `.gitignore`, `pyproject.toml`, `git rm` | Archive tag/zip check + `git status --ignored` guard |
| `R-02` | Runnable package (`__main__.py`, CLI-first dispatch) | Phase 1 & 5 | `__main__.py`, `main.py`, `launch_kyouka.bat` | `py -3.12 -m kyouka --help` without importing `PySide6` |
| `R-03` | Single DDL owner + WAL single-writer + per-thread readers | Phase 1 | `core/state_store.py`, `core/fsutil.py` | Concurrent read/write test + clean Windows `close()` |
| `R-04` | A2 version discovery + 60s cooldown + bounded `HEAD` probe | Phase 1 | `cdn/version_finder.py` | Mocked estertion 200/403 + cooldown + cap=20 tests |
| `R-05` | Verified 2-hash parser + sub-manifest dedupe + no-op sync | Phase 1 | `cdn/manifest.py` | Lowercase hash, `all2` precedence, duplicate sync skip |
| `R-06` | Deterministic folder-only virtual tree + Catalog Search | Phase 1 | `cdn/manifest.py`, `config/tree_rules.json` | 300k-row scale benchmark + `EXPLAIN QUERY PLAN` |
| `R-07` | Pure `story_codec.py` whitelist (zero `UnityPy` imports) | Phase 1 | `pipeline/story_codec.py` | AST/import test + byte-exact characterization test |
| `R-08` | `MasterDB` reader-lease + `exclusive()` + legacy root discovery | Phase 2 | `db/master_db.py` | Multi-thread readers + exclusive swap contention test |
| `R-09` | Hardened `roboninon.win` updater + `db_versions` seed/upsert | Phase 2 | `db/updater.py`, `core/fsutil.py` | Same-drive stage, history copy, re-download same SHA256 |
| `R-10` | Atomic background FTS5 `trigram` + escaped `<3`-char `LIKE` | Phase 2 | `db/fts_index.py` | JP substring, 1–2 char `%/_\` escaping, rebuild states |
| `R-11` | Dynamic A1 resolver (`cdn_mapping` vs `context_only`) + reverse index | Phase 2 | `db/resolver.py`, `context/annotator.py` | 1:1 parity test vs `docs/audit/resolver-rule-table.md` |
| `R-12` | Hardened streaming downloader (A3) + dual-dir preflight | Phase 3 | `cdn/downloader.py`, `core/fsutil.py` | In-flight dedupe, Range resume, corrupt cache miss, 403/404 |
| `R-13` | `PipelineRunner` + `ProcessPoolExecutor` `BrokenProcessPool` replay | Phase 3 | `pipeline/runner.py`, `_unity_env.py`, `unity_ops.py` | `os._exit(1)` crash attribution test (1 fail, siblings pass) |
| `R-14` | Output namespacing, Windows-safe filenames, `D1` Misora handoff | Phase 3 | `pipeline/unity_ops.py`, `pipeline/handoff.py` | `CON`/`NUL` guard, `<=240` chars, exact CDN basename copy |
| `R-15` | Independent CDN + DB delta (`A7`), silent baseline, mass-change guard | Phase 4 | `delta/engine.py`, `db/db_delta.py`, `delta/reports.py` | Pre-load A7 tests, `change_kind`, `ATTACH` 10k cap, exports |
| `R-16` | 3-panel PySide6 GUI + paginated table + ordered `closeEvent()` | Phase 5 | `ui/*.py` | Offscreen Qt smoke test (`QT_QPA_PLATFORM=offscreen`) |
| `R-17` | P1 raw DB export (CSV/JSON/SQL), local extracted FTS5, BepInEx badge, CLI | Phase 5 | `db/master_db.py`, `db/extracted_fts.py`, `context/bepinex_guard.py`, `cli.py` | Exact basename guard, deduped FTS5, T5 CLI >500 MB block |
| `R-18` | P2 Media (`UsmToolkit`+`ffmpeg`, `vgmstream`), dual-EXE onedir packaging, QA | Phase 6 | `pipeline/media_ops.py`, `packaging/kyouka.spec`, `THIRD_PARTY_NOTICES.md` | Mocked CLI adapters, frozen bundle smoke test, G4 lint |

---

## 2. Technical Risk Register & Mitigations

| Risk ID | Risk Description | Severity | Mitigation Enforced in `v1.2` |
| :--- | :--- | :--- | :--- |
| `RK-01` | Windows `WinError 32` / `PermissionError` during `master.db` swap or test teardown | High | `MasterDB` short-lived `reader()` + `exclusive(timeout=30)` lock; same-drive `.downloading` staging; `replace_with_retry()`; `StateStore.close()` closes all `threading.local` readers + `wal_checkpoint(TRUNCATE)`. |
| `RK-02` | Corrupt Unity 6 bundle crashes native C/C++ decoder and aborts batch | High | `ProcessPoolExecutor` isolation + `BrokenProcessPool` 1-worker replay so only the crashing item fails; single-process fallback setting. |
| `RK-03` | Overlapping `all2_assetmanifest` + category manifest causes PK violation | High | Staging deduplication on `(pool, logical_path)` preferring specific manifests over `all2_assetmanifest` + MD5 conflict warning. |
| `RK-04` | `QTreeView` freezes when loading 100k+ manifest entries | High | Tree displays folder/group nodes ONLY; Center `QTableView` paginates (`canFetchMore`/`fetchMore`); selection uses SQL-backed specs. |
| `RK-05` | `launch_kyouka.bat` or CLI `--help` loads `PySide6` or spawns GUI loops | Medium | `main.py` calls `freeze_support()` first and dispatches `len(sys.argv) > 1` to `cli.py` without importing `PySide6`; dual-EXE onedir packaging separates GUI (`console=False`) and CLI (`console=True`). |
| `RK-06` | Untracked user files or local `master.db` accidentally deleted in Phase 1 cleanup | Critical | Commit 3 uses `git rm` on tracked paths ONLY, runs `git status --ignored --short` pre-check, never runs `rm -rf`, and never touches `master.db`. |
| `RK-07` | Resumed `.part` download or same-size corrupted cache passes validation | Medium | Cache hits verify BOTH size and MD5; resumed MD5 mismatch automatically retries once from byte `0`. |
| `RK-08` | `resolver-rule-table.md` count drifts between docs and code | Medium | Dynamic runtime parser + 1:1 parity test against `docs/audit/resolver-rule-table.md`; zero hardcoded counts. |

---

## 3. 4-AI Audit Closure Matrix (`v1.1 -> v1.2`)

| Audit Item | Raised By | Resolution Applied in `v1.2` | Target Files |
| :--- | :--- | :--- | :--- |
| A1: Resolver table sync & dynamic parse (`cdn_mapping` vs `context_only`) | All 4 AIs | Dynamic loader, kind split, 1:1 parity test, sync reminder | `00_`, `01_`, `02_`, `03_`, `PHASE_2` |
| A2: Missing `__main__.py` & CLI dispatch without `PySide6` | All 4 AIs | Added `__main__.py` in Phase 1; lazy `main.py` CLI dispatch in Phase 5 | `01_`, `03_`, `PHASE_1`, `PHASE_5` |
| A3: Phase 1 commit order, pure `story_codec` whitelist, untracked user-file protection | All 4 AIs | 4-commit green sequence, `UnityPy`-free `story_codec.py`, `git rm`-only guard | `01_`, `03_`, `PHASE_1` |
| A4: `MasterDB` reader lease, `exclusive()`, same-drive staging, `replace_with_retry()`, legacy root discovery | ChatGPT, Claude, Gemini | Full reader-lease lock design + `core/fsutil.py` + discovery fallback order | `01_`, `03_`, `PHASE_1`, `PHASE_2` |
| A5: Missing `A1–A7` & G8 Exit Report template; `A3`/`A4` numbering fix | Qwen | Added §5 (`A1–A7`) & §6 (G8 template) in `03_`; fixed `PHASE_3` ref to `(A3)` | `03_`, `PHASE_3` |
| A6: Overlapping sub-manifest PK collision & no-op sync bloat | Gemini, Claude | Specific-over-`all2` dedupe, lowercase hashes, deterministic `manifest_set_hash` skip | `01_`, `03_`, `PHASE_1` |
| A7: `BrokenProcessPool` crash attribution + `_unity_env.py` + `pipeline.max_workers` | Claude, Gemini, Qwen | Throwaway 1-worker replay + `os._exit(1)` test + centralized `configure_unitypy()` | `01_`, `03_`, `PHASE_3` |
| A8: `db_versions` seeding, `archive_path` update, `ON CONFLICT(sha256) DO UPDATE` | Gemini, Claude | Startup seed + silent first DB baseline + upsert | `01_`, `03_`, `PHASE_2` |
| B1–B5: Single DDL owner, acyclic deps, downloader hardening, `ATTACH` DB delta, GUI scale/teardown, T5 CLI guard, USM demux+mux, dual-EXE onedir, non-circular Phase 6 tests | All 4 AIs | Embedded across `01_`, `03_`, `04_`, and `PHASE_1..6` | All files |
