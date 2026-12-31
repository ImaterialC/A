# Kyouka Asset Explorer Audit

**Source:** Qwen  
**Date:** 11/30/2026, 12:56:53 PM  
**Link:** [https://chat.qwen.ai/c/eb05e3cc-dc80-46e5-88ba-910cd2800c57](https://chat.qwen.ai/c/eb05e3cc-dc80-46e5-88ba-910cd2800c57)  
**Method:** API  

## Response:
The GitHub mirror of the ZIP is available. Let me pull the full document set — first the reviewer README, master plan, and the prompts folder listing.

I've located the full package in the reference repo. Now pulling the verified baseline, shared contracts, and traceability matrix.

The sandbox has no network access, so I'll continue pulling the documents via the web extractor.

# Holistic Technical Audit — Kyouka Asset Explorer v2 Planning & Prompt Suite (`KAE-UNIFY-004` v1.1)

**Audit basis:** No ZIP was attached, so I audited the identical file set published in your reference mirror `ImaterialC/Kyouka-Reference/Kyouka_v2_MasterPlan_and_All_Phase_Prompts` (all 4 core docs + `00_README` + all 6 phase prompts, fetched verbatim), cross-checked against the actual target repo `ImaterialC/Kyouka-Asset-Explorer` (`modules/story_codec.py`, `modules/bepinex_guard.py`, `modules/glossary.py`, `modules/db_explorer.py`, `docs/audit/resolver-rule-table.md`, `docs/audit/overlap-matrix.md`, `tests/`, full git tree).

**Clean checks (verified, no findings):** `md5_hash=col1` / `url_hash=col2` naming is 100% consistent across 01/02/03/Phase 1/3/4/5; the canonical DDL, config keys, and `pool_url` template match everywhere; zero CUT features leaked into any prompt (Phase 2/4/5 CUT-enforcement clauses are explicit and name the real legacy function `reinject_json_translations`); `story_codec` port order is correct and its Phase 3 interface (`parse_story → decode_arg → story_to_text`) exactly matches the real legacy module and the existing characterization test; the PySide6 install gate matches T7; D1 handoff contract is airtight in Phases 3/5; WAL + single-writer queue + `mode=ro&immutable=1` close-before-`os.replace()` are consistently specified. The locked stack and owner decisions are **not** reopened by anything below — every fix is a documentation/prompt patch.

---

## BLOCKER

### B1. `resolver-rule-table.md` does not match the locked Phase 0b baseline, and Phase 2 hard-codes rule counts that will force a G2 stall
**Cites:** `02_PHASE0_VERIFIED_BASELINE.md` §5; `prompts/PHASE_2_MASTER_DB_FTS5_CONTEXT.md` "Verified Phase 0/0b Inputs" item 2, Step 4.1, Step 6.4; target repo `docs/audit/resolver-rule-table.md` (the only inspectable copy).

The ledger claims the on-disk table was updated in Phase 0b to **7 `VERIFIED` / 6 `DISABLED`**. The published table (header still says "Phase 0") contains **13 rules: 6 `VERIFIED` / 7 `DISABLED`**, and the statuses contradict the ledger's category lists:

| Rule | Published table status | 02 §5 claims |
|---|---|---|
| UNIT-01 (unit asset naming) | **DISABLED** | listed as *verified* |
| UNIT-02 (unit→bond 2-hop) | **DISABLED** (`no such column: d.unit_id`) | listed as *verified* |
| VISUAL-01 (`still`) | **DISABLED** | listed as *verified* |
| ITEM-01 (item/equipment icons) | **DISABLED** | listed as *verified* |
| EVENT-01 (hatsune) | **VERIFIED** (DB join only; CDN pattern *unresolved*) | listed as *disabled* ("Hatsune event filename pattern") |

Additionally, the ledger's "verified categories" sentence enumerates 9 rules while claiming 7, and only STORY-01/02/03 actually yield CDN paths — EVENT-01/02 and DATE-01 are context-only rules, a distinction Phase 2's registry spec never makes. Phase 2 instructs Codex to "implement ONLY the **7 VERIFIED** rules" and test "all 7"; if the disk copy shows 6, G2 mandates STOP; if Codex trusts the ledger narrative instead, it will implement DISABLED unit/still/item rules — resurrecting the exact loose-substring `CONFIRMED_MAPPING` bug T1 exists to kill.

**Fix (apply all three parts):**

1. Owner action: confirm which copy is authoritative (the mirror's single commit predates the Nov 30 Phase 0b run, so it may simply be stale) and sync `docs/audit/resolver-rule-table.md` + the mirror. Then patch `02` §5 to state counts that match the actual table, or remove counts entirely:
```markdown
- **Authoritative Ledger on Disk:** `D:\Kyouka-Asset-Explorer\docs\audit\resolver-rule-table.md`
  is the single source of truth. Phase 2 implements exactly the rows marked `VERIFIED`
  at execution time (no fixed count is contractual). Rules whose CDN Pattern column is
  unresolved/N/A are CONTEXT-ONLY rules (DB metadata enrichment), never CDN mappers.
```
2. Patch `PHASE_2` Inputs item 2 and Step 4.1:
```markdown
- Read `docs/audit/resolver-rule-table.md` from disk. Parse the table and build
  `VERIFIED_RULES` from every row with Status=VERIFIED and every `DISABLED_RULES`
  entry from Status=DISABLED (enabled=False). Do NOT assume any fixed count.
  Each rule carries `kind: "cdn_mapping" | "context_only"` — only `cdn_mapping`
  rules (a concrete CDN Pattern exists) may emit CDN candidates.
- Pre-flight gate: if the file is missing, unparseable, or contains zero VERIFIED
  rows, STOP and report per G2.
```
3. Patch `PHASE_2` Step 6.4: replace "Tests all 7 `VERIFIED` A1 rules" with:
```markdown
- Dynamically derives the expected rule set from `docs/audit/resolver-rule-table.md`
  (or a committed synthetic copy of it) and asserts registry == table contents;
  verifies every DISABLED rule is never executed; verifies context-only rules
  never emit CDN candidates.
```

### B2. `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` is missing the Amendments A1–A7 and Exit Report template that the entire suite normatively references — and "A4" is used with two conflicting meanings
**Cites:** `00_README_FOR_REVIEWERS.md` §2 (promises 03 contains "amendments (A1–A7) … and exit report template"); `03` (file verifiably ends at §4 "Module Ownership", 8,409 bytes — no §5/§6 exist); references in `01` §1.2/§5, `02` §5, `04` §1 ("Owner / A1 / A5 / A6", "Amendment A2", "Amendment A7"), `PHASE_1` Step 4.1 ("Amendment A2"), `PHASE_3` Step 1.4 ("Atomic Commit & Cancel Cleanup **(A4)**"), `PHASE_5` Step 2.1 ("Enforces **A4**: ZERO cross-thread UI calls"), `PHASE_4` Step 4.3 ("Amendment A7 Acceptance Test").

A1–A7 are cited as binding authority in 5 documents but defined nowhere; A3, A5, A6 have no definition at all, and A4 simultaneously names the download-atomicity rule (Phase 3) and the Qt-threading rule (Phase 5). A Codex agent told "ALL rules … apply" and pointed at an undefined amendment will either stall (G2) or improvise.

**Fix:** Append to `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (numbering reconstructed from actual usage; A3 = atomic download commit, A4 = Qt threading):
```markdown
## 5. Binding Amendments (A1–A7)
- **A1 (Verified Resolver Only):** `db/resolver.py` implements exactly the rows marked
  VERIFIED in `docs/audit/resolver-rule-table.md` at execution time; DISABLED rows are
  registered with enabled=False and never executed; no loose-substring CONFIRMED status.
- **A2 (Version Discovery Order):** one browser-UA GET to estertion `last_version_jp.json`
  per sync -> Akamai `manifest_assetmanifest` HTTP 200 verify (Unity UA) -> bounded
  fallback probing -> `utc:<ISO8601>_<manifest_set_hash[:12]>` identity fallback.
- **A3 (Atomic Download Commit & Cancel Cleanup):** stream to `<cache_path>.part`;
  verify size+MD5; promote via `os.replace()`; delete `.part` on cancel/error; resumable
  `.part` retained only on explicit pause.
- **A4 (Qt Threading):** zero cross-thread widget calls; all service results reach the UI
  exclusively via `ui/workers.py` signals; cooperative `cancel_event` +
  `QThreadPool.waitForDone()` on window close.
- **A5 (FTS5 Trigram + Short-Query Fallback):** `trigram` MATCH for >=3 chars;
  parameterized LIKE fallback for 1–2 chars; Layer 3 indexes ONLY locally
  extracted/converted text (T5 bulk preset stays PARKED).
- **A6 (Anti-404 Manifest Verification):** every resolved CDN candidate is cross-checked
  against the active snapshot's `cdn_entries`; absent -> `DB Reference Only`,
  `queueable=False`.
- **A7 (Independent CDN/DB Baselines):** `cdn_snapshots.acknowledged_at` and
  `db_versions.acknowledged_at` are fully independent; neither update nor delta blocks
  the other; verified by `tests/test_phase4_preload_independence.py`.

## 6. Exit Report Template (G8)
    ## Phase <N> Exit Report
    1. Commits & files changed: <list>
    2. Command outputs (verbatim): compileall / unittest discover / git status
    3. Spec deviations: 0  —or—  <flagged list with rationale>
    4. Blockers / open items: <list or NONE>
```
Then patch `PHASE_3` Step 1.4 heading: `**Atomic Commit & Cancel Cleanup (A4):**` → `**Atomic Commit & Cancel Cleanup (A3):**`.

---

## CONTRACT MISMATCH

### C1. Module dependency map forbids imports the pipeline demonstrably needs; `pipeline/extracted_fts.py` exists in Phase 5 but not in the canonical structure
**Cites:** `03` §4 ("`pipeline/` -> imports `core/`, `UnityPy`, `Pillow`"); `PHASE_3` Step 3.2 (Stage 1 "Fetch missing items to MD5 cache" — requires `cdn/downloader.py`); `PHASE_5` Step 1.2 (creates `src/kyouka/pipeline/extracted_fts.py`); `01` §5 tree (pipeline lists only `runner/unity_ops/story_codec/subtitle_ops/media_ops/handoff`). Also `PHASE_4` Step 1.6 says delta output "feeds seamlessly into Phase 3 `calculate_dry_run()` and `PipelineRunner`" — if Codex wires that *inside* `delta/engine.py`, it violates `delta/ -> core, db, context` too.

**Fix:** In `03` §4 replace the pipeline line and add a wiring rule:
```markdown
- `pipeline/` -> imports `core/`, `cdn/` (downloader + dry-run only), `UnityPy`, `Pillow`
  (UnityPy/Pillow lazy inside worker functions). Never imports `db/`, `context/`, `delta/`, `ui/`.
- Cross-domain orchestration (e.g., delta result -> dry-run -> PipelineRunner) is wired
  ONLY in `cli.py` / `ui/workers.py`; `delta/` never imports `cdn/` or `pipeline/`.
```
In `01` §5 tree under `pipeline/` add:
```
│       │   ├── extracted_fts.py  # Phase 5: Layer 3 FTS5 over locally converted text (via core StateStore)
```

### C2. `kyouka fetch --preset story` is undefined and can resurrect the PARKED T5 bulk preset
**Cites:** `PHASE_5` Step 1.4 (`--preset <text|textures|story|delta-text>`); `01` §1.4 / `02` §4 (T5 "Download All Stories" = 19,441 files / 2.23 GB, **PARKED**); no preset semantics are defined anywhere in the suite.

A coding agent will most plausibly implement `story` as "all `asset_class='story'` entries in the active snapshot" — i.e., exactly the parked 2.23 GB bulk download, via a headless path with no Dry-Run guard (`--dry-run` is optional).

**Fix:** Replace the fetch line in `PHASE_5` Step 1.4 with:
```markdown
- `kyouka fetch --preset <text|textures|delta-text> [--stop-at ...] [--dry-run] [--handoff] [--yes]`
  Preset semantics (active snapshot): `text` = asset_class in (story, subtitle, text)
  restricted to the current delta (ADDED/MODIFIED) or an explicit `--ids <id,...>` list;
  `textures` = texture class, same scoping; `delta-text` = Phase 4
  `select_delta_for_download()` defaults. There is NO whole-catalog `story` preset:
  selecting the entire `storydata2_assetmanifest` is PARKED (T5) and must be rejected
  with an English error. Every non-dry-run fetch prints the Dry-Run totals and requires
  `--yes` when `new_download_bytes > 500 MB`.
```

### C3. `py -3.12 -m kyouka` can never work: `src/kyouka/__main__.py` is never created in any phase
**Cites:** `PHASE_1` Step 2.2 (`launch_kyouka.bat` = `py -3.12 -m kyouka %*`); `01` §5 tree (lists `main.py`, no `__main__.py`); `PHASE_5` Step 1.4 (creates `main.py` only). `python -m kyouka` requires `kyouka/__main__.py`; the launcher is dead in Phase 1–4 (expected) **and still dead after Phase 6** (defect). No test exercises the launcher, so the 12-item QA would pass with a broken double-click entry point.

**Fix:** Add to `PHASE_5` Step 1.4:
```markdown
- Create `src/kyouka/__main__.py`:
      from kyouka.main import main
      if __name__ == "__main__":
          main()
- Add `tests/test_phase5_cli_minimal.py` case: `subprocess.run([sys.executable, "-m", "kyouka", "--help"])` exits 0.
```
Add `│       ├── __main__.py         # python -m kyouka entry (delegates to main.main)` to `01` §5, and a note in `PHASE_1` Step 2.2: "`launch_kyouka.bat` is intentionally inert until Phase 5 creates `main.py`/`__main__.py`; do not test it in Phase 1."

### C4. Phase 4 references a `PipelineRunner` class that Phase 3 never names
**Cites:** `PHASE_4` Step 1.6 ("Feeds seamlessly into Phase 3 `calculate_dry_run()` and `PipelineRunner`"); `PHASE_5` Step 1.2 ("whenever `PipelineRunner` finishes converting"); `PHASE_3` Step 3 (defines only `run_job(...)` / `reprocess_local(...)` without declaring the owning class).

**Fix:** Add one line to `PHASE_3` Step 3: "**Class contract:** `class PipelineRunner` in `pipeline/runner.py` exposes `run_job(entries, stop_at_by_class, keep_raw_originals=True, progress_cb=None, cancel_event=None)` and `reprocess_local(entries, target_stage)`; `AssetDownloader` and `calculate_dry_run` live in `cdn/downloader.py`." (Phases 4/5 then match verbatim.)

---

## EDGE-CASE GAP

### E1. POSIX-only env-var syntax in Windows exit gates
**Cites:** `PHASE_5` "Exit Gate & Report" item 2 and `PHASE_6` "Final Exit Gate" item 2: `QT_QPA_PLATFORM=offscreen py -3.12 -m unittest ...` — this fails in `cmd.exe`/PowerShell, the locked target shell.
**Fix (paste into both gates):**
```markdown
2. Windows cmd: `set QT_QPA_PLATFORM=offscreen&& py -3.12 -m unittest discover -s tests -v`
   (PowerShell: `$env:QT_QPA_PLATFORM='offscreen'; py -3.12 -m unittest discover -s tests -v`).
   GUI tests must also set `os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")` in
   `setUpModule()` so the suite is shell-independent.
```

### E2. Phase 6 version-bump gate is circular
**Cites:** `PHASE_6` Step 4.2 (test "Verifies `pyproject.toml` version matches … `__version__` (`2.0.0`)") vs Step 4.3 ("Bump … to `2.0.0` ONLY if all automated suites pass 100%"); `PHASE_1` Step 2.2 sets `2.0.0-dev`. If the test asserts the literal `2.0.0`, it fails before the bump is permitted → deadlock.
**Fix:** In Step 4.2 replace with: "Verifies `pyproject.toml` version **equals** `kyouka.__version__` (whatever the current value, e.g. `2.0.0-dev`)." In Step 4.3: "After a 100% green run, bump BOTH files to `2.0.0` in Commit 4 and re-run the full suite once to confirm."

### E3. `workspace/extracted/<logical_path_stem>/` collides across pools and across MODIFIED versions
**Cites:** `PHASE_3` Step 3.2 (Stages 2–3); `03` §2 `local_inventory` PK `(pool, logical_path, md5_hash, stage)`. Same stem in different pools/manifests overwrites outputs; re-extracting a MODIFIED bundle silently invalidates `output_path` content of older inventory rows (raw cache is safe, outputs are not).
**Fix:** In `PHASE_3` Step 3.2 use: `workspace/extracted/{pool}/{stem}_{md5_hash[:8]}/` and `workspace/converted/{pool}/{stem}_{md5_hash[:8]}/`; add a test case in `test_phase3_pipeline_stages.py`: "two versions of one logical_path keep distinct output dirs; old inventory `output_path` bytes remain intact."

### E4. Process-pool worker contract underspecified (pickling, cancellation, DB ownership)
**Cites:** `PHASE_3` Step 3.3–3.5; `03` §2 (single-writer queue). `spawn` workers cannot receive `StateStore`, sqlite connections, or `threading.Event`; nothing says DB writes happen only in the parent, or how extraction cancel works.
**Fix:** Add to Step 3.3:
```markdown
- Worker input/output are plain picklable dataclasses/dicts (paths, hashes, options only).
  Workers NEVER open state.sqlite or receive StateStore/cancel_event; all inventory writes
  happen in the parent after each future completes. Cancellation = `future.cancel()` +
  `executor.shutdown(cancel_futures=True)`; running workers finish their current bundle.
```

### E5. Phase 1 Commit 1 leaves the test suite red mid-phase
**Cites:** `PHASE_1` Step 1.2 (ports `story_codec` into `src/kyouka/pipeline/` and rewrites `tests/test_story_codec_characterization.py` imports) vs Step 2 (package `__init__.py` files, `pyproject.toml`, editable install). At Commit 1, `kyouka.pipeline.story_codec` is unimportable (no `__init__.py`, no install/PYTHONPATH) — an agent running tests per commit hits G2.
**Fix:** Add to Step 1.2: "Also create minimal `src/kyouka/__init__.py` and `src/kyouka/pipeline/__init__.py` in Commit 1; run the characterization test with `set PYTHONPATH=src&& py -3.12 -m unittest tests.test_story_codec_characterization -v` until the Commit 2 editable install lands."

### E6. `first_seen`/`last_seen` computed as MIN/MAX of TEXT `truth_version` breaks with `utc:` fallback identities
**Cites:** `PHASE_4` Step 1.4; `PHASE_2` Step 5.2 (Tab 3); `PHASE_1` Step 4.1 (`utc:<ISO8601>_<hash>` fallback). Lexicographically `'u…' > '1…'`, so a fallback snapshot always sorts as "newest".
**Fix:** In both prompts: "Compute first/last via `MIN(cdn_snapshots.id)` / `MAX(cdn_snapshots.id)` (insertion order is chronological) and display that snapshot's `truth_version` string; never order by `truth_version` text."

### E7. A2 bounded fallback has no step size or attempt cap → quota/network burn
**Cites:** `PHASE_1` Step 4.1 Step 3 ("bounded low-concurrency probing … strict upper step limit" — undefined); `data/versions.json` cache file appears nowhere in `03` §3.
**Fix:** "Probe `cached_truth_version + 100*k` for `k = 1..20` (TruthVersion increments by 100), HTTP **HEAD** on `manifest_assetmanifest` only, `max_workers=4`, stop at first 200; hard cap 20 requests per sync. Cache the last good version in `data/versions.json` (runtime file, gitignored under `data/`)." Add that file note to `03` §3.

### E8. P2 media chain is technically wrong: ffmpeg alone cannot demux `.usm`
**Cites:** `PHASE_6` Step 1.1 ("Invokes … `usmtoolkit_exe` (**or `ffmpeg_exe` if configured**)" for `.usm -> .mp4`); `01` §1.2 P2. USM is CRI middleware; the valid chain is demux → ffmpeg mux. Also vgmstream multi-subsong ACB/AWB handling is unspecified.
**Fix:** "Movies: `UsmToolkit` demuxes `.usm` into intermediate video/audio streams, then `ffmpeg` muxes to `.mp4`; if either binary is missing the movie converter is disabled with an English diagnostic (ffmpeg-only is NOT a valid USM path). Audio: `vgmstream-cli -o <out>.wav <in>`; for multi-subsong files iterate `-s <n>` and write `<stem>_s<n>.wav`."

### E9. Frozen (onedir) app has no config/data path resolution rule
**Cites:** `PHASE_6` Step 2.1 (bundles `config/*.json` into the build) vs `03` §3 ("All paths resolve relative to project root") — under PyInstaller, "project root" is ambiguous and `config/` lands in `_internal/`.
**Fix:** Add to Step 2.1: "When `getattr(sys, 'frozen', False)`: resolve bundled defaults from `Path(sys.executable).parent / '_internal' / 'config'`, user `settings.json` and all `data/`/`workspace/` paths relative to `Path(sys.executable).parent`. Add a smoke check that the frozen exe finds `settings.default.json` and creates `data/` next to the exe."

---

## MINOR POLISH

- **M1 — Stale glossary note survives the port.** `PHASE_1` Steps 1.2/2.3 port `modules/glossary.py`, whose `storydata` entry still says `a/storydata_storydata_<id>.unity3d` (contradicts verified T2). Add: "When generating `config/glossary.json`, rewrite the `storydata` note to the verified `a/storydata_<id>.unity3d` template."
- **M2 — UI label drift.** `01` §4 says `Open Containing Folder` / column `Checkbox`; `PHASE_5` Step 3.2 says `Open Output Folder` / `Select`. Pin one spelling in both (suggest Phase 5's).
- **M3 — BepInEx badge legacy artifacts.** `PHASE_5` Step 1.3 ports `modules/bepinex_guard.py`, whose inactive message says "set `--bepinex` to enable" (v1 CLI flag) and whose loose `endswith(f"_{base}")` suffix match can false-positive. Add: "Reword inactive message to reference Settings; keep exact-filename match + the documented `storydata_storydata_` normalization only; drop generic suffix matching."
- **M4 — Repo hygiene leftovers.** `PHASE_1` Step 1.4 never decides the fate of `CONTRIBUTING.md`, `.github/` (incl. `backup-to-gdrive.yml`), `.gdrive-sync-filter`, and leaves the v1 `README.md` advertising CUT features (`reinject-db`, CAT exports) until Phase 6. Add: "Replace README.md with a short English v2-WIP stub in Commit 1; update or remove CONTRIBUTING.md; keep `.github/` but verify the backup workflow excludes `master.db`/`data/`." Also add `config/settings.json` (written by Phase 5 `settings_dialog.py`) to the Step 1.3 `.gitignore` list.
- **M5 — English audit only blacklists Indonesian.** `PHASE_6` Step 4.2 would pass Japanese comments/UI. Add: "Additionally flag kana/CJK (`[\u3040-\u30ff\u4e00-\u9fff]`) in `src/kyouka/**.py` comments/docstrings and in `docs/` (excluding `docs/audit/`), with an explicit `# jp-data-ok` inline allowlist marker for legitimate game-data constants; include `CONTRIBUTING.md` in the scan."
- **M6 — Acceptance criteria without explicit tests.** `01` §6 items 2/4/11: add to `test_phase5_gui_smoke.py`: "assert search→result→`Queue Download` completes in ≤3 interactions; assert tri-state subtree selection propagates; static-scan `src/kyouka/ui/` asserting zero occurrences of `reinject`, `_translation`, `Repack`, `CAT` (library `story_codec.encode` exempt)."
- **M7 — Traceability matrix hole.** `04` §1 Delta row omits `test_phase4_reports.py` (mandated by `PHASE_4` Step 4.4). Add it to the "Enforcing Automated Test(s)" cell.
- **M8 — Notices completeness.** `PHASE_6` Step 2.1/2.2: extend `THIRD_PARTY_NOTICES.md` beyond PySide6/Qt + PAE (attribution to `lskyset/priconne-asset-extractor` is correct — MIT confirmed [[1]]) to UnityPy, requests, Pillow, lz4, and the PyInstaller bootloader exception.
- **M9 — Sidecar deletion guard.** `PHASE_1` Step 1.4 "also remove local `-shm`/`-wal` sidecars if present": add "only after re-verifying `master.db-wal` is 0 bytes at execution time; otherwise STOP per G2" (T8's safety proof was a point-in-time probe).
- **M10 — Timing-flaky assertion.** `PHASE_1` Step 5.3 `< 100 ms` on a synthetic 10k-row snapshot can flake on slow disks; use a warm-run median of 3 or relax to `< 250 ms`.
- **M11 — FTS indexer underspecification.** `PHASE_2` Step 3: specify `entity_type`/`entity_id` population (derive from `CATEGORY_RULES` category + table name; `entity_id = pk_value`) and pin the short-query fallback source: "`LIKE` runs over `fts_db_text.content` when the index is built; if not yet built, run parameterized `LIKE` via `MasterDB.query()` and surface an 'indexing in background' notice."
- **M12 — Reviewer note on the mirror.** The GitHub reference repo is a single fresh commit with **0 tags** — `legacy-v1-archive` and `git show legacy-v1-archive:…` exist only in the local `D:\Kyouka-Asset-Explorer` workspace. Add one line to `00_README` §2 so reviewers don't flag the G5 gate as unverifiable, and push the tag/Phase 0b docs to the mirror.

---

## Verdict

**REVISE BEFORE PHASE 1**

The architecture, scope lock, concurrency model, and 2-hash/Unity 6 contracts are sound and internally consistent; nothing above reopens a locked owner decision. But two blockers (resolver-rule-table divergence with hard-coded counts; missing A1–A7 amendments with a conflicting A4) and three contract defects (dependency map, `story` preset vs PARKED T5, missing `__main__.py`) will stall or misdirect a coding agent under G1/G2. All fixes are documentation patches.

**Exact patch list (apply before freezing the suite for Phase 1):**

| # | File | Patch | Finding |
|---|---|---|---|
| P1 | `docs/audit/resolver-rule-table.md` (target repo) + mirror | Owner confirms authoritative revision; sync table ↔ `02` §5; remove fixed counts | B1 |
| P2 | `prompts/PHASE_2_*.md` Inputs 2, Step 4.1, Step 6.4 | Dynamic VERIFIED/DISABLED registry + `cdn_mapping`/`context_only` kinds + pre-flight gate + dynamic tests | B1 |
| P3 | `03_SHARED_*.md` | Append §5 Amendments A1–A7 + §6 Exit Report Template | B2 |
| P4 | `prompts/PHASE_3_*.md` Step 1.4 | `(A4)` → `(A3)` | B2 |
| P5 | `03_SHARED_*.md` §4 + `01_MASTER_*.md` §5 | Allow `pipeline→cdn`; add `extracted_fts.py`; cross-domain wiring only in cli/ui | C1 |
| P6 | `prompts/PHASE_5_*.md` Step 1.4 | Define presets; delete whole-catalog `story` preset; `--yes` size guard | C2 |
| P7 | `prompts/PHASE_5_*.md` Step 1.4 + `01` §5 + `PHASE_1` Step 2.2 note | Create `__main__.py` + `-m kyouka --help` test; mark bat inert until Phase 5 | C3 |
| P8 | `prompts/PHASE_3_*.md` Step 3 | Name `class PipelineRunner` + signatures; worker pickling/cancel/parent-only DB writes | C4, E4 |
| P9 | `prompts/PHASE_5_*.md` + `PHASE_6_*.md` exit gates | Windows-correct `QT_QPA_PLATFORM` invocation | E1 |
| P10 | `prompts/PHASE_6_*.md` Steps 1.1, 2.1, 4.2–4.3 | USM demux→ffmpeg chain + subsongs; frozen path resolution; version-consistency test then bump | E2, E8, E9 |
| P11 | `prompts/PHASE_3_*.md` Step 3.2 + `PHASE_4` Step 1.4 + `PHASE_2` Step 5.2 | Pool+md5-namespaced output dirs; first/last_seen by snapshot id | E3, E6 |
| P12 | `prompts/PHASE_1_*.md` Steps 1.2–1.4, 4.1, 5.3 + `00_README` §2 + `04` §1 | Commit-1 skeleton/PYTHONPATH; fallback probe bounds; sidecar 0-byte guard; glossary note fix; hygiene items; matrix row; mirror note | E5, E7, M1–M12 |

After P1–P8 land (P9–P12 recommended in the same pass), the suite is **READY FOR PHASE 1 EXECUTION** — Phase 1 itself is otherwise excellent: safety-gated, correctly ordered around `story_codec`/glossary preservation, and fully testable offline.

[[1]] https://github.com/lskyset/priconne-asset-extractor

