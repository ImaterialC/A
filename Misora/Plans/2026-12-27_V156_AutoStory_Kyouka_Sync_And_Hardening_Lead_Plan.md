# Implementation Plan (Lead Initial Version — Settled Decisions D1–D10) — `v1.5.6`: Auto Story Phase 1 (Kyouka `v1.0.148` CDN Auto-Sync/Download + Durable Receipts `AUD-05` + Tag/META/Wrap Hardening `AUD-22`/`AUD-12`)

- **Author:** Lead Web AI (Gemini) — **Initial Lead Plan for Senior Smart Agent (Astra) local codebase verification, critique, and finalization (product/policy decisions D1–D10 settled upfront)**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.5` (`main@cccd3ef6144169ee1977232aca305c800bcb26ce`, `ai-slices@56af668273ff60a71c797ff51ffe642f4dab69df`, PR #76 merged)
- **Target Version (`DEC-31`):** **`1.5.6`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **3-Release Auto Story Overhaul Sequence (Fresh Architecture Replacing Retired `6b2fc57e`):**
  - **`v1.5.6` (THIS PLAN — Phase 1):** Kyouka `v1.0.148` CDN update detection & one-shot raw bundle download + durable `AUD-05` receipt reconciliation (`fsync`) + `AUD-22` (`[color=...]`, META numeric guard, `maxsplit=1`) + `AUD-12` CLI literal-`\n` wrap verification.
  - **`v1.5.7` (Phase 2):** Mimi-style minimal-rule `@batch / @1 / @hold` block worker protocol, job-local `AGENTS.md`, `WIRE_ECHO_LEAK` guard, isolated failed/truncated translation quarantine + `retry-isolated` (allowing healthy episodes to install cleanly), and integrated auto-wrap UX.
  - **`v1.5.8` (Phase 3):** 4-mode job dispatch (`Agent` unbounded `w01`, `Hybrid`, `ZIP`, `Web/GitHub`), full-queue zero-truncation HTML dashboard, and non-destructive mid-run collect/apply.
- **Cross-Project & Audit References (`ImaterialC/A`):**
  - Kyouka `v1.0.148` Release Notice (`939f8ca4`): `Misora/Comms/2026-12-27_Lead_Kyouka_Release_v1_0_148_Ready.md` (`86759976`)
  - Kyouka `v1.0.148` Confirmed Misora Contract: `Misora/Comms/2026-12-27_Lead_Kyouka_Reply_Story_Bundle_JSON.md` (`cb87b3ed`)
  - Mimi Kyouka Sync Reference (lessons `K-01..K-04`): `ImaterialC/Leave-it-to-Mimi` `src/mimi/extract/kyouka_sync.py` (PR #36 `3635bee0` + PR #37 `9819c5d2`)
  - Misora Segment 5 Audit Evidence (`AUD-05`, `AUD-22`, `AUD-12`): `Misora/Reviews/v150_audit/2026-12-26_Seg5_GlossaryV4_StoryCLI_GPT.md` (`0e907a07`) & `2026-12-26_Seg5_GlossaryV4_StoryCLI_Qwen.md` (`aaad138f`)

---

## 1. Settled Product & Policy Decisions (D1–D10 — Do Not Re-Ask User Unless Code Contradicts)

| # | Topic | Settled Decision for `v1.5.6` |
|---|---|---|
| **D1** | **Phase 1 Scope Boundary** | Deliver Kyouka `v1.0.148` CDN auto-sync/download + `AUD-05` durable receipt recovery + `AUD-22` tag/META/deprecation cleanup + `AUD-12` CLI literal-`\n` wrap proof in one clean `1.5.6` merge. Leave worker block protocol / isolation (`v1.5.7`) and 4-mode HTML dashboard (`v1.5.8`) cleanly out of scope. |
| **D2** | **Zero Desktop Impact & Governance** | Zero edits to `misora.py`, `ui/**`, `core/story_ast.py`, `core/adv_commands.py`, `core/adv_edits.py`, `core/ruler_tiers.py`, `assets/icons/**` (`DEC-04`), or `story.bat`. Keep Hosted CI pinned at **43 suites** (add tests inside `tests/test_story_workflow_headless_contract.py` and `tests/test_glossary_v4_core.py`) and preserve **Rule 22** (`import core` loads neither `tkinter` nor `UnityPy`). |
| **D3** | **Kyouka Adapter Hygiene (Mimi `K-01..K-04`)** | Pure-stdlib `core/story_kyouka.py` using `shell=False` subprocesses. Enforce strict non-reparse/non-symlink checks on `kyouka_root` and `kyouka_asset_explorer.py`, while allowing resolved regular interpreter executables/shims for `kyouka_python` / `.venv` / `sys.executable` (`K-03`). Decode stdout strictly as UTF-8, reject duplicate keys / non-finite numbers / escaped lone surrogates, and decode stderr with `errors="replace"` (`K-04`). |
| **D4** | **Portable Config & Discovery** | Add optional `kyouka_root`, `kyouka_python`, and `kyouka_timeout_seconds` (default `300`, range `10..3600`) under `misora_config.json["story_workflow"]` plus env overrides `MISORA_STORY_KYOUKA_ROOT` / `MISORA_STORY_KYOUKA_PYTHON`. Zero hardcoded machine paths. If `kyouka_root` is unset, auto-discover only from the parent directory of a configured `master_db` when `kyouka_asset_explorer.py` sits beside it. |
| **D5** | **One-Shot Multi-Bundle Sync (Zero Tool Churn)** | Always detect updates via **one** read-only `--list-bundles --manifest "^(?:storydata2|lipsyncothers2)_assetmanifest$" --json` call (zero disk writes), and download missing/stale bundles in **one shot per manifest group** using `--bundle-list <temp_file> --mode skip --no-convert --content-profile all --json` (zero `UnityPy`/`PIL`, never 1 subprocess per episode!). Consume authoritative `bundle_path`, `size_bytes`, and `content_md5` from `results[]` — never guessing CDN subfolder layout. |
| **D6** | **Explicit Sync UX (No Silent Startup Downloads)** | Add CLI subcommand `sync [--type adv|lipsync|movie|all] [--check-only] [--ids ...] [--version <TruthVersion>] [--update-master-db]` and interactive launcher action `S. Sync CDN via Kyouka`. Never auto-download silently on launcher startup or menu redraw (learning from Mimi `K-02`). Support opt-in `--auto-download` on `new` when requested IDs are missing locally and `kyouka_root` is configured. |
| **D7** | **Local Inventory Bridge After Kyouka Download** | Because Kyouka `--list-bundles --json` writes zero disk manifests and `--manifest ... --no-convert` writes raw `.unity3d` bundles under `cdn_root` using `bundle_path`, persist the verified Kyouka inventory snapshot (`truth_version`, `entries[]` with `name`/`bundle_path`/`size_bytes`/`content_md5`) under `work_dir/.local/kyouka_inventory.json` (or resolve `cdn_root` bundles directly from Kyouka's reported `bundle_path` + existing `manifests/` fallback) so `scan` and `new` work seamlessly even if no disk `storydata2_assetmanifest` file exists yet! |
| **D8** | **`AUD-05` Lean Durable Receipts + `fsync`** | Enforce durable `flush + os.fsync` (+ POSIX parent-dir fsync where supported, learning from Mimi PR #35 `F-05`) on journal/receipt saves and `publish_file_atomic()`. Enrich new receipts with `sid`, `source_sha`, and optional `run` while preserving 100% backward compatibility with legacy 3-key `{"sha", "file", "state"}` receipts. Keep `scan`/`status` strictly read-only; reconcile `pending` receipts only inside locked `apply` and confirmed `undo` (`promoted` / `cleared_unpublished` / fail-closed `conflict_blocked`; persist `blocked` if `publish_file_atomic(overwrite=False)` hits `FileExistsError`). |
| **D9** | **`AUD-22` Tag Parity, META Guard & Deprecation** | Protect `[color=...]` (both `=` and `\ue000`) and `[/color]` in `core/glossary_v4/masking.py` and `ATTR_TAG` in `core/story_worker.py`; issue `ADAPTER = "misora-v4-01/b3b12ded/2"` for new assignments while retaining exact `/1` replay compatibility without mutating process-global regexes. Skip empty / `[+-]?\d+` arg 0 on META (`cmd 0/1/32`) in `core/story_packet.py:fields()`. Fix `re.split(..., maxsplit=1)` at `core/story_packet.py:107` (zero `DeprecationWarning`s). |
| **D10** | **Explicitly Retired / Deferred From `v1.5.6`** | **Do NOT implement** the old `6b2fc57e` JSON-era `retry-holds` state machine or Windows/POSIX `worker.py` byte-beyond-EOF file locking (`AUD-20` is superseded by `v1.5.7`'s Mimi-style block protocol + per-slot isolation). Do NOT redesign the HTML dashboard or add 4-mode Hybrid dispatch (`v1.5.8`). Do NOT weaken DB reference checks (`F6`/`F8`) or touch `story.bat` (`F9`). |

---

## 2. File-by-File Technical Design

### 2.1 New Pure-Stdlib Module: `core/story_kyouka.py` (Rule 22 Compliant)

Zero `tkinter`, `UnityPy`, or third-party imports. Mirrors Mimi's hardened `kyouka_sync.py` patterns (`K-03`, `K-04`, strict schema-v1 validation) extended for Kyouka `v1.0.148`'s two bundle JSON contracts:

1. **Path & Interpreter Resolution:**
   - `resolve_kyouka_entrypoint(kyouka_root: Path) -> Path`: validates `kyouka_root` and `kyouka_asset_explorer.py` via `story_files.assert_no_reparse_in_path` (strictly regular file, no symlink/junction/ADS/UNC).
   - `resolve_kyouka_python(kyouka_root: Path, configured_python: Optional[str]) -> Path`: checks explicit `configured_python`, then `kyouka_root/.venv/Scripts/python.exe` (or POSIX `.venv/bin/python`), then `sys.executable`; allows resolved regular files/shims (`K-03` lesson).
   - Strict JSON decoder `_decode_strict_json(raw: bytes) -> dict`: decodes UTF-8 strictly, rejects duplicate keys, rejects `NaN`/`Infinity`, rejects escaped lone surrogates (`\ud800..\udfff`), bounds stdout size cleanly (e.g., `<= 32 MiB` for large manifest inventories).
2. **Data Models (Frozen Dataclasses):**
   - `KyoukaInventoryItem(name: str, raw_path: str, manifest: str, kind: str, size_bytes: Optional[int], content_md5: Optional[str], family: Optional[str], sid: Optional[str])`
   - `KyoukaInventoryReport(application_version: str, truth_version: str, manifests_matched: Tuple[str, ...], complete: bool, entries: Tuple[KyoukaInventoryItem, ...], warnings: Tuple[str, ...])`
   - `KyoukaSyncBundleItem(name: str, raw_path: str, manifest: str, bundle_path: Optional[str], size_bytes: Optional[int], content_md5: Optional[str], download_status: str, conversion_status: str, integrity_passed: Optional[bool], error_message: Optional[str])`
   - `KyoukaSyncReport(application_version: str, truth_version: str, status: str, complete: bool, output_dir: Path, results: Tuple[KyoukaSyncBundleItem, ...], warnings: Tuple[str, ...], error_message: Optional[str])`
   - `KyoukaMasterDbResult(application_version: str, status: str, truth_version: Optional[str], db_path: Optional[str], updated: bool, message: str)`
3. **Three Subprocess Operations (`shell=False`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`):**
   - `list_story_bundles(kyouka_root, *, manifests=("storydata2_assetmanifest", "lipsyncothers2_assetmanifest"), version=None, python_exe=None, timeout=300) -> KyoukaInventoryReport`:
     - Invokes `kyouka_asset_explorer.py --list-bundles --manifest "^(?:storydata2|lipsyncothers2)_assetmanifest$" [--version <ver>] --json`.
     - Detects Kyouka `< 1.0.148` fail-fast on exit `2` or version check (`< (1, 0, 148)`).
     - Maps each entry's literal `name` to Misora's `(family, sid)` using `core/story_family.py` (`ADV`, `MOVIE`, `LIPSYNC`), ignoring non-story/dummy filenames cleanly.
     - Fails closed if `schema_version != 1`, `status != "ok"`, or `complete is not True`.
   - `sync_story_bundles(kyouka_root, output_dir, *, truth_version, manifest_name, bundle_names, python_exe=None, timeout=600) -> KyoukaSyncReport`:
     - Writes a bounded temporary UTF-8 newline-delimited `--bundle-list` file (chunking cleanly at `<= 9,500` names if ever exceeded, unlinking temp file in `finally:`).
     - Invokes `kyouka_asset_explorer.py --version <truth_version> --manifest "^<escaped_manifest>$" --bundle-list <tmp> --output <output_dir> --mode skip --no-convert --content-profile all --json`.
     - Verifies `schema_version == 1`, `effective_settings["enable_convert"] is False`, validates every returned `bundle_path` stays safely inside `output_dir` (no `..` traversal or reparse escape), and returns per-bundle outcomes (`downloaded`, `reused_cache`, `skipped`, `failed`).
   - `update_master_db(kyouka_root, *, python_exe=None, timeout=300, force=False) -> KyoukaMasterDbResult`:
     - Invokes `kyouka_asset_explorer.py --update-master-db --json --lock-timeout 30` (+ `--force` if requested), validating `schema_version == 1` and `status`.

---

### 2.2 Workflow Integration & Local Inventory Bridge (`core/story_workflow.py`, `core/story_family.py`)

1. **Config Persistence (`core/story_workflow.py`):**
   - Add `kyouka_root`, `kyouka_python`, `kyouka_timeout_seconds` to `STORY_WORKFLOW_CONFIG_KEYS` / `STORY_WORKFLOW_ENV_VARS` / `normalize_workflow_config()`.
   - Verify `misora.py:_save_user_prefs` preserves unknown/new keys inside `story_workflow` automatically (Smart Agent to verify live `misora.py` so zero edits to `misora.py` are needed!).
   - Auto-discover `kyouka_root` from `master_db.parent` when `kyouka_root` is unset and `(master_db.parent / "kyouka_asset_explorer.py").is_file()`.
2. **Update Detection & Diffing (`Library.sync_cdn(...)`):**
   - Calls `list_story_bundles(...)` read-only for requested families (`adv` & `movie` -> `storydata2_assetmanifest`; `lipsync` -> `lipsyncothers2_assetmanifest`; `all` -> both).
   - Cross-references against `RedirectedResources/` installed inventory (Global / Manual / Misora) and local CDN files (checking exact `size_bytes` and MD5 when present to detect missing OR updated bundles).
   - Classifies episodes into: `already_installed`, `up_to_date_local`, `missing_local`, `outdated_local` (MD5/size changed on CDN).
   - If `check_only=True`: prints clear per-family counts + sample new IDs, performs zero disk writes, returns exit `0`.
   - If `check_only=False`:
     - Filters target download set to requested `--ids` (if given) OR all `missing_local | outdated_local` untranslated episodes (skipping `already_installed` unless explicitly requested via `--ids`).
     - Calls `sync_story_bundles(...)` in **one shot per manifest group** into `cdn_root` (`--mode skip --no-convert --content-profile all --json`).
     - Atomically persists `work_dir/.local/kyouka_inventory.json` (using durable `write_bytes_atomic` with `fsync`) mapping `(family, sid) -> {"name", "bundle_path", "truth_version", "size_bytes", "content_md5"}`.
     - Reports exact downloaded / reused / failed counts; exits `0` on full success or `1` on partial/failed downloads.
3. **Resolving Local Source Files & Manifests Without Disk Manifest Lock-In:**
   - Update `manifest_rows()` and local source path lookup in `core/story_workflow.py`:
     - Continue supporting existing `cdn_root/manifests/<ver>/<manifest>` + `cdn_root/a/...` layouts 100% unchanged!
     - Also honor `work_dir/.local/kyouka_inventory.json` (when fresher than or in absence of a disk manifest) and resolve a bundle's local path from Kyouka's recorded `bundle_path` first before falling back to legacy candidate paths.
     - Note: in `new --ids ... --auto-download`, if any requested ID is missing from `cdn_root` and `kyouka_root` is available, run targeted `sync_cdn(ids=missing_ids)` before packet extraction!
4. **CLI & Launcher Menu:**
   - Add `sync` subparser (`--type adv|lipsync|movie|all`, `--check-only`, `--ids ...`, `--version`, `--update-master-db`).
   - Add `--auto-download` flag to `new`.
   - Add `S. Sync CDN via Kyouka` option to the interactive `story.bat` launcher menu (explicitly user-triggered; never runs on menu redraw).

---

### 2.3 `AUD-05` — Durable `pending` Receipt Reconciliation & Enriched Provenance (`core/story_files.py`, `core/story_apply.py`, `core/story_workflow.py`)

1. **Durable Barrier (`core/story_files.py`):**
   - Verify `write_bytes_atomic()` calls `f.flush()` + `os.fsync(f.fileno())` before replace, and add POSIX parent-dir `fsync` helper (`_fsync_dir_best_effort`) after `os.replace()` / hardlink publish (`publish_file_atomic`).
   - Ensure `story_apply.save()` writes receipts through `write_bytes_atomic(..., overwrite=True)` (durable fsync!) rather than bare `write_text`/`os.replace`.
2. **Receipt Provenance & Pure Inspector (`core/story_apply.py`):**
   - `install(..., *, report_movie=None, run_id=None)`: write `{"sha": out_sha, "file": dest.name, "state": "pending", "sid": str(sid), "source_sha": binding["sha"]}` (+ `"run": str(run_id)` when supplied).
   - If `publish_file_atomic(scratch, dest, overwrite=False)` fails due to an existing file (`FileExistsError` cause), persist `receipt["state"] = "blocked"` durably before raising so a later run can never adopt a pre-existing colliding file even if its bytes happen to match!
   - Add pure read-only `inspect_receipt(sid, output, journal, *, expected_run=None, expected_source_sha=None)` and locked `reconcile_pending_receipt(...) -> Tuple[str, Optional[Path]]`:
     - Always derive expected leaf from `family_for(sid).filename(sid)` (never joining untrusted paths from JSON).
     - Validate legacy 3-key and new enriched receipts (rejecting malformed shapes, unsupported states, mismatched `file`/`sid`/`run`/`source_sha`, directories, reparse points, dangling links, empty files, duplicates, or competing live claims).
     - Outcomes: `"already_installed"`, `"promoted"` (`pending` + exact expected regular file matching `sha` -> atomically save `state="installed"`), `"cleared_unpublished"` (`pending` + definitely absent expected file -> atomically save `state="undone"`), `"conflict_blocked"` (any mismatch/collision/`blocked`/uncertainty -> fail closed, leave evidence untouched!).
3. **Host Wiring (`core/story_workflow.py`):**
   - `scan` / `status` stay strictly read-only, surfacing recoverable pending vs blocked/conflict receipts clearly and reserving unresolved SIDs against new work.
   - `Library.apply()` passes `run_id` into `install()` and reconciles `pending` receipts under lock before shortcuts (`promoted` counts as already installed without rebuild; `cleared_unpublished` proceeds to fresh reviewed install; `conflict_blocked` fails that SID).
   - `Library.remove(..., "undo", ...)` reconciles `pending` receipts directly (`promoted` -> verify, unlink, save `undone`; `cleared_unpublished` -> save `undone`, return cleanly; `conflict_blocked` -> fail closed without touching destination).

---

### 2.4 `AUD-22` & `AUD-12` Hardening (`core/glossary_v4/masking.py`, `core/glossary_v4/worker.py`, `core/story_worker.py`, `core/story_packet.py`, `core/story_apply.py`)

1. **`[color=...]` Parity & Adapter `/2` (`AUD-22a`):**
   - `core/glossary_v4/masking.py`: add `\[color(?:=|\ue000)[^\]\r\n]*\]|\[/color\]` to `PROTECTED_SPAN_RE` (retaining previous `_PROTECTED_SPAN_RE_V1` for `/1` replay!).
   - `core/story_worker.py`: add case-insensitive single-line `[color=...]` alternative to `ATTR_TAG` so `protect_equals()` / `expose_equals()` round-trip `=` cleanly.
   - `core/glossary_v4/worker.py`: issue `ADAPTER = "misora-v4-01/b3b12ded/2"` for new assignments; support exact offline replay for both `/1` (using v1 span regex) and `/2` (using v2 span regex) per assignment without mutating process-global state; reject unknown adapters fail-closed.
2. **META Numeric Guard & `re.split` Deprecation Fix (`AUD-22b`):**
   - `core/story_packet.py:fields()`: skip argument 0 of `0 TITLE`, `1 OUTLINE`, and `32 SITUATION` when absent, blank, or matching `^[+-]?\d+$` after stripping (retaining original non-numeric text verbatim).
   - `core/story_packet.py:107` (`_nameplates`): pass `maxsplit=1` by keyword — verified with `DeprecationWarning` promoted to error!
3. **CLI Literal-`\n` ADV Word Wrap Regression (`AUD-12`):**
   - Verify `story_apply.inject(..., wrap)` on a parsed literal-`\n`-only ADV `StoryDocument` forcing at least one new wrap line emits literal `\n` and zero physical LF bytes after binary serialize/reopen; fix only if a real defect reproduces, and add headless regression test.

---

## 3. Verification Matrix (Keep Hosted CI Pinned at 43 Suites)

| Registered CI Suite | New / Extended Regression Coverage |
|---|---|
| `tests/test_glossary_v4_core.py` | `AUD-22a`: `[color=FF0000]ヒヨリ[/color]` protected in raw and `\ue000`-escaped forms, glossary term inside attribute untouched, mutation/reordering rejected, exact `/1` vs `/2` adapter replay without global mutation, unknown adapter rejected, Desktop Glossary consumer parity. |
| `tests/test_story_workflow_headless_contract.py` | - **Kyouka `v1.0.148` integration (`core/story_kyouka.py` + `sync`):** mocked `subprocess.run` covering `--list-bundles --json` read-only check (`storydata2_assetmanifest` + `lipsyncothers2_assetmanifest`), missing/outdated detection, one-shot `--bundle-list` download with `--no-convert --content-profile all --json` using returned `bundle_path`/`content_md5`, `kyouka_inventory.json` bridge into `scan`/`new`, `new --auto-download`, `< 1.0.148` exit-2 fail-fast, duplicate/lone-surrogate JSON rejection (`K-04`), reparse/symlink rejection on `kyouka_root` while allowing resolved Python interpreter (`K-03`), `bundle_path` traversal rejection, and optional `--update-master-db`.<br>- **`AUD-05` durable receipts:** crash before publish (`cleared_unpublished`), crash after publish before final save (`promoted` on `apply` and direct `undo`), `FileExistsError` publish collision persists `blocked` and refuses equal-byte adoption, mismatched digest/reparse/wrong leaf/bad provenance stay fail-closed, legacy 3-key installed/pending compatibility, all 3 families (`adv`/`movie`/`lipsync`), and `fsync` call ordering.<br>- **`AUD-22b` & `AUD-12`:** numeric META args skipped (`0`/`1`/`32`), `_nameplates` exercised under `-W error::DeprecationWarning`, and forced literal-`\n` ADV wrap through `story_apply.inject()` -> binary reopen asserting added literal `\n` and zero physical LF bytes.<br>- **Rule 22:** fresh-process `import core` and `import core.story_kyouka` load neither `tkinter` nor `UnityPy`. |

**Real-Environment Windows Smoke (Chores Agent on `D:\Misora-Editor` — Read-Only / Disposable Roots):**
- Live read-only `story.bat sync --check-only` against real local Kyouka `v1.0.148` (`D:\Kyouka-Asset-Explorer-Beta`) proving zero disk writes and real TruthVersion + story bundle inventory.
- Disposable temp-root `sync --ids 5012006` -> `new` -> `apply` (with simulated pending-receipt crash + recovery + forced literal-`\n` wrap) -> binary reopen -> `undo`, leaving live `D:\CDN` and `C:\[Gacha]\PriconneRe-TL` SHA-256 untouched.

---

## 4. Concrete Code Seams for Smart Agent (Astra) Verification

All product/policy decisions D1–D10 are settled. Please inspect live `main@cccd3ef6` and verify only the real implementation seams (pushing back wherever live code suggests a cleaner or tighter design):
1. **`misora.py:_save_user_prefs` preservation of new `story_workflow` keys:** Confirm whether Desktop Misora's `_save_user_prefs()` already preserves arbitrary string/int keys inside `misora_config.json["story_workflow"]` (or if `kyouka_root`/`kyouka_python`/`kyouka_timeout_seconds` need a specific type/key handling to avoid being dropped when Desktop Misora saves preferences).
2. **`core/story_workflow.py` `manifest_rows()` & local source path resolution:** Inspect how `Library` currently pairs CDN manifests with local `.unity3d` paths so `work_dir/.local/kyouka_inventory.json` integrates cleanly without breaking existing disk-manifest setups or `test_story_workflow_headless_contract.py` fixtures.
3. **`core/story_apply.py` & `core/story_files.py` durability & receipt hooks:** Verify exact `save()` / `publish_file_atomic()` / `undo()` / `Library.apply()` seams for `AUD-05` (`pending` -> `promoted` / `cleared_unpublished` / `blocked` + `os.fsync`).
4. **`core/glossary_v4/worker.py` `/1` vs `/2` replay isolation:** Verify exact `Assignment.from_state()` / `dump_state()` seam so `/1` and `/2` select their span regex cleanly per instance with zero global mutation.
5. **Docs & N-4 housekeeping:** Confirm zero desktop regressions, exact 43 CI suites, `PROJECT_STATE.md <= 15,360 B`, and cleanup of the stale `v1.5.5+` roadmap wording in `PROJECT_STATE.md` / `CHANGELOG.md`.
