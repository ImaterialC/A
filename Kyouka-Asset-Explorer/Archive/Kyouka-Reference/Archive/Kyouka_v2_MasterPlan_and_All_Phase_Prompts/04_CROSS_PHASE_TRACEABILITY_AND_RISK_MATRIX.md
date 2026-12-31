# Cross-Phase Traceability & Risk Audit Matrix

Designed so independent AI reviewers can audit full requirement coverage, contract alignment, and risk mitigation across Phases 1–6 in one pass.

---

## 1. Requirement-to-Phase-to-Test Traceability

| Requirement / Mandate | Source | Implemented In | Enforcing Automated Test(s) |
| :--- | :--- | :--- | :--- |
| Clean repo (remove `OLD/`, `OLD2/`, legacy CLI, `-wal`/`-shm` safely) | Owner / G5 / T8 | Phase 1 Step 1 | `git status` + `git ls-files` audit + verified `legacy-v1-archive` gate |
| Zero code edits to browse CDN folders (Virtual Tree + Raw toggle + Smart Views) | Owner / KAE-UNIFY-004 | Phase 1 (`cdn/manifest.py`) + Phase 5 (`ui/tree_panel.py`) | `test_phase1_tree_and_catalog_search.py`, `test_phase5_gui_smoke.py` |
| A2 Version Discovery (`1x estertion` browser UA -> Akamai verify -> bounded fallback -> UTC+hash) | Amendment A2 / T2 | Phase 1 (`cdn/version_finder.py`) | `test_phase1_version_finder.py` |
| Verified 2-hash rule across all 3 pools (`col2` URL, `col1` MD5, `col4` size) | Phase 0b T4 | Phase 1 (`cdn/manifest.py`) + Phase 3 (`cdn/downloader.py`) | `test_phase1_manifest_parser.py`, `test_phase3_downloader.py` |
| Story path template `a/storydata_<id>.unity3d` | Phase 0 T2 | Phase 1 (`cdn/manifest.py`) + Phase 2 (`db/resolver.py`) | `test_phase1_manifest_parser.py`, `test_phase2_resolver.py` |
| `master.db` opened `mode=ro&immutable=1` (zero `-wal`/`-shm`) | K4.4 / T6 | Phase 2 (`db/master_db.py`) + Phase 4 (`db/db_delta.py`) | `test_phase2_master_db_immutable.py`, `test_phase4_db_delta.py` |
| Hardened `roboninon.win` updater (`HEAD` 8-digit version + `Content-Length`, close -> history -> `os.replace()`) | T3 / T1 | Phase 2 (`db/updater.py`) | `test_phase2_db_updater.py` |
| `DB -> CDN` Context Search (FTS5 `trigram` + `<3`-char `LIKE`, A1 verified rules only, Anti-404 check) | Owner / A1 / A5 / A6 | Phase 2 (`db/fts_index.py`, `db/resolver.py`) + Phase 5 (`ui/`) | `test_phase2_fts5_trigram.py`, `test_phase2_resolver.py` |
| Context Drawer (3 tabs: Context / Glossary Legend / Raw Metadata) + Provenance tags | R2ChatGPT / K4.2 / K4.8 | Phase 2 (`context/glossary.py`, `context/annotator.py`) + Phase 5 (`ui/context_drawer.py`) | `test_phase2_context_annotator.py`, `test_phase5_gui_smoke.py` |
| Separate Download / Extract (no convert) / Convert + Offline Reprocessing + MD5 cache | Owner / S4.1 / K4.7 | Phase 3 (`cdn/downloader.py`, `pipeline/runner.py`, `pipeline/unity_ops.py`) | `test_phase3_pipeline_stages.py` |
| Unity 6 (`UnityPy 1.25.x`, `6000.0.58f2`) + byte-exact `story_codec` preservation | PAE 2026 / T4 | Phase 1 Step 1 + Phase 3 (`pipeline/story_codec.py`, `pipeline/unity_ops.py`) | `test_story_codec_characterization.py`, `test_phase3_pipeline_stages.py` |
| `D1` Misora RAW `.unity3d` handoff (zero renaming/redirection) | C1 / C2 / D1 / O1 | Phase 3 (`pipeline/handoff.py`) | `test_phase3_handoff_d1.py` |
| Delta Update: silent first baseline, atomic staging, manual `acknowledged_at`, mass-change warning | R4Claude / R5Claude / K4.1 | Phase 1 (`cdn/manifest.py`) + Phase 4 (`delta/engine.py`, `delta/reports.py`) | `test_phase1_state_and_snapshots.py`, `test_phase4_delta_engine.py` |
| Independent CDN vs DB pre-load updates | Amendment A7 | Phase 2 (`db/updater.py`) + Phase 4 (`delta/engine.py`, `db/db_delta.py`) | `test_phase4_preload_independence.py` |
| P1 Read-Only Raw DB Export (NO `*_translation`, NO re-inject) | 2B / R4Claude | Phase 5 (`db/master_db.py`, `ui/`) | `test_phase5_raw_db_export.py` |
| P1 Local Extracted Text Search (Layer 3; bulk 2.23 GB preset PARKED) | T5 / A5 | Phase 5 (`pipeline/`, `ui/`) | `test_phase5_local_extracted_fts.py` |
| P1 Read-Only BepInEx Guard Badge | K4.9 | Phase 5 (`context/bepinex_guard.py`, `ui/asset_table.py`) | `test_phase5_bepinex_guard.py` |
| P1 Minimal Headless CLI (`sync`, `delta report`, `fetch`) | 3A / D4.2 | Phase 5 (`cli.py`) | `test_phase5_cli_minimal.py` |
| P2 Opt-In Movie/Audio external tools + graceful degradation | Owner / S4.1 | Phase 6 (`pipeline/media_ops.py`) | `test_phase6_media_ops.py` |
| LGPL PySide6 Onedir Windows Packaging + English-Only Audit | R5Claude / G4 | Phase 6 (`scripts/build_windows_onedir.py`, QA audit) | `test_phase6_english_and_hygiene.py` |

---

## 2. Critical Technical Risks & Built-In Mitigations

| Risk | Likelihood | Impact | Mitigation Baked Into Prompts |
| :--- | :--- | :--- | :--- |
| **`database is locked` in `state.sqlite`** under 4 download threads + FTS5 indexer | High if naive | High | `PRAGMA journal_mode=WAL`, `busy_timeout=10000`, AND strict **single-writer queue** in `core/state_store.py` (Phase 1). |
| **Windows `PermissionError` during `master.db` swap** | High if naive | High | `db/updater.py` explicitly calls `master_db.close()` before `os.replace()` and `master_db.reopen()` after (Phase 2), verified by Windows unit test. |
| **Native `UnityPy` crash killing PySide6 GUI** on a corrupt bundle | Medium | High | Extraction runs inside `ProcessPoolExecutor` (`spawn` + `freeze_support()`), with a configurable `use_process_pool` toggle (Phase 3). |
| **False 100% checksum failure** if `col2` (16-hex) is checked as MD5 | Eliminated | Critical | Phase 0b proved `col2` = `url_hash` and `col1` = `md5_hash` across all 3 pools; column names strictly separated in `state.sqlite` DDL (Phase 1 & 3). |
| **403 Forbidden from `estertion.win`** on repeated/bare-UA requests | High if naive | Medium | `version_finder.py` sends explicit browser UA, caches response, calls `estertion.win` at most once per sync, with bounded Akamai fallback (Phase 1). |
| **Cross-thread Qt crash / teardown hang** | High if naive | High | Strict `ui/workers.py` Qt signal bridge; zero cross-thread widget calls; headless `QT_QPA_PLATFORM=offscreen` smoke test checks clean teardown (Phase 5). |
| **Deleting `modules/` in Phase 1 before porting `story_codec`/`glossary`** | Medium | Medium | Phase 1 Step 1 explicitly extracts `config/glossary.json` and ports `story_codec.py` BEFORE deleting `modules/`; legacy `db_explorer.py` & `bepinex_guard.py` remain safely retrievable via `git show legacy-v1-archive:...`. |
| **`PySide6` missing in local Python 3.12.10 env** (observed in T7) | Confirmed | Medium | Phase 5 Prerequisites include explicit check/install gate (`py -3.12 -m pip install PySide6`) before running Qt code or tests. |
| **Scope creep (translation/repack features sneaking back in)** | Medium | Medium | Explicit CUT list repeated in Shared Contracts + automated Phase 5/6 checks (`test_phase5_raw_db_export.py` asserts zero `*_translation` headers). |
