# PR #164 Final Polish Report — Wave 5C (`1.0.112`) Windows-Explorer-Style 2-Pane Explorer

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`
- **Pull Request:** `#164` (Closes `#161`)
- **Branch:** `feat/wave5c-two-pane-explorer-1.0.112`
- **Final Polish Commit SHA:** `b9a7da0be0eafbfc8982c8f40fdc93394ee69d78` (`fix(explorer): apply Wave 5C PR #164 tempering polish (1.0.112)`)
- **Prior Base Commit on Branch:** `dbc0e414b11d26282107665dd8936b5de0171e0c`
- **Version:** Strictly preserved at `1.0.112` (`main`, docs, `explorer_icons.py`, and `.github/workflows/` untouched)
- **Working Tree (`git status --short`):** Clean (empty)

---

## Changed Files (4 total, `+1,087 / -164`)

1. **`src/cdn_explorer_tree.py`** (`+64 / -27`)
   - Sorted every container's `_leaf_ids_by_node[cid]` tuple once at build time by `(raw_path.casefold(), manifest_name.casefold(), pool_token)` while preserving `node.child_ids` and `folder_children()` untouched, and derived `_leaf_order` from `_leaf_ids_by_node[ROOT_ALL_ID]`.
   - Updated `_ordered_folder_leaf_ids()` so unscoped lookups read `_leaf_ids_by_node.get(folder_id, ())` directly without invoking `_active_descendant_leaves()`, unscoped `sort_key="path", sort_desc=False` remains O(1) zero-copy, and `sort_key="path", sort_desc=True` performs a single stable sort preserving ascending `(manifest_name.casefold(), pool_token)` tiebreakers.
   - Evicted scoped `_page_order_cache` entries (`v[0] is not None`) on every `filter_tree()` call and cleared `_scratch_scope_key`, `_scratch_scope_total`, and `_scratch_scope_checked` on empty queries.
   - Compacted `matched_cnt` via `_compact_count_text(matched_cnt)` in `format_folder_compact_count()` when `matched_cnt >= 10_000`.

2. **`src/ui/explorer_tab.py`** (`+322 / -79`)
   - Implemented Policy B filtered navigation with a dedicated `_filter_back_stack` (preserving unfiltered `back_stack` untouched), shared `_is_navigable_in_scope()` and `_is_valid_back_candidate()` predicates, pure no-op handling when clicking an already-effective folder while filtered (`CDN` breadcrumb preserves Clear Filter), query-edit scope reset, `Clear Filter` history handoff, `set_tree()` `same_tv` / `!same_tv` hygiene (including same-TV 0-match normalization), and `page_offset = 0` reset on `toggle_raw_path()` resort.
   - Fixed Left `#1` (`Sel`) focus via guarded `focus(iid)` + `focus_set()` without `selection_set()`, added `handle_folder_double_click()` + `<Double-Button-1>` / `<Triple-Button-1>` guards on `folder_tree`, replaced `_programmatic_left_iid` with `_programmatic_left_iids: set[str]` (`selection() != (fid,)` guard), removed dead `_suppress_next_double_click`, and detached `_search_trace_id` idempotently in `dispose()`.
   - Fixed first-click flip on `#0` in `sort_by_column()` when `sort_key in ("path", "name")`.
   - Hardened `980x680` & `150%` DPI layout: `BREADCRUMB_MAX_LABEL_CHARS = 15` with exported `truncate_breadcrumb_label()`, `DEFAULT_LEFT_PANE_MIN_PX = 216`, rebalanced Left (`#0` 96 / `check` 34 / `count` 60) and Right (`#0` 110 / `size` 56 / `type` 54 / `manifest` 70 / `folder` 70) column widths, `width=1, anchor="w"` + explicit full-text tooltips on `truth_version_label`, `right_header_label` (count-first format), `page_status_label`, and `selection_summary_label`, compact pager buttons (`|<`, `< Prev`, `Next >`, `>|`), scoped `ExplorerBreadcrumb.Toolbutton` (using `Card.TFrame` background + `style.map`) & `ExplorerPager.TButton` styles, and `winfo_ismapped()` + min-width lock guard in `place_initial_sash()`.

3. **`tests/test_cdn_explorer_tree.py`** (`+224 / -37`)
   - Added 100%-step (1,200-op) brute-force O(N) invariant checks with interleaved scratch scope, independent expected-order assertions across all 6 sort keys asc/desc & shuffled/reversed inputs, and `filter_tree()` scoped LRU / scratch eviction + `15k/15k` compact-count tests.

4. **`tests/test_explorer_tab.py`** (`+477 / -21`)
   - Added filtered navigation matrix (Traces A/B/C, `go_up()`, query edit, `set_tree()` hygiene, already-active `CDN` breadcrumb no-op), `#0` first-click flip & `truncate_breadcrumb_label(0..18)`, outer-perimeter icon silhouette pixel assertions, mapped real-Tk `#1` focus / `Space` / rapid double-triple-click / multi-highlight `<<TreeviewSelect>>` flush / idempotent `dispose()` tests, fresh-root `980x680` & `tk scaling 2.0` (`150%` DPI) geometry assertions, and heading-region tooltip checks with non-`None` events.

---

## Validation Results (Exact Head `b9a7da0b`)

- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`: **PASS**
- `python -c "import src, src.gui; assert src.__version__ == '1.0.112'"`: **PASS** (`1.0.112`)
- **Focused Suite (6 modules):** **138 / 138 PASS** (`OK` in `11.876s`)
- **Full Local Discovery (`python -m unittest discover -s tests -q`):** **810 run — 804 passed, 5 skipped**, 1 pre-existing unrelated local external-fixture SHA-256 mismatch (`tests/test_story_sample_acceptance.py`, `0000011.unity3d`, skipped on CI).
- **GitHub Actions CI (`quality.yml`, Run `48224049435`):** `Validate (ubuntu-latest)` **PASS**; `Validate (windows-latest)` verified prior to merge.
