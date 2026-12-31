# Kyouka Asset Explorer v2 — Master Plan & All Phase Prompts (v1.3)

**Package Version:** `v1.3` (Post-Repo-Verification Hardening Release — Ready for Phase 1 Execution)
**Spec Baseline:** `KAE-UNIFY-004` + Phase 0 / 0b Verified Empirical Ground Truth + Consolidated 4-AI Audit Patches + Repo Cross-Check (`v1.2 -> v1.3`)
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer` (`D:\Kyouka-Asset-Explorer`)
**Target Runtime:** Windows 64-bit, Python `3.12` (`>=3.11, <3.15`), `PySide6` (LGPL onedir), `UnityPy>=1.25.0,<1.26.0`, `requests`, `Pillow`, `sqlite3`

---

## 1. What Changed in `v1.3` (Repo-Verified Blockers & Token-Efficiency Fixes)

`v1.3` resolves 5 execution blockers and 5 cross-phase implementation gaps discovered by cross-checking `v1.2` directly against `ImaterialC/Kyouka-Asset-Explorer` (`8d792cf7`) and `ImaterialC/priconne-asset-extractor` (`5542d883`):

- **Blockers Closed (`B1–B5`):**
  1. **B1 — Resolver Table Alignment:** Aligned `02_` and `PHASE_2` with the actual `docs/audit/resolver-rule-table.md`: parser reads ONLY the first 7-column Markdown table, `kind="context_only"` applies deterministically when `Status == "VERIFIED"` and `CDN Pattern == "N/A"` (`DATE-01`), while `EVENT-02` is `VERIFIED` `cdn_mapping` (`a/event_shiori_teaser_<event_id>.unity3d`) and `EVENT-01` is `DISABLED`.
  2. **B2 — Verified 3-Pool JP CDN Manifest Endpoints:** Documented exact Akamai manifest URLs (2-stage `AssetBundles/Windows/manifest/manifest_assetmanifest` + sub-manifests, `Movie/PC/High/manifest/movie2manifest`, `Sound/manifest/soundmanifest`) so Phase 1 never guesses paths or burns Codex tokens inspecting legacy repos.
  3. **B3 — Live `icon_icon_*` Tree Prefixes:** Updated `config/tree_rules.json` to match verified live prefixes (`a/icon_icon_item_`, `a/icon_icon_equipment_`).
  4. **B4 — Unity 6 (`UnityPy 1.25.0`) Binary `TextAsset` Contract:** Locked `surrogateescape` encoding for `TextAsset.m_Script`, `m_Name` attribute usage, and defensive `container` attribute checks in `PHASE_3`.
  5. **B5 — Unified Frozen Resource Resolution:** Added `get_resource_path(rel_path)` and `get_runtime_root()` in `core/config.py` (Phase 1) so both `config/` defaults and `docs/audit/resolver-rule-table.md` resolve reliably inside frozen PyInstaller bundles.
- **Cross-Phase Hardening (`C1–C5`) & Codex Quota Optimization:**
  - **C1:** Explicit editable install (`pip install --no-deps --no-build-isolation -e .`) + `[tool.pytest.ini_options] pythonpath = ["src"]` in Phase 1 Commit 1; explicit cleanup dispositions for `docs/TUTORIAL_EN.md`, `.gitkeep` placeholders, `manifests/README.md`, and `tests/test_manifest_parser_fixture.py`.
  - **C2:** Fixed first-update legacy root `master.db` archiving in `PHASE_2` (`updater.py` archives `master_db.active_path` even when `data/db/master.db` does not exist yet so Phase 4 DB delta works on the very first update).
  - **C3:** Deterministic table/column scope for `fts_db_text` (Phase 2); NULL-safe `IS NOT`, `quote_ident()`, and no-PK full-row `EXCEPT` fallback in `db_delta.py` (Phase 4). Also fixed the `ESCAPE '\'` typo in `03_` §5 A5.
  - **C4:** Recursive `bepinex_guard.py` scan (exact case-insensitive basename match only) and explicit wiring of `extracted_fts.py` from `cli.py` and `ui/` without breaking the acyclic `pipeline/ -> db/` boundary.
  - **C5:** Original-basename + `.acb`/`.awb` pair temp staging in `media_ops.py` (Phase 6), and explicit `G4` lint scoping to `src/`, `docs/`, `README.md`, and `tests/` (excluding `.github/` and `.gdrive-sync-filter`).
  - **Codex Token Discipline:** Split heavy Phase 5 into **`PHASE_5A` (P1 Utilities & Headless CLI)** and **`PHASE_5B` (PySide6 Desktop GUI)**, and added a **Public Interface Summary** section to the `G8` Exit Report template so subsequent phases never re-read entire prior-phase modules.

---

## 2. Pre-Flight Owner Actions Before Running Phase 1

1. **Merge & Pull Repo Cleanup PR:** Merge the PR deduplicating `docs/audit/resolver-rule-table.md` in `ImaterialC/Kyouka-Asset-Explorer` and run `git pull` in `D:\Kyouka-Asset-Explorer`.
2. **Push Archive Tag to Remote (Recommended):** Run `git push origin legacy-v1-archive` in `D:\Kyouka-Asset-Explorer` so the verified local archive tag is backed up on GitHub as well.
3. **Confirm `master.db` Backup:** Phase 1 is strictly forbidden from deleting or modifying your local `D:\Kyouka-Asset-Explorer\master.db`, and Commit 3 touches git-tracked legacy paths only.

---

## 3. Package Contents & Execution Order

| File | Purpose |
| :--- | :--- |
| `00_README.md` | Package overview, `v1.3` changelog, pre-flight checklist, and execution guide. |
| `01_MASTER_PLAN_KAE_UNIFY_004.md` | Self-contained `v1.3` Master Architecture Blueprint (`KAE-UNIFY-004`). |
| `02_PHASE0_VERIFIED_BASELINE.md` | Locked empirical ground truth from Phase 0 / 0b probes + verified 3-pool manifest URLs. |
| `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` | Binding Codex guardrails (`G1–G8`), Amendments (`A1–A7`), SQLite DDL, JSON config schemas, module boundaries, and `G8` Exit Report + Interface Cheat Sheet template. |
| `04_CROSS_PHASE_TRACEABILITY_AND_RISK_MATRIX.md` | Requirement-to-phase traceability, risk register, and `v1.2 -> v1.3` audit closure matrix. |
| `prompts/PHASE_1_CLEANUP_SCAFFOLD_CATALOG.md` | Codex prompt: Archive gate, safe cleanup, editable `src/` scaffold, `StateStore`, `A2` version finder, 3-pool 2-hash manifest sync, virtual tree, catalog search. |
| `prompts/PHASE_2_CONTEXT_ENGINE_DB_INTEGRATION.md` | Codex prompt: `MasterDB` reader lease, hardened `roboninon.win` updater (with legacy-root history archive), background FTS5 `trigram`, dynamic `A1` resolver + reverse index, glossary annotator. |
| `prompts/PHASE_3_DOWNLOADER_PIPELINE_HANDOFF.md` | Codex prompt: Thread-safe streaming downloader, hash cache, dual-path preflight, Unity 6 `unity_ops.py` (`surrogateescape`), `PipelineRunner` + `BrokenProcessPool` replay, `D1` Misora handoff. |
| `prompts/PHASE_4_UNIFIED_DELTA_CENTER.md` | Codex prompt: Silent baseline, manual `acknowledged_at`, mass-change guard, `change_kind` CDN delta, NULL-safe SQLite `ATTACH` DB delta, unified "What's New" summary, MD/CSV/JSON exports. |
| `prompts/PHASE_5A_P1_UTILS_AND_CLI.md` | Codex prompt: P1 raw DB export, P1 local extracted FTS5, P1 recursive exact-basename BepInEx guard, and headless CLI + `main.py` dispatch (no `PySide6`). |
| `prompts/PHASE_5B_PYSIDE6_DESKTOP_GUI.md` | Codex prompt: `PySide6` install gate, 3-panel English desktop GUI, paginated center table, Context Drawer, Delta Center, Queue dock, UI `extracted_fts` wiring, ordered `closeEvent()` teardown. |
| `prompts/PHASE_6_MEDIA_PACKAGING_QA.md` | Codex prompt: P2 opt-in USM (`UsmToolkit` + `ffmpeg`) & audio (`vgmstream` with `.acb`/`.awb` staging), dual-EXE onedir PyInstaller spec, `THIRD_PARTY_NOTICES.md`, frozen smoke test, English-only & release QA. |

---

## 4. How to Run with Local Codex (Low-Quota Discipline)

1. Execute strictly **one prompt per session**: `PHASE_1` -> `PHASE_2` -> `PHASE_3` -> `PHASE_4` -> `PHASE_5A` -> `PHASE_5B` -> `PHASE_6`.
2. Keep `03_SHARED_CODEX_RULES_AND_CONTRACTS.md`, the current `prompts/PHASE_*.md`, and **Section 6 (Public Interface Summary)** from prior Exit Reports in context. Avoid loading raw CDN manifests, `D:\Misora-Editor\misora.py`, or archived legacy scripts.
3. Never advance to the next session if any exit gate fails or reports unapproved deviations.
