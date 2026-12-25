# Kyouka Asset Explorer (`v1.0.142` @ `ef2ff663`) — Dual-AI Audit Adjudication & Remediation Plan

- **Date:** 2026-12-26
- **Adjudicator:** Lead Web AI
- **Audited Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `v1.0.142` (`ef2ff663acd3c96d011829aa39386f44b18f6d2c`, `ai-slices` @ `88a5cddd`)
- **Raw Reports Adjudicated (10 immutable reports across 5 identical segments):**
  - **Segment 1 (CDB & Master DB):** GPT (`1277d7ed`) + Qwen (`0j5ugy9io`)
  - **Segment 2 (CDN Pipeline, Delta, Workers & Retry):** GPT (`315fa3e8`) + Qwen (`j6tb418kk`)
  - **Segment 3 (Unity Pipeline, Extractors, TypeTree, Spine & Inventory):** GPT (`01bb7036`) + Qwen (`e3r04hnok`)
  - **Segment 4 (Search, Metadata, Glossary/Aliases, IntentResolver & Explorer):** GPT (`a1377d40`) + Qwen (`lumm5sd4c`)
  - **Segment 5 (Post-M-09 GUI Shell, `src/ui/*` & CLI):** GPT (`326b9a07`) + Qwen (`33t2fgqzl`)
- **Out-of-Scope Note:** `leave-it-to-mimi-repository-audit (1).md` targets `ImaterialC/Leave-it-to-Mimi` (`e684c783`) and is excluded from Kyouka remediation.

---

## 1. Executive Verdict

**Zero Critical vulnerabilities** were found across the entire codebase by either independent auditor. Core invariants that held up strongly under adversarial scrutiny from **both** GPT (with real Python + Xvfb + real `0003.cdb` / `master_cdb_derived.db` execution) and Qwen (line-by-line canonical audit):
- **G-09 GUI decomposition:** 0 forbidden `src.gui` imports across all 26 `src/ui/*` modules; clean callback wiring and Tk queue/token marshalling.
- **380-table CDB adapter:** Decoded the newer uploaded `0003.cdb` cleanly into all 380 tables with 0 drift; SSRF DNS pinning/redirect validation, AES-GCM/LZ4 bounds, and optional savepoint isolation held up.
- **Metadata SQL & formula hardening:** Parameterized queries, `LIKE ... ESCAPE '!'`, 64-probe ceiling, and CSV/TSV formula guards held up with 0 SQLi or formula-injection bypasses.
- **Delta G-07 & 7-field download queue identity:** Cleanly verified by both auditors.

At the same time, running **both models blind on identical segments** eliminated blind spots on both sides:
- **5 findings were independently dual-confirmed** by both GPT and Qwen.
- **GPT's live runtime/Xvfb execution** caught concrete crashes and disproved 2 static assumptions from Qwen (real-Tk `StringVar` trace leaks + `TclError` on destroyed dialogs; Explorer G-07 leak on alias/glossary fallback; JSON `RecursionError` aborting bundle inspection; real-DB `union burst` 0-row bug; Settings clipping at `980x680` @ `tk scaling 2.0`).
- **Qwen's deeper static line reads** caught critical concurrency/integrity gaps GPT missed (`RawCleanup` holding `_FAILED_TASKS_LOCK` + process lock across multi-GB SHA-256 hashing; fixed `.tmp` races in Delta translation export & `config.save`; `_run_pipeline` downloader/pool creation outside `try/finally`; `AssetInventory` multi-CAB `entry_id` collision; `UIAtlas` cross-SerializedFile `("", pid)` PPtr misattribution; unclosable cancel-and-exit wait loop; orphaned `_set_preview_text` + Indonesian text fragment in `pae_gui.py`).

---

## 2. Master Adjudicated Findings Table (Deduplicated & Prioritized)

### Tier P1 — High-Priority Guardrail, Crash & Data-Safety Fixes (Fix First)

| ID | Priority | Source(s) | Locations | Confirmed Defect |
|---|---|---|---|---|
| **A-01** | **P1 (High)** | **Dual-confirmed** (GPT S3-01 High + Qwen S3 F-02 Med) | `src/asset_bundle.py:99-106, 220, 281, 723`; `src/manifests/manifest.py:17-20, 68-111` | **G-07 boundary gap before `UnityPy.load()`:** `AssetBundle.from_local()`, `_read()`, `inspect_bundle_details()`, and `extract_matching()` lack `.cdb`/`.sig` suffix + CDB/SQLite magic rejection, and `manifest.py` only routes `masterdata_master_*.cdb(.sig)` to `CdbFile`. |
| **A-02** | **P1 (High)** | GPT S3-02 High (reproduced) | `src/unity_text.py:240-242`; `src/asset_bundle.py:492-516` | **Uncaught `RecursionError` on deep JSON TextAsset:** A ~20 KB deeply nested JSON payload escapes `except (JSONDecodeError, UnicodeError, ValueError)` inside `extract_text_asset_fields_detailed()` and aborts the entire bundle inspection. |
| **A-03** | **P1 (High)** | **Dual-confirmed + compounded** (Qwen S2 H1+H2 High + GPT S2-04 Low) | `src/failed_task_store.py:33-47`; `src/dataminer.py:3733-3736`; `src/raw_cleanup.py:174-229` | **Windows failed-task lock failure + GUI freeze:** `failed_tasks_process_lock` uses `msvcrt.LK_LOCK` (hard `OSError` after ~10s, losing pending retry records in `finally`), compounded by `_run_pipeline` holding both in-process `_FAILED_TASKS_LOCK` and OS lock across the entire multi-GB `RawCleanup.remove_verified()` SHA-256 hash/unlink pass. |
| **A-04** | **P1 (Med-High)** | GPT S4-01 Med (reproduced) | `src/cdn_explorer_tree.py:2547-2550, 2717-2742` | **Explorer G-07 leak on alias/glossary fallback:** `exclude_cdb_unconditionally` checks facet/variant only and omits `resolution.has_expansion` + `bool(glossary_tokens)`, allowing queries like `skill` or `storydata` to surface `.cdb`/`.cdb.sig` leafs via literal fallback. |
| **A-05** | **P1 (Med-High)** | GPT S2-01 + S2-02 Med (both reproduced) | `src/retry_planner.py:97-110, 142-151, 366-395, 425-437` | **Retry provenance & MD5 integrity holes:** (a) 6-field `retry_task_key()` drops `content_md5`, `manifest_name`, and `truth_version`, suppressing distinct conversion retries; (b) conversion-only retry verifies file size only and ignores restored `content_md5`, allowing same-size wrong-MD5 bundles to convert and falsely resolve the failure. |

### Tier P2 — Reliability, Security Hardening, Search Precision & GUI Lifecycle Fixes

| ID | Priority | Source(s) | Locations | Confirmed Defect |
|---|---|---|---|---|
| **A-06** | **P2 (Med)** | GPT S1 F-01 Med (reproduced) | `src/db_updater.py:492, 1332-1336, 1582-1584` | **Fixed `.bak` copy follows symlinks/hardlinks:** `shutil.copy2(self.db_path, self.backup_path)` can clobber linked victim files; should stage via `mkstemp` + `fsync` + `os.replace`. |
| **A-07** | **P2 (Med)** | GPT S1 F-02 Med (reproduced) + Qwen S1 F2 Med | `src/cdb_master_adapter.py:714, 788-817, 861-867`; `src/coneshell_v3.py:589, 1011-1017` | **CDB source & staged-SQLite identity TOCTOU:** Adapter never asserts `cdb_report["input"]["sha256"] == input_sha256_before`; `validate_obfuscated_sqlite` opens staged SQLite separately without `O_NOFOLLOW`/`samestat` binding to `_hash_staged_file`. |
| **A-08** | **P2 (Med)** | Qwen S1 F1 Med | `src/cdb_anchor_map.py:311`; `src/cdb_master_adapter.py:122-150` | **Typeless SQLite column coerced to `TEXT` instead of `BLOB`:** Violates SQLite §3.1 affinity rules and can silently coerce numeric values on typeless columns to strings. |
| **A-09** | **P2 (Med)** | GPT S2-03 Med (reproduced) + Qwen S2 M1 Med | `src/version_finder.py:17-20, 419-451`; `src/delta_update.py:718`; `src/config.py:398` | **Non-process-safe state/export writes:** `versions.json` lacks cross-process lock + uses `get_ident()` temp name; `export_changed_master_translation_entries` and `RuntimeSettings.save` use fixed `.tmp` filenames (concurrent POSIX write can corrupt JSON or silently reset settings). |
| **A-10** | **P2 (Med)** | Qwen S2 M2 Med | `src/dataminer.py:2609-3422` | **Startup callback exception leaks HTTP sessions & worker pools:** `RobustDownloader` and 3 executor pools are created before `try:` at L3422 with user callbacks (`_emit_telemetry`/`_emit_stage`/`_emit_log`) in between. |
| **A-11** | **P2 (Med)** | **Dual-confirmed** (GPT S3-04 Med reproduced + Qwen S3 F-07 Low) | `src/typetree_provider.py:578-598, 1031-1052` | **TypeTree cache staleness on same-size/same-mtime swap:** Stat-only cache key can return stale schema definitions and stale SHA-256 fingerprints into `AssetInventory`/`BundleContentIndex`. |
| **A-12** | **P2 (Med)** | GPT S3-03 + S3-05 + S3-06 Med (reproduced) | `src/story_deserializer.py:428-487`; `src/cysp2skel.py:60-107, 217-272` | **Parser & CYSP hardening:** (a) Story parser materializes unbounded `decoded_args` before checking `max_fields`; (b) `Cysp2Skel._get_base()` omits `_resolve_cysp_input_path()` containment on 7 base `.cysp` parts (symlink escape); (c) CYSP reads lack per-file/aggregate byte caps. |
| **A-13** | **P2 (Med)** | Qwen S3 F-01 + F-03 Med | `src/asset_inventory.py:1067-1074`; `src/monobehaviour_extractors.py:386, 433, 1396, 1510, 1840-1841` | **Multi-CAB provenance collisions:** (a) Inventory translation export `record_key` omits `object_index`/SerializedFile, colliding `entry_id` across CABs sharing a `path_id`; (b) `UIAtlas` falls back to `raw_objects.get(("", path_id))` across SerializedFiles on dangling `m_FileID==0` PPtrs. |
| **A-14** | **P2 (Med)** | GPT S4-02 + S4-03 Med (reproduced on real DB) + Qwen S4 HIGH-1 + MED-1/2/3 | `src/intent_resolver.py:1015, 1548-1616, 1889-1923`; `src/metadata_catalog.py:1432-1495, 1803-1931`; `src/cdn_explorer_tree.py:2625-2658` | **Search/Intent precision & honest notices:** (a) `IntentResolver(sqlite_path=...)` leaves default `AliasCatalog` unloaded and emits false `"Master DB not loaded"` even when `db_available=True`; (b) `hatsune`/`shiori` + Event chip + variant/6* misses `character_plus_event_conflict=True` (silent 0-match + contradictory banner) and filename-prefix Event hits omit `Candidate` label; (c) `union burst`/`cutin` return 0 rows in `Unit skills` while `ub` leaks non-UB slots; (d) short 2-char aliases (`an`/`ram`/`rem`) over-match via unbounded literal OR. |
| **A-15** | **P2 (Med)** | **Dual-confirmed** (GPT S5 Med reproduced + Qwen S5 L-2 Low) | `src/gui.py:913-940, 990-1062, 6276-6347` | **G-12 busy-lock bypass in Options menu:** `Edit User Aliases` and `Reload Aliases` stay enabled while busy and mutate shared caches mid-run. |
| **A-16** | **P2 (Med)** | GPT S5 Med (reproduced on Xvfb) + Qwen S5 M-1 Med | `src/gui.py:520-521, 2056-2085`; `src/ui/settings_tab.py:53-61, 386-435` | **Settings viewport clipping & missing startup screen clamp:** At `980x680` @ `tk scaling 2.0`, Settings clips TypeTree Clear and Save Settings outside the viewport (`956x331` allocation vs `1246x725` requested), and startup `1180x820`/`minsize(980,680)` never clamps to display size. |
| **A-17** | **P2 (Med)** | **Dual-noticed, GPT-proven on Xvfb** (GPT S5 Med + Low) | `src/gui.py:4226, 4330`; `src/ui/download_right_panel.py:1291-1317, 1646-1653`; `src/ui/download_tab.py:449-484`; `src/ui/spine_tab.py:36-37` | **Unowned `StringVar` trace leaks:** Inventory dialogs leak traces (retaining up to 5k rows and raising `TclError` on dead Treeviews); `DownloadTab.dispose()` misses 6 right-panel traces; `SpineTab` has no `dispose()`. |
| **A-18** | **P2 (Med)** | Qwen S5 M-2 Med | `src/gui.py:8456-8533` | **Cancel-and-exit wait loop has no deadline/escape hatch:** Stops tray before waiting, ignores subsequent `X` and `force_quit` once `_close_when_idle` is set, and polls `after(100)` forever if a worker wedges. |

### Tier P3 — Low-Severity Hygiene & Polish (Bundle Opportunistically)

- **A-19 (Low):** `src/gui.py:8431-8435` orphaned dead method `_set_preview_text()` referencing deleted `self.preview_text` (Qwen S5 L-1).
- **A-20 (Low):** `pae_gui.py:50-56` Indonesian text fragment `"lalu klik dua kali 'run_gui.bat'"` inside English dialog + `Pillow` check mismatch (Qwen S5 L-4).
- **A-21 (Low):** `src/cli.py:1117` `--workers 0` silently ignored via truthiness check instead of `is not None` (GPT S5 Low); `--gui` flag precedence & fallback narrowing in `priconne_asset_extractor.py:36-56` (Qwen S5 L-6).
- **A-22 (Low):** `src/gui.py:6503, 6507, 6773` `_dropped_ui_events` unsynchronized increment/reset (Qwen S5 L-3); auto-probe acquire-failure retry re-arm at `gui.py:6858-6872` (Qwen S5 L-7).
- **A-23 (Low):** `src/asset_inventory.py:110` `hashlib.md5()` missing `usedforsecurity=False` (Qwen S3 F-05); `src/cdb_anchor_map.py:298` `LIKE 'v1_%'` unescaped `_` (Qwen S1 F6); `src/db_updater.py:299-356` `_master_db_update_lock` deadline option when `cancel_event=None` (Qwen S1 F5); `src/delta_update.py:49-57` cancellable/bounded lock polling (Qwen S2 M3); `src/dataminer_workers.py:295-332` `_iter_worker_results` `GeneratorExit` cleanup + structured cancel flag instead of substring check (Qwen S2 L2, L4); `src/retry_planner.py:130-165` reject `size<=0` for CDB retries (Qwen S2 L1); `src/metadata_catalog.py:1304` `unit_ids[:8]` vs `MAX_RESOLVED_UNIT_IDS=12` (Qwen S4 LOW-2).

### Adjudicated Non-Defects / By-Design Items (Do NOT Churn)
- **Qwen S1 F3 (RSA key pinning):** By design — Kyouka never ships proprietary Cygames certificates/keys and labels skipped RSA honestly (`partial/GCM`). Optional doc clarification only.
- **GPT S1 3 pytest failures (`165 passed, 3 failed`):** Expected fixture-version mismatch (uploaded `0003.cdb` was a newer TruthVersion, `30,128,606` bytes vs pinned `10071800` fixture `30,506,739` bytes); the newer CDB still derived all 380 tables cleanly.
- **Qwen S4 MEDIUM-4 (`orig_id % 1000`):** Keep as monitor/verify once a live full `master.db` containing `shiori_event_list` > 11000 is checked; already labeled `Candidate`.

---

## 3. Recommended Execution Batches (Small, Focused PRs)

1. **Immediate (In Progress):** Finish **`v1.0.143`** (`fix/windows-sqlite-uri-extended-path` — 3-item Smart fix + Chores rerun + merge).
2. **Hardening PR 1 (`v1.0.144` — Pipeline, Retry & Process-Safe Persistence):** Fix **A-03** (`LK_NBLCK` + release `RawCleanup` locks), **A-05** (retry pairing key + MD5 verify), **A-09** (`versions.json` process lock + `mkstemp` for Delta export & `config.save`), **A-10** (`_run_pipeline` `try/finally` resource cleanup).
3. **Hardening PR 2 (`v1.0.145` — Unity/G-07/Parser/CYSP/CDB Safety):** Fix **A-01** (`AssetBundle` + `manifest.py` G-07 guard), **A-02** (JSON `RecursionError` guard), **A-06** (staged `.bak` atomic replace), **A-07** (CDB source + staged SQLite identity binding), **A-08** (typeless `BLOB` affinity), **A-11** (TypeTree digest validation on cache hit), **A-12** (Story arg cap + CYSP base symlink containment & byte budget), **A-13** (inventory `object_index` `entry_id` + `UIAtlas` SerializedFile PPtr scoping).
4. **Hardening PR 3 (`v1.0.146` — Search/Intent/Explorer G-07 + Post-M-09 GUI/CLI Polish):** Fix **A-04** (Explorer G-07 alias/glossary exclusion), **A-14** (`IntentResolver` unit loading + honest notices + `hatsune`/`shiori` conflict + `Unit skills` UB slot filtering + short-alias boundary), **A-15** (G-12 Options menu lock), **A-16** (Settings scroll/responsive layout at `980x680` @ `2.0` + startup screen clamp), **A-17** (`StringVar` trace disposal), **A-18** (cancel-and-exit escape hatch/deadline), plus **A-19..A-21** (`_set_preview_text`, `pae_gui.py` English fix, `--workers 0`).
5. **Next Feature Milestone:** Advance cleanly to **`M-08` (All-in-One Atlas Utility)** on a hardened, dual-audited baseline.
