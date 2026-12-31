# PR #153 Final Polish Commit Report (`feat/wave1-cdb-ux-skel-flatten-1.0.102`)

- **Branch:** `feat/wave1-cdb-ux-skel-flatten-1.0.102` (not merged)
- **Previous HEAD:** `9f1bda5e715d55b6ca9c1017ce04d31c1d75608e`
- **New HEAD:** `ecea7e91589c2f54e515ace24cd70b4ab5379f41`
- **Version:** `1.0.102` (preserved)

---

## Summary of Fixes Applied

### 1. P1-1 — Exact `0003.cdb` Download Failure Match
- **Files:** `src/gui.py`, `tests/test_preset_capabilities_and_ui.py`
- **Change:** Replaced loose `"0003.cdb" in str(err)` in `KyoukaAssetExplorerApp._start_download()` with `_CDB_0003_DOWNLOAD_ERROR_RE = re.compile(r"(?<![.\w])masterdata_master_0003\.cdb(?![.\w])")`. This matches `masterdata_master_0003.cdb` download failures without false-triggering on `masterdata_master_0003.cdb.sig`.
- **Test:** Added coverage in `test_cdb_post_download_reporting_on_skipped_stage_a_and_occupied_explicit_dir` verifying `summary.errors = ["DL masterdata_master_0003.cdb.sig: HTTP 404"]` with a valid local `masterdata_master_0003.cdb` still proceeds to post-download C1/C2 execution cleanly.

### 2. P1-2 — SerializedFile-Safe `BundleFile` Claim Identity
- **Files:** `src/asset_bundle.py`, `src/files/bundle_file.py`, `tests/test_wave1_skel_and_flatten.py`
- **Change:**
  - `AssetBundle._read()` now passes `object_index=inspected_objects` when constructing `BundleFile(self, obj, object_index=inspected_objects)`.
  - `BundleFile` stores `_object_index` and `_serialized_file_name` (extracted from `getattr(obj, "assets_file", None).name` when present) in `__slots__`, and exposes `_source_identity_scope()`.
  - `BundleFile.resolve_target_path()` includes that scope token in `source_identity` (`f"bundle|{self._parent_raw_path}|{sf_or_idx}|{self._path_id}|{self._type.value}"`), and `BundleFile._extract_text()` includes it in the `.raw` fallback `raw|...` identity.
- **Test:** Added `test_same_named_same_type_same_path_id_objects_in_one_bundle_flatten_and_rerun` verifying two same-named, same-type, same-`path_id` `TextAsset` objects from separate `SerializedFile`s inside one bundle both extract distinctly under `flatten_extracted_output=True` and skip idempotently on rerun.

### 3. P1-3 — Do Not Surface Deleted Temporary SQLite Path on C1-Only Runs
- **Files:** `src/gui.py`, `tests/test_preset_capabilities_and_ui.py`
- **Change:** Updated `KyoukaAssetExplorerApp._build_cdb_post_summary()` so `sqlite_path` and `reused_identical` are populated only when `decode_sqlite` is `True`; when `decode_sqlite` is `False` (such as C1-only `decode_sqlite=False, export_nonstory=False` runs using a `tempfile.TemporaryDirectory`), `sqlite_path` is `None` and `reused_identical` is `False`. Also guarded the `_start_download()` CDB exception fallback `sqlite_path` on `cdb_post_opts.get("decode_sqlite")`.
- **Test:** Added `test_cdb_c1_only_does_not_surface_deleted_temp_sqlite_path` asserting `sqlite_path is None`, `reused_identical is False`, and the completion dialog text omits `SQLite path:` and temporary SQLite filenames.

### 4. P2-1 — Bound Converter Staging Directory Prefix
- **Files:** `src/files/sound_file.py`, `src/files/movie_file.py`, `tests/test_download_reliability.py`
- **Change:** Replaced `TemporaryDirectory(prefix=f".{self.path.stem}.convert-", dir=extract_dir)` with `TemporaryDirectory(prefix=".kconv-", dir=extract_dir)` in both `SoundFile.convert()` and `MovieFile.convert()`, and updated the staging cleanup globs in `tests/test_download_reliability.py` from `.intro.convert-*` / `.voice.convert-*` to `.kconv-*`.

### 5. P2-2 — Fix Ledger Wording
- **File:** `docs/ledger/DELTA_AND_GUI.md`
- **Change:** Updated the sanitizer sentence in the Context-aware Download capability panels section to state accurately that hidden Unity filters and conversion switches cannot leak into `DELTA`, `CDB`, `SOUND`, or `MOVIE` runs, while derivative layout flags (`flatten_extracted_output`, `prefix_extracted_filenames`) are cleared for `DELTA` and `CDB` and intentionally retained for `ASSET_BUNDLE`, `SOUND`, `MOVIE`, and `CUSTOM`.

---

## Validation Results

1. **Bytecode compilation:**
   - Command: `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`
   - Result: Exit code `0`
2. **Focused suite:**
   - Command: `python -m unittest tests.test_wave1_skel_and_flatten tests.test_preset_capabilities_and_ui tests.test_cdb_anchor_map tests.test_coneshell_v3 tests.test_gui_localization -v`
   - Result: `Ran 86 tests in 30.247s` — `OK (skipped=2)`
3. **Full test suite:**
   - Command: `python -m unittest discover -s tests -v`
   - Result: `Ran 632 tests in 94.044s` — `OK (skipped=5)`

---

## Git & Workspace Notes

- Pushed commit `ecea7e91589c2f54e515ace24cd70b4ab5379f41` to `origin/feat/wave1-cdb-ux-skel-flatten-1.0.102`.
- Left pre-existing untracked runtime files (`user_aliases.json`, `user_aliases.json.lock`) untracked and excluded from the commit.
