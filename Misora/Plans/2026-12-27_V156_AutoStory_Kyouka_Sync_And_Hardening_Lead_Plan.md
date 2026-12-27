# Implementation Plan (Rev 2 — Live-Source Verified, Execution-Ready) — `v1.5.6`: Auto Story Phase 1 (Kyouka `v1.0.148` CDN Auto-Sync/Download + Durable Receipts `AUD-05` + Tag/META/Wrap Hardening `AUD-22`/`AUD-12`)

- **Author:** Lead Web AI (Gemini) — **Verified directly against live `ImaterialC/Misora-Editor` @ `main@cccd3ef6` (`v1.5.5`), `ImaterialC/Kyouka-Asset-Explorer-Beta` @ `main@939f8ca4` (`v1.0.148`), and `ImaterialC/Leave-it-to-Mimi` `kyouka_sync.py` (`9819c5d2`) so Smart Agent can implement directly (`Mode: Tidak perlu Plan`) without an extra `/plan` rotation.**
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main@cccd3ef6144169ee1977232aca305c800bcb26ce` (`v1.5.5`, PR #76 merged, 43 Hosted CI suites).
- **Target Version (`DEC-31`):** **`1.5.6`** (`__init__.py`; compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **3-Release Auto Story Sequence (Fresh Architecture):**
  - **`v1.5.6` (THIS EXECUTION — Phase 1):** Kyouka `v1.0.148` CDN update detection & one-shot raw bundle download + `AUD-05` durable `fsync` pending-receipt reconciliation + `AUD-22` (`[color=...]` `/2` adapter, META numeric guard, `maxsplit=1`) + `AUD-12` CLI literal-`\n` wrap regression proof.
  - **`v1.5.7` (Phase 2 — Queued):** Mimi-style minimal-rule `@batch / @1 / @hold` block worker protocol, job-local `AGENTS.md`, `WIRE_ECHO_LEAK` guard, isolated failed/truncated translation quarantine + `retry-isolated`, and integrated auto-wrap UX.
  - **`v1.5.8` (Phase 3 — Queued):** 4-mode job dispatch (`Agent` unbounded `w01`, `Hybrid`, `ZIP`, `Web/GitHub`), full-queue zero-truncation HTML dashboard, and non-destructive mid-run collect/apply.
- **Cross-Project Contracts (`ImaterialC/A`):**
  - Kyouka `v1.0.148` Release Notice: `Misora/Comms/2026-12-27_Lead_Kyouka_Release_v1_0_148_Ready.md` (`86759976`)
  - Kyouka `v1.0.148` Approved Schema: `Misora/Comms/2026-12-27_Lead_Kyouka_Reply_Story_Bundle_JSON.md` (`cb87b3ed`)

---

## 1. Live-Source Seam Audit (All 5 Seams Verified Before Coding)

| Seam | Live Source Finding (`main@cccd3ef6`) | Exact Implementation Consequence |
|---|---|---|
| **1. `misora.py:_save_user_prefs()`** | Verified (`5ba37cd7`, lines 1912–1962): Desktop Misora re-reads `CONFIG_PATH` and writes back `current["story_workflow"]` verbatim without normalizing or stripping keys. | **ZERO edits to `misora.py` or `ui/**`!** New keys (`kyouka_root`, `kyouka_python`, `kyouka_timeout_seconds`) inside `story_workflow` survive Desktop preference saves untouched. |
| **2. `_is_cdn_root()` & `Library.scan()` / `source()`** | Verified (`core/story_workflow.py`, `8ac706bf` & `95d81e07`): `_is_cdn_root()` requires BOTH `manifests/` AND `a/<group>/assetbundle`; `Library.scan()` only calls `_latest_manifest()`; `Library.source()` only checks `self.sources / name`. Because Kyouka `v1.0.148` `--list-bundles --json` writes zero disk manifests, a fresh Kyouka-synced CDN root may have `a/<group>/assetbundle` with NO `manifests/` dir! | Persist verified Kyouka inventory in `work_dir/.local/kyouka_inventory.json`. Allow `sync` on any safe existing/creatable `cdn_root` dir. Extend `Library.scan()` to compare disk `_latest_manifest()` vs `kyouka_inventory.json` (preferring the higher numeric `truth_version`, working cleanly if only one exists). Extend `Library.source(sid)` to prefer validated `bundle_path` from `kyouka_inventory.json` before falling back to `self.sources / name`. |
| **3. `core/story_workflow.py` flat `argparse`** | Verified (`95d81e07`, lines 1642–1730): `main()` uses flat `parser.add_argument("action", nargs="?", choices=[...])` (NOT subparsers). | Add `"sync"` to `action` choices and add optional `--check-only`, `--version`, `--update-master-db`, `--auto-download`, `--kyouka-root`, `--kyouka-python`, `--kyouka-timeout` cleanly without breaking any existing CLI invocation. |
| **4. `AUD-05` `story_apply.py` + `story_files.py` + `story_worker.py`** | Verified (`95d81e07`, `87da1972`): `story_worker.save()` already calls `flush() + os.fsync()` before `os.replace()`, but lacks POSIX parent-dir fsync; `story_files.publish_file_atomic()` lacks POSIX parent-dir fsync; `story_apply.install()` writes `pending` before `publish_file_atomic(..., overwrite=False)` and does NOT transition to `blocked` on `FileExistsError`; `Library.apply()` skips `pending` receipts when `sid` exists on disk; `undo()` rejects `pending` outright. | Add best-effort POSIX parent-dir fsync helper `_fsync_dir_best_effort()` in `core/story_files.py` (used by `publish_file_atomic` & `story_worker.save`). Persist `state="blocked"` if `publish_file_atomic(overwrite=False)` hits `FileExistsError`. Enrich new receipts with `sid`, `source_sha`, optional `run` while keeping legacy 3-key receipts 100% compatible. Add read-only `inspect_receipt()` (for `scan()`) and locked `reconcile_pending_receipt()` (for `apply()` & `undo()`). |
| **5. `AUD-22` & `AUD-12` exact lines** | Verified (`0078ac41`, `95d81e07`, `87da1972`): `core/glossary_v4/masking.py:47` omits `[color=...]`/`[/color]`; `core/story_worker.py:118` `ATTR_TAG` omits `color` inside `[...]`; `core/glossary_v4/worker.py:13` has `ADAPTER = "misora-v4-01/b3b12ded/1"`; `core/story_packet.py:107` uses positional `re.split(r"[（(]", label, 1)`; `core/story_packet.py` `fields()` lacks empty/numeric arg-0 guard on `META`; `core/story_apply.py:inject()` ALREADY does `wrap(value).replace("\n", doc.break_char)`! | Keep `_PROTECTED_SPAN_RE_V1` alongside updated `PROTECTED_SPAN_RE` (`[color(?:=|\ue000)[^\]\r\n]*\]|\[/color\]`); pass instance-scoped `protected_span_re` into `GlossaryPlaceholderEngine` and `adapter` into `Assignment` (issuing `/2` for new assignments, replaying `/1` and `/2` cleanly with zero global mutation). Add `color` to `ATTR_TAG`, `maxsplit=1` on `_nameplates`, numeric guard on `META`, and an explicit headless regression test for `AUD-12` literal-`\n` wrap through `inject()` + binary round-trip. |

---

## 2. Settled Product & Governance Rules (D1–D10)

- **D1 (Version & Scope):** Bump `__init__.py` to `"1.5.6"`. Scope is strictly Phase 1 (`core/story_kyouka.py`, `core/story_workflow.py`, `core/story_files.py`, `core/story_apply.py`, `core/story_packet.py`, `core/story_worker.py`, `core/glossary_v4/masking.py`, `core/glossary_v4/worker.py`, tests, docs, N-4).
- **D2 (Zero Desktop Touch & Locks):** Do NOT touch `misora.py`, `ui/**`, `core/story_ast.py`, `core/adv_commands.py`, `core/adv_edits.py`, `core/ruler_tiers.py`, `assets/icons/**`, or `story.bat`. Keep Hosted CI pinned at **43 suites** (add tests inside `tests/test_story_workflow_headless_contract.py` and `tests/test_glossary_v4_core.py`). Preserve **Rule 22** (`import core` & `import core.story_kyouka` load neither `tkinter` nor `UnityPy`).
- **D3 (Kyouka Subprocess Hygiene — Mimi `K-01..K-04`):** `shell=False` only; `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`. Strict `assert_no_reparse_in_path` on `kyouka_root` and `kyouka_asset_explorer.py`; allow resolved regular files/symlinks/shims for Python interpreter (`kyouka_python`, `.venv`, `sys.executable`). Capture raw `bytes` stdout/stderr: decode stdout strictly as UTF-8, stderr with `errors="replace"`; reject duplicate JSON keys, `NaN`/`Infinity`, and escaped lone surrogates (`\ud800..\udfff`); bound stdout (`<= 32 MiB`). Exit `130` raises `KeyboardInterrupt`.
- **D4 (Portable Config & Discovery):** Add `kyouka_root`, `kyouka_python` (`_WORKFLOW_PATH_KEYS` + env `MISORA_STORY_KYOUKA_ROOT`, `MISORA_STORY_KYOUKA_PYTHON`), and `kyouka_timeout_seconds` (`int` `10..3600`, default `300`, reject `bool`/`float`). Zero hardcoded machine paths. Auto-discover `kyouka_root` only from `master_db.parent` or a unique immediate sibling of `_REPO_ROOT` containing `kyouka_asset_explorer.py`.
- **D5 (One-Shot Multi-Bundle Sync):** Inventory via **one** `--list-bundles --manifest "^(?:storydata2|lipsyncothers2)_assetmanifest$" --json` call (zero disk writes). Downloads via **one shot per manifest group** using a bounded temp UTF-8 `--bundle-list <file>` (chunking at `<= 9,500` names if ever exceeded, unlinked in `finally:`) with `--version <TruthVersion> --manifest "^<escaped>$" --bundle-list <tmp> --output <cdn_root> --mode skip --no-convert --content-profile all --json`. Always consume `bundle_path`, `size_bytes`, `content_md5` from `results[]` and validate `bundle_path` via `validate_safe_relative_path()` + containment inside `cdn_root`.
- **D6 (Explicit User-Triggered Sync):** Never auto-download silently on launcher startup or menu redraw. Expose `sync` CLI action (`--type adv|lipsync|movie|all`, `--check-only`, `--ids`, `--version`, `--update-master-db`), opt-in `new --auto-download`, interactive launcher menu `S. Sync CDN via Kyouka`, and `Kyouka folder` in `5. Settings / Paths`.
- **D7 (Inventory Bridge):** Persist verified Kyouka inventory atomically (`write_bytes_atomic`) to `work_dir/.local/kyouka_inventory.json` (`schema_version: 1`, `cdn_root`, `truth_version`, `manifests`, `entries` keyed by family -> sid -> `{name, raw_path, manifest, bundle_path, size_bytes, content_md5}`). `scan()` merges/selects between disk `_latest_manifest()` and `kyouka_inventory.json` by highest numeric version, and `source(sid)` resolves recorded `bundle_path` first before legacy `a/<group>/assetbundle` fallback.
- **D8 (`AUD-05` Durable Receipts):** Keep `scan`/`status` strictly read-only. Reconcile `pending` receipts only under `lock(lib.state)` during `apply` and `undo`. Never adopt a pre-existing file after a `FileExistsError` publish collision (`state="blocked"` persisted immediately). Support both legacy 3-key and enriched 5/6-key receipts seamlessly.
- **D9 (`AUD-22` & `AUD-12`):** Protect `[color=...]`/`[/color]` (raw `=` and `\ue000`) with `/2` adapter while retaining isolated `/1` replay; skip blank/numeric META arg 0; fix `re.split(..., maxsplit=1)`; prove literal-`\n` wrap via `inject()` -> binary reopen.
- **D10 (Strictly Out of Scope for `v1.5.6`):** No JSON-era `retry-holds` or `worker.py` EOF file locking (`6b2fc57e` retired), no `@batch/@1/@hold` block protocol (`v1.5.7`), no failed-translation quarantine (`v1.5.7`), no 4-mode HTML dashboard redesign (`v1.5.8`).

---

## 3. Concrete Implementation Blueprint (File by File)

### 3.1 `[NEW]` `core/story_kyouka.py` (Pure Stdlib, Rule 22 Compliant)

- Constants: `KYOUKA_SCHEMA_VERSION = 1`, `MIN_KYOUKA_BUNDLE_VERSION = (1, 0, 148)`, `DEFAULT_KYOUKA_TIMEOUT = 300`, `MIN_KYOUKA_TIMEOUT = 10`, `MAX_KYOUKA_TIMEOUT = 3600`, `MAX_KYOUKA_STDOUT_BYTES = 32 * 1024 * 1024`, `MAX_BUNDLE_LIST_CHUNK = 9500`, `STORY_MANIFEST_PATTERN = r"^(?:storydata2|lipsyncothers2)_assetmanifest$"`.
- Helpers:
  - `is_kyouka_root(candidate: Path) -> bool` (non-reparse dir containing non-reparse regular file `kyouka_asset_explorer.py`).
  - `resolve_kyouka_entrypoint(kyouka_root: Path) -> Path` (strict `assert_no_reparse_in_path` on root & `kyouka_asset_explorer.py`).
  - `resolve_kyouka_python(kyouka_root: Path, configured_python: Optional[str | Path] = None) -> str` (allows resolved regular file/shim/venv symlink per Mimi `K-03`; checks explicit path / `shutil.which`, then `.venv/Scripts/python.exe` / `.venv/bin/python`, then `sys.executable`).
  - `_parse_version_tuple(raw: str) -> Optional[Tuple[int, ...]]` (parses `"1.0.148"` -> `(1, 0, 148)`).
  - `_decode_strict_json(raw_stdout: bytes, stderr_snippet: str = "") -> dict[str, Any]` (size bound `<= 32 MiB`, strict UTF-8, duplicate-key rejection, `parse_constant` NaN/Inf rejection, escaped lone-surrogate rejection via `json.dumps(..., ensure_ascii=False).encode("utf-8")`).
  - `_classify_story_entry(manifest: str, name: str) -> Tuple[Optional[str], Optional[str]]`: maps `name.lower()` against `ADV`, `MOVIE`, `LIPSYNC` via `Family.key()` (`storydata2_assetmanifest` -> `ADV` or `MOVIE`; `lipsyncothers2_assetmanifest` -> `LIPSYNC`). Returns `(None, None)` for non-story or non-translatable dummy LipSync categories.
  - `_validate_bundle_relpath(output_dir: Path, raw_rel: Optional[str]) -> Optional[str]`: if non-None, runs `validate_safe_relative_path(raw_rel)` and checks `(output_dir / clean_rel)` stays inside `output_dir` without reparse escapes.
- Frozen dataclasses:
  - `KyoukaInventoryItem(name, raw_path, manifest, kind, size_bytes, content_md5, family, sid)`
  - `KyoukaInventoryReport(application_version, truth_version, manifests_matched, complete, entries, warnings)`
  - `KyoukaSyncBundleItem(name, raw_path, manifest, bundle_path, size_bytes, content_md5, download_status, conversion_status, integrity_passed, error_message)`
  - `KyoukaSyncReport(application_version, truth_version, status, complete, output_dir, results, warnings, error_message)`
  - `KyoukaMasterDbResult(application_version, status, truth_version, db_path, updated, warnings, error_message)`
- Public functions:
  - `list_story_bundles(kyouka_root, *, manifests=("storydata2_assetmanifest", "lipsyncothers2_assetmanifest"), version=None, python_exe=None, timeout=DEFAULT_KYOUKA_TIMEOUT) -> KyoukaInventoryReport`:
    - Runs `[py, str(entry), "--list-bundles", "--manifest", pattern, *(["--version", str(version)] if version else ()), "--json"]` with `cwd=str(kyouka_root)`, `shell=False`, `env={..., "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}`.
    - Fails fast with clear upgrade message on exit `2` (`--list-bundles` unrecognized) or `application_version < (1, 0, 148)`.
    - Validates `schema_version == 1`, `status == "ok"`, `complete is True`, `truth_version` non-empty string, and parses `bundles` / `entries` (check exact key name in Kyouka `v1.0.148` `src/cli_json_reports.py`!). *(Note: verify exact field name in local `D:\Kyouka-Asset-Explorer-Beta\src\cli_json_reports.py` or `tests/test_cli_bundle_json.py` during implementation so schema parity is 100% exact!)*
  - `sync_story_bundles(kyouka_root, output_dir, *, truth_version, manifest_name, bundle_names, python_exe=None, timeout=DEFAULT_KYOUKA_TIMEOUT) -> KyoukaSyncReport`:
    - Validates `output_dir` via `ensure_safe_directory`.
    - Deduplicates & sorts `bundle_names`; chunks into `<= MAX_BUNDLE_LIST_CHUNK` temporary UTF-8 files (`delete=False`, unlinked in `finally:`).
    - Invokes `[py, str(entry), "--version", str(truth_version), "--manifest", f"^{re.escape(manifest_name)}$", "--bundle-list", str(tmp_list), "--output", str(output_dir), "--mode", "skip", "--no-convert", "--content-profile", "all", "--json"]`.
    - Verifies `schema_version == 1`, `effective_settings.get("enable_convert") is False`, validates every `bundle_path`, aggregates chunk results, and returns `KyoukaSyncReport`.
  - `update_master_db(kyouka_root, *, python_exe=None, timeout=DEFAULT_KYOUKA_TIMEOUT, force=False) -> KyoukaMasterDbResult`:
    - Invokes `[py, str(entry), "--update-master-db", "--json", "--lock-timeout", "30", *(["--force"] if force else ())]`.
    - Fails fast if `--update-master-db` unrecognized (exit `2`), validates `schema_version == 1` and `status`.

### 3.2 `[MODIFY]` `core/story_files.py` & `core/story_worker.py` (Durable `fsync` + POSIX Dir Sync)

- `core/story_files.py`:
  - Add `fsync_directory_best_effort(directory: Path) -> None`: on POSIX (`hasattr(os, "O_DIRECTORY")`), opens `directory` with `os.O_RDONLY | os.O_DIRECTORY` and calls `os.fsync(fd)` in `try/finally: os.close(fd)`, ignoring `OSError` when unsupported.
  - Call `fsync_directory_best_effort(dest_path.parent)` after successful `os.rename()` / `os.link()` / `os.replace()` inside `publish_file_atomic()`.
- `core/story_worker.py`:
  - Update `ATTR_TAG` line 118: `re.compile(r"\[(?:size|color|url|rub:)[^\]\r\n]*\]|<(?:size|color|rub)\b[^<>\r\n]*>", re.IGNORECASE)`.
  - In `save(path, obj)`: after `os.replace(temp, path)`, call POSIX directory fsync best-effort (keep `story_worker.py` 100% standalone stdlib — do NOT import `core.story_files` into `story_worker.py` because `worker.py` is copied standalone into job folders!).

### 3.3 `[MODIFY]` `core/story_apply.py` (`AUD-05` Enriched Durable Receipts & Reconciliation)

- Enrich `install(sid, source, output, binding, addresses, restored, wrap, journal, occupied, *, report_movie=None, run_id=None)`:
  - Build `receipt = {"sha": digest(scratch.read_bytes()), "file": dest.name, "state": "pending", "sid": str(sid), "source_sha": binding["sha"]}`; if `run_id is not None`: `receipt["run"] = str(run_id)`.
  - Call `save(journal, receipt)`.
  - Wrap `publish_file_atomic(scratch, dest, overwrite=False)`:
    - On `StoryValidationError` where `isinstance(exc.__cause__, FileExistsError)`: durably `save(journal, receipt | {"state": "blocked"})` before re-raising!
  - Verify `digest(dest.read_bytes()) == receipt["sha"]`, then `save(journal, receipt | {"state": "installed"})`.
- Add `inspect_receipt(sid, output, journal, *, expected_run=None, expected_source_sha=None) -> tuple[str, Path | None, str]` (strictly read-only):
  - Returns `("missing", None, "")` if `not journal.exists()`.
  - Reads & validates receipt (`sha` 64-hex, `file == expected_leaf`, `state in {"pending", "installed", "undone", "blocked"}`, optional `sid == sid`, optional `run == expected_run`, optional `source_sha == expected_source_sha`). Any violation -> `("conflict_blocked", None, reason)`.
  - Checks `dest = assert_no_reparse_in_path(output / family_for(sid).filename(sid), must_exist=False)` (catching `StoryError`/`OSError` -> `conflict_blocked`).
  - `state == "undone"` -> `("undone", dest, "")`; `state == "blocked"` -> `("conflict_blocked", dest, "publish collision blocked")`.
  - `state == "installed"` -> verify `dest.is_file()` (not dir/reparse/empty) and `digest(dest.read_bytes()) == receipt["sha"]`, else `("conflict_blocked", dest, "ownership uncertain, missing or edited")`.
  - `state == "pending"`:
    - If `dest` does not exist (`os.lstat` raises `FileNotFoundError`): `("recoverable_clear", dest, "interrupted before publish")`.
    - If `dest` exists as non-reparse regular file with exact `digest(dest.read_bytes()) == receipt["sha"]`: `("recoverable_promote", dest, "interrupted after publish")`.
    - Otherwise (mismatch, dir, reparse, unreadable): `("conflict_blocked", dest, "pending receipt conflicts with destination")`.
- Add `reconcile_pending_receipt(sid, output, journal, *, expected_run=None, expected_source_sha=None) -> tuple[str, Path | None]`:
  - Calls `inspect_receipt(...)`:
    - `"installed"` -> `("already_installed", dest)`
    - `"recoverable_promote"` -> `save(journal, read(journal) | {"state": "installed"})`; returns `("promoted", dest)`
    - `"recoverable_clear"` -> `save(journal, read(journal) | {"state": "undone"})`; returns `("cleared_unpublished", dest)`
    - `"undone"` -> `("cleared_unpublished", dest)`
    - `"missing"` -> `("missing", None)`
    - `"conflict_blocked"` -> `("conflict_blocked", dest)` (never mutates receipt or destination!)
- Update `owned_output(sid, output, receipt, *, expected_run=None, expected_source_sha=None)` and `undo(sid, output, journal, *, expected_run=None, expected_source_sha=None)`:
  - `undo()` handles `state == "undone"` (idempotent return), `state == "pending"` (calls `reconcile_pending_receipt()`: if `"cleared_unpublished"` -> return; if `"promoted"` -> verify & unlink & save `"undone"`; if `"conflict_blocked"` -> raise `ValueError`), and `state == "installed"` (existing `owned_output()` check -> unlink -> save `"undone"`).

### 3.4 `[MODIFY]` `core/story_workflow.py` (Kyouka Sync, Inventory Bridge, `AUD-05` Wiring)

- Config & Paths:
  - Add `"kyouka_root"`, `"kyouka_python"` to `_WORKFLOW_PATH_KEYS` and `STORY_WORKFLOW_ENV_VARS` (`"MISORA_STORY_KYOUKA_ROOT"`, `"MISORA_STORY_KYOUKA_PYTHON"`).
  - Add `kyouka_root: Path | None = None`, `kyouka_python: Path | None = None`, `kyouka_timeout_seconds: int = DEFAULT_KYOUKA_TIMEOUT` to `WorkflowPaths`.
  - Validate `kyouka_timeout_seconds` (`type is int` and `10 <= val <= 3600`) in `normalize_workflow_config()` and `save_workflow_config()`.
  - Extend `discover_workflow_paths()` to discover `kyouka_root` from `master_db.parent` (if `is_kyouka_root`) or unique depth-1 sibling of `repo_root`.
- Kyouka Inventory Bridge (`work_dir/.local/kyouka_inventory.json`):
  - Add `_load_kyouka_inventory(state_dir: Path, cdn_root: Path, family: Family) -> tuple[str | None, dict[str, str], dict[str, str]]` returning `(truth_version, manifest_md5_by_sid, rel_bundle_path_by_sid)` when cached `cdn_root` matches `str(cdn_root.resolve())`.
  - Add `_save_kyouka_inventory(state_dir: Path, cdn_root: Path, report: KyoukaInventoryReport, downloaded_paths: Mapping[tuple[str, str], str]) -> None` using `write_bytes_atomic(..., overwrite=True)`.
  - Update `_is_cdn_root(candidate, family=ADV, *, work_dir=None)` and `Library.scan()`:
    - Disk manifest (`_latest_manifest`) and `kyouka_inventory.json` are compared by numeric version; the fresher valid source wins (and if disk `manifests/` does not exist yet, `kyouka_inventory.json` suffices!).
    - `Library.source(sid)` checks validated `self.bundle_paths.get(sid)` under `self.paths.cdn_root` first, then falls back to `self.family.source_names(sid)` under `self.sources`.
    - `Library.available` includes SIDs whose resolved `Library.source(sid).is_file()` is true.
- `Library.sync_cdn(...)` & `sync` CLI Action:
  - Supports `--type adv|lipsync|movie|all` (default `all` for `sync`, or current family in launcher), `--check-only`, `--ids`, `--version`, `--update-master-db`.
  - If `--update-master-db`: runs `story_kyouka.update_master_db(...)` first (refusing if any active run is currently holding a live DB? No—Misora runs offline from `.state`, so updating `master_cdb_derived.db` is safe unless a dispatch is actively reading it; run under `lock(lib.state)`!).
  - Runs `story_kyouka.list_story_bundles(...)` read-only.
  - Compares against `RedirectedResources/` and existing local files (checking file presence, `size_bytes`, and MD5 only when size matches and `content_md5` is known — fast!).
  - Prints clean per-family summary (`already_installed`, `up_to_date`, `missing_local`, `outdated_local`).
  - If `--check-only`: zero disk writes, return `0`.
  - Otherwise: selects requested `--ids` OR all untranslated `missing_local | outdated_local` bundles, groups by `manifest`, runs one-shot `story_kyouka.sync_story_bundles(...)` per manifest group into `cdn_root`, persists `work_dir/.local/kyouka_inventory.json`, and returns `0` if 0 failed else `1`.
- `new --auto-download`:
  - When `--auto-download` is passed with `new`, if selected IDs are missing locally and `paths.kyouka_root` is configured, automatically runs targeted `sync_cdn(ids=missing_ids)` and rescans before `create()`.
- `AUD-05` Wiring in `Library.scan()`, `Library.apply()`, `Library.remove()`, `_undo_latest()`:
  - `Library.scan()`: calls `story_apply.inspect_receipt(...)` read-only; marks `recoverable_*` and `conflict_blocked` SIDs in `self.busy[sid]` with clear printed notice.
  - `Library.apply()`: before the `if sid in self.installed or sid in self.empty:` shortcut, if `receipt.exists()` and `worker.read(receipt).get("state") == "pending"`, calls `story_apply.reconcile_pending_receipt(sid, self.output, receipt, expected_run=run, expected_source_sha=binding.get("sha"))`:
    - `"promoted"` -> `counts["already installed"] += 1; continue`
    - `"conflict_blocked"` -> record error, `counts["failed"] += 1; continue`
    - `"cleared_unpublished"` -> fall through to normal review + fresh install!
    - Pass `run_id=run` to `story_apply.install(...)`.
  - `Library.remove(..., "undo", ...)` and `_undo_latest(lib)`: pass `expected_run=run` / `expected_source_sha` and include `pending` receipts in `_undo_latest` eligibility.
- Launcher Menu (`_show_runs`, `_launcher`, `_settings`):
  - Add `S Sync CDN via Kyouka` option in launcher menu (explicit user choice only; never runs on startup/redraw).
  - Add `Kyouka folder` in `_settings` / `_configure`.

### 3.5 `[MODIFY]` `core/glossary_v4/masking.py`, `core/glossary_v4/worker.py`, `core/story_packet.py` (`AUD-22`)

- `core/glossary_v4/masking.py`:
  - Define `_PROTECTED_SPAN_RE_V1` (verbatim current pattern) and `PROTECTED_SPAN_RE` (adds `r"|\[color(?:=|\ue000)[^\]\r\n]*\]|\[/color\]"`).
  - Update `GlossaryPlaceholderEngine.__init__(self, snapshot: Snapshot, *, protected_span_re: Optional[re.Pattern[str]] = None)`: store `self.protected_span_re = protected_span_re or PROTECTED_SPAN_RE` and use `self.protected_span_re.finditer(jp_text)` inside `substitute()`.
- `core/glossary_v4/worker.py`:
  - Define `ADAPTER_V1 = "misora-v4-01/b3b12ded/1"`, `ADAPTER = "misora-v4-01/b3b12ded/2"`, `_ADAPTER_SPAN_RE = {ADAPTER_V1: _PROTECTED_SPAN_RE_V1, ADAPTER: PROTECTED_SPAN_RE}`.
  - Update `Assignment.__init__(self, root: Snapshot, snapshot: dict | None = None, *, adapter: str = ADAPTER)`: validate `adapter in _ADAPTER_SPAN_RE`, set `self._adapter = adapter`, pass `protected_span_re=_ADAPTER_SPAN_RE[adapter]` to `GlossaryPlaceholderEngine`.
  - `dump_state()` emits `"adapter": self._adapter`.
  - `from_state()` validates `state.get("adapter") in _ADAPTER_SPAN_RE` and instantiates `cls(root, state["resolution"], adapter=state["adapter"])`.
  - `finish()` checks `self.engine.protected_span_re.findall(source) != self.engine.protected_span_re.findall(report.restored_en)`.
- `core/story_packet.py`:
  - `fields(doc)`: under `elif record.cmd_id in META and args:`, add `if not args[0].strip() or re.fullmatch(r"[+-]?\d+", args[0].strip()): continue`.
  - `_nameplates(entries)` line 107: `re.split(r"[（(]", label, maxsplit=1)[0].strip()`.

### 3.6 `[MODIFY]` Docs & Tests (43 CI Suites Preserved)

- `tests/test_glossary_v4_core.py`: `AUD-22a` `[color=FF0000]...[/color]` raw + `\ue000` protection, attribute-interior term untouched, mutation/reorder rejection, `/1` vs `/2` isolated replay without global mutation, unknown adapter rejection.
- `tests/test_story_workflow_headless_contract.py`:
  - Kyouka `v1.0.148` adapter & `sync` tests (mocked `subprocess.run`, zero network): `--list-bundles --json`, missing/outdated detection, one-shot `--bundle-list --no-convert --content-profile all --json` download + `bundle_path`/`content_md5` -> `kyouka_inventory.json` -> `scan`/`new` without disk `manifests/`, `new --auto-download`, `< 1.0.148` fail-fast, duplicate/NaN/lone-surrogate JSON rejection, reparse guard on `kyouka_root` vs resolved interpreter shim, `bundle_path` traversal rejection, `--update-master-db`, config persistence + `kyouka_timeout_seconds` validation.
  - `AUD-05` tests: crash before publish (`cleared_unpublished` -> retry install & direct undo), crash after publish (`promoted` on apply & direct undo), `FileExistsError` publish collision persists `blocked` & refuses equal-byte adoption, mismatched SHA / reparse / wrong leaf / bad provenance fail closed, legacy 3-key receipt compatibility, all 3 families (`adv`/`movie`/`lipsync`), and `fsync` ordering.
  - `AUD-22b` & `AUD-12` tests: numeric META (`0`/`1`/`32`) skipped, `_nameplates` clean under `-W error::DeprecationWarning`, forced literal-`\n` ADV wrap through `story_apply.inject()` -> `to_binary()` -> `from_binary()` proving added literal `\n` and zero physical LF bytes.
  - Rule 22 fresh subprocess test: `import core; import core.story_kyouka; import core.story_workflow` loads neither `tkinter` nor `UnityPy`.
- Docs: `__init__.py` (`1.5.6`), `docs/architecture/ARCHITECTURE.md` (add `core/story_kyouka.py`), `docs/specs/TECHNICAL_SPEC.md`, `CHANGELOG.md`, `PROJECT_STATE.md` (`<= 15,360 B`, fix stale `v1.5.5+` roadmap wording), `docs/project/MILESTONES.md`, and N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md` (regenerated by Chores Agent after Commit 1).
