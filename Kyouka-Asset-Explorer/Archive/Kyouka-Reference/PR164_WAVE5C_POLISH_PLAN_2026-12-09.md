# PR #164 Wave 5C (`1.0.112`) Tempering Polish Plan (2026-12-09)

> **Preflight note:** The local workspace working tree is currently checked out on `main` (`93cce21a`), while `feat/wave5c-two-pane-explorer-1.0.112` is present locally at exact HEAD `dbc0e414b11d26282107665dd8936b5de0171e0c` (`__version__ = "1.0.112"`). All findings below were verified directly against `dbc0e414` without modifying any repository files (`gh` CLI is unauthenticated locally, so remote PR #164 CI checks could not be queried). Before applying the patch, the working tree will be switched to `feat/wave5c-two-pane-explorer-1.0.112`.

---

## 1. Verification Table (against `dbc0e414`)

| # | Review Finding | Status | Exact File, Lines & Symbols (`dbc0e414`) | Verification Notes |
|---|---|---|---|---|
| 1a | **Trace A:** Unfiltered in `grp:asset_bundles:unit` -> `apply_filter("kyouka")` -> narrow to `grp:sound:voice` -> `< Back` jumps sideways to `AssetBundles > Unit` instead of `CDN > Search Results` | **Confirmed** | `src/ui/explorer_tab.py:807-819` (`navigate_to`), `1033-1039` (`apply_filter`) | `apply_filter()` leaves `current_folder_id = "grp:asset_bundles:unit"` while `_search_scope_folder_id = "root:all"`. `navigate_to()` then pushes `self.current_folder_id` instead of visible `eff_folder` (`root:all`). |
| 1b | **Trace B:** Unfiltered in `grp:sound:voice` -> `apply_filter("kyouka")` -> click `grp:sound:voice` -> `btn_back` stays disabled / fails to return to `CDN > Search Results` | **Confirmed** | `src/ui/explorer_tab.py:813-815` (`navigate_to`) | `if push_history and self.current_folder_id != folder_id:` evaluates `False` because `current_folder_id` is already `"grp:sound:voice"`, so `eff_folder` (`root:all`) is never pushed. |
| 1c | **Trace C:** 0-match folders in unfiltered `back_stack` enable `btn_back` for dead clicks; `go_back()` pops & discards history and diverges `current_folder_id` / `_search_scope_folder_id` from `eff_folder` | **Confirmed** | `src/ui/explorer_tab.py:332-345` (`resolve_item_scope`), `705-711` (`_update_address_bar`), `848-861` (`go_back`) | `_update_address_bar()` checks only `is_folder(fid) and fid != eff_folder`. `go_back()` pops unconditionally and calls `navigate_to()` on a 0-match folder, which `resolve_item_scope()` silently falls back to `root:all`, causing a dead click, lost history, and `_navigated_during_filter = True`. |
| 1d | **`set_tree()` lifecycle hygiene:** stale `filter_result` on `same_tv=False`; un-reset `page_offset` on ancestor fallback when `same_tv=True` | **Confirmed** | `src/ui/explorer_tab.py:932-965` (`set_tree`), `1020` (`apply_filter`) | On `same_tv=False`, `self.filter_result` is not cleared before `apply_filter()`, leaving `was_filtered = True` from the old TruthVersion. On `same_tv=True`, ancestor fallback via `nearest_existing_folder()` retains the previous folder's `page_offset`. |
| 2a | **Left `#1` (`Sel`) focus alignment:** clicking `#1` returns `"break"` without focusing `folder_tree` or the clicked `iid` | **Confirmed** | `src/ui/explorer_tab.py:1244-1268` (`handle_folder_click`) | Returning `"break"` skips Tk's default `<Button-1>` binding, so keyboard focus stays in `search_entry` (or Right `tree`) and `folder_tree.focus()` stays on `root:all`; subsequent `Space` or `Toggle Check` targets the wrong widget/folder. |
| 2b | **Left `#1` (`Sel`) rapid double/triple-click leaks into Tk expand/collapse** | **Confirmed** | `src/ui/explorer_tab.py:1962-1969` (`build_explorer_tab`) | `folder_tree` has no `<Double-Button-1>` or `<Triple-Button-1>` binding, so rapid clicks on `#1` invoke Tk's default Treeview toggle-open handler. |
| 2c | **Dead `_suppress_next_double_click`, unremoved `search_var` trace in `dispose()`, undocumented `_programmatic_left_iid` coalescing** | **Confirmed** | `src/ui/explorer_tab.py:248`, `477-495`, `1270-1290`, `1325`, `1348-1350`, `1583-1589`, `1943` | `_suppress_next_double_click` is never set `True`. `search_var.trace_add()` ID is discarded and never removed in `dispose()`. `_programmatic_left_iid` lacks an inline Tk async-coalescing comment and real-Tk flush test. |
| 3a | **Breadcrumb & `right_header_label` overflow on `980x680` / 150% DPI** | **Confirmed** | `src/ui/explorer_tab.py:600-618` (`_update_right_header`), `719-755` (`_update_address_bar`), `1707-1727`, `1773-1778` | Deep 4-level labels (e.g., `Story & Bond CG Illustrations (still)`) + `Search Results` render untruncated; `right_header_label` has no truncation and no `width=1`, inflating `right_pane` requested width. |
| 3b | **Left-pane `folder_tree` columns clip on startup at 100%/125%/150% DPI** | **Confirmed** | `src/ui/explorer_tab.py:42` (`DEFAULT_LEFT_PANE_MIN_PX`), `1756-1758` (`build_explorer_tab`) | Base widths `170 + 36 + 72 = 278px` (+ ~19px scrollbar/border = `297px`) exceed both `DEFAULT_LEFT_PANE_MIN_PX = 180` and the `980px` initial sash (`269px`). |
| 3c | **Pager strip overflows `right_min_px` at narrow / 150% DPI** | **Confirmed** | `src/ui/explorer_tab.py:1813-1837` (`build_explorer_tab`) | Four `width=8` buttons (`|< First`, `< Prev`, `Next >`, `Last >|`) + unconstrained `page_status_label` exceed `right_min_px` (`320px` at 100%, `480px` at 150%). |
| 3d | **Unscoped breadcrumb `Toolbutton` style & missing `winfo_ismapped()` guard in `place_initial_sash()`** | **Confirmed** | `src/ui/explorer_tab.py:1529-1558` (`place_initial_sash`), `1710` (`build_explorer_tab`) | Bare `style="Toolbutton"` may clash with `Card.TFrame` surface; `place_initial_sash()` can lock `_sash_placed = True` on an unmapped tab when `width_override is None`. |
| 4a | **`_ordered_folder_leaf_ids()` `sort_key="path"` is group-concatenated across multi-group folders and reverses tiebreakers on `sort_desc=True`** | **Confirmed (Nuance)** | `src/cdn_explorer_tree.py:1761-1786` (`_ordered_folder_leaf_ids`) | Across `root:all`, `root:asset_bundles`, and `root:sound`, `_leaf_ids_by_node` follows group order (`storydata` before `bg`, `v/` before `b/` and `m/`), and `reversed(leaves)` reverses `(manifest_name, pool_token)` tiebreakers. **Nuance:** Single-leaf-container folders (and single-group roots) are already lexicographically sorted in `_leaf_ids_by_node`, so precomputing `_folder_path_presorted` keeps O(1) zero-cost fast-path for all single-group folders while true-sorting multi-group folders with LRU caching. |
| 4b | **First click on `#0` (`Name / Path`) in default friendly mode is a visual no-op** | **Confirmed** | `src/ui/explorer_tab.py:227-229`, `524`, `896-916` (`sort_by_column`) | Startup has `sort_key="path", sort_desc=False` (heading `Name / Path ^`) with `raw_path_var=False`. First click maps `#0` -> `"name"`, sees `"path" != "name"`, and leaves `sort_desc=False`. |
| 4c | **`filter_tree("")` leaves `_scratch_scope_*` and scoped `_page_order_cache` entries pinned** | **Confirmed** | `src/cdn_explorer_tree.py:1971-1975` (`filter_tree`) | Only `_active_scope_*` is cleared on empty query; `_scratch_scope_*` and scoped LRU entries (`v[0] is not None`) remain retained. |
| 5 | **Regression test gaps (property sampling, full sort matrix, filtered Back, cache eviction, real-Tk `#1` focus/double-click/flush, `980x680` & `tk scaling 2.0` geometry, heading tooltips, outer-perimeter icon border)** | **Confirmed (Nuance)** | `tests/test_cdn_explorer_tree.py:852-864`, `1017`; `tests/test_explorer_tab.py:1273-1276`, `1278-1373`, `1440-1459` | **Nuance on icons:** Empirical rasterizer verification confirms all 6 icons in `src/ui/explorer_icons.py` already have 0 bad outer-perimeter pixels at 16/20/24px, so `src/ui/explorer_icons.py` needs **zero** production edits — only the test assertion in `tests/test_explorer_tab.py` needs upgrading. |

---

## 2. Minimal Patch Plan (One Polish Commit, Version Strictly `1.0.112`)

Zero changes to `src/__init__.py`, `README.md`, `LEDGER.md`, `src/ui/explorer_icons.py`, `.github/workflows/`, or `main`. Only 4 files are touched:

### A. `src/cdn_explorer_tree.py`
1. **Precompute O(1) path-presorted flags in `CdnExplorerTree.__init__`:**
   - Compute `self._folder_path_presorted: dict[str, bool]` over `self._container_ids` in O(containers): a folder is presorted iff its descendant leaves come from at most one leaf-bearing container (true for every leaf group/subgroup and any single-group root).
2. **True lexicographical `sort_key="path"` + ascending tiebreakers in `_ordered_folder_leaf_ids()`:**
   - Keep zero-cost O(1) fast path when `visible_leaf_ids is None and sort_key == "path" and not sort_desc and self._folder_path_presorted.get(folder_id, False)`.
   - For `sort_key == "path"`:
     - Ascending (`not sort_desc`): if `self._folder_path_presorted.get(folder_id, False)`, `ordered = leaves` (filtered subset preserves order); otherwise sort by `(raw_path.casefold(), manifest_name.casefold(), pool_token)`.
     - Descending (`sort_desc=True`): two-pass stable sort preserving ascending `(manifest_name.casefold(), pool_token)` tiebreakers (skipping pass 1 when `_folder_path_presorted` is True since ties are already ascending, then `sort(key=raw_path.casefold(), reverse=True)`).
   - Store in existing 4-entry LRU `_page_order_cache`.
3. **Full cache cleanup in `filter_tree("")`:**
   - Clear `_scratch_scope_key = None`, `_scratch_scope_total.clear()`, `_scratch_scope_checked.clear()`.
   - Evict all filter-scoped entries (`[k for k, v in self._page_order_cache.items() if v[0] is not None]`) from `_page_order_cache` while keeping unscoped entries intact.

### B. `src/ui/explorer_tab.py`
1. **Constants & pure breadcrumb truncation helper:**
   - Add `BREADCRUMB_MAX_LABEL_CHARS = 18`, `RIGHT_HEADER_FOLDER_MAX_CHARS = 28`, `RIGHT_HEADER_QUERY_MAX_CHARS = 24`.
   - Bump `DEFAULT_LEFT_PANE_MIN_PX = 200` (keeping `DEFAULT_RIGHT_PANE_MIN_PX = 320`, `DEFAULT_SASH_WIDTH_PX = 6`; total scaled minimum at 150% DPI = `300 + 480 + 9 = 789px <= 960px`).
   - Add pure exported `truncate_breadcrumb_label(text: str, max_chars: int = BREADCRUMB_MAX_LABEL_CHARS) -> str` returning `text` if `len <= max_chars`, else `f"{text[:max_chars - 3].rstrip()}..."` (handling `max_chars <= 3` safely). Export in `__all__`.
2. **Filtered navigation & `go_back()` state machine:**
   - Add shared predicate `_is_navigable_in_scope(folder_id: str) -> bool`:
     - `False` if `model is None` or `not model.is_folder(folder_id)`.
     - `True` if unfiltered or `folder_id == ROOT_ALL_ID`.
     - Otherwise `filter_result.filtered_counts.get(folder_id, (0, 0))[0] > 0`.
   - Add shared `_is_valid_back_candidate(folder_id: str, eff_folder: str) -> bool` (`folder_id != eff_folder and self._is_navigable_in_scope(folder_id)`).
   - Update `navigate_to(folder_id, push_history=True)`:
     - Guard entry with `if not self._is_navigable_in_scope(folder_id): return False`.
     - Resolve `eff_folder, _vis, _mode = self.resolve_item_scope()` up front.
     - In filtered mode: return `False` only if `folder_id == eff_folder == self.current_folder_id == self._search_scope_folder_id`; push `eff_folder` (NOT `self.current_folder_id`) whenever `push_history and eff_folder != folder_id`.
   - Update `_update_address_bar()`:
     - Compute `has_valid_back = any(self._is_valid_back_candidate(fid, eff_folder) for fid in self.back_stack)`.
     - Keep full labels in `_breadcrumb_slot_labels[idx]` (tooltips) and `breadcrumb_var`, while passing `truncate_breadcrumb_label(lbl)` to `btn.configure(text=...)`.
   - Update `go_back()`:
     - Peek first with `any(self._is_valid_back_candidate(fid, eff_folder) for fid in self.back_stack)`; if `False`, refresh address bar and return `False` without popping/discarding `back_stack`.
     - Otherwise pop until the first `_is_valid_back_candidate(cand, eff_folder)` is found and call `self.navigate_to(cand, push_history=False)`.
3. **`set_tree()` lifecycle hygiene:**
   - On `same_tv=False`: set `self.filter_result = None` before `self.apply_filter(...)`.
   - On `same_tv=True`: track previous `current_folder_id` and `_search_scope_folder_id`; if either falls back to an ancestor via `nearest_existing_folder()`, reset `self.page_offset = 0`.
4. **Left-pane `#1` (`Sel`) focus, double/triple-click guard, & dead-code/lifecycle cleanup:**
   - In `handle_folder_click(column="#1")`: safely call `self.folder_tree.focus(iid)` and `self.folder_tree.focus_set()` (without `selection_set()`) before toggling and returning `"break"`.
   - Add `handle_folder_double_click(*, region: str, column: str, iid: str, element: str = "") -> str | None` returning `"break"` for `column == "#1"` on non-heading, non-indicator folder rows; bind `<Double-Button-1>` and `<Triple-Button-1>` on `folder_tree`.
   - Remove dead `_suppress_next_double_click` field and branches in `handle_tree_click()` / `handle_tree_double_click()`.
   - Add `_search_trace_id: str | None = None`, capture `search_var.trace_add(...)`, and call `search_var.trace_remove("write", self._search_trace_id)` in `dispose()`.
   - Document Tk's asynchronous `<<TreeviewSelect>>` queuing/coalescing contract on `_highlight_left_folder()` and `on_folder_select()`.
5. **`#0` first-click flip in `sort_by_column()`:**
   - For `col_id == "#0"`: if `self.sort_key in ("path", "name")`, flip `self.sort_desc = not self.sort_desc` and set `self.sort_key = mapped` (`"path"` if raw else `"name"`); otherwise set `self.sort_key = mapped` and `self.sort_desc = False`.
6. **Narrow `980x680` & `150%` DPI geometry fixes:**
   - Configure scoped `ExplorerBreadcrumb.Toolbutton` (`background=surface_color, padding=(4, 2)`) and `ExplorerPager.TButton` (`padding=(3, 2)`).
   - Compact `_update_right_header()` via `truncate_breadcrumb_label` on long `folder_lbl`/`query` and create `right_header_label` with `width=1, anchor="w"`.
   - Rebalance `folder_tree` base columns: `#0` `width=96, minwidth=80` (`stretch=True`), `check` `width=30, minwidth=28`, `count` `width=52, minwidth=46` (base sum `178px`, fitting inside `200px` base / `250px` at 125% / `300px` at 150% including scaled scrollbar + 2px border).
   - Compact `pager_frame` buttons: `|<` (`width=3`), `< Prev` (`width=6`), `Next >` (`width=6`), `>|` (`width=3`), style `ExplorerPager.TButton`, tighter `padx`, and `page_status_label(..., width=1, anchor="center")` (keeping `page_status_var` string format unchanged).
   - Add `winfo_ismapped()` guard in `place_initial_sash()` when `width_override is None`.

---

## 3. Regression Test Plan

### A. `tests/test_cdn_explorer_tree.py`
1. **Upgrade `test_incremental_counts_property_invariant_seeded`:**
   - Assert full invariants on **100% of steps** (every step, not `% 15`; keep runtime fast with e.g. 1,000-1,500 steps or full 3,000 if `<1.5s`) AND interleave an arbitrary external scratch `frozenset` query/toggle alongside the active filter scope, verifying both active and scratch scope counts match brute force.
2. **Upgrade `test_get_item_page_sorting_cache_identity_and_invalidation`:**
   - Verify **all 6 sort keys** (`path`, `name`, `size`, `type`, `manifest`, `folder`) for **both `asc` and `desc`** across multi-group folders (`root:all`, `root:asset_bundles`, `root:sound`).
   - Include duplicate `raw_path` / same-size / same-type entries across multiple manifests and pool tokens, asserting deterministic **ascending** `(manifest_name.casefold(), pool_token)` tiebreakers on both `sort_desc=False` and `sort_desc=True`.
3. **Add `test_clear_filter_evicts_scratch_scope_and_scoped_page_cache`:**
   - Prime active scope, scratch scope, unscoped `_page_order_cache` entry, and scoped `_page_order_cache` entry, then call `filter_tree("")`; assert `_active_scope_*` and `_scratch_scope_*` are cleared, scoped LRU entries (`v[0] is not None`) are evicted, and unscoped LRU entries remain cached.

### B. `tests/test_explorer_tab.py`
1. **Add `test_filtered_navigation_go_back_traces_and_set_tree_hygiene` (headless):**
   - **Trace A:** unfiltered `grp:asset_bundles:unit` -> `apply_filter("kyouka")` -> narrow to `grp:sound:voice` -> `btn_back == "normal"`, `go_back()` returns to `ROOT_ALL_ID` (`"CDN > Search Results"`, `"global"`).
   - **Trace B:** unfiltered `grp:sound:voice` (with empty / 0-match history) -> `apply_filter("kyouka")` -> click `grp:sound:voice` -> `btn_back == "normal"`, `go_back()` returns to `ROOT_ALL_ID` (`"CDN > Search Results"`).
   - **Trace C:** unfiltered history containing only 0-match folders -> `apply_filter("movie_999")` -> `btn_back == "disabled"`, `go_back()` returns `False`, `back_stack` is preserved intact (no silent discard), `current_folder_id` / `_search_scope_folder_id` do not diverge, and `clear_search()` restores both pre-filter folder and history.
   - **`set_tree()` hygiene:** `same_tv=False` clears stale `filter_result` cleanly; `same_tv=True` ancestor fallback resets `page_offset = 0`.
2. **Add `test_primary_column_first_click_flips_and_breadcrumb_truncation` (headless):**
   - Verify first `sort_by_column("#0")` in default friendly mode flips immediately to `sort_key="name", sort_desc=True` (`"Name / Path v"`), second click flips to `sort_desc=False` (`"Name / Path ^"`), and switching from `"size"` to `"#0"` starts ascending.
   - Verify `truncate_breadcrumb_label()` edge cases, truncated visible button text vs full tooltip text in `_breadcrumb_slot_labels` and full `breadcrumb_var`, and `handle_folder_double_click(column="#1") == "break"` vs `#0` returning `None`.
3. **Upgrade `test_pure_geometry_helpers_and_icon_specs_wcag_contrast`:**
   - Add strict **outer-perimeter pixel assertion** for all 6 icons at 16/20/24px (every opaque pixel adjacent to a transparent or out-of-bounds 4-neighbor must equal `ICON_BORDER_COLORS[key]`).
   - Add `compute_initial_sash` checks for `DEFAULT_LEFT_PANE_MIN_PX = 200`.
4. **Upgrade `test_real_tk_two_pane_icons_dpi_smoke` (real Tk):**
   - Test Left `#1` (`Sel`) click while focus is in `search_entry`: assert `folder_tree.focus() == clicked_iid`, keyboard focus moves to `folder_tree`, `current_folder_id` does not change, subsequent `Space` and `Toggle Check` act on `clicked_iid`, and rapid `<Double-Button-1>` / `<Triple-Button-1>` on `#1` do not flip the folder's `open` state.
   - Test `apply_filter()` + `root.update()` event flush: assert queued `<<TreeviewSelect>>` echo does not push history or flip `_navigated_during_filter`.
   - Test `dispose()` removes `search_var` write trace cleanly (`search_var.trace_info() == []`).
   - Test `place_initial_sash()` without `width_override` returns `None` while unmapped.
5. **Add `test_real_tk_narrow_980x680_and_150_dpi_geometry` (real Tk):**
   - Construct tab at both default scaling and `tk scaling 2.0` (`150%` DPI) with a deep 4-level path + active search + multi-page folder (`600` items):
     - Assert `address_bar.winfo_reqwidth() <= 960` (fits inside `980x680`).
     - Assert `sum(folder_tree.column(c, "width") for c in ("#0", "check", "count")) + vscroll_reqwidth <= widgets.left_min_px`.
     - Assert `widgets.left_min_px + widgets.right_min_px + widgets.sash_width_px <= 960`.
     - Assert `widgets.pager_frame.winfo_reqwidth() <= widgets.right_min_px`.
     - Assert `ExplorerBreadcrumb.Toolbutton` style background matches `surface_color`.
6. **Upgrade `test_wave5a_5c_explorer_tooltips_and_1px_contrast_borders` (real Tk):**
   - Invoke both `_folder_tree_tooltip` and `_right_tree_tooltip` callbacks with synthetic non-`None` events positioned over the heading region (`identify_region == "heading"`) for `#0/#1/#2` (Left) and `#0..#4` (Right), verifying each returns its dedicated heading tooltip without crashing.
