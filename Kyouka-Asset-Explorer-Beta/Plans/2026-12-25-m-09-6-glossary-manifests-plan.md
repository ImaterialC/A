# Kyouka M-09.6 — Detailed Implementation Plan: Glossary Tab & Manifests Tab / Inspection Window Extraction

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: Drafted for direct execution — Smart Agent is explicitly invited to develop, improvise, refine, push back, or critique any boundary, API shape, or risk below against live `src/gui.py` and `tests/`.
Target Version: `1.0.138` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

## 1. Baseline & Authoritative References

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `6b049468d52bd33d3b23d9e840a249a1c0938941` (`v1.0.137`, 0 open PRs).
- **Consolidated M-09 Plan:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-m-09-consolidated-completion-plan.md` (`440c522c`).
- **M-09 Blueprint & Agreed Exit Gate:** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`, consolidating blueprint PRs 7–9).
- **Proven Controller Template (`GO`):** `ImaterialC/A` `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-21-m-09-checkpoint-review.md` (`820c2afd`) and merged extractions:
  - `src/ui/local_converter_tab.py` (PR #180, `M-09.2`)
  - `src/ui/spine_tab.py` & `src/ui/failed_tab.py` (PR #184, `M-09.4`)
  - `src/ui/log_tab.py` (PR #186, `M-09.5`)
  - `src/ui/glossary_aliases_panel.py` (PR #165, `1.0.113`)

## 2. Objective & Scope Boundary

Extract two mid-tier UI surfaces out of `src/gui.py` into flat, callback-driven `src/ui/` modules while preserving 100% of existing runtime behavior, UX-04 TruthVersion provenance guarantees, and G-09 import isolation:

1. **Glossary Tab** (`_build_tab_glossary`, decoder UI, Developer Codenames filter/table, and nested Search Aliases sub-tab wiring) -> `src/ui/glossary_tab.py`.
2. **Manifests Tab & Manifest Inspection Window** (`_build_tab_manifests`, manifest table filtering/row-index identity, and the paginated `Manifest Contents` inspection `tk.Toplevel`) -> `src/ui/manifests_tab.py` (or `src/ui/manifests_tab.py` + `src/ui/manifest_inspect_dialog.py` if splitting the dialog yields a cleaner boundary).

**Strictly Out of Scope for M-09.6:**
- Any behavior change, new feature, wording redesign, or new major tab.
- Any edits to `src/dataminer.py`, `src/version_finder.py`, `src/preset_resolver.py`, `src/delta_update.py`, or `src/ui/explorer_tab.py`.
- Leaving dual `hasattr(...)` fallback paths in `src/gui.py` (per M-09.4/M-09.5 policy: keep one single path per operation and update thin test harnesses cleanly).

## 3. Source-Grounded Analysis (Verified vs. To Verify on Live `src/gui.py`)

### A. Glossary Tab

**Verified from repository commits (`7d51906a`, `ddb3218e`, `a5d9f853`):**
- `src/gui.py::_build_tab_glossary()` builds a top-level `tab = ttk.Frame(self.notebook, padding=10)` (`self.glossary_tab`), adds it as `"Glossary"`, builds the top ID/asset Decoder card (`self.decode_output`, `self._run_decoder()`), and places an inner `self.glossary_subnotebook = ttk.Notebook(tab)` with two sub-tabs:
  1. `"Developer Codenames"` — search input (`self.gloss_search_var`), glossary `Treeview` (`self.gloss_tree`), and `_populate_glossary_table(keyword)` backed by `src/glossary.py` (`ASSET_GLOSSARY`, `explain_asset_name`, `explain_manifest_name`, `search_glossary`).
  2. `"Search Aliases"` — delegates directly to `build_glossary_aliases_panel(...)` from `src/ui/glossary_aliases_panel.py`, passing `resolve_intent_resolver=self._get_intent_resolver`, `on_edit_user_aliases=self._edit_user_aliases`, `on_open_alias_folder=self._open_alias_folder`, `on_reload_aliases=self._reload_aliases`, `bind_tooltip=self._bind_tooltip_provider`, `border_color=COLORS["border"]`, `surface_color=COLORS["surface"]`.
- **Lazy population contract:** `self.glossary_subnotebook.bind("<<NotebookTabChanged>>", ...)` calls `aliases_panel.ensure_populated()` ONLY when the `"Search Aliases"` sub-tab is actually selected (zero SQLite/Master DB I/O at startup).
- **Cross-tab & unified reload integration (MUST stay in `src/gui.py`):**
  - `_open_glossary_search_aliases()`: called from Explorer's G-06 banner (`Alias Inspector` link); selects the Glossary tab in `self.notebook`, switches `glossary_subnotebook` to the Search Aliases sub-tab, and calls `ensure_populated()`.
  - `_refresh_glossary_aliases_panel()`: called by `_invalidate_explorer_alias_cache()` (which runs on `_reload_aliases()` and `_apply_saved_settings()`); refreshes `aliases_panel` ONLY if `is_populated` is already True.
  - **Existing test contract (`tests/test_glossary_aliases_panel.py`):** directly invokes `KyoukaAssetExplorerApp._reload_aliases(app)` and `KyoukaAssetExplorerApp._refresh_glossary_aliases_panel(app)` on a `SimpleNamespace` carrying `_glossary_aliases_widgets = panel`. Preserving `self._glossary_aliases_widgets` (pointing to `self._glossary_tab_ui.aliases_widgets`) keeps this integration seamless.

**To verify directly on live `src/gui.py` & `tests/` before editing:**
- Exact widgets/labels/traces inside `_build_tab_glossary`, `_run_decoder`, and `_populate_glossary_table` (e.g., whether decoder supports live trace, Enter key, button click, and which `src.glossary` helpers it calls).
- Whether any test in `tests/` directly touches `app.glossary_tab`, `app.glossary_subnotebook`, `app.gloss_search_var`, `app.gloss_tree`, `app.decode_output`, `app._run_decoder`, or `app._populate_glossary_table`.

### B. Manifests Tab & Manifest Inspection Window

**Verified from repository commits (`686e648b`, `56037b05`, `266ad448`):**
- **Manifests Tab (`_build_tab_manifests`, `_filter_manifest_tree`, `_get_selected_manifests`):**
  - Displays loaded CDN manifests (`self._loaded_manifests`) with live search filtering (`manifest_search_var`), row count (`manifest_count_var`), and a `ttk.Treeview` (`manifest_tree`) whose item IDs MUST remain `iid=str(index)` (the original index in `_loaded_manifests`) even after filtering so `_get_selected_manifests()` always resolves exact manifest objects.
  - Action buttons invoke app-owned workflows: Load / Refresh Manifests (`_start_load_manifests`), Inspect Manifest (`_inspect_selected_manifest`), Send to Download (`_send_manifest_to_download_tab`), and Download Selected (`_download_selected_manifests`).
  - `_clear_manifest_views()` clears `_loaded_manifests_version = None`, empties `_loaded_manifests`, refreshes the Manifests table to empty, and resets Explorer when TruthVersion or output folder changes.
- **Manifest Inspection Window (`_inspect_selected_manifest` -> `_done`):**
  - Opens a `tk.Toplevel` transient to `root` (`geometry("1240x600")`, `minsize(900, 460)`, `bg=COLORS["bg"]`, `after_idle` tooltip installation callback, `<Escape>` bound to destroy).
  - Top search/paging bar: `"Search name or CDN path:"`, `q_var` (`Entry` focused on open), `page_info_var` (`"Showing {first:,}–{last:,} of {match_count:,} · Page {current_page + 1}/{page_count}"` or `"No matching entries"`), `Previous` and `Next` buttons.
  - Bounded pagination: `DELTA_REVIEW_PAGE_SIZE = 250` using `_delta_review_page_indices(files, query, page, page_size)`.
  - Treeview columns: `("name", "cdn_path", "local_path", "size")` with `iid=str(index)` preserving original index into `files`. Missing `raw_path` or `path` renders `"Unavailable"`; local output path is shown relative to `manifest._base_dir` when possible.
  - Double-click (`<Double-1>`) target handoff guards:
    1. Ignore clicks outside rows (`tree.identify_row(event.y)`).
    2. Reject duplicate displayed filenames (`len(same_name_entries) > 1`) with `"Filename Is Not Unique"` warning (`parent=win`).
    3. Reject missing `raw_path` (`raw_path is None`) with `"Original CDN Path Unavailable"` warning (`parent=win`).
    4. Invoke app callback (which checks `_review_is_current(inspect_version)` and `_apply_exact_download_target(manifest.name, file_entry.name, raw_cdn_path=raw_path_text, source="Inspect Manifest", source_version=inspect_version)`).
    5. Destroy `win` ONLY when the handoff callback returns `True`. Closing `win` (`<Escape>` / `X`) or changing row selection NEVER dispatches a target.
- **Critical UX-04 TruthVersion & Existing Test Pins (`tests/test_startup_probe.py`):**
  - `test_manifest_provenance_builtin_fallback_never_promotes_and_blocks_stale_continuations` and `test_competing_newer_cache_blocks_stale_manifest_continuations_and_keeps_builtin_offline_flow` construct `app = object.__new__(KyoukaAssetExplorerApp)` and interact with:
    - `_loaded_manifests`, `_loaded_manifests_version`, `_filter_manifest_tree()`, `_get_selected_manifests()`, `_clear_manifest_views()`, `_inspect_selected_manifest()`, `_send_manifest_to_download_tab()`, `_download_selected_manifests()`.
    - Crucially, `test_manifest_provenance_builtin_fallback_never_promotes_and_blocks_stale_continuations` currently patches `src.gui.tk.Toplevel`, `src.gui.ttk.Treeview`, `src.gui.messagebox.showwarning`, etc. to inspect the `<Double-1>` callback of the inspection window! Updating this test cleanly to target the extracted module / controller (while keeping every UX-04 stale-version and non-promotion assertion intact) is required—do NOT introduce `hasattr` dual paths in `src/gui.py`.

**To verify directly on live `src/gui.py` & `tests/` before editing:**
- Exact widget layout, column widths, tooltips, button captions, and double-click/Enter bindings inside `_build_tab_manifests()` and `_filter_manifest_tree()`.
- Exact `tests/test_gui_settings_and_presets.py` and `tests/test_preset_capabilities_and_ui.py` references to `manifest_tree`, `manifest_search_var`, `manifest_count_var`, `_delta_review_page_indices`, or `_build_tab_manifests`.
- Exact current state of `tests/test_gui_localization.py` (which labels live in `gui.py` vs. sub-tab modules).

## 4. Proposed Architecture & Responsibility Split

### 1. `src/ui/glossary_tab.py` — `GlossaryTab`
- **Owns:**
  - Top-level `self.frame = ttk.Frame(parent, padding=10)` (does NOT call `parent.add(...)`; `src/gui.py` remains sole owner of notebook registration).
  - Decoder card widgets, `decode_var` (with explicit `master=self.frame`), `decode_output`, and local `run_decoder()` using `src.glossary` (`explain_asset_name`, `explain_manifest_name`, etc.).
  - Inner `self.subnotebook = ttk.Notebook(self.frame)`:
    - Sub-tab 1 (`"Developer Codenames"`): `search_var` (`master=self.frame`), `tree`, and `populate_glossary_table(keyword)` backed by `src.glossary`.
    - Sub-tab 2 (`"Search Aliases"`): mounts `self.aliases_widgets = build_glossary_aliases_panel(...)` and binds `<<NotebookTabChanged>>` for lazy `ensure_populated()`.
  - Clean public helpers for app integration: `select_search_aliases()`, `refresh_aliases_if_populated()`, and `dispose()` (if needed).
- **Imports allowed:** stdlib (`tkinter`, `tkinter.ttk`, `typing`), `..glossary`, `.glossary_aliases_panel`, `.palette` (if needed). Zero imports of `src.gui`, `src.config`, `src.dataminer`, `PIL`, `pystray`, or `UnityPy`.
- **Retained in `src/gui.py`:**
  - `_build_tab_glossary()` instantiates `self._glossary_tab_ui = GlossaryTab(...)`, calls `self.notebook.add(self._glossary_tab_ui.frame, text="Glossary")`, and keeps only thin aliases needed by cross-tab callers (`self.glossary_tab`, `self.glossary_subnotebook`, `self._glossary_aliases_widgets`).
  - `_get_explorer_alias_catalog()`, `_get_intent_resolver()`, `_edit_user_aliases()`, `_open_alias_folder()`, `_reload_aliases()`, `_invalidate_explorer_alias_cache()`, `_refresh_glossary_aliases_panel()`, and `_open_glossary_search_aliases()`.

### 2. `src/ui/manifests_tab.py` — `ManifestsTab` & `ManifestInspectDialog` (or separate flat `src/ui/manifest_inspect_dialog.py`)
- **Open design choice for Senior AI:** Keeping `ManifestsTab` + `ManifestInspectDialog` (plus pure pagination helper `paginate_indexed_items` / `_delta_review_page_indices`) together in `src/ui/manifests_tab.py` OR placing the dialog in a separate flat `src/ui/manifest_inspect_dialog.py` are both acceptable—pick whichever keeps imports, tests, and G-09 hygiene cleanest.
- **Pagination helper seam:** `_delta_review_page_indices` (and `DELTA_REVIEW_PAGE_SIZE = 250`) is shared between Manifest Inspection and Delta Review (not extracted until `M-09.8`) and imported from `src.gui` by `tests/test_gui_settings_and_presets.py`. Moving the pure helper into the new UI module (or a tiny flat helper) and re-exporting `_delta_review_page_indices` and `DELTA_REVIEW_PAGE_SIZE` in `src/gui.py` avoids duplicating pagination logic while keeping Delta Review and existing imports 100% compatible.
- **`ManifestsTab` owns:**
  - `self.frame` (does NOT call `parent.add(...)`), toolbar buttons wired to injected callbacks (`on_load`, `on_refresh`, `on_inspect`, `on_send_to_download`, `on_download_selected`, optional `register_tooltip`), search entry (`search_var` with explicit `master=self.frame`), `count_var` (`master=self.frame`), and `tree`.
  - Pure display/filter state: `set_manifests(manifests)` / `clear()` / `filter_rows()` preserving `iid=str(index)` for original indices in the backing sequence, and `get_selected_indices() -> tuple[int, ...]`.
- **`ManifestInspectDialog` (or `open_manifest_inspect_window(...)`) owns:**
  - `tk.Toplevel` creation (`transient(parent)`), search bar (`q_var` with explicit `master=win`), `Previous`/`Next` pagination controls, 4-column `Treeview` (`iid=str(index)`), `_path_text` / `_local_relative` formatting, `<Escape>` close, and `<Double-1>` handler with duplicate-filename and missing-`raw_path` guards (using injectable warning callback defaulting to `messagebox.showwarning(..., parent=win)` for clean headless/Tk testing).
  - Calls injected `on_select_target(manifest_name, file_name, raw_cdn_path) -> bool`; destroys `win` ONLY if callback returns `True`. Closing the window or changing selection never calls `on_select_target`.
  - Calls injected `on_install_tooltips(win)` via `win.after_idle(...)` when provided.
- **Retained in `src/gui.py`:**
  - `_loaded_manifests`, `_loaded_manifests_version`, `_manifest_source_version()`, `_review_is_current()`, `_clear_manifest_views()`.
  - `_start_load_manifests()`, `_inspect_selected_manifest()` (background manifest fetch with `reviewed_version=source_version`, then opening the dialog with a guarded callback checking `_review_is_current(inspect_version)` and calling `_apply_exact_download_target(..., source="Inspect Manifest", source_version=inspect_version)`).
  - `_send_manifest_to_download_tab()`, `_download_selected_manifests()`, `_download_selected_manifests_guarded()` (`with self._guard_version():`), and `_apply_exact_download_target()`.

## 5. Mandatory Guard & Test Updates

1. **Lean focused regression tests (prioritizing real behavior over brittle mock bloat):**
   - `tests/test_glossary_tab.py`:
     - Standalone `GlossaryTab` (callback-only, no app instance): decoder output on asset path / Story ID / Unit ID, Developer Codenames search filtering, lazy Search Aliases non-population on init -> population on sub-tab select, and zero auto-registration on parent notebook.
     - App integration: `_open_glossary_search_aliases()` jumps to Glossary -> Search Aliases and populates lazily; `_invalidate_explorer_alias_cache()` / `_reload_aliases()` refreshes only when populated.
   - `tests/test_manifests_tab.py`:
     - Standalone `ManifestsTab`: `set_manifests()`, live filtering preserves original `iid=str(index)` -> `get_selected_indices()`, `clear()`, and button callbacks.
     - Standalone `ManifestInspectDialog`: pagination (`>250` items), search by name AND `raw_path`, `iid=str(index)` fidelity across pages/filters, duplicate-filename rejection without callback, missing-`raw_path` rejection without callback, valid `<Double-1>` invokes callback and destroys only on `True`, and closing (`<Escape>` / destroy) or changing selection dispatches nothing.
     - App integration: `_clear_manifest_views()` clears loaded manifests on TruthVersion change; UX-04 stale-version rejection still blocks inspect / send / download / dialog double-click.
2. **Existing test alignment (no `hasattr` dual paths in `src/gui.py`):**
   - `tests/test_startup_probe.py`: align the two manifest provenance tests cleanly to the extracted `ManifestsTab` / dialog seam while preserving 100% of their UX-04 assertions.
   - `tests/test_preset_capabilities_and_ui.py`: add new `src/ui/` module filename(s) to `test_tooltip_modules_stay_light_and_localized` (AST check forbids `gui`, `config`, `dataminer`, `PIL`, `pystray` and raw JP characters).
   - `tests/test_completion_popup_and_tray.py`: add `import src.ui.glossary_tab; import src.ui.manifests_tab;` (and dialog module if separate) to `test_architecture_isolation_and_no_eager_pystray_import`.
   - `tests/test_gui_localization.py`: add per-module `subTest` checks using `tab_source` for moved English labels while keeping all `gui.py` `source` checks intact.

## 6. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Create clean worktree/branch `refactor/m-09-6-glossary-manifests` from `origin/main` @ `6b049468d52bd33d3b23d9e840a249a1c0938941`.
  - Inspect live `src/gui.py` and existing tests, audit external references, critique/refine any seam in this plan if needed, implement the extraction + lean tests + guard updates.
  - Stop right after `py_compile` / import sanity check (do NOT run full test sweeps, Ruff loops, `1.0.138` version/doc bumps, `ROADMAP.md` refresh, commit, or push).
  - Return changed files, concise rationale (including any plan improvements/pushback), and a Remaining Verification checklist for Chores Agent.
- **Phase 2 — Chores Agent (Tier 3, Verification, Single-Pass Cleanup & Push):**
  - Run focused suites (`test_glossary_tab`, `test_manifests_tab`, `test_glossary_aliases_panel`, `test_startup_probe`, `test_preset_capabilities_and_ui`, `test_completion_popup_and_tray`, `test_gui_localization`, `test_gui_settings_and_presets`), real Tk smoke, Ruff, zero-JP scan, `compileall`, and full unittest discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Fix any trivial lint/fixture nits in one pass; update `docs/ledger/DELTA_AND_GUI.md`, refresh `ROADMAP.md` to `v1.0.138`, bump `1.0.137 -> 1.0.138` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit, push branch, and publish report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge on Hard Gate pass, and immediately prepare **`M-09.7`** (`Settings` + `Metadata` tabs).
