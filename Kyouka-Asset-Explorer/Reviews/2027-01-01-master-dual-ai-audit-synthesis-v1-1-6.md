# Kyouka Asset Explorer `v1.1.6` — Master Dual-AI Cross-Audit Synthesis & Adjudication (Rev 2 — Sharpened)

- **Repository & Pinned Baseline:** `ImaterialC/Kyouka-Asset-Explorer` · `main` @ `81fcce33c4fa2f508e6f746d76a61c97ddfa2016` (`v1.1.6`, PR #216 merged & released `2026-12-31T23:08:06Z`) · `ai-slices` @ `9340f301269420edd3a54616e153ae11a5e432a0`
- **Audit Corpus Accounted:** **22 / 22 reports (100% — 627,138 bytes)** across 11 blind-parallel scopes (`S01–S11`): GPT Web (`322,322 B`) + Qwen (`304,816 B`). Both sandboxes lacked `UnityPy` and a live Windows Tk display.
- **Lossless Stage Ledgers (`ImaterialC/A`):**
  - Stage 1 (`S01–S03`): `2027-01-01-recap-stage1-s01-s03.md` (`758ccf0d`)
  - Stage 2 (`S04–S06`): `2027-01-01-recap-stage2-s04-s06.md` (`3e960cfb`)
  - Stage 3 (`S07–S09`): `2027-01-01-recap-stage3-s07-s09.md` (`a110d1e4`)
  - Stage 4 (`S10–S11`): `2027-01-01-recap-stage4-s10-s11.md` (`1c16e483`)

---

## 1. Zero-Remainder Quantitative Accounting & Coverage Trust Matrix

Every single raw finding across all 22 reports is accounted for below (`215` raw bug claims + `111` raw overengineering observations):

| Scope | GPT Raw Bugs (`C/H/M/L`) | Qwen Raw Bugs (`C/H/M/L`) | Raw OE (`GPT/Qwen`) | Dual-Confirmed Bugs | Coverage & Trust Caveats |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **S01** CDB / Master DB | `9` (`0/0/5/4`) | `15` (`0/3/8/4`) | `5 / 8` | **6** | GPT full static + harnesses; Qwen partial static (quota hit before dynamic tests & anchor data files) |
| **S02** DB Browser / JSONL | `8` (`0/0/7/1`) | `12` (`0/1/4/7`) | `6 / 5` | **3** | **High trust:** Both ran real SQLite/CSV/JSONL/authorizer sandbox tests |
| **S03** Pipeline / Delta | `7` (`0/1/2/4`) | `16` (`0/1/6/9`) | `6 / 9` | **1** | GPT full scope; Qwen unread on `dataminer.py`, `retry_planner.py`, `version_finder.py`, `manifests/*`, `abc/*` |
| **S04** Unity Extractors | `6` (`0/0/4/2`) | `16` (`0/2/8/6`) | `5 / 5` | **4** | **High trust** on pure-Python/SQLite; all `UnityPy.load()` paths `[UNVERIFIED-RUNTIME]` |
| **S05** Media / Atlas / Renamer | `7` (`0/0/4/3`) | `4` (`1*/1*/1†/1`) | `5 / 2` | **1** | GPT ran 32 checks; Qwen brief — **2 false positives (`*`) & 1 by-design (`†`) adjudicated & rejected** |
| **S06** Search / Explorer / Presets | `5` (`0/0/1/4`) | `14` (`0/2/8/4`) | `6 / 8` | **3** | GPT full scope; Qwen unread on `metadata_*` & `intent_resolver.py:1397-1981` |
| **S07** CLI Contracts | `7` (`0/0/4/3`) | `15` (`0/0/7/8`) | `4 / 4` | **4** | Both full static; GPT ran subprocess harnesses; Qwen hit sandbox reset before CLI battery |
| **S08** GUI Core (`gui.py`) | `5` (`0/0/1/4`) | `12` (`0/0/5/7`) | `4 / 5` | **3** | Both read full 9,827L `gui.py`; no live Tk display (`[UNVERIFIED-RUNTIME]`) |
| **S09** UI Workflows | `4` (`0/0/2/2`) | `11` (`0/1/2/8`) | `5 / 6` | **2** | GPT full static; Qwen decoded all 5 real `Done_*.webp` + G-09 sandbox, unread on `explorer_tab:1554+`, `download_*`, `delta_review` |
| **S10** UI Tools / Infra | `4` (`0/0/1/3`) | `6` (`0/0/3/3`) | `5 / 4` | **2** | GPT full 17-file body read; Qwen AST/imports/JP scan 100%, body read ~15% only |
| **S11** Release / CI / Docs | `8` (`0/2/2/4`) | `24` (`0/5/9/10`) | `4 / 4` | **8** | **Highest trust & convergence:** Both ran `run_tier.py`, YAML, mocked `release.py`; Qwen verified live GitHub Actions API |
| **TOTAL** | **`70` (`0/3/33/34`)** | **`145` (`1/16/61/67`)** | **`55 / 56`** | **`37`** | **0 confirmed Critical bugs** after direct source adjudication |

---

## 2. Direct Lead Source Adjudication (`main` @ `81fcce33`)

Every contested, Critical/High, or cross-scope claim was verified directly against pinned commits/diffs (`PR #196`, `#201`, `#205`, `#207`, `#209`, `#210`, `#212`, `#213`, `5b7f7f50`, `da5552f6`):

| ID / Claim | Source Auditor | Verified Evidence in `main@81fcce33` | Verdict |
| :--- | :--- | :--- | :--- |
| **`S11-01` / `B2` / `B3` / `B4` — `run_tier.py` classifier holes** | Dual (`High`) | Verified verbatim in `5b7f7f50` (`tests/run_tier.py:57, 95, 104, 150`): `lstrip("./")` breaks `.github/workflows/quality.yml`; `".txt"` puts `requirements.txt` in Tier 0; Unity parser modules fall to Tier 1; static tuples ignore new `tests/test_*.py`. | **CONFIRMED P0** |
| **`S11-02` / `B1` — `v1.1.4` over-pruned headless core suites** | Dual (`High`) | Verified verbatim in `5b7f7f50` (`-50,750` lines, 71 files deleted): deleted ~35–40 pure headless data/DB/CDB/Delta/dataminer/Unity-parser suites alongside GUI mocks. | **CONFIRMED P0** |
| **`S11 B5` / `B6` — `release.py::revision()` fails non-bumping `main` pushes** | Dual (`High`) | Verified verbatim in `PR #209` (`.github/release/release.py:41-50` & `quality.yml`): `build.py` calls `revision()` unconditionally on `main` push, breaking CI on docs commits. | **CONFIRMED P0** |
| **`S01 F-01` / `1.1` — `10072000` single-copy SHA-256 inventory pin** | Dual (`High/Med`) | Verified verbatim in `PR #213` (`cdb_master_adapter.py:63, 843`): hashes all sorted `v1_*` table names and applies only when `anchor_specs is None`. Next patch breaks single-copy mode. | **CONFIRMED P0** |
| **`S09 R1` — `from datetime import UTC` breaks Python 3.10** | Qwen (`High`) | Verified verbatim in `PR #207` (`src/bundle_renamer.py:13`), eagerly imported via `src/__init__.py` while `run_gui.bat` & `run_gui.sh` still list Python 3.10. | **CONFIRMED P1** (1-line fix: `timezone.utc`) |
| **`S05-01` — `usm_audio.py` reads 16-bit payload offset `header[8:10]`** | GPT (`Med`) | Verified verbatim in `PR #212` (`src/files/usm_audio.py:45`): `int.from_bytes(header[8:10], "big")` combines byte 8 with 1-byte offset `header[9]`. | **CONFIRMED P1** |
| **`S03-02` — `retry_planner.py` drops `awb/` and `usm/` subdirs** | GPT (`Med`) | Verified verbatim in `PR #196` (`src/retry_planner.py:167-174`): constructs `SoundFile(raw_path)` / `MovieFile(raw_path)` directly instead of manifest canonical local layout. | **CONFIRMED P1** |
| **`S07 F-01` / `L2` — Launcher preflight mistakes modifier flags for ops** | Dual (`Med`) | Verified verbatim in `PR #207` & `da5552f6` (`priconne_asset_extractor.py:52-62`): `--apply`, `--db`, `--overwrite` trigger fabricated JSON error payloads when `requests` is absent. | **CONFIRMED P1** |
| **`S07 F-03` / `M1` — Atlas cancel exits `1` instead of `130`** | Dual (`Med`) | Verified verbatim in `PR #205` (`src/cli.py::_run_atlas`): `return 0 if payload["outcome"] == "ok" else 1`. | **CONFIRMED P1** |
| **`S07 F-02` / `L4` — Frozen TTY skips UTF-8 reconfigure (CP932 crash)** | Dual (`Med`) | Verified verbatim in `PR #209` (`kyouka_asset_explorer.py:42`): `if stream is not None and not stream.isatty(): stream.reconfigure(...)`. | **CONFIRMED P1** |
| **`S11-07` / `B7` — Discord `429` treated as permanent rejection** | Dual (`Med/Low`) | Verified verbatim in `PR #209` (`.github/release/release.py:179-180`): `if 400 <= response.status < 500: return None`. | **CONFIRMED P2** |
| **`S08 F-01` — Quick Download confirm prints literal `\n`** | Qwen (`Low`) | Double-escaped `\\n` inside `src/gui.py:8082-8088` f-strings (sandbox AST-proven). | **CONFIRMED P1** (1-line UX fix) |
| **`S04 H-2` — `typetree_provider.py` re-hashes provider on every cache hit** | Qwen (`High`) | Verified in `PR #201` (`src/typetree_provider.py:578-586, 681, 1064`): deliberate `v1.0.146` A-11 TOCTOU hardening, but re-hashing 100–256 MB per bundle instead of once per run hurts bulk throughput. | **ADJUDICATED TRADE-OFF** (P2: hoist verify once per run, keep A-11) |
| **`S05` `cysp2skel.py` drops header & anim table, corrupts all `.skel`** | Qwen (`CRITICAL`) | Verified in `PR #201` & `8d8bbfcb`: bytes `0..((count+1)*32 - 1)` ARE the Cygames `.cysp` wrapper header that must be stripped to produce raw Spine `.skel`; covered by `tests/test_cysp2skel.py` & GPT's 32 checks. | **REJECTED (False Positive)** |
| **`S05` `atlas_utility.py` misreads `offsets:` as `(L,B,R,T)` padding** | Qwen (`HIGH`) | Verified in `PR #205` (`src/atlas_utility.py:253-261`): Spine 4.0+ compact `offsets:` IS `(offsetX, offsetY, origW, origH)` (bottom-left origin), matching `AtlasRegion.canvas`. | **REJECTED (False Positive)** |
| **`S05` `bundle_renamer.py::_canonical` keeps uppercase prefix** | Qwen (`Med`) | Verified in `PR #207` (`src/bundle_renamer.py:202-208` & `tests/test_bundle_renamer.py:64`): explicitly locked by design as case-preserving. | **BY-DESIGN (Non-Bug)** |
| **`S01 1.15` — `coneshell_v3.py` RSA lacks pinned SPKI constant** | Qwen (`Med`) | Previously adjudicated in `v1.0.142` audit: Kyouka ships zero Cygames keys/certs by policy. | **BY-DESIGN** (keep status wording honest) |

---

## 3. Six Systemic Root-Cause Clusters (Why Bugs Keep Reappearing)

Instead of treating ~100+ deduplicated defects as unrelated one-offs, nearly all confirmed findings trace back to **six structural root causes**:

### Cluster A — Identity & Keying Drift (9+ Bugs: `S02, S03, S04, S06`)
- `resolve_delta_targets` & `resolve_master_translation_records` use logical path/`(table, row_key)` instead of a **content-generation fingerprint** (`S03-01`).
- `retry_planner` rebuilds `SoundFile`/`MovieFile` from `raw_path` without canonical `awb/`/`usm/` layout (`S03-02`); standard `datamine()` skips `_run_pipeline`'s duplicate-destination guard (`S03-03`).
- `master_db_translation.py` serializes composite PKs as unescaped `col=val`, drops BLOB PKs into `None` + omits `rowid` (`S02-03/04`), and diverges from Character Map's `chara_id_N` lookup (`S02-06`/`H-01`).
- `AssetBundle.from_local()` keys local rows by basename only (`S04 M-3`); `BundleContentIndex` drops `local_sha256` when manifest MD5 exists (`S04-05`); `TypeTree` fingerprint hashes fallback Unity version instead of bundle `SerializedFile.unity_version` (`S04 M-5`).
- **Structural Remedy:** Introduce canonical typed identity primitives (`TargetSpec`, canonical JSON/length-prefixed PK key, shared `chara_story_status` helper, full-path/SHA local bundle key).

### Cluster B — Duplicated Safety, Staging & Parsing Engines (11+ Bugs: `S01, S02, S04, S05, S06, S10`)
- **3× Unity inspection loops** (`asset_bundle.py`, `unity_text_export.py`, `parser_lab.py`) → `parser_lab` misses G-07 (`S04-01`), uneven post-read bounds (`S04-02`), `BundleFile.is_storydata` misses `payload` (`S04 M-7`).
- **3× atomic/no-clobber staging helpers** (`db_browser.py`, `translation_export.py`, `config.staged_path`) → POSIX `lexists()`+`os.replace()` race (`S02-01/02`), `..` policy drift (`S02 L-02`), unlocked non-atomic `cdb_master_adapter` DB+provenance promotion (`S01 1.3`).
- **2× `bind_class` scroll handlers** (`scroll_helper.py`, `quick_guide_dialog.py`) omit `deletecommand(token)` while `atlas_tab.py` had to patch around it (`S10-01`).
- **2× `WeakKeyDictionary` closure-captures-key leaks** (`gui.py` `R-03`, `glossary_aliases_panel.py` `S10-02`).
- **2× bundle renamers** (`bundle_renamer.py` vs weaker `rename_plugin_bundles.bat`, `S05-07`).

### Cluster C — Over-Coupled Monoliths & Implicit State Machines (10+ Bugs: `S03, S07, S08, S09, S10`)
- `src/gui.py` (**448 KB / 9,827L**, `107–160` flattened aliases, `~300` `getattr`/`hasattr`, `11` lifecycle flags) → `done` overtakes >80 queued `stage`/`progress` events (`S08 R-01`), `_set_busy()` sweeps foreign `Toplevel`s & breaks on re-entry (`S08 F-02/03`), unguarded `_on_close` dispose chain (`S08 F-07`), stranded `_start_automatic_probe` retry (`S08 F-04`), stale `_pending_completion_data` (`S09 R2`).
- `src/cli.py` (**103 KB / 2,456L**) + pre-parser `_ensure_requests()` → modifier flags emit false JSON (`S07 F-01`), `--help`/`--app-version` blocked (`S07 F-06`), `--gui` & human-mode silently drop flags (`S07 M3/M4`), `allow_abbrev=True` drift (`S07 F-05`), inconsistent JSON envelopes.
- Eager `src/__init__.py` (loads 65 modules) & `src/ui/__init__.py` (re-exports 9 UI modules) → Python 3.10 `datetime.UTC` crash hits entire app (`S09 R1`), transitive `src.config` leak breaks G-09 spirit (`S09-01`, `S10-01/04`).

### Cluster D — Unbounded / Synchronous / Post-Hoc Work (10+ Bugs: `S01, S02, S03, S04, S06, S08, S09`)
- `cdb_full_extract.py`: unbounded duplicate nullable PK `pending_group` (`S01 F-03`) + single-pass `heapq.merge` FD fan-in (`S01 F-04`).
- `delta_update.py`: holds global OS lock across full-DB SHA-256 + `quick_check` + quadratic `O(changes × targets)` loop (`S03-06`).
- `process_file_lock`: unbounded wait & Windows `EACCES` infinite spin (`S03-04`).
- `db_browser.py`: 5B-opcode progress limit instead of wall-clock deadline (`S02-07`), `380 × COUNT(*)` overview.
- `unity_text_export.py`: no total directory scan-entry cap (`S04-04`); `asset_bundle.py`: `obj.read()` before byte budget (`S04-02`).
- Synchronous Tk thread stalls: `DeltaReviewDialog` search (`S09-02`), 5k inventory filter (`S08 R-05`), 5s `preset_store` lock (`S06-05`), `resolve_output_dir()` on every filter keystroke (`S08 F-09`).

### Cluster E — Patch / Schema / Persistence Fragility (10+ Bugs: `S01, S02, S03, S05, S06, S07`)
- `10072000` single-copy whole-inventory SHA-256 sentinel (`S01 F-01`/`1.1`) + `optional`/`SAVEPOINT`/collision gaps (`S01 F-09`/`1.4`) + `mdb.py` missing `query_only=ON`/raw `.c` (`S01 F-02`/`1.9`) + `immutable=1` ignoring `-wal` (`S01 1.7`).
- `config.py` `isdigit()`/`lstrip("+-")` wipes entire settings file (`S03-02`); `preset_store.py` silently deletes >100 or non-whitelist entries on save/delete (`S06-03`/`01`); `metadata_catalog.py` exact numeric ID starved by unordered `OR LIKE` (`S06-01`).
- `db_browser.py` CSV apostrophes negative numbers (`S02 M-01`), `"Hide 0/empty"` drops columns from full CSV (`S02 M-02`), `"Follow Value"` breaks on `;`/newline/`"null"` (`S02 M-03`), unstable pagination without default `ORDER BY` (`S02 M-04`).
- `usm_audio.py` 16-bit offset (`S05-01`), `sound_file.py` non-transactional multi-WAV (`S05-02`), `bundle_renamer.py` non-WAL journal (`S05-03`), `cli.py` CP932 TTY crash (`S07 F-02`) & CWD config inheritance (`S07 F-04`).

### Cluster F — CI, Test-Safety & Documentation Blindness (`S11`)
- `tests/run_tier.py` `lstrip("./")`, `requirements.txt` → Tier 0, missing Unity parser Tier 2 rules, static tuples ignoring new tests (`S11-01`/`B2`/`B3`/`B4`).
- `v1.1.4` over-pruned ~35–40 core headless suites (`S11-02`/`B1`).
- `release.py::revision()` reddens `main` on docs commits (`S11 B5/B6`); Discord `429` treated as permanent rejection (`S11-07`/`B7`); launchers omit `cryptography` (`S11-05`/`B9`) & `requirements.txt` omits `pystray` (`S09 R8`).
- Doc drift: `IMPLEMENTATION_STATUS.md` (34 missing test refs), `QUALITY_AND_REUSE.md` (10 missing), `ROADMAP.md` (`1.0.138` header), `LEDGER.md` (skips `1.1.0–1.1.5`), `README.md:94-96` duplicate paragraph.

---

## 4. Concrete PR-by-PR Execution Sequence (`v1.1.7` → `v1.1.12`)

Each PR is bounded, disjoint, and sized to avoid mega-PR review fatigue while honoring `task-delegator` quota hierarchy:

| Release | Theme & Exact Scope | Primary Files | Owner Split | Exit Gate |
| :--- | :--- | :--- | :--- | :--- |
| **`v1.1.7`** | **PR 1 (P0): CI Safety Net, Docs-vs-EXE Decoupling, Launchers & Doc Sync** — Fix `run_tier.py` (`./` strip, `requirements.txt` & Unity parsers → Tier 2, auto-discover orphan tests), restore ~12–15 lean core headless test suites from `v1.1.3` git history (no GUI mocks), decouple docs-only `main` pushes from `windows-exe`/`revision()` failure, add Discord `429` retry + `backup-to-gdrive.yml` hardening, add `cryptography` to launchers, fix `bundle_renamer.py:13` `timezone.utc` (Py3.10), sync `IMPLEMENTATION_STATUS`/`ROADMAP`/`QUALITY_AND_REUSE`/`LEDGER`/`README:96`. | `tests/run_tier.py`, `tests/test_*.py` (restored headless core), `.github/workflows/{quality,backup-to-gdrive}.yml`, `.github/release/{release,build}.py`, `run_gui.bat`, `run_cli.bat`, `run_gui.sh`, `src/bundle_renamer.py`, root/ledger `.md` | Smart (`run_tier` + `release.py`/workflow) + Chores (restore tests, launcher/doc sync, CI) | All Tier 2 + restored core tests green on Windows & Ubuntu; docs-only check validated |
| **`v1.1.8`** | **PR 2 (P0/P1): CDB Single-Copy Resilience, Adapter Locking & Full-Extract Bounds (`S01`)** — Replace whole-inventory `10072000` SHA-256 switch with matched-copy cardinality + explicit layout policy (incl. custom specs & contract hash); fix `_LOCAL_MAPPING_FAILURES`, `SAVEPOINT` `sqlite3.Error`, required-owner collision priority; add `PRAGMA query_only=ON` & remove/lock `mdb.c`; lock `cdb_master_adapter` promotion; drop `immutable=1` on external SQLite; fix `db_updater` `check_only` lock race + `O_NOFOLLOW`; multi-pass external sort + spillable duplicate-PK groups in `cdb_full_extract.py`; platform-branch `path_safety.py`. | `src/cdb_master_adapter.py`, `src/cdb_anchor_map.py`, `src/cdb_full_extract.py`, `src/db_updater.py`, `src/mdb.py`, `src/path_safety.py` | Smart (core) → Chores (real `0003.cdb` + `10072000` drift tests + Tier 2) | Real `0003.cdb` + synthetic `10072000` ±1 table drift + MDB `ATTACH` test PASS |
| **`v1.1.9`** | **PR 3 (P1): Pipeline, Delta Generation Safety, Retry Paths, Config & Media (`S03` + `S05`)** — Generation-aware `resolve_delta_targets` & `resolve_master_translation_records`, carry-forward unseen pending on partial manifests, move DB hash outside Delta lock, fix `list(records)` leak & empty baseline; fix `retry_planner` `awb/`/`usm/` paths; enforce duplicate-destination guard on all `_run_pipeline()`; fix `config.py` per-field `try/except` + NUL + locked migration; timeout/cancel on `process_file_lock`; retry truncated close-delimited transfers; fix `usm_audio.py` `header[9]` offset, transactional AWB WAV install, and write-ahead/rollback `bundle_renamer` journal. | `src/delta_update.py`, `src/retry_planner.py`, `src/dataminer.py`, `src/config.py`, `src/downloader.py`, `src/files/{usm_audio,sound_file}.py`, `src/bundle_renamer.py` | Smart (core) → Chores (real USM/AWB/Delta/retry tests + Tier 2) | Two-process Delta generation test + AWB 2nd-track rollback + USM non-zero byte-8 test PASS |
| **`v1.1.10`** | **PR 4 (P1): M-01/M-02 DB Browser & JSONL Identity + Unity/Parser G-07 (`S02` + `S04`)** — Unify `chara_story_status` (`chara_id_N`, `>=100_000`); canonical typed composite-PK + BLOB/`rowid` identity; unified atomic no-clobber staging helper; decouple per-page `hide_empty` from full CSV, exempt numbers from CSV apostrophe, direct-bind Follow Value, default `ORDER BY` PK/`rowid`, monotonic SQL timeout; add G-07 preflight to `parser_lab.py`; route `BundleFile._extract_text` Story through strict parser + `is_storydata(payload=...)`; add scan-entry budget & stage-cleanup order to `unity_text_export.py`; bind local `AssetInventory` identity + `local_sha256` in `BundleContentIndex`; fix `DerivativeLayoutSession` lazy race; hoist `TypeTreeProvider` verify once per run. | `src/db_browser.py`, `src/master_db_translation.py`, `src/translation_export.py`, `src/ui/db_browser_tab.py`, `src/parser_lab.py`, `src/asset_bundle.py`, `src/files/bundle_file.py`, `src/unity_text_export.py`, `src/asset_inventory.py`, `src/bundle_content_index.py`, `src/derivative_layout.py`, `src/typetree_provider.py` | Smart (core) → Chores (SQLite/JSONL/CSV/G-07/UnityPy smoke + Tier 2) | Zero-drop composite/BLOB PK JSONL + CSV negative-number + ParserLab G-07 PASS |
| **`v1.1.11`** | **PR 5 (P1/P2): Search Precision, Presets & CLI Contracts (`S06` + `S07`)** — Exact numeric ID priority before `LIKE` in `metadata_catalog.py`; exclude `.cdb`/`.sig` in `metadata_asset_links.py`; index/cap `find_cdn_asset_queries()`; stop `preset_store.py` silent drop (>100 / non-whitelist) + reserve built-in names + unify `cdn`/`cdn_path_filter`; fix `glossary.py:217` Indonesian text & `new_character` movie Who×What; Atlas cancel exit `130`; CP932 UTF-8 TTY reconfigure; parse argv before `requests` preflight (`--help`/`--app-version`, modifier-only exit `2`); `allow_abbrev=False` global; `--no-config`/`--config PATH`; sanitize `--update-master-db` JSON errors; symmetric `--gui`/human conflict checks. | `src/metadata_catalog.py`, `src/metadata_asset_links.py`, `src/preset_store.py`, `src/preset_resolver.py`, `src/cdn_explorer_tree.py`, `src/glossary.py`, `src/cli.py`, `src/cli_json_reports.py`, `priconne_asset_extractor.py`, `kyouka_asset_explorer.py` | Smart (core) → Chores (CLI subprocess matrix + CP932 + preset migration + Tier 2) | Full CLI subprocess contract matrix (0/1/2/130, stdout JSON purity, CP932) PASS |
| **`v1.1.12`** | **PR 6 (P1/P2): GUI Lifecycle, Event Ordering & UI Hygiene (`S08` + `S09` + `S10`)** — Fix Quick Download `\\n` (`gui.py:8082-8088`); run-token on `stage`/`progress`/`done`/`error` + separate log retention; `_set_busy()` re-entry guard + explicit dialog registry (stop root-wide `Toplevel` sweep); guarded `_on_close` dispose chain + timeout prompt; fix `_start_automatic_probe` retry & clear `_pending_completion_data`; fix `WeakKeyDictionary` tooltip closures (`gui.py` + `glossary_aliases_panel.py`); delete Tcl `bind_class` tokens in `scroll_helper.py` + reuse in `quick_guide_dialog.py`; debounce `DeltaReviewDialog` & 5k inventory filter; cache `resolve_output_dir()`; fix Explorer breadcrumb tail truncation (`…` + last 3) & chip overflow; reset Metadata DB recovery text; stale renamer preview across app-busy; lazy `src/ui/__init__.py` & break `download_tab -> src.config` transitive edge. | `src/gui.py`, `src/ui/{scroll_helper,quick_guide_dialog,delta_review_dialog,explorer_tab,metadata_tab,bundle_renamer_dialog,glossary_aliases_panel,download_right_panel,spine_tab,__init__}.py` | Smart (GUI) → Chores (native Windows Tk + DPI + Tcl command count smoke) | Native Windows Tk `980x680 @ 2.0` + F1 repeated open/close 0 Tcl leak + >80-event queue test PASS |
| **Post-`v1.1.12`** | **Wave 4 (P3 — Optional Refactor Track):** Unify 3 Unity inspection engines into 1 visitor, consolidate `TargetSpec` + typed `WorkerTask`, split `src/cli.py` & `metadata_dialogs.py`, retire `rename_plugin_bundles.bat`, and incrementally retire the 107–160 alias facade in `src/gui.py` into `LifecycleController`/`VersionController`/`WindowRegistry`/`PreviewState`. | — | Separate planned refactors after functional bugs are closed | Zero behavior regressions |

---

## 5. Mandatory Windows & `UnityPy` `[UNVERIFIED-RUNTIME]` Field-Test Checklist

Neither GPT nor Qwen could execute these paths in Linux/headless/no-`UnityPy` sandboxes — Chores/Owner must verify them on Windows:

1. **Native Windows `UnityPy==1.25.4` & Frozen `Kyouka.exe`:**
   - Launch `Kyouka.exe` from Explorer vs `cmd.exe` (`--hide-console hide-early` + `--cli` on CP932/UTF-8 console) and verify bundled `assets/`, `config/`, `UnityPy`, and `cryptography` load inside `_MEIPASS`.
   - Run real `UnityPy.load()` corpus export + `ParserLab` against renamed `.cdb`/`.sqlite` files and real Story/Subtitle/UIAtlas/DummyDll bundles (verify memory/RSS & cancel responsiveness).
2. **Native Windows Multi-Process Locking (`msvcrt.locking` & Share Modes):**
   - Spawn competing Windows processes updating `kyouka_config.json`, `failed_tasks.json`, `versions.json`, `user_presets.json`, `.kyouka_delta_state.json`, and `master_cdb_derived.db` (including open `MDB` reader vs promotion replace).
   - Verify `build_sqlite_file_uri` on real Windows drive, `\\?\` extended-length, UNC, and `\\?\UNC\` paths.
3. **Native Windows Tk / High-DPI / Multi-Monitor (`100%`, `150%`, `200%`):**
   - Open `SupportAuthorDialog` (`grab_set`), `QuickGuide`, `CompletionDialog`, and `MetadataUnityCrossRefDialog` while triggering a background run (verify no modal soft-lock or disabled Close button — Qwen S08 T1).
   - Stall a converter past 15s during `"Cancel active job and exit"` (verify no orphan process tree or truncated outputs — Qwen S08 T2).
   - Check `DeltaReviewDialog` (`1240×700`), `ExplorerTab` chips/icons/breadcrumbs, `CompletionDialog` 5 WebPs, and `TrayController` `pystray` restore/flash across mixed-DPI monitors.
4. **Real Game Media Corpus (`USM` / `AWB` / `0003.cdb`):**
   - Test multitrack `USM`s with non-zero byte 8 and staggered/gapped `frame_time` tracks (`S05-01`/`S05-04`).
   - Test live `10072000` (and next patch `100720xx`) `0003.cdb` derivation end-to-end.
