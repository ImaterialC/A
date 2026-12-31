# Cross-Phase Traceability, Risk Register & Audit Closure Matrix (`v1.3`)

**Spec Baseline:** `KAE-UNIFY-004` (`v1.3`)
**Purpose:** Guarantees every locked requirement, empirical Phase 0/0b finding, 4-AI audit patch, and `v1.3` repo-verification fix maps to an exact phase, module, and automated verification gate.

---

## 1. Requirement-to-Phase Traceability Matrix

| Req ID | Capability / Mandate | Target Phase | Primary Modules | Automated Verification Gate |
| :--- | :--- | :--- | :--- | :--- |
| `R-01` | Archive gate + safe tracked-only legacy cleanup | Phase 1 | `.gitignore`, `pyproject.toml`, `git rm` | Archive tag/zip check + `git status --ignored` guard |
| `R-02` | Runnable editable package (`__main__.py`, CLI-first dispatch, frozen path helpers) | Phase 1 & 5A | `__main__.py`, `main.py`, `core/config.py`, `launch_kyouka.bat` | `py -3.12 -m kyouka --help` without importing `PySide6` |
| `R-03` | Single DDL owner + WAL single-writer + per-thread readers | Phase 1 | `core/state_store.py`, `core/fsutil.py` | Concurrent read/write test + clean Windows `close()` |
| `R-04` | A2 version discovery + 60s cooldown + bounded `HEAD` probe | Phase 1 | `cdn/version_finder.py` | Mocked estertion 200/403 + cooldown + cap=20 tests |
| `R-05` | Verified 3-pool endpoints + 2-hash parser + sub-manifest dedupe + no-op sync | Phase 1 | `cdn/manifest.py` | Exact 3-pool URLs, lowercase hash, `all2` precedence, no-op skip |
| `R-06` | Deterministic folder-only virtual tree + Catalog Search | Phase 1 | `cdn/manifest.py`, `config/tree_rules.json` | 300k-row scale benchmark + `EXPLAIN QUERY PLAN` + `icon_icon_*` match |
| `R-07` | Pure `story_codec.py` whitelist (zero `UnityPy` imports) | Phase 1 | `pipeline/story_codec.py` | AST/import test + byte-exact characterization test |
| `R-08` | `MasterDB` reader-lease + `exclusive()` + legacy root discovery | Phase 2 | `db/master_db.py` | Multi-thread readers + exclusive swap contention test |
| `R-09` | Hardened `roboninon.win` updater + `active_path` history archive + upsert | Phase 2 | `db/updater.py`, `core/fsutil.py` | Same-drive stage, first-update legacy-root archive, same SHA256 upsert |
| `R-10` | Atomic background FTS5 `trigram` + escaped `<3`-char `LIKE` | Phase 2 | `db/fts_index.py` | JP substring, 1–2 char `%/_\\` escaping, rebuild states |
| `R-11` | Dynamic A1 first-table resolver (`cdn_mapping` vs `context_only`) + reverse index | Phase 2 | `db/resolver.py`, `context/annotator.py` | 1:1 parity test vs `docs/audit/resolver-rule-table.md` |
| `R-12` | Hardened streaming downloader (A3) + dual-dir preflight | Phase 3 | `cdn/downloader.py`, `core/fsutil.py` | In-flight dedupe, Range resume, corrupt cache miss, 403/404 |
| `R-13` | `PipelineRunner` + Unity 6 `surrogateescape` + `BrokenProcessPool` replay | Phase 3 | `pipeline/runner.py`, `_unity_env.py`, `unity_ops.py` | `os._exit(1)` crash attribution test + `surrogateescape` binary round-trip |
| `R-14` | Output namespacing, Windows-safe filenames, `D1` Misora handoff | Phase 3 | `pipeline/unity_ops.py`, `pipeline/handoff.py` | `CON`/`NUL` guard, `<=240` chars, exact CDN basename copy |
| `R-15` | Independent CDN + DB delta (`A7`), silent baseline, NULL-safe `ATTACH` diff | Phase 4 | `delta/engine.py`, `db/db_delta.py`, `delta/reports.py` | Pre-load A7 tests, `IS NOT` NULL diff, no-PK fallback, 10k cap, exports |
| `R-16` | P1 raw DB export (CSV/JSON/SQL), local extracted FTS5, recursive BepInEx badge, CLI | Phase 5A | `db/master_db.py`, `db/extracted_fts.py`, `context/bepinex_guard.py`, `cli.py` | Recursive exact-basename guard, deduped FTS5, T5 CLI `>500 MB` block |
| `R-17` | 3-panel PySide6 GUI + paginated table + UI FTS hook + ordered `closeEvent()` | Phase 5B | `ui/*.py` | Offscreen Qt smoke test (`QT_QPA_PLATFORM=offscreen`) |
| `R-18` | P2 Media (`UsmToolkit`+`ffmpeg`, `vgmstream` `.acb`/`.awb` staging), dual-EXE onedir, QA | Phase 6 | `pipeline/media_ops.py`, `packaging/kyouka.spec`, `THIRD_PARTY_NOTICES.md` | Mocked CLI adapters, frozen bundle smoke test, scoped G4 lint |

---

## 2. Technical Risk Register & Mitigations

| Risk ID | Risk Description | Severity | Mitigation Enforced in `v1.3` |
| :--- | :--- | :--- | :--- |
| `RK-01` | Windows `WinError 32` / `PermissionError` during `master.db` swap or test teardown | High | `MasterDB` short-lived `reader()` + `exclusive(timeout=30)` lock; same-drive `.downloading` staging; `replace_with_retry()`; `StateStore.close()` closes all `threading.local` readers + `wal_checkpoint(TRUNCATE)`. |
| `RK-02` | Corrupt Unity 6 bundle crashes native C/C++ decoder and aborts batch | High | `ProcessPoolExecutor` isolation + `BrokenProcessPool` 1-worker replay so only the crashing item fails; single-process fallback setting. |
| `RK-03` | Overlapping `all2_assetmanifest` + category manifest causes PK violation | High | Staging deduplication on `(pool, logical_path)` preferring specific manifests over `all2_assetmanifest` + MD5 conflict warning. |
| `RK-04` | `QTreeView` freezes when loading 100k+ manifest entries | High | Tree displays folder/group nodes ONLY; Center `QTableView` paginates (`canFetchMore`/`fetchMore`); selection uses SQL-backed specs. |
| `RK-05` | `launch_kyouka.bat` or CLI `--help` loads `PySide6` or fails `ModuleNotFoundError` | Medium | Editable install + `pythonpath = ["src"]` in Phase 1; `main.py` calls `freeze_support()` first and dispatches `len(sys.argv) > 1` to `cli.py` without importing `PySide6`; dual-EXE onedir packaging separates GUI and CLI. |
| `RK-06` | Untracked user files or local `master.db` accidentally deleted in Phase 1 cleanup | Critical | Commit 3 uses `git rm` on tracked paths ONLY, runs `git status --ignored --short` pre-check, never runs `rm -rf`, and never touches `master.db`. |
| `RK-07` | Unity 6 `TextAsset.m_Script` binary payload corrupted by plain UTF-8 encoding | High | Locked `val.encode("utf-8", "surrogateescape")` contract in `unity_ops.py` with synthetic surrogate byte test. |
| `RK-08` | Frozen bundle fails to find `docs/audit/resolver-rule-table.md` or `config/` defaults | High | Unified `core/config.py:get_resource_path()` resolving `sys._MEIPASS` when frozen, verified in Phase 6 frozen smoke test. |
| `RK-09` | First `master.db` update from legacy root skips archiving old DB (breaking `V1 -> V2` DB delta) | High | `updater.py` copies `master_db.active_path` (even when `target_db_path` does not exist yet) into `data/db/history/` and updates prior row's `archive_path`. |

---

## 3. Audit Closure Matrix (`v1.2 -> v1.3`)

| Audit Item | Resolution Applied in `v1.3` | Target Files |
| :--- | :--- | :--- |
| **B1:** `resolver-rule-table.md` duplicate table & `EVENT-*` vs `DATE-01` kind mismatch | First-table-only parser; deterministic `VERIFIED` + `N/A` -> `context_only` (`DATE-01`); `EVENT-02` `cdn_mapping`, `EVENT-01` `DISABLED` | `00_`, `01_`, `02_`, `03_`, `PHASE_2` + PR on `Kyouka-Asset-Explorer` |
| **B2:** Missing exact 3-pool JP CDN manifest endpoints | Locked `AssetBundles/Windows/manifest/manifest_assetmanifest` (+ sub-manifests), `Movie/PC/High/manifest/movie2manifest`, `Sound/manifest/soundmanifest` | `01_`, `02_`, `PHASE_1` |
| **B3:** `tree_rules.json` mismatch against live `a/icon_icon_*` prefixes | Updated `config/tree_rules.json` to `a/icon_icon_item_`, `a/icon_icon_equipment_`, `a/icon_icon_unit_` | `02_`, `03_`, `PHASE_1` |
| **B4:** Unity 6 (`UnityPy 1.25.0`) `TextAsset.m_Script` `surrogateescape`, `m_Name`, safe `container` | Locked binary read contract + unit test in `PHASE_3` | `01_`, `02_`, `PHASE_3` |
| **B5:** Frozen PyInstaller lookup for `docs/audit/resolver-rule-table.md` | Added `get_resource_path()` + `get_runtime_root()` in `core/config.py` (Phase 1) and wired into Phase 2 & 6 | `01_`, `02_`, `03_`, `PHASE_1`, `PHASE_2`, `PHASE_6` |
| **C1:** `src/` editable install, pytest `pythonpath`, exact Commit 3 file list | Added `pip install --no-deps --no-build-isolation -e .`, `pythonpath = ["src"]`, explicit handling of `TUTORIAL_EN.md`, `.gitkeep`, `manifests/README.md`, `test_manifest_parser_fixture.py` | `PHASE_1` |
| **C2:** First-update legacy root `master.db` missing from `data/db/history/` | `updater.py` copies `master_db.active_path` (read-only) to history even if `target_db_path` does not exist yet | `01_`, `03_`, `PHASE_2` |
| **C3:** Unspecified `fts_db_text` table scope; SQLite `!=` NULL bug & no-PK tables; `ESCAPE '\'` typo | Deterministic text-table filter in Phase 2; `IS NOT` + `quote_ident()` + full-row `EXCEPT` fallback in Phase 4; fixed `03_` §5 A5 | `01_`, `03_`, `PHASE_2`, `PHASE_4` |
| **C4:** Flat vs recursive `bepinex_guard.py`; missing `extracted_fts.py` caller boundary | Recursive `os.walk`/`rglob` with exact case-insensitive basename; `extracted_fts` invoked from `cli.py` and `ui/` only | `01_`, `PHASE_5A`, `PHASE_5B` |
| **C5:** Hash-named cache breaking `vgmstream`/`UsmToolkit` & `.acb`/`.awb` pairs; `G4` lint false-positive on `.github/` | Original-basename temp staging + `.acb`/`.awb` pair co-staging; strict `G4` lint scope (`src/`, `docs/`, `README.md`, `tests/`) | `01_`, `03_`, `PHASE_6` |
| **Token Optimization:** Heavy Phase 5 split + Cross-Phase Interface Cheat Sheet | Split Phase 5 into `PHASE_5A` and `PHASE_5B`; added §6 Public Interface Summary to `G8` template | `00_`, `03_`, `PHASE_5A`, `PHASE_5B` |


## v1.4 Additional Traceability

| Req ID | Capability | Phase | Verification |
|---|---|---|---|
| R-19 | Optional manifest/ prefix normalization | 1B | Prefixed and bare fixtures resolve identically |
| R-20 | Indexed path-prefix filters and tree precedence | 1B | Query plan uses index; longest-prefix/tie tests |
| R-21 | Shared SelectionSpec and JobSpec | 1B, 4, 5A, 5B | All callers use one job builder |
| R-22 | StateStore cross-thread cleanup | 1B | Background read, join, owner close, immediate unlink |
| R-23 | Runtime resolver RULE_BINDINGS | 2 | SQL binding, pattern grammar, parity and NULL tests |
| R-24 | Atomic stored-content FTS5 | 2 | Rebuild twice without duplicates; non-ready status gating |
| R-25 | Same-SHA DB update preservation | 2 | No archive/swap; acknowledgement/archive retained |
| R-26 | Pipeline output/cache/handoff contracts | 3 | Relative output directory identity, pruning order, Sprite and Texture2D |
| R-27 | Content-only mass-change and leased DB diff | 4 | url_only/size_only excluded; current DB lease held |
| R-28 | Glob fetch and exact-ID acknowledgement | 5A | Active-snapshot logical_path glob; report IDs acknowledged |
| R-29 | GUI worker lifecycle | 5B-1/2 | Deferred close while workers remain; no resource race |
| R-30 | Frozen native dependency evidence | 6 | pip freeze captured; frozen imports and one-item ProcessPool smoke |
