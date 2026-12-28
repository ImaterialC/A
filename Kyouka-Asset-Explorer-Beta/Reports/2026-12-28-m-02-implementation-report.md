# Marathon Track 3 of 3 — `M-02` Unit JSONL Corpus Export & Mimi Handoff · 2026-12-28

Implements [M-02 Rev 3](../Plans/2026-12-28-m-02-unit-jsonl-and-mimi-bridge-plan.md) (`1ba7ea26`) under [Marathon Coordination Plan Rev 2.3](../Plans/2026-12-28-marathon-pr-b-m01-m02-plan.md) (`5d33222b`), continuing directly from [Track 2 Report](./2026-12-28-m-01-implementation-report.md) (`16db07ed`).

## Worktree & Local Checkpoints (No Source Push)

- **Active worktree & branch:** `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02` (clean worktree; `D:\Kyouka-Asset-Explorer-Beta` and `D:\Kyouka-renamer-b` left untouched; parent `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9`, `v1.0.152`, `#207`).
- **Checkpoint 1/3 (Track 1 — Wishlist PR B):** `7a94846ae1b318f49e5b833c25590c956d5f9920` — `checkpoint(1/3): Wishlist PR B BundleRenamerDialog`
- **Checkpoint 2/3 (Track 2 — `M-01`):** `90cc31c2594d8cd09e97125f990034b8ced7c691` — `checkpoint(2/3): M-01 read-only Master DB browser and Character Map`
- **Checkpoint 3/3 (Track 3 — `M-02`):** `51a615f302c8c806958e0db2c52a19c312052a35` — `checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff`
- **Track 3 files (8 files, strict scope):** `src/translation_export.py`, `src/master_db_translation.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/ui/metadata_footer.py`, `src/ui/metadata_tab.py`, `src/ui/db_browser_tab.py`, `src/gui.py`.

## Public Contracts

### Backend (`src/translation_export.py`, `src/master_db_translation.py`)
- **`src/translation_export.py` (100% pure stdlib leaf — zero internal imports):**
  - `write_translation_entries_jsonl(entries, destination, *, overwrite=False) -> int`
  - Validates raw `".."` traversal before resolution, checks ancestor symlink/reparse points and game directories (`PrincessConnectReDive_Data`, `priconner_data`, `UnityPlayer.dll`, `GameAssembly.dll`) before `mkdir()`, stages via `tempfile.mkstemp` + `fsync()`, and promotes atomically (`os.replace` on overwrite; Windows `os.rename` or POSIX `os.link`+`os.unlink` with `EPERM`/`EXDEV`/`EOPNOTSUPP`/`ENOSYS` fallback when `overwrite=False`).
- **`src/master_db_translation.py`:**
  - `UnitExportCancelled(RuntimeError)`
  - `UnitJsonlExportReport(unit_id, unit_name, db_path, output_path, entry_count, tables_matched, db_truth_version="", db_source="", warnings=())`
  - `iter_unit_translation_entries(db_or_catalog, unit_id, *, db_truth_version="", db_source="", cancel_event=None) -> Iterator[dict[str, Any]]` — streams read-only across `unit_data`, `unit_profile`, `unit_profile_display_override`, `unit_comments`, `room_unit_comments`/`room_unit_comment`, `unit_skill_data` (+ `unit_skill_data_rf`) → `skill_data` → `skill_action` (`^action_\d+$`, `400`-ID chunks), `story_detail` (`requirement_id`), `chara_story_status` (`chara_id_1 = unit_id // 100`), and `unit_unique_equip`/`unit_unique_equipment` → `unique_equipment_data` (+ `unique_equipment_enhance_rate`). Builds deterministic `record_key` from `PRAGMA table_info` PK ordinals (`primary_key_order > 0`), deduplicates by `entry_id`, and emits Schema-v1 entries (`schema_version=1`, `unit_id`, enriched `context`).
  - `export_unit_translation_jsonl(db_path, unit_id, destination, *, overwrite=False, db_truth_version="", db_source="", cancel_event=None) -> UnitJsonlExportReport` — opens read-only `MDB` (rejecting symlinks/reparse/non-regular files). Writes a valid empty `.jsonl` + warning if `unit_id` exists in `unit_data` with 0 JP cells; raises `ValueError` without creating a file if absent from `unit_data` and 0 entries yielded.

### Headless CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`)
- **CLI flags:** `--export-unit-jsonl UNIT_ID --output PATH [--db PATH] [--overwrite] [--json]`
  - `_UNIT_EXPORT_TRIGGER_FLAGS = {"--export-unit-jsonl", "--db", "--overwrite"}` vs `_UNIT_EXPORT_ALLOWED_FLAGS = _UNIT_EXPORT_TRIGGER_FLAGS | {"--output", "--json"}` (protects `--manifest ... --output ... --json`).
  - Early dispatch with `parser.allow_abbrev = False` + post-parse abbreviation guard; rejects repeated/unknown flags (exit `2`).
  - `--json` redirects stray stdout to `stderr` and emits strictly ONE 13-key Schema-v1 JSON object (`schema_version`, `application_version`, `command="export_unit_jsonl"`, `status`, `unit_id`, `unit_name`, `db_path`, `truth_version`, `output_path`, `entry_count`, `tables_matched`, `warnings`, `error`). Exit codes: `0` (`ok`), `1` (`error`), `2` (usage), `130` (`cancelled`). Zero `tkinter`/`UnityPy`/`PIL`/`pystray` imports and zero `kyouka_config.json` writes.
- **Launcher (`priconne_asset_extractor.py`):** `_has_unit_export_option(args)` added to `has_headless_op` and `_ensure_requests()` with matching 13-key Schema-v1 JSON error payload when `requests` is absent.

### UI & Mimi Handoff (`metadata_footer.py`, `metadata_tab.py`, `db_browser_tab.py`, `src/gui.py`)
- **`src/ui/metadata_footer.py` & `src/ui/metadata_tab.py`:** Indices `0..4` preserved; appended `5` (`"Export Unit Corpus (JSONL)..."`) and `6` (`"Copy Master DB Handoff for Mimi (JSON)"`); `_DB_DEPENDENT_MENU_INDICES = (0, 1, 2, 3, 5, 6)` (index `4` `"Export Indexed Unity Text"` remains active when DB is absent). New callbacks `on_export_unit_jsonl=None`, `on_copy_mimi_handoff=None` remain optional.
- **`src/ui/db_browser_tab.py`:** Added read-only `active_unit_id` property for smart Unit ID prefill; existing `on_export_unit_jsonl` callback wired directly in `src/gui.py`.
- **`src/gui.py`:** Added `_UnitExportOutcome` to `_handle_ui_event("done", ...)` late-cancel tuple `(_AtlasOutcome, _BundleRenameOutcome, _DbBrowserOutcome, _UnitExportOutcome)`. Wired `_export_unit_jsonl()` (smart prefill from selected Metadata row / `Specific Unit (ID)` combo / active Character Map unit), `_export_unit_jsonl_for_id(unit_id)`, and `_copy_mimi_db_handoff()` (reusing `DatabaseUpdater.for_settings(...)._snapshot_local_db_state()` + streaming SHA-256 fallback, copying Schema-v1 `kyouka_master_db_handoff` JSON with CLI commands to clipboard — zero Mimi repo coupling).

## Live Audit Refinements Made Inline

1. **Exact `MetadataCatalog._columns()` key (`primary_key_order`):** Verified live column schema dict uses `"primary_key_order"` (not `"pk"`), ensuring accurate composite PK `record_key` ordering (e.g., `room_unit_comments`: `voice_id=...,time=...,trigger=...,unit_id=...`).
2. **Zero-`requests` explicit `--db` CLI path:** When `--db` is explicitly provided to `src/cli.py --export-unit-jsonl`, `_run_export_unit_jsonl` avoids importing `DatabaseUpdater` and `RuntimeSettings` completely.
3. **Graceful Mimi handoff when custom URL is invalid:** `_copy_mimi_db_handoff` wraps `DatabaseUpdater.for_settings(...)` in a guard and falls back to cancel-aware streaming SHA-256 on disk so a local DB handoff still succeeds even if provider settings have an invalid custom URL.

## Verification Status & Consolidated Remaining Checklist for Chores Agent

- **PASS (exit 0):** `py -3.12 -m py_compile src/translation_export.py src/master_db_translation.py src/cli.py priconne_asset_extractor.py src/ui/metadata_footer.py src/ui/metadata_tab.py src/ui/db_browser_tab.py src/gui.py src/ui/bundle_renamer_dialog.py src/db_browser.py`
- **UNVERIFIED / DEFERRED (Consolidated Post-Marathon Pass on `D:\Kyouka-marathon`):**
  1. Author focused unit/UI tests: `tests/test_bundle_renamer_dialog.py`, `tests/test_db_browser.py`, `tests/test_db_browser_tab.py`, `tests/test_unit_jsonl_export.py`.
  2. Update existing guard/count tests: `tests/test_preset_capabilities_and_ui.py` (7 export menu items, 6 DB-gated, `index("end") == 6`, G-09 module list including `bundle_renamer_dialog.py` & `db_browser_tab.py`), `tests/test_metadata_tab.py`, `tests/test_gui_settings_and_presets.py`, `tests/test_completion_popup_and_tray.py` (imports + Options menu indices lines 504–518).
  3. Run native Windows Tk `980x680` @ `tk scaling 2.0` smoke (`BundleRenamerDialog`, `Metadata -> Search` footer unclipped, `Metadata -> DB Browser`, `Ctrl+K` Quick Find, `Character Map`, `SQL Console`) and CLI `--export-unit-jsonl` smoke.
  4. Verify Ruff (`0` added), G-09 AST (`0`), `build_sqlite_file_uri` AST (`0`), zero-JP (`0`), `compileall`, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  5. Recalculate patch version from live `main` (`1.0.153` if `main` is still `1.0.152`), sync `src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, and owning `docs/ledger/*`, push, open PR, wait for Windows + Ubuntu + publish CI ALL GREEN, and squash-merge.

[HANDOFF: READY FOR CONSOLIDATED TESTING & CHORES]
