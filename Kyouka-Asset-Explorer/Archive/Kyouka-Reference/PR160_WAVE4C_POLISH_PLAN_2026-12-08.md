# PR #160 — Wave 4C Explorer Tab Polish Plan (`1.0.109`)

**Date:** 2026-12-08  
**Repository:** `D:\Kyouka-Asset-Explorer-Beta`  
**Branch / HEAD:** `feat/wave4c-explorer-tab-1.0.109` @ `8325a6492a1ef1bc3c0932fe2b960102bb31c6b1`  
**Target:** Draft PR #160 (closing Issue #146) — **ONE single polish commit, keeping version strictly at `1.0.109`** (`src/__init__.py`, `README.md`, `LEDGER.md` unchanged).  
**Baseline Verification:** Working tree clean; `python -m unittest tests.test_cdn_explorer_tree tests.test_explorer_tab -v` passes `16/16` in `1.05s` (`gh` CLI unauthenticated in shell, so live PR status checks could not be queried via `gh`).

---

## 1. Verification Table

| # | Severity | Scope Item | Status | Exact Files, Line Numbers & Symbols | Summary of Verified Behavior |
|---|---|---|---|---|---|
| **1A** | **P1** | `_start_load_explorer_manifests()` token poisoning when `_busy` is `True` | **Confirmed** | `src/gui.py:2256-2259`, `src/gui.py:2298-2301`, `src/gui.py:2331`, `src/gui.py:8235-8245` (`KyoukaAssetExplorerApp._start_load_explorer_manifests`, `_run_in_background`) | `_explorer_load_token` is incremented **before** checking `self._busy` or calling `_run_in_background()`. If invoked while `self._busy` is `True` (e.g. during an active Explorer load), `_run_in_background()` aborts with `"Task in Progress"`, leaving the token incremented and causing the in-flight load's `_done()` to silently drop its valid `CdnExplorerTree` (`result_token != self._explorer_load_token`). |
| **1B** | **P1** | `_set_busy()` locking & live selection-bar desync (`G-12`) | **Confirmed** *(Partial)* | `src/gui.py:8162-8234` (`_set_busy`), `src/ui/explorer_tab.py:483-520` (`ExplorerTabWidgets.update_selection_bar`, `send_selection`) | `_set_busy(True)` recursively disables all Explorer `ttk.Button`/`ttk.Checkbutton`/`ttk.Entry` widgets (`btn_load_manifests`, `btn_refresh_manifests`, `search_entry`, `btn_clear_search`, `raw_path_check`, `btn_expand_groups`, `btn_collapse_all`, `btn_clear_selection`, `btn_send_to_download`), while keeping `Treeview` interactive. **Defect:** `ExplorerTabWidgets` has no `_busy` awareness: (1) toggling an Explorer checkbox while `_busy == True` calls `update_selection_bar()`, prematurely re-enabling `btn_send_to_download` and `btn_clear_selection` during a running background job; (2) `_set_busy(False)` restores stale pre-busy `was_disabled` snapshots without resyncing Explorer buttons, leaving `btn_send_to_download` enabled with 0 selected files or disabled with >0 selected files. |
| **2** | **P2** | Treeview click / double-click / expand interaction | **Confirmed** | `src/ui/explorer_tab.py:689-736` *(prompt cited 725-757)* (`_on_tree_click`, `_on_tree_double_click`, `_on_tree_key_toggle`, `build_explorer_tab`) | Verified against live Tk `ttk::treeview::Press` & `ttk::treeview::DoubleClick`: (1) Double-clicking a **file** in `#0` (`region == "tree"`) toggles on `<Button-1>` (`[ ] -> [x]`) and toggles back on `<Double-Button-1>` (`[x] -> [ ]`, net undo), and triple-clicking falls back to `<Button-1>` (triple-toggle); (2) Single-clicking or double-clicking a **folder** in `#0` bulk-toggles all descendants on Click 1 before Click 2 expands it (accidental 10k+ selection); (3) Double-clicking `__more__:` deletes the sentinel on Click 1 and toggles the newly inserted file at `event.y` on Click 2; (4) Indicator check misses `*disclosure` and `<Double-Button-1>` skips indicator check; `<Return>` on a folder bulk-toggles instead of expanding/collapsing. |
| **3A** | **P2** | `dm.get_manifests("")` root coverage & `manifest.get_files("")` across all manifest classes | **Not Reproduced** | `src/dataminer.py:1553-1576` (`Dataminer.get_manifests`), `src/files/file_container.py:82-85, 115-119` (`compile_filter`, `FileContainer.get_files`), `src/manifests/asset_manifest.py:30-86`, `src/manifests/manifest.py:61-105`, `src/manifests/sound_manifest.py:26-46`, `src/manifests/movie_manifest.py:26-46` | Verified clean: `dm.get_manifests("")` compiles `""` to `None`, returns all `AssetManifest` sub-manifests (including `masterdata_assetmanifest` whose `_read()` produces `CdbFile` for `masterdata_master_*.cdb(.sig)` and `AssetBundle` for others), plus `SoundManifest` (`soundmanifest`) and `MovieManifest` (`movie2manifest`). All three inherit `FileContainer.get_files("")` which returns `list(self.files)` verbatim. |
| **3B** | **P2** | `_derive_local_rel_path()` path normalization & `AssetBundle` fallback | **Confirmed** | `src/cdn_explorer_tree.py:231-271` (`_derive_local_rel_path`), `src/cdn_explorer_tree.py:325-329, 369-374` (`ExplorerTarget.create`, `from_manifest_item`), `src/asset_bundle.py:119-133` (`AssetBundle.path`), `src/dataminer.py:1375-1392` (`Dataminer.download_cdn_assets`) | Two defects: (1) `Path(item_path).relative_to(Path(resolved_base))` is lexical-only — on Windows (mixed drive case `d:` vs `D:`, 8.3 short paths `RUNNER~1`, symlinks/junctions, unexpanded `~`, or relative vs `.resolve()`d `base_dir`) it raises `ValueError` and silently falls back to `raw_path`; (2) the `raw_path` fallback mirrors `awb/` (sound) and `usm/` (movie) but does **not** mirror `AssetBundle.path`'s `<parent>/<prefix>/assetbundle/<name>` convention for non-CDB `asset_bundles`. Any such fallback fails `download_cdn_assets()`'s exact relative-path check (`ValueError: ... is not found`). |
| **4A** | **P2** | `cdn_prefixes` trailing-slash matching in `filter_tree()` | **Confirmed** | `src/cdn_explorer_tree.py:1270-1274` *(prompt cited 1303)* (`CdnExplorerTree.filter_tree`), `config/aliases.json:183` (`subtitle.cdn_prefixes = ["storydata_movie_", "m/"]`) | `cdn_prefixes` checks `raw_lower.startswith(pfx) or pfx in raw_lower or pfx in manifest_lower` without anchoring slash-bearing prefixes. Consequently `"m/"` matches any path containing `m/` internally (e.g. `a/room/x`, `v/bgm/x`, `a/cm/x`), and rooted prefixes like `"a/room"` are not anchored to start-of-path. |
| **4B** | **P2** | `single_standard` Delta/CDB lock clearing | **Not Reproduced** *(minor legacy-badge & fallback polish)* | `src/gui.py:2379-2390` (`_handle_explorer_send_to_download`), `src/gui.py:9556-9626` (`_apply_exact_download_target`), `src/gui.py:2344-2356` (`_activate_cdb_panel_for_explorer`) | `_apply_exact_download_target()` **already** sets `self._active_capability_override = None` (`L9594`), calls `self._clear_preset_selection()` (`L9595`), switches to Download (`L9612`), and calls `self._sync_download_capability_ui()` (`L9614`). **Minor gaps:** (1) neither `_apply_exact_download_target()` nor `multi_standard` (`L2406`) resets `_set_legacy_delta_scope_badge("all")`; (2) `_activate_cdb_panel_for_explorer()` swallows `tk.TclError` without falling back to `capability_profile_for_kind(PresetCapabilityKind.CDB)`; (3) `test_explorer_tab.py:316` mocked `_apply_exact_download_target`, leaving the real lock-clearing path untested. |
| **5A** | — | `_run_in_background(..., show_log=...)` tab switch | **Not Reproduced** | `src/gui.py:2331`, `src/gui.py:8235-8249` (`_run_in_background`) | Default is already `show_log: bool = False`, and `_start_load_explorer_manifests()` does not pass `show_log=True`, so Explorer stays active while loading. Pass `show_log=False` explicitly and assert it in tests. |
| **5B** | **P2** | Selection preservation / reset on `TruthVersion` & Settings change | **Confirmed** | `src/ui/explorer_tab.py:202-220` (`ExplorerTabWidgets.set_tree`), `src/gui.py:6340-6392` (`_save_settings`, `_reset_settings_to_default`) | `set_tree()` lines `206-207` call `model.clear_selection()` on a brand-new `CdnExplorerTree` (dead no-op), while same-TruthVersion refreshes wipe valid checked selections. Additionally, changing `settings.version` or `output_dir` in Settings clears `_dm` and `_explorer_alias_catalog_cache` but leaves the stale-version Explorer tree and checked selections active and queueable. |
| **N1** | **P1** | Glossary prose over-matching explodes Explorer filter results | **New Finding** | `src/cdn_explorer_tree.py:1248-1284` (`CdnExplorerTree.filter_tree`), `src/glossary.py:263-272` (`search_glossary`) | **Live-reproduced:** `filter_tree()` passes every query to `search_glossary(cleaned)` (unrestricted substring across `code + meaning + scope + notes`) and expands single-letter CDN roots (`a/`, `v/`, `b/`, `s/`, `m/`). On `_sample_targets()`: `"unit"` hits `"Unity"` in `"a/"` meaning -> **10/13** files (every AssetBundle + CDB!); `"story"` -> **11/13** (all `a/` + `v/`); `"text"` -> **13/13 (100%)**; `"e"`/`"a"` -> **13/13 (all 27 glossary tokens × 50k leaves!)**; numeric `"2018"` hits `hatsune` notes. |
| **N2** | **P1** | User Cancel during manifest download shows spurious `"Explorer Load Failed"` error popup | **New Finding** | `src/gui.py:2320-2329` (`_start_load_explorer_manifests._error`), `src/downloader.py:20` (`DownloadCancelledError(RuntimeError)`) | `RobustDownloader.download()` raises `DownloadCancelledError` (subclass of `RuntimeError`, **not** `InterruptedError`) on user cancellation. `_error()` only checks `isinstance(exc, InterruptedError)`, so clicking Cancel during manifest download logs an error and opens `messagebox.showerror("Explorer Load Failed", ...)`. `_error()` also omits the `load_token` staleness guard. |

---

## 2. Guardrail (`G-01..G-12`) & Cross-Module Hygiene Audit

| Guardrail | Status | Notes on Wave 4C |
|---|---|---|
| **G-01 / G-02** | Pass | No changes to `preset_store.py`; `_activate_cdb_panel_for_explorer()` uses `resolve_preset_capability()` / `PresetCapabilityKind.CDB`. |
| **G-03** | Pass | Pure `grid()` / `grid_remove()` (`alias_banner_label`); AST test enforces zero `.pack()` calls in `src/ui/explorer_tab.py`. |
| **G-04** | Pass | Weighted grid + vertical/horizontal scrollbars; no hardcoded pixel click math on `#0` (DPI-safe at 125%/150%); `HoverTooltip` sets `_kyouka_tooltip_attached=True` so `_install_control_tooltips` does not duplicate bindings. |
| **G-05** | N/A | Applies to Metadata `Export... ▾` Menubutton. |
| **G-06** | Pass | `alias_banner_label` lives in Row 1 outside `Treeview` (Row 2). |
| **G-07** | Pass | `.cdb`/`.sig` strictly isolated in `build_explorer_handoff_plan()` and refused with `ValueError` in `explorer_target_to_metadata_match()` and `build_exact_target_filters()`. |
| **G-08** | Pass | Bottom bar uses weighted `grid` (`columnconfigure(0, weight=1)`), no `pack(side="right")` overflow chain. |
| **G-09** | Pass | `src/cdn_explorer_tree.py` has zero `tkinter`/`UnityPy` imports; all tests are headless and deterministic (no `mainloop`/`after` waits). Extracting click/double-click/key handlers into pure controller methods strengthens `G-09` coverage further. |
| **G-10** | Pass | `src/ui/explorer_tab.py` never imports `src/gui.py` (AST-verified). |
| **G-11** | N/A | Applies to preset lock timeout. |
| **G-12** | **Needs Fix (1B)** | Fixing `ExplorerTabWidgets.set_busy()` + `_set_busy()` resync restores strict disabled-vs-hidden widget state parity. |

---

## 3. Minimal Patch Plan (Single Polish Commit, Version Strictly `1.0.109`)

Touch **only 5 files** (3 source + 2 test files); do **not** bump `1.0.109` or modify `src/dataminer.py`, `src/manifests/`, or docs.

### File 1: `src/cdn_explorer_tree.py`
1. **`_derive_local_rel_path()` (`L231-271`)** — Add optional `is_cdb_or_sig: bool = False` parameter:
   - Import `_normalize_resolved_path` from `.path_safety` (pure stdlib `os`/`pathlib`, keeps zero-Tk/zero-UnityPy invariant).
   - Try lexical `Path(item_path).relative_to(Path(resolved_base))` first; on `(OSError, ValueError)`, retry with canonicalized paths: `_normalize_resolved_path(Path(item_path).expanduser().resolve()).relative_to(_normalize_resolved_path(Path(resolved_base).expanduser().resolve()))`. Also try `getattr(item, "_base_dir", None)` / `getattr(item, "base_dir", None)` if different from caller `base_dir`.
   - In the `raw_path` fallback (`L259-271`), mirror `AssetBundle.path` for non-CDB `root_key == "asset_bundles"`:
     - If `posix.parent.name.casefold() == "assetbundle"`, return `normalized_raw`.
     - Else split `prefix, sep, suffix = posix.name.partition("_")`; if `sep and suffix`, return `(posix.parent / prefix / "assetbundle" / posix.name).as_posix().lstrip("./")`.
   - Pass `is_cdb_or_sig=cdb_flag` from `ExplorerTarget.create()` (`L328`) and `ExplorerTarget.from_manifest_item()` (`L369`).
2. **`CdnExplorerTree` selection helpers (`~L1120`)** — Add two tiny pure methods for safe same-version refresh:
   - `get_checked_leaf_ids(self) -> frozenset[str]`
   - `restore_checked_leaf_ids(self, leaf_ids: Iterable[str]) -> int` (adds only IDs present as `node_kind == "file"` in `self._nodes`, so changed/removed targets across refreshes are never re-checked).
3. **`CdnExplorerTree.filter_tree()` (`L1248-1285`)**:
   - **Fix `N1` (glossary over-matching):** Replace raw `search_glossary(cleaned)` expansion with a focused helper `_match_explorer_glossary_terms(cleaned)`:
     - Skip pure numeric queries (`cleaned.isdigit()`) and queries `< 3` chars unless exact root token (`kw in {"a/", "v/", "b/", "s/", "m/"}`).
     - For root codes (`code.endswith("/")`), match **only** when `kw == code`.
     - For non-root codes (`len(code) >= 3`), match only when `kw == code`, `code.startswith(kw)`, or whole-word regex `rf"\b{re.escape(kw)}\b"` matches `term.meaning.casefold()` (never prose `term.scope` or `term.notes`).
     - Keep `"movie_subtitle"` -> `"storydata_movie_"` mapping.
   - **Fix `4A` (`cdn_prefixes` trailing-slash & rooted matching):**
     - In `for pfx in cdn_prefixes:`: if `"/" in pfx` (covers `"m/"`, `"a/"`, `"v/"`, `"b/"`, `"s/"`, `"a/room"`, `"a/mypage"`, etc.), require `raw_lower.startswith(pfx)`; otherwise check `pfx in raw_lower or pfx in manifest_lower`.

### File 2: `src/ui/explorer_tab.py`
1. **Busy state locking (`1B` / `G-12`):**
   - Add `_busy: bool = field(default=False, init=False)` and `_suppress_next_double_click: bool = field(default=False, init=False)` to `ExplorerTabWidgets`.
   - Add `set_busy(self, busy: bool) -> None`: sets `self._busy = bool(busy)`, disables/enables `btn_load_manifests` and `btn_refresh_manifests`, and delegates `btn_send_to_download` & `btn_clear_selection` to `self.update_selection_bar()`.
   - In `update_selection_bar()` (`L483-510`): force `btn_state = "disabled"` whenever `self._busy` is `True` (even if user toggles checkboxes in the readable Treeview during a background job), while still keeping `selection_summary_var` accurate. When `not self._busy`, enable iff `self.model is not None and summary.file_count > 0`.
   - In `send_selection()` (`L512-519`): return `ExplorerHandoffPlan(action="empty")` immediately if `self._busy` is `True`.
2. **TruthVersion / Settings lifecycle (`5B`):**
   - In `set_tree(self, model)` (`L202-220`): if `previous is not None` and `previous.truth_version is not None`:
     - When `model.truth_version == previous.truth_version` and `not model.get_checked_leaf_ids()`: restore `previous.get_checked_leaf_ids()` via `model.restore_checked_leaf_ids(...)` (only unchanged `target_id` leaves survive).
     - When `model.truth_version != previous.truth_version`: ensure `model.clear_selection()` (zero carryover across TruthVersions).
   - Add `reset_tree(self, notice: str = "TruthVersion changed — click Load Manifests") -> None`: clears `self.model`, `self.filter_result`, cancels pending debounced search, updates `truth_version_var`, clears tree widget, and calls `update_selection_bar()`.
3. **Predictable Treeview click / double-click / key controller (`2`):**
   - Extract three pure, headless-testable methods on `ExplorerTabWidgets`:
     - `handle_tree_click(self, *, region: str, iid: str, element: str = "") -> str | None`:
       - Reset `self._suppress_next_double_click = False`.
       - Return `None` for empty `iid` or expand indicators (`"indicator" in elem_l or "disclosure" in elem_l`).
       - For `PLACEHOLDER_PREFIX`: return `"break"`.
       - For `LOAD_MORE_PREFIX`: call `self.handle_item_activate(iid)`, set `self._suppress_next_double_click = True`, return `"break"`.
       - For `region == "tree"`: check `node = self.model.get_node(iid)` — **toggle ONLY when `node.node_kind == "file"`**! For folders (`root`/`group`/`subgroup`), return `None` (focus/select only — zero accidental bulk selection!).
       - For `region == "cell"` or other regions: return `None`.
     - `handle_tree_double_click(self, *, region: str, iid: str, element: str = "") -> str | None`:
       - If `self._suppress_next_double_click`: reset flag to `False` and return `"break"` (prevents `__more__:` replacement-row bleed-through).
       - Return `None` for empty `iid` or expand indicators (`"indicator" in elem_l or "disclosure" in elem_l`).
       - For `PLACEHOLDER_PREFIX`: return `"break"`.
       - For `LOAD_MORE_PREFIX`: call `self.handle_item_activate(iid)` and return `"break"`.
       - For `node.node_kind == "file"`: if `region == "tree"`, return `"break"` (Click 1 already toggled — prevents double-toggle undo!); if `region == "cell"`, call `self.handle_item_activate(iid)` and return `"break"` (toggles once cleanly).
       - For folders (`root`/`group`/`subgroup`): return `None` (lets native `ttk::treeview::DoubleClick` expand/collapse cleanly without toggling selection!).
     - `handle_tree_key(self, keysym: str, iid: str | None = None) -> str`:
       - `<space>`: toggles focused file **or** folder check state (or loads `__more__:`) via `handle_item_activate(iid)`; returns `"break"`.
       - `<Return>`: for `__more__:` or `file`, calls `handle_item_activate(iid)`; for folders, toggles `open` state (calling `on_tree_open(target_iid)` when opening) without bulk-selecting; returns `"break"`.
   - Bind `<Triple-Button-1>` to return `"break"` on file/sentinel rows so accidental triple-clicks never triple-toggle.
   - Add an optional `btn_toggle_check: Any = None` (or keep bottom bar minimal: add `"Toggle Check (Space)"` right next to `"Send Selection to Download"` in `bottom` with default `None` on `ExplorerTabWidgets` so existing headless constructors remain backward-compatible, disabled when `model is None` or `_busy` is `True`, calling `widgets.handle_item_activate()` on the focused folder/file so mouse-only users can intentionally bulk-check a folder with 1 click!). Update Treeview tooltip / toolbar tooltip text to clarify: single-click checks files, double-click expands folders, `Space` or `Toggle Check` bulk-checks a folder.

### File 3: `src/gui.py`
1. **Import `DownloadCancelledError` (`L73`):** `from .downloader import DownloadCancelledError, RobustDownloader`.
2. **`_start_load_explorer_manifests()` (`L2256-2332` — fixes `1A`, `5A`, `N2`):**
   - Guard **before** touching `_explorer_load_token`:
     ```python
     if getattr(self, "_busy", False):
         messagebox.showinfo(
             "Task in Progress",
             "Wait for the current task to finish or click Cancel.",
         )
         return
     load_token = int(getattr(self, "_explorer_load_token", 0)) + 1
     self._explorer_load_token = load_token
     ```
   - In `_error(exc)`:
     - Drop stale errors if `load_token != getattr(self, "_explorer_load_token", None)`.
     - Treat `isinstance(exc, (InterruptedError, DownloadCancelledError))` or `bool(getattr(self, "_cancel_event", None) and self._cancel_event.is_set())` as clean user cancellation (update `stage_var`, log `"warn"`, **no** `messagebox.showerror`).
   - Explicitly pass `show_log=False` to `self._run_in_background(_task, on_done=_done, on_error=_error, show_log=False)`.
3. **`_set_busy()` (`L8162-8234` — fixes `1B`):**
   - At the end of `_set_busy(busy)`: if `getattr(self, "_explorer_tab_widgets", None) is not None`, call `self._explorer_tab_widgets.set_busy(busy)` (mirrors the existing `preset_tree` post-restore sync at `L8226-8233`, keeping `btn_send_to_download` & `btn_clear_selection` locked during busy and accurately synced to live selection count on unlock).
4. **Handoff & CDB fallback polish (`4B`):**
   - In `_apply_exact_download_target()` (`L9594`) and `_handle_explorer_send_to_download()` `multi_standard` (`L2406`): also call `if hasattr(self, "_set_legacy_delta_scope_badge"): self._set_legacy_delta_scope_badge("all")`.
   - In `_activate_cdb_panel_for_explorer()` (`L2344-2356`): track `activated = False` so if `preset_tree.selection_set(...)` raises `tk.TclError`, it cleanly falls through to the `capability_profile_for_kind(PresetCapabilityKind.CDB)` override.
5. **Settings version / output-dir invalidation (`5B`):**
   - In `_save_settings()` (`L6340-6356`) and `_reset_settings_to_default()` (`L6376-6388`): capture `previous_version = self.settings.version` and `previous_output = self.settings.resolve_output_dir()` before replacing `self.settings`. If either changed and `self._explorer_tab_widgets is not None`, call `self._explorer_tab_widgets.reset_tree(...)` so stale-version Explorer selections cannot be queued into Download.

---

## 4. Targeted Regression Tests (Headless Windows + Ubuntu CI-Safe)

All tests are pure Python headless `unittest` cases (zero `mainloop`, zero `after` sleeps, zero live network calls, zero raw JP text).

### `tests/test_cdn_explorer_tree.py`
1. **`test_derive_local_rel_path_handles_windows_casing_unexpanded_base_and_assetbundle_fallback`** (`3B`):
   - Tests `ExplorerTarget.from_manifest_item()` with real `AssetBundle`, `SoundFile`, `MovieFile`, `CdbFile` when `base_dir` differs by unexpanded/relative/unresolved/simulated-mismatch path -> verifies `AssetBundle` always produces `a/<prefix>/assetbundle/<name>` (never raw `a/<name>`) and `CdbFile` stays `a/masterdata_master_0003.cdb`.
   - Tests `ExplorerTarget.create(root_key="asset_bundles", raw_path="a/unit_unit_103601.unity3d", ...)` produces `local_rel_path == "a/unit/assetbundle/unit_unit_103601.unity3d"`, and single-word `a/simple.unity3d` stays `a/simple.unity3d`.
   - **End-to-end `download_cdn_assets()` path-validation test:** feeds `explorer_target_to_metadata_match()` outputs from real `Manifest`, `SoundManifest`, and `MovieManifest` items into `Dataminer.download_cdn_assets()`'s manifest matching contract (mocking actual HTTP download) and verifies zero `ValueError: not found`.
2. **`test_filter_tree_anchors_slash_cdn_prefixes_and_avoids_glossary_prose_overmatch`** (`4A`, `N1`):
   - Verifies `"subtitle"` (`cdn_prefixes=("storydata_movie_", "m/")`) matches `m/movie_*.usm` and `a/storydata_movie_*.unity3d` and does **NOT** match `a/room/item.unity3d`, `v/bgm/track.awb`, or `a/cm/test.unity3d`.
   - Verifies `"unit"` matches only unit entries (not `masterdata_master_0003.cdb`, `room`, or `comic`).
   - Verifies `"story"` does **not** expand `"a/"` or `"v/"` roots; `"text"` and `"e"` and `"2018"` do **not** match unrelated CDN roots.
   - Verifies regex metacharacters (`"[unit("`, `".*?"`, `"a\\b"`) never raise `re.error` and return cleanly.
3. **`test_restore_checked_leaf_ids_preserves_valid_leaves_only`** (`5B`):
   - Verifies `restore_checked_leaf_ids()` restores unchanged file leaves and ignores removed/rehashed IDs and non-file node IDs.

### `tests/test_explorer_tab.py`
1. **`test_start_load_explorer_manifests_does_not_poison_token_when_busy_and_keeps_explorer_tab`** (`1A`, `5A`, `N2`):
   - Sets `app._busy = True`, `app._explorer_load_token = 1`, invokes `_start_load_explorer_manifests()`: asserts token remains `1` (NOT `2`), `_run_in_background` is NOT called, and in-flight `_done((1, built_tree))` still installs the tree!
   - When `app._busy = False`: asserts `_run_in_background` is called with `show_log=False`.
   - Invokes captured `on_error(DownloadCancelledError("cancelled"))`: asserts `messagebox.showerror` is **NOT** called and `stage_var` reports cancellation cleanly.
   - Invokes captured `on_error(RuntimeError("boom"))` after token advances: asserts stale error is ignored.
2. **`test_busy_lock_prevents_checkbox_re_enabling_and_resyncs_selection_buttons_on_unlock`** (`1B` / `G-12`):
   - Starts with 0 selected files -> calls `widgets.set_busy(True)` -> simulates toggling a checkbox while busy -> asserts `btn_send_to_download.state == "disabled"` and `btn_clear_selection.state == "disabled"` during busy -> calls `widgets.set_busy(False)` -> asserts both buttons become `"normal"` (reflecting the 1 selected file).
   - Reverse case: starts with 1 selected file -> `set_busy(True)` -> unchecks file while busy -> `set_busy(False)` -> asserts `btn_send_to_download.state == "disabled"` and `btn_clear_selection.state == "disabled"` (never re-enabled with 0 files).
   - Calls `KyoukaAssetExplorerApp._set_busy(app, True/False)` with `_explorer_tab_widgets` attached -> verifies `set_busy()` is invoked on both transitions.
3. **`test_tree_click_double_click_and_keys_prevent_double_toggle_and_accidental_folder_bulk_select`** (`2`):
   - Exercises `widgets.handle_tree_click()`, `handle_tree_double_click()`, and `handle_tree_key()` directly:
     - Click 1 + Double-click on a **file** in `region="tree"`: checked **once** (`[x]`, NOT toggled back to `[ ]`).
     - Click 1 + Double-click on a **file** in `region="cell"`: Click 1 is no-op; Double-click checks **once** (`[x]`).
     - Click 1 + Double-click on a **folder** in `region="tree"` or `"cell"`: returns `None` (lets Tk expand), **0 files selected** (no accidental bulk select!).
     - Indicator (`"Treeitem.indicator"` / `"disclosure"`) click & double-click: returns `None`, **0 files selected**.
     - `__more__:` Click 1 followed immediately by `<Double-Button-1>` on the newly inserted file row: loads next page without toggling the replacement file row (`_suppress_next_double_click`).
     - `<space>` on a folder toggles all descendants; `<Return>` on a folder expands/collapses without bulk-selecting; `<Return>` on a file toggles the file; `<Return>` on `__more__:` loads the next page.
4. **`test_single_standard_handoff_clears_real_delta_and_cdb_locks_and_legacy_badge`** (`4B`):
   - Calls the **real** `KyoukaAssetExplorerApp._handle_explorer_send_to_download` -> real `_apply_exact_download_target` (unmocked!) starting from an active `PresetCapabilityKind.DELTA` / `CDB` override + selected preset row + active legacy Delta scope badge -> asserts `_active_capability_override is None`, `preset_tree` selection cleared, `_set_legacy_delta_scope_badge("all")` called, `_sync_download_capability_ui()` called, exact filters populated, and `_activate_cdb_panel_for_explorer()` falls back to `PresetCapabilityKind.CDB` when `preset_tree.selection_set` raises `tk.TclError`.
   - Updates `test_explorer_tab.py:375` expected `AssetBundle` queued path to `"a/unit/assetbundle/unit_unit_103601.unity3d"`.
5. **`test_set_tree_preserves_selection_on_same_truth_version_and_clears_on_version_change`** (`5B`):
   - Checks a leaf on `truth_version=10071800` -> `set_tree(new_model_same_tv)` -> leaf stays checked.
   - `set_tree(new_model_10071900)` -> selection is cleared cleanly.
   - `widgets.reset_tree()` (triggered by Settings version/output_dir change) -> clears model, tree, and disables `btn_send_to_download`.
