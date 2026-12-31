# Kyouka v2 phase prompts audit

_Claude · 2 messages · exported Nov 30, 2026_

### You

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

referensi link:
[https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts](https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts)
[https://github.com/ImaterialC/Kyouka-Asset-Explorer](https://github.com/ImaterialC/Kyouka-Asset-Explorer)

### Claude

No ZIP arrived in this chat, so I audited the live folder `Kyouka_v2_MasterPlan_and_All_Phase_Prompts` at commit `128072c` in `Kyouka-Reference`: all of `00`–`04` and all six prompts. I also cross-checked the current `Kyouka-Asset-Explorer` remote (root, `tests/`, `docs/audit/`, `.github/`) to test the Phase 1 cleanup assumptions. Nothing here reopens a locked decision. I found no CUT-feature leakage.

What is clean:

- `md5_hash` (col1) and `url_hash` (col2) are consistent in every document, the DDL and the URL templates.
- The module dependency direction is mostly respected.
- The PySide6 install gate exists before Phase 5.
- `story_codec` names (`parse_story`, `decode_arg`, `story_to_text`, `text_to_recs`, `build_story_bytes`) match the legacy test.
- `story_codec.encode` stays in the library for byte-exact characterization tests, which is acceptable.

---

## BLOCKER

**B1. Phase 1 commits are red between steps (`PHASE_1…` Steps 1, 2, 5).**
 Commit 1 deletes `modules/` and rewrites `tests/test_story_codec_characterization.py` to import `kyouka.pipeline.story_codec`. But `pyproject.toml` and the `src/kyouka/` skeleton are only created in Step 2. The old test currently imports `modules.story_codec`. `tests/test_manifest_parser_fixture.py` is only migrated in Step 5, and I did not inspect its imports.

Fix: replace Steps 1–2 with this order, so every commit is green and the “port before delete” rule (G5) still holds:

text

```text
Step 1 (Commit 1) Gate + .gitignore + minimal skeleton:
  pyproject.toml (with [build-system]), src/kyouka/{__init__,__main__}.py,
  src/kyouka/{core,cdn,pipeline,context,db,delta}/__init__.py
Step 2 (Commit 2) Port (additive; modules/ still exists):
  config/glossary.json, pipeline/story_codec.py, migrate BOTH existing tests to kyouka.*
  Gate: unittest green
Step 3 (Commit 3) Cleanup (delete OLD/, OLD2/, modules/, ...; git rm --cached sidecars)
  Gate: unittest still green
```

**B2. `py -3.12 -m kyouka` cannot work: no `__main__.py` exists anywhere (`01` §5, Phase 1 Step 2, Phase 5 Step 1.4, Phase 6 Step 2).**
 `launch_kyouka.bat`, the README quickstart and the packaged exe all assume it. PyInstaller also cannot use `main.py` directly as an entry script if it uses relative imports.

Fix: add to `01` §5 and Phase 1 Step 1:

python

```python
# src/kyouka/__main__.py
from kyouka.main import main
if __name__ == "__main__":
    main()
```

In Phase 5, `main.py` must import `PySide6` and `kyouka.ui` lazily, inside the GUI branch only. Spawned workers re-import `__main__`, so a top-level Qt import would load Qt into every extraction process.

**B3. `resolver-rule-table.md` cannot be validated, and the copy I can see contradicts the plan (`02` §5, Phase 2 Step 4).**
 The package does not ship the table. The copy on the `Kyouka-Asset-Explorer` remote is headed “Phase 0” (blob `0286a61`) and has 6 VERIFIED and 7 DISABLED rules, the inverse of the “7 VERIFIED / 6 DISABLED” that `02` §5 and Phase 2 state. In that copy:

- `UNIT-02` (bond-story 2-hop), `VISUAL-01` (still), `ITEM-01` (icons) and `UNIT-01` are DISABLED, yet `02` §5 lists those categories as verified.
- The VERIFIED rows `EVENT-01`, `EVENT-02` and `DATE-01` have no CDN pattern at all. They are metadata checks, not DB→CDN resolver rules.

The Phase 0b update may exist only on your local disk. Phase 2’s hard-coded counts would trigger a G2 stop or make Codex invent rules.

Fix:

1. Add the Phase 0b `resolver-rule-table.md` into the package as `05_RESOLVER_RULE_TABLE_0B.md` and push it to the repo.
2. Patch Phase 2 Step 4.1 to:

text

```text
Read docs/audit/resolver-rule-table.md. Implement every row whose Status == VERIFIED and
whose "CDN Pattern" is a concrete path template as a resolver rule (kind="cdn_mapping").
VERIFIED rows without a CDN pattern (e.g. EVENT-*, DATE-*) become annotator metadata
fields (kind="metadata"), not resolver rules. Every non-VERIFIED row is registered with
enabled=False. Do NOT assert counts; report the counts found in the Exit Report.
```

**B4. “Mark ONLY that item FAILED” is not how `ProcessPoolExecutor` behaves (Phase 3 Step 3.3; `04` risk row 3).**
 A native crash raises `BrokenProcessPool` for all pending and in-flight futures, and the pool is dead afterwards. The crashing item cannot be identified. The planned test uses a malformed bundle, which raises a normal exception rather than a segfault, so it would not catch this.

Fix: replace Step 3.3’s second sentence with the following and add the test below.

python

```python
def _run_isolated(items, worker, make_pool):
    pool, broken = make_pool(), []
    futs = {pool.submit(worker, it): it for it in items}
    for f, it in futs.items():
        try:
            yield it, f.result()
        except BrokenProcessPool:
            broken.append(it)                 # cannot attribute; replay below
        except Exception as e:
            yield it, Failed(str(e))
    pool.shutdown(cancel_futures=True)
    for it in broken:                         # replay one-by-one, throwaway 1-worker pools
        with make_pool(max_workers=1) as p1:
            try:
                yield it, p1.submit(worker, it).result()
            except BrokenProcessPool:
                yield it, Failed("native crash during decode")
```

Test: a module-level worker in `kyouka`, not in the test file, that calls `os._exit(1)` for one item. Assert the other items succeed and only that item is `FAILED`.

**B5. A single `MasterDB` connection cannot satisfy “close-before-`os.replace()`” with background threads (Phase 2 Steps 1–3; Phase 5 `closeEvent`).**
 `sqlite3` connections are thread-bound by default. The FTS builder, resolver, annotator, DB delta and export all read `master.db` from different threads. Any other open handle makes `os.replace()` raise `PermissionError` on Windows, which is the exact failure the plan claims to eliminate.

Fix: add to Phase 2 Step 1:

python

```python
class MasterDB:
    def __init__(self, path): self._path=path; self._cv=threading.Condition(); self._readers=0; self._swapping=False
    @contextmanager
    def reader(self):                       # one short-lived connection per call, counted
        with self._cv:
            while self._swapping: self._cv.wait()
            self._readers += 1
        con = sqlite3.connect(Path(self._path).resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
        try: yield con
        finally:
            con.close()
            with self._cv: self._readers -= 1; self._cv.notify_all()
    @contextmanager
    def exclusive(self, timeout=30):        # updater wraps archive + os.replace in this
        with self._cv:
            self._swapping = True
            if not self._cv.wait_for(lambda: self._readers == 0, timeout):
                self._swapping = False; raise TimeoutError("master.db still in use")
        try: yield
        finally:
            with self._cv: self._swapping = False; self._cv.notify_all()
```

The updater must set the FTS `cancel_event` and wait for the builder to exit before calling `exclusive()`. `MasterDB(path)` must take an arbitrary path, because `db_delta` opens baseline copies with it. Name the class in Phase 2; currently only Phases 4 and 5 mention it.

---

## CONTRACT MISMATCH

**C1. `PipelineRunner` is used in Phases 4–6, but Phase 3 defines only functions `run_job` and `reprocess_local`.**
 Fix: in Phase 3 Step 3, define `class PipelineRunner` with `run_job()`, `reprocess_local()` and `close()` in `pipeline/runner.py`.

**C2. The FTS virtual tables have no clear owner (`03` §2; Phase 1 Step 3.3; Phase 2 Step 3; Phase 5 Step 1.2).**
 Phase 1 says “exact canonical DDL (cdn_snapshots, cdn_entries, local_inventory, db_versions, fts_meta)”, which omits `fts_db_text` and `fts_extracted_text`. `StateStore` lives in `core/`, so Phase 2 and 5 would need to edit a Phase 1 file.

Fix: Phase 1 Step 3.3 should read “run the complete §2 DDL (all 7 objects, including both FTS5 tables), then `PRAGMA user_version=1`”. Also add `PRAGMA synchronous=NORMAL` to §2.

**C3. `db_versions` is never linked to the history archive (Phase 2 Step 2.4 vs Phase 4 Step 2).**
 Phase 4 resolves the DB baseline from `db_versions.archive_path`, but Phase 2 never sets `archive_path` on the row for the DB being archived. A legacy `master.db` placed by hand never gets a `db_versions` row at all, so there is no baseline to diff against.

Fix, in Phase 2:

text

```text
On MasterDB open/startup: if sha256(active master.db) has no db_versions row, insert it
(db_version=None, acknowledged_at=fetched_at if table was empty).
In download_and_apply_update, after the history copy succeeds, UPDATE the PREVIOUS
row SET archive_path=<history file>. Use INSERT OR IGNORE for the new row
(sha256 is UNIQUE; re-downloading an identical DB must not raise).
History filename: master_<ver_or_utc>_<sha256[:8]>.db. Use COPY, then os.replace (never move).
```

**C4. The single-source-of-version rule is violated, and the Phase 6 test is circular (`01` §5 vs Phase 6 Step 4.2/4.3).**
 The test asserts `2.0.0`, but the bump happens only after the tests pass.

Fix:

toml

```toml
[project]
dynamic = ["version"]
[tool.setuptools.dynamic]
version = {attr = "kyouka.__version__"}
```

Phase 6 then only bumps `__version__`, and the test asserts `importlib.metadata.version(...) == kyouka.__version__`.

**C5. Catalog Search and the tree are defined twice, with a dependency-direction conflict (Phase 1 Steps 3.3 vs 4.2).**
 Both `StateStore.search_catalog()/query_tree_children()` and `manifest.py` `VirtualTreeBuilder/Catalog Search` are specified. Catalog Search also needs glossary codenames. `context/glossary.py` arrives in Phase 2, and `cdn/` may not import `context/`.

Fix: put SQL in `StateStore` only, and have `cdn/catalog.py` hold `VirtualTreeBuilder` and `catalog_search` as thin callers. Add `load_glossary_codenames(path)` (stdlib `json`) to `core/config.py`. Phase 2’s `context/glossary.py` wraps it.

**C6. `ManifestEntry.pool_url` needs the CDN host, but `core/` is stdlib-only and has no config access (Phase 1 Step 3.2).**
 Fix: make it a method `pool_url(host: str)`, and have the Phase 3 downloader pass `config.cdn.host`.

**C7. Modules and files used by later phases are missing from `01` §5 and `03` §3.**

- `pipeline/extracted_fts.py` (Phase 5).
- `__main__.py`.
- `THIRD_PARTY_NOTICES.md`.
- `core/fsutil.py` (see E5).
- Fetch presets: `fetch --preset text|textures|story|delta-text` has no definition anywhere. Add `config/presets.json` and list it in `03` §3.
- `config/settings.json` is user-written by the Phase 5 Settings dialog but not git-ignored. Add `/config/settings.json` to Phase 1 Step 1.3.

**C8. Delta provenance fields use lexical `truth_version` (Phase 4 Step 1.4; Phase 1 Step 4.1.4).**
 `MIN/MAX(truth_version)` breaks when a `utc:…` fallback identity is mixed with 8-digit versions.

Fix: derive `first_seen`/`last_seen` from `MIN/MAX(snapshot_id)`, then join to get `truth_version`.

**C9. The “Resolved Context” column and the “Database-Linked Assets” Smart View have no backing interface (`01` §4; Phase 5 Step 3.2).**
 Phase 2’s resolver is forward (DB entity → CDN paths) and per-query. Labeling 300k rows needs a reverse path → entity index.

Fix: add to Phase 2 Step 4:

text

```text
resolver.build_reverse_index(master_db, snapshot_id) -> dict[(pool, logical_path), ResolvedLabel],
cached in memory keyed by (master_db_sha256, manifest_set_hash), built on a background worker.
The asset table fills "Resolved Context" from the cache for visible rows only (Unknown until ready).
Smart View "Database-Linked Assets" = keys of that index.
```

**C10. Output directories collide across versions and pools (Phase 3 Step 3.2).**
 `workspace/extracted/<logical_path_stem>/` ignores `pool` and `md5_hash`. A `MODIFIED` bundle overwrites the previous extraction, and `fts_extracted_text` rows keyed by old `md5_hash` then point at overwritten content. Stems also collide across extensions (`.acb`/`.awb`).

Fix:

text

```text
workspace/{raw,extracted,converted}/<pool>/<logical_path_without_ext>/<md5_hash[:8]>/
```

Add this path rule to `03`, keep `local_inventory.output_path` pointing at it, and add a test that a `MODIFIED` re-extract leaves the old output intact.

**C11. Upstream attribution is inconsistent (Phase 6 Steps 2–3 vs `01` header).**
 Phase 6 says “MIT attribution to `lskyset/priconne-asset-extractor`”, while `01` lists `ImaterialC/priconne-asset-extractor` as the fork. The license type does not appear in the Phase 0 ledger.

Fix: verify the actual upstream `LICENSE` and owner before Codex writes `THIRD_PARTY_NOTICES.md`, and give Codex the exact text.

---

## EDGE-CASE GAP

**E1. Duplicate `(pool, logical_path)` across sub-manifests aborts the whole sync (Phase 1 Step 4.2; PK in `03` §2).**
 The atomic transaction rolls back on a PK collision, so `Sync` could fail forever. The Phase 4 identity key also assumes uniqueness.

Fix: use `INSERT OR IGNORE`. If the duplicate’s `md5_hash` differs, raise `ManifestConflictError`. Otherwise keep the first by manifest order and record `duplicates=<n>` in `cdn_snapshots.note`.

**E2. No snapshot dedupe (Phase 1 Step 4.2).**
 Each Sync stores a full `cdn_entries` copy, probably 300k rows with 4 indexes, and the default is keep-all. Repeated clicks on Sync with no change bloat `state.sqlite`.

Fix: if `manifest_set_hash == latest.manifest_set_hash`, insert nothing and return the existing snapshot. Add a test. Report `state.sqlite` size after a real sync in the Phase 1 exit report.

**E3. `StateStore` read-connection threading is unspecified (Phase 1 Step 3.3).**
 Reads from Qt worker threads raise `ProgrammingError`.

Fix: “Read connections are per-thread (`threading.local()`), opened with `PRAGMA query_only=ON`. `submit_write` after `close()` raises `StoreClosedError`. `close()` runs `PRAGMA wal_checkpoint(TRUNCATE)`.”

**E4. Downloader hazards (Phase 3 Step 1.2).**

- Two entries with the same `(pool, md5_hash)` but different paths share one `.part` file. Dedupe by `(pool, md5_hash)` before submitting and keep a per-key lock.
- Add `Accept-Encoding: identity`. Otherwise `iter_content` can decompress and break the size and MD5 check.
- Treat 403, 404 and 410 as non-retryable `NOT_AVAILABLE`. The remote `STORY-01` row notes a DB-selected bundle that returned 403 despite appearing in the manifest.
- If MD5 fails after a resume, retry once from byte 0 before raising.

**E5. Windows `os.replace()` can fail transiently on Defender or indexer handles (Phase 2 swap, Phase 3 cache promote, handoff).**
 Fix: add `core/fsutil.py` and use it everywhere `os.replace` appears:

python

```python
def replace_with_retry(src, dst, attempts=8, base=0.05):
    for i in range(attempts):
        try:
            os.replace(src, dst); return
        except PermissionError:
            if i == attempts - 1: raise
            time.sleep(base * 2 ** i)
```

**E6. Windows-hostile extracted filenames (Phase 3 Step 2.2).**
 “Sanitizes against path traversal” is not enough. Duplicate `m_Name` values within a bundle overwrite each other, which is silent data loss. `CON`/`NUL`, `<>:"|?*`, trailing dots and `MAX_PATH` are also unhandled.

Fix: “Filename = `<sanitized_m_Name>__<path_id>.<ext>`. Sanitize reserved device names, illegal characters and trailing dots/spaces. Truncate the stem so the full path is ≤ 240 characters. Test with a duplicate name, `CON`, and a 300-character name.”

**E7. SQLite URI construction on Windows (Phase 2 Step 1.1; `01` §2).**
 `file:{abs_posix_path}` mishandles spaces and `%`, and drive-letter forms are fragile.

Fix: `Path(p).resolve().as_uri() + "?mode=ro&immutable=1"` with `sqlite3.connect(..., uri=True)`. Test with a path containing a space.

**E8. Phase 1 cleanup can destroy untracked user data (Step 1.4; G5).**
 `output/`, `input/`, `text/`, `exports/` and `manifests/` may hold untracked or ignored local files that the tag does not cover. The zip check is only `testzip()`. The plan also never mentions `.github/` (a Drive backup workflow), `CONTRIBUTING.md`, `.gdrive-sync-filter`, or the legacy `docs/ARCHITECTURE.md` and `DEVELOPER_GLOSSARY.md`.

Fix: add a pre-delete gate.

text

```text
1. git rev-parse legacy-v1-archive^{commit} == daf8ac17358c4e64d82e699be1a115a04a8c7ac7
2. zipfile namelist contains the dirs about to be deleted
3. git status --ignored --short for those dirs: if any untracked/ignored file exists,
   STOP and list it (G2). Use `git rm -r`, never `rm -rf`, for tracked paths.
4. Leave .github/, CONTRIBUTING.md, .gdrive-sync-filter untouched; list them as "retained".
```

**E9. FTS rebuild atomicity (Phase 2 Step 3).**
 A cancelled build leaves partial rows, and queries during a rebuild return partial results.

Fix: “A rebuild starts with `DELETE FROM fts_db_text`, writes `fts_meta` only in the final batch, and exposes `index_state()` ∈ {`missing`,`building`,`ready`}. Searches in `building` state return a ‘Index is building’ status, not partial hits. Test: cancel mid-build, then restart, and assert a full rebuild.”

**E10. Qt scale and shutdown (Phase 5 Steps 2–3).**

- Tri-state subtree selection of 250k rows must not materialize one checkbox per row. Store the selection as `(snapshot_id, include_prefixes, excluded_keys)` and resolve it to entries via SQL when opening Dry-Run.
- The asset model should use `canFetchMore/fetchMore` over SQL pages, not a full Python list of dataclasses.
- Specify the `closeEvent` order: set `cancel_event`, `QThreadPool.waitForDone(5000)`, shut down the process pool, `StateStore.close()`, then close `MasterDB`. A bare `waitForDone()` can hang on a blocked request.

**E11. DB delta performance and schema drift (Phase 4 Step 2).**
 Python-side row diffs over about 1k tables are slow. Added or removed columns are unhandled, and a full-table rewrite can produce millions of `modified_rows`.

Fix: “Open the target connection, then `ATTACH` the baseline with `file:...?mode=ro&immutable=1`. Per table: compare common columns only; emit `added_columns`/`removed_columns`; compute added/removed/modified via `EXCEPT`/`JOIN` on the PK; cap output at 10,000 rows per table with a `truncated: true` flag; support `cancel_event` and `progress_cb`.”

**E12. Phase 6 packaging pitfalls.**

- A windowed PyInstaller exe has `sys.stdout is None`, so `KyoukaAssetExplorer.exe --help` can fail or print nothing. Build two EXEs from one spec: `KyoukaAssetExplorer.exe` (`console=False`) and `kyouka-cli.exe` (`console=True`). Verify `kyouka-cli.exe --help` exits 0.
- UnityPy ships data files (the typetree resource) that PyInstaller does not collect by default. Add `--collect-data UnityPy` and collect the native deps (`texture2ddecoder`, `etcpak`, `lz4`, and related). Add a frozen-app smoke step that opens a tiny synthetic bundle, because `--help` proves nothing about UnityPy.

**E13. The Dry-Run disk heuristic ignores extract expansion (Phase 3 Step 1.1).**
 `new_download_bytes * 1.15` is right for `download` only. PNG export of compressed textures can expand several-fold.

Fix: `required = new_download_bytes * {download:1.15, extract:4.0, convert:5.0}[stop_at]`, with the multipliers as config keys.

**E14. `spawn` specifics (Phase 3 Step 3.3).**

- Set `UnityPy.config.FALLBACK_UNITY_VERSION` inside a shared `pipeline/_unity_env.py:configure_unitypy()` that both `story_codec` and `unity_ops` call at import. The setting is per-process, and children start fresh.
- Worker arguments and return values must be plain paths, strings and dicts. Never pass `StateStore`, `Session` or Qt objects. The parent does all `local_inventory` writes.
- Add the missing config key `pipeline.extract_workers` (default `min(4, cpu_count)`).

**E15. A2 fallback is under-specified (Phase 1 Step 4.1).**
 “Strict upper step limit” and the step size are unspecified, `data/versions.json` appears in no contract, and the `403`-on-repeat risk is only mitigated within a single sync.

Fix: add `cdn.version_probe_step` and `cdn.version_probe_max` to `03` §3, taking the step value from Phase 0 evidence. If the increment is unknown, state “no probing; use the last snapshot’s version and warn”. Persist `last_estertion_fetch_at` in a tiny `data/versions.json` and enforce a minimum interval of 60 s between hits.

**E16. Requirements with no enforcing test (`04` §1).**
 Add rows and tests for:

- tri-state selection (Phase 5 smoke);
- the Smart Views list;
- `keep_raw_originals=False` pruning;
- `pipeline.default_stop_at` per class actually driving `run_job`;
- Settings save and reload round-trip;
- Movies/Audio unchecked in every default preset and Delta quick-action (GUI-level);
- a reverse-index “Resolved Context” smoke;
- the DB→CDN ≤ 3 clicks criterion, as a documented manual check since there is no automated test.

**E17. Phase 1 scale test is too small (Step 5.3).**
 10k rows with a `<100 ms` bound says little about about 300k real rows.

Fix: generate 300k rows and assert Catalog Search under 250 ms and tree-children expansion under 150 ms. Run `EXPLAIN QUERY PLAN` and assert no unindexed scan for tree queries.

**E18. Headless CLI cannot complete a workflow (Phase 5 Step 1.4).**
 There is no way to update the DB or acknowledge a baseline, so `delta report` always reports from snapshot #1.

Fix, without adding scope: `kyouka sync --db` (calls the same updater) and `kyouka delta report --acknowledge` (acknowledges after a successful export). Define the `--preset` names in `config/presets.json` (see C7).

---

## MINOR POLISH / CODEX CLARITY

**M1. POSIX env syntax in Windows exit gates (Phase 5 and 6 Exit Gate).**
 `QT_QPA_PLATFORM=offscreen py -3.12 …` fails in cmd and PowerShell. Replace with `$env:QT_QPA_PLATFORM='offscreen'; py -3.12 -m unittest discover -s tests -v`. Also add `os.environ.setdefault("QT_QPA_PLATFORM","offscreen")` at the top of `test_phase5_gui_smoke.py`, before the `PySide6` import.

**M2. The editable install is ambiguous and likely to fail (Phase 1 Step 2.1).**
 `pip install -e . --no-deps --no-build-isolation` needs setuptools preinstalled, which Python 3.12 does not provide by default. The “`tests/__init__.py`” fallback does not put `src` on `sys.path`.

Fix: add `[build-system] requires=["setuptools>=68"], build-backend="setuptools.build_meta"` and use `py -3.12 -m pip install -e . --no-deps`. The fallback is `$env:PYTHONPATH='src'`. Report which one was used.

**M3. G8’s “exact outputs” burns quota.**
 Replace it with: “Report the last 15 lines of each command, `Ran N tests … OK/FAILED`, and full tracebacks only for failures.” For `git ls-files` audits, use `git ls-files | Select-String -Pattern '\.db$|-wal|-shm|\.unity3d|OLD'` and report matches only.

**M4. `.gitignore` patterns are unanchored (Phase 1 Step 1.3).**
 `data/`, `tools/`, `build/` and `workspace/` match at any depth and would hide `tests/data/` fixtures. Use:

gitignore

```gitignore
/data/
/workspace/
/tools/
/dist/
/build/
/config/settings.json
```

The Phase 6 hygiene test already passes with these, since it matches substrings.

**M5. Runtime capability check.**
 Add to `StateStore` init: assert `sqlite3.sqlite_version_info >= (3,34,0)` (trigram) and FTS5 availability, with a clear English error.

**M6. Cancel vs pause (Phase 3 Step 1.2; Phase 5 queue dock).**
 The GUI has `[Pause/Cancel]` but only `cancel_event` exists, and “configurable pause” has no config key. Either rename the control to `[Cancel]` or add `download.keep_part_on_cancel` (default `true`) to `03` §3.

**M7. Hex normalization.**
 State “lowercase `md5_hash` and `url_hash` at parse time” in Phase 1 Step 4.2, so cache filenames, SQL equality and delta comparison agree.

**M8. Delta change kind (Phase 4 Step 1.1, 3.2).**
 A path where only `url_hash` or `size` differs, with an identical MD5, still counts as `MODIFIED` and inflates the mass-change counter. Add `change_kind ∈ {content, url_only, size_only}`, count `content` for the mass-change threshold, and add `old_url_hash`/`new_url_hash` to the CSV/JSON.

**M9. `manifest_set_hash` input is ambiguous (`03` §2).**
 Define it as: `sha256` over `for (pool, manifest_name) in sorted order: name + b"\0" + len + b"\0" + raw_bytes`.

**M10. Hygiene regexes (Phase 6 Step 4.2).**
 Use `\b(saya|anda|silakan|terjemahan|unduh)\b` to avoid false hits like “Candan”. Confirm `docs/audit/*` itself is English, since it is excluded from the scan but G4 still applies to docs.

**M11. `.sql` export (`01` §1.2 vs Phase 5 Step 1.1).**
 `export_raw_rows` supports only csv/json, while the master plan promises `.sql` for hits and deltas. Either add `sql` or narrow `01` §1.2. Also state that “no `*_translation` columns” means “never add columns”, not “filter by name”.

---

## Verdict: **REVISE BEFORE PHASE 1**

The architecture and the locked decisions hold up. The defects are all prompt-level, and each is a small text patch. Four of them (B1, B2, M2, M4) affect Phase 1 itself. The rest would surface in Phases 2–6, and fixing them now avoids contract drift later.

Patch list, in order:

1. **Phase 1:** B1 (reorder to scaffold → port → delete), B2 (`__main__.py`), M2 (`[build-system]` and install command), M4 (anchored `.gitignore` plus `settings.json`), E8 (pre-delete gate), C2 (full DDL plus `user_version`), C5/C6 (catalog placement, `pool_url(host)`), E1/E2 (duplicate paths, snapshot dedupe), E3 (per-thread reads), E15/M7/M9 (A2 limits, hex case, hash definition), E17 (300k test), M1/M3 (exit-gate commands).
2. **Package and contract files:** add the Phase 0b `resolver-rule-table.md` (B3). Update `01` §5 and `03` §3 for C4, C7, E14, E15, E13 and M6. Add path rule C10 and tests E16 to `03`/`04`.
3. **Phase 2:** B3 (count-agnostic rules), B5 (`MasterDB` gate), C3, C9, E7, E9, E5.
4. **Phase 3:** B4, C1, C10, E4, E5, E6, E13, E14.
5. **Phase 4:** C8, E11, M8.
6. **Phase 5:** E10, E18, M1, M11.
7. **Phase 6:** C4, C11, E12, M10.

After patches 1–3, Phase 1 can start. I’d re-check the Phase 2 and 3 prompts once more before executing them.

I could not verify two things: whether the Phase 0b resolver table is on your local disk only, and what `tests/test_manifest_parser_fixture.py` imports. Please confirm both.
