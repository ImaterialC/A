# Wave 4C (`1.0.109`) Implementation Plan — Issue #146 Stage 3 (`Explorer` Tab: Virtual CDN Folder Tree)

- **Date:** 2026-12-08
- **Repository:** `D:\Kyouka-Asset-Explorer-Beta`
- **Verified `origin/main` Baseline:** `e0471872` (`Merge pull request #159 from ImaterialC/feat/wave4b-cdb-master-provider-1.0.108`, including polish commit `5c185a7`, `src/__init__.py` `__version__ = "1.0.108"`)
- **Target Version & Scope:** `1.0.109` (Issue #146 Stage 3 — Virtual CDN Folder Tree `Explorer` tab; closes `#146`)
- **Mode:** Read-only `/plan` — zero repository files modified and zero commits created.

---

## 1. Codebase Seam Analysis

All seams below were directly verified against `origin/main` (`1.0.108`):

### A. Manifest Loading & Target Identity Seams
- **Manifest Index Loader:**
  - `src/dataminer.py::Dataminer.list_available_manifests()` (`:1578`) and `Dataminer.get_manifests()` (`:1553`) return `list[Manifest | SoundManifest | MovieManifest]` across all 3 CDN manifest roots (`AssetManifest` sub-manifests, `SoundManifest`, `MovieManifest`). This downloads only text manifest index files under `manifests/<TruthVersion>/` and never downloads asset binaries.
  - `src/manifests/abstract_manifest.py::parse_manifest_row()` (`:19`) parses each row into `(path, first_hash, second_hash, size)` and skips malformed/negative-size rows safely.
- **Per-Root Manifest Item Contracts:**
  - `src/manifests/manifest.py::Manifest._read()` (`:61`) -> `src/asset_bundle.py::AssetBundle` (`.raw_path`, `.name`, `.size`, `.content_md5` = field-2 32-hex MD5, `.hash` = field-3 CDN pool token, `.manifest_name`, `.path`) and `src/files/cdb_file.py::CdbFile` (`.raw_path`, `.name`, `.size`, `.content_md5` = field-2 MD5, `.hash` = field-3 pool token, `.manifest_name`, `.path`, matched by `_CDB_RAW_TARGET = ^masterdata_master_.*\.cdb(?:\.sig)?$`).
  - `src/manifests/sound_manifest.py::SoundManifest._read()` (`:26`) -> `src/files/sound_file.py::SoundFile` (`.raw_path` e.g. `v/vo_cmn_103601.acb`, `.name`, `.size`, `.hash` = field-3 pool token, `.path` = `<base>/<root>/awb/<name>`). Per `docs/ledger/DOWNLOAD_PIPELINE.md:28`, Sound manifests do not provide a verified byte-level field-2 content MD5, so `content_md5` must stay `""` (never conflating `pool_token` with `content_md5`).
  - `src/manifests/movie_manifest.py::MovieManifest._read()` (`:26`) -> `src/files/movie_file.py::MovieFile` (`.raw_path` e.g. `m/movie_001.usm`, `.name`, `.size`, `.hash` = field-3 pool token, `.path` = `<base>/m/usm/<name>`, `content_md5=""`).

### B. Download Tab Handoff & `G-07` CDB Isolation Seams
- **Single Standard Target Handoff:**
  - `src/gui.py::KyoukaAssetExplorerApp._apply_exact_download_target()` (`:9335`) -> `src/preset_resolver.py::build_exact_target_filters()` (`:170`).
  - Supports `.unity3d` (sets `AssetBundle Filter`, `requires_all_bundle_content=True`) and `.awb`/`.acb`/`.usm` (sets `File Filter`), switches to the Download tab without auto-downloading, and **strictly rejects `.cdb`/`.sig`** (`ValueError`).
- **Multi-Target Exact Queue Handoff:**
  - `src/metadata_asset_links.py::MetadataAssetMatch` (`:49`) already carries `manifest_name`, `asset_name`, `kind` (`"asset_bundle" | "sound" | "movie"`), `size`, `path` (local output-relative path), `hash` (pool token), `raw_path`, and `content_md5`.
  - `src/gui.py::KyoukaAssetExplorerApp._queue_metadata_targets()` (`:5646`) deduplicates by `(kind, manifest_name, path, hash)`, switches to `self.download_tab`, and activates `self.btn_metadata_queue` (`"Download Metadata (N)"` — keep this exact text to preserve `tests/test_gui_settings_and_presets.py:988`).
  - `src/dataminer.py::Dataminer.download_cdn_assets()` (`:1284`) re-validates every queued item against live manifest name, kind/class (`AssetBundle`/`SoundFile`/`MovieFile` only — refuses `CdbFile`), asset name, relative path, exact size, and pool token before downloading.
  - **Important UI seam discovered:** `src/gui.py:2197` selects the Delta preset on startup, and `src/gui.py:6482-6491` hides `btn_metadata_queue` via `grid_remove()` whenever `CapabilityProfile.show_download_metadata_button` is `False` (Delta or CDB panels). Therefore, multi-target Explorer handoffs MUST clear Delta/CDB selection (`_clear_preset_selection()` + `_sync_download_capability_ui()`) before calling `_queue_metadata_targets()` so the queue action buttons are immediately visible.
- **CDB Isolation Seam (`G-07`):**
  - `src/preset_capabilities.py::PresetCapabilityKind.CDB` (`:45,83`), `CDB_MANIFEST_FILTER`, `CDB_ASSETBUNDLE_FILTER`, `CDB_CDN_PATH_FILTER`, and `src/ui/download_right_panel.py` (`cdb_panel`). Any `.cdb`/`.sig` selection from Explorer must route ONLY to the isolated CDB panel (or be excluded with an explicit warning in mixed selections), never entering `build_exact_target_filters()`, `MetadataAssetMatch`, or `download_cdn_assets()`.

### C. Alias Catalog, Glossary & Modular UI Seams
- **Alias Resolution:** `src/alias_catalog.py::AliasCatalog` (`:1032`), `AliasCatalog.from_sqlite()`, `AliasCatalog.resolve(query)` -> `AliasResolution` (`:290`) with `resolved_unit_ids`, `cdn_prefixes` (e.g. `["hatsune", "a/hatsune"]`, `["storydata_movie_", "m/"]`), `glossary_hints`, `matched_aliases`, `ambiguous`, `blocked_reason`, `warnings`, and `summary_note`. Reload seam: `src/gui.py::_reload_user_aliases()` (`:1144`).
- **Glossary:** `src/glossary.py::ASSET_GLOSSARY`, `MANIFEST_HINTS`, `explain_manifest_name()`, `search_glossary()`, `explain_asset_name()`. (Note: existing `MANIFEST_HINTS["emblem"]` at `src/glossary.py:217` contains a legacy non-English phrase; Wave 4C Explorer group labels will define clean English descriptions directly in `src/cdn_explorer_tree.py` and keep all new strings strictly English.)
- **Notebook & Threading:**
  - `src/gui.py::_build_ui()` (`:1748-1758`) hosts `self.notebook` (`Download`, `Manifests`, `Converter`, `Glossary`, `Failed`, `Spine`, `Settings`, `Metadata`, `Log`). Add `Explorer` right after `Download` (tab index 1; Download remains index 0) and register its tooltip in `_notebook_tab_tooltips` (`:938`).
  - Background worker seam: `KyoukaAssetExplorerApp._run_in_background()` (`:8014`) marshals `done`/`error` via `_ui_control_queue` (`:674,8060`) and `log`/`stage`/`progress` via bounded `_ui_queue`, locking controls with `_set_busy()` (`:7941`).
- **Modular Panel Pattern:** Mirrors `src/ui/metadata_footer.py` and `src/ui/download_right_panel.py` — `src/ui/explorer_tab.py` exports a typed widget dataclass + builder function, is re-exported in `src/ui/__init__.py`, and **never imports `src/gui.py`**.

---

## 2. Module & Data-Model Design

### A. Pure Headless Model: `src/cdn_explorer_tree.py` (Zero `tkinter` / `UnityPy` Imports)

#### Core Data Structures
```python
RootKey = Literal["asset_bundles", "sound", "movie"]
TargetKind = Literal["asset_bundle", "sound", "movie", "cdb"]
CheckState = Literal["unchecked", "partial", "checked"]

CHECK_MARKERS: dict[CheckState, str] = {
    "unchecked": "[ ]",
    "partial": "[-]",
    "checked": "[x]",
}

@dataclass(frozen=True)
class ExplorerTarget:
    target_id: str          # Deterministic identity: f"{root_key}|{manifest_name}|{raw_path}|{pool_token}"
    root_key: RootKey
    kind: TargetKind
    manifest_name: str
    asset_name: str         # Exact basename
    raw_path: str           # Exact raw CDN path (a/..., v/..., b/..., s/..., m/...)
    local_rel_path: str     # Output-relative path (e.g. v/awb/..., m/usm/..., a/...)
    size: int
    content_md5: str = ""   # Field-2 32-hex MD5 (AssetBundle / CdbFile); "" for Sound/Movie
    pool_token: str = ""    # Field-3 CDN pool URL token (strictly separate from content_md5)
    is_cdb_or_sig: bool = False  # True for CdbFile or *.cdb / *.cdb.sig (G-07)

@dataclass(frozen=True)
class ExplorerNode:
    node_id: str            # "root:<root_key>", "grp:<root_key>:<group>", "sub:<root_key>:<group>:<subkey>", "leaf:<target_id>"
    parent_id: str | None
    node_kind: Literal["root", "group", "subgroup", "file"]
    friendly_label: str
    raw_label: str
    description: str
    manifest_label: str
    target: ExplorerTarget | None = None
    child_ids: tuple[str, ...] = ()
    file_count: int = 0
    total_bytes: int = 0
```

#### Deterministic Prefix Grouping (`classify_explorer_group(target) -> tuple[group_key, subgroup_key | None, friendly_label, raw_label, description]`)
Checked in deterministic specificity order (most-specific prefix first):
1. **`root:asset_bundles`** (`AssetBundles (a/)` / `a/`):
   - `masterdata_cdb` (`target.is_cdb_or_sig`): `"Master Data (CDB / Raw Only)"` / `"a/masterdata_master_*"`
   - `storydata_movie_` (basename starts with `storydata_movie_` or `movie_`): `"Cutscene Subtitles (storydata_movie_)"` / `"a/storydata_movie_*"`
   - `storydata` (`storydata`): `"Story Scripts (storydata)"` / `"a/storydata_*"`
   - `still` (`still`): `"Story & Bond CG Illustrations (still)"` / `"a/still_*"`
   - `bg` (`bg`): `"Backgrounds (bg)"` / `"a/bg_*"`
   - `icon` (`icon`): `"Icons (icon)"` / `"a/icon_*"`
   - `atlasngui` (`atlasngui`): `"UI Atlases (atlasngui)"` / `"a/atlasngui_*"`
   - `unit` (`unit`): `"Characters & Units (unit)"` / `"a/unit_*"`
   - `spine` (`spine`): `"Spine2D Rigs (spine)"` / `"a/spine_*"`
   - `room` (`room`): `"Guildhouse / Room (room)"` / `"a/room_*"`
   - `hatsune` (`hatsune`): `"Story Events (hatsune)"` / `"a/hatsune_*"`
   - `shiori` (`shiori`): `"Side Stories (shiori)"` / `"a/shiori_*"`
   - `consttext` (`consttext`): `"Constant Text / Config (consttext)"` / `"a/consttext_*"`
   - `prefab` (`prefab`): `"UI Prefabs (prefab)"` / `"a/prefab_*"`
   - `mypage` (`mypage`): `"Home Screen / MyPage (mypage)"` / `"a/mypage_*"`
   - `other` (catch-all): `"Other AssetBundles (a/)"` / `"a/* (other)"`, sub-grouped deterministically by sanitized leading filename token (e.g. `comic`, `wac`, `tower`, `clanbattle`, `gacha`, `shader`, `font`, `emblem`, `minigame`, `misc`) with English glossary descriptions so catch-all prefixes remain navigable and never dump 20k items into one flat list.
2. **`root:sound`** (`Sound (v/, b/, s/)` / `soundmanifest`):
   - `voice` (`raw_path` starts with `v/` or basename `vo_`): `"Character Voices (v/)"` / `"v/"`
   - `bgm` (`raw_path` starts with `b/` or basename `bgm_`): `"Background Music (b/)"` / `"b/"`
   - `se` (`raw_path` starts with `s/` or basename `se_`): `"Sound Effects (s/)"` / `"s/"`
   - `other_sound`: `"Other Sound"` / `"soundmanifest (other)"`
3. **`root:movie`** (`Movie (m/)` / `movie2manifest`):
   - `movie` (`raw_path` starts with `m/`): `"Cutscenes & Videos (m/)"` / `"m/"`
   - `other_movie`: `"Other Movie"` / `"movie2manifest (other)"`

#### Tri-State Selection, Filtering & Handoff APIs on `CdnExplorerTree`
- **Factory:** `CdnExplorerTree.from_targets(targets: Sequence[ExplorerTarget], *, truth_version: int | None = None) -> CdnExplorerTree` and `CdnExplorerTree.from_manifests(manifests: Sequence[Any], *, truth_version: int | None = None, base_dir: Path | None = None, cancel_event: threading.Event | None = None, on_manifest_progress: Callable[[int, int, str], None] | None = None) -> CdnExplorerTree`.
  - Deduplicates identical `target_id` entries deterministically; precomputes `nodes_by_id`, sorted `child_ids`, `leaf_ids_by_node: dict[str, tuple[str, ...]]`, `file_count`, and `total_bytes` in one bottom-up pass on the worker thread.
- **Display formatting:** `format_node_label(node_id: str, *, show_raw_path: bool, visible_leaf_ids: frozenset[str] | None = None) -> str` returns `"[ ] ..."`, `"[-] ..."`, or `"[x] ..."` without mutating `ExplorerTarget`.
- **Tri-state selection state machine (leaf-set single source of truth):**
  - `_checked_leaf_ids: set[str]`
  - `get_check_state(node_id: str, *, visible_leaf_ids: frozenset[str] | None = None) -> CheckState`
  - `toggle_node(node_id: str, *, visible_leaf_ids: frozenset[str] | None = None) -> tuple[str, ...]`
    - Leaf toggle: adds/removes `node_id`.
    - Folder toggle: operates strictly on the folder's active descendant leaves (`descendants & visible_leaf_ids` when filtered, else all `descendants`). If current state is `"checked"`, unchecks those leaves; if `"unchecked"` or `"partial"`, checks those leaves.
    - Returns ordered tuple of affected node IDs (descendants + node + ancestors) so the UI refreshes only materialized rows.
  - `clear_selection() -> None`
  - `get_selection_summary(*, visible_leaf_ids: frozenset[str] | None = None) -> ExplorerSelectionSummary`: returns deduplicated `targets`, `standard_targets`, `cdb_targets`, `file_count`, `total_bytes`, `visible_selected_count`, `hidden_selected_count`.
- **Stage 1 Alias & Glossary Filter (`filter_tree`):**
  - `filter_tree(query: str, *, alias_catalog: AliasCatalog | None = None) -> ExplorerFilterResult`
  - Combines:
    1. Literal case-insensitive substring matching against `raw_path`, `asset_name`, `manifest_name`, and ancestor group `friendly_label` (preserving numeric ID and exact filename search).
    2. `alias_catalog.resolve(query)`: matches exact 6-digit `resolved_unit_ids` strings in `raw_path`/`asset_name` and `cdn_prefixes` against `raw_path`/`manifest_name`.
    3. `search_glossary(query)`: matches glossary codenames (`len >= 3` or CDN root ending in `/`) to surface feature groups (e.g. `"guildhouse"` -> `room`, `"subtitle"` -> `storydata_movie_`).
  - Produces `visible_node_ids`, `visible_leaf_ids`, per-node filtered counts/sizes, `alias_resolution`, and an English-only `alias_banner_text` designed to render **outside** the `Treeview` (`G-06`).
- **Download Handoff Partitioning (`G-07`):**
  - `build_explorer_handoff_plan(targets: Sequence[ExplorerTarget]) -> ExplorerHandoffPlan`:
    - `action`: `"empty"` | `"cdb_only"` | `"single_standard"` | `"multi_standard"`.
    - Strictly partitions `standard_targets` (`.unity3d`, `.awb`, `.acb`, `.usm`) from `cdb_targets` (`is_cdb_or_sig == True`).
    - Sets explicit English `warning_message` whenever `cdb_targets` are isolated or excluded from a mixed selection.
  - `explorer_target_to_metadata_match(target: ExplorerTarget) -> MetadataAssetMatch`:
    - Raises `ValueError` if `target.is_cdb_or_sig` or `target.kind == "cdb"` (`G-07` defense-in-depth).
    - Preserves `manifest_name`, `asset_name`, `kind`, `size`, `path=target.local_rel_path`, `hash=target.pool_token`, `raw_path=target.raw_path`, `content_md5=target.content_md5`.

---

### B. Modular UI Panel: `src/ui/explorer_tab.py` (Zero `src/gui.py` Imports)

- **Exports:** `ExplorerTabWidgets`, `build_explorer_tab(...)`, `DEFAULT_CHILDREN_PAGE_SIZE = 250`, `PLACEHOLDER_PREFIX = "__placeholder__:"`, `LOAD_MORE_PREFIX = "__more__:"` (re-exported in `src/ui/__init__.py`).
- **Layout (strictly `grid()` across all siblings; zero `tk.Label` tuple `pady`; English-only labels & tooltips):**
  1. **Row 0 — Toolbar (`ttk.Frame`, `style="Card.TFrame"`):**
     - `btn_load_manifests` (`"Load Manifests"`, `Primary.TButton`) -> `on_load_manifests(False)`
     - `btn_refresh_manifests` (`"Refresh"`) -> `on_load_manifests(True)`
     - `truth_version_label` (`truth_version_var`: `"TruthVersion: not loaded"`)
     - `ttk.Label("Filter / Alias:")` + `search_entry` (`search_var`, debounced `150ms` via single tracked `after()` handle cancelled on `<Destroy>`) + `btn_clear_search` (`"Clear"`)
     - `raw_path_check` (`"Raw CDN Path"`, `raw_path_var: tk.BooleanVar`) -> toggles display labels in-place without reloading manifests or mutating targets
     - `btn_expand_groups` (`"Expand Groups"`) / `btn_collapse_all` (`"Collapse All"`)
     - `btn_clear_selection` (`"Clear Selection"`)
  2. **Row 1 — Dedicated Alias Resolution Banner (`ttk.Label`, OUTSIDE `Treeview`, `G-06`):**
     - `alias_banner_var` / `alias_banner_label`: toggled with `grid()` / `grid_remove()`, never inserted as a fake Treeview row.
  3. **Row 2 — Virtual Folder Tree (`ttk.Frame`, `weight=1`):**
     - `tree = ttk.Treeview(..., columns=("count_size", "manifest_type"), show="tree headings", selectmode="browse")`
     - Columns: `#0` (`"CDN Folder / Asset"`), `count_size` (`"Items / Size"`, right-aligned), `manifest_type` (`"Manifest / Type"`).
     - Vertical & horizontal `ttk.Scrollbar`s via `grid()`.
     - **Lazy Child Population & Bounded Pagination:**
       - `set_tree(model)` / `_render_filtered_tree()` inserts ONLY the 3 root nodes (and auto-expands roots to show prefix groups, ~20–40 rows total).
       - Every non-empty group/subgroup receives a single `__placeholder__:<node_id>` child so Tk renders the expand disclosure triangle in O(1).
       - `<<TreeviewOpen>>` replaces the placeholder with up to `250` visible children; if more remain, appends one `__more__:<node_id>:<next_offset>` sentinel (`"... Show next 250 items (N remaining)"`). Clicking/activating the sentinel streams the next `250` children into that parent.
       - Click on checkbox column / `<space>` / double-click on a file toggles tri-state selection via `model.toggle_node(...)` and refreshes ONLY materialized `iid`s (`tree.exists(nid)`), updating the bottom selection bar immediately.
  4. **Row 3 — Bottom Selection Bar (`ttk.Frame`, `style="Card.TFrame"`):**
     - `selection_summary_var` (`"Selected: 0 files (0 B)"`, explicitly noting hidden-filter selections or isolated `.cdb`/`.sig` counts when present).
     - `btn_send_to_download` (`"Send Selection to Download"`, `Primary.TButton`, enabled only when selection count > 0) -> builds `ExplorerHandoffPlan` and invokes `on_send_selection(plan)`.

---

### C. Minimal Wiring in `src/gui.py` (~100 Lines)
1. `_build_tab_explorer()`: instantiates `build_explorer_tab(...)`, adds tab `"Explorer"` to `self.notebook` right after `Download`, registers tooltip in `_notebook_tab_tooltips`.
2. `_start_load_explorer_manifests(force_refresh: bool)`: increments monotonic `self._explorer_load_token`, runs `dm.list_available_manifests(...)` + `CdnExplorerTree.from_manifests(...)` inside `self._run_in_background(...)` (cancelling cleanly between manifests, zero Tk calls in worker thread, completion/error delivered via `_ui_control_queue`), and drops stale results if token changed.
3. `_handle_explorer_send_to_download(plan: ExplorerHandoffPlan)`:
   - `"cdb_only"` -> switches Download tab to CDB preset / `PresetCapabilityKind.CDB`, displays clear notice explaining `.cdb`/`.sig` isolation (`G-07`).
   - `"single_standard"` -> calls `self._apply_exact_download_target(t.manifest_name, t.asset_name, raw_cdn_path=t.raw_path, source="CDN Explorer")`; logs/shows isolation notice if `plan.cdb_targets` were skipped.
   - `"multi_standard"` -> clears Delta/CDB preset lock (`_clear_preset_selection()` + `_sync_download_capability_ui()`), converts `plan.standard_targets` via `explorer_target_to_metadata_match()`, calls `self._queue_metadata_targets(matches)`, and logs/shows isolation notice if `plan.cdb_targets` were skipped.
4. `_get_explorer_alias_catalog()`: lazily builds/caches `AliasCatalog.from_sqlite(active_db)` when active Master DB (`master_cdb_derived.db` or `master.db`) exists, falling back to `AliasCatalog()`; invalidated on `_reload_user_aliases()`, `_save_settings_from_tab()`, `_reset_settings_to_default()`, and Master DB updates.
5. **Version & Documentation Sync (`1.0.109`):**
   - Bump `1.0.108` -> `1.0.109` in `src/__init__.py`, `README.md`, `LEDGER.md`.
   - Update `IMPLEMENTATION_STATUS.md` (mark Stage 3 Explorer tab `#146` Implemented) and add concise Explorer tab contract to `docs/ledger/DELTA_AND_GUI.md`.

---

## 3. Performance & Edge-Case Risk Register

| # | Risk / Edge Case | Impact | Concrete Mitigation in Design |
|---|---|---|---|
| R1 | **50k–150k manifest rows freezing `ttk.Treeview`** | High — inserting 100k items eagerly blocks Tkinter for 10–30s+ | Build `CdnExplorerTree` on worker thread via `_run_in_background()`; insert only roots + groups initially; lazy `__placeholder__` expansion; bounded `250`-item pages with `__more__` sentinel; `150ms` debounced search; `"Expand Groups"` never expands leaves recursively. |
| R2 | **`.cdb` / `.sig` routed into UnityPy or Unity exact-target filters (`G-07`)** | High — violates Stage A / CDB safety lock | Three-layer enforcement: `ExplorerTarget.is_cdb_or_sig` classification, `build_explorer_handoff_plan()` partitioning with explicit warning, `explorer_target_to_metadata_match()` raising `ValueError` on CDB items, plus existing `build_exact_target_filters()` & `Dataminer.download_cdn_assets()` guards. |
| R3 | **Folder checkbox toggling hidden items under an active search filter** | High — user filters for `"karyl"`, checks `AssetBundles`, and accidentally queues 80k unrelated files | `toggle_node()` scopes folder check/uncheck strictly to `visible_leaf_ids` when a filter is active; bottom selection bar explicitly discloses any previously checked items outside the active filter (`"N hidden by filter"`). |
| R4 | **`Download Metadata (N)` button invisible when Delta or CDB panel was previously active** | Medium — multi-target handoff lands on Download tab with hidden queue button | `_handle_explorer_send_to_download()` clears Delta/CDB preset lock (`_clear_preset_selection()` + `_sync_download_capability_ui()`) before `_queue_metadata_targets()`, preserving `"Download Metadata (N)"` button text (`test_gui_settings_and_presets.py:988`). |
| R5 | **Sound / Movie `raw_path` vs `local_rel_path` mismatch in `download_cdn_assets()`** | High — `SoundFile` uses `v/awb/...` locally vs `v/...` on CDN; `MovieFile` uses `m/usm/...` vs `m/...` | `ExplorerTarget` stores both `raw_path` (for display, grouping, filtering, `Raw CDN Path` toggle) and `local_rel_path` (passed as `MetadataAssetMatch.path`), and keeps `content_md5` (`""` for sound/movie) separate from `pool_token`. |
| R6 | **Stale manifest load / cancellation / TruthVersion change / widget destroy race** | Medium — background thread finishes after cancel or settings change, or debounced `after()` fires after destroy | Check `cancel_event.is_set()` before each manifest; close `RobustDownloader` in `finally`; drop results when monotonic `_explorer_load_token` no longer matches; reset selection when `truth_version` changes; cancel debounce `after()` handle in `<Destroy>`. |
| R7 | **Alias catalog staleness or missing Master DB** | Low/Medium — Romaji queries like `"karyl"` fail after user edits `user_aliases.json` or installs Master DB | Invalidate Explorer alias catalog cache in `_reload_user_aliases()`, `_save_settings_from_tab()`, `_reset_settings_to_default()`, and Master DB updates; when no Master DB exists, fall back cleanly to `AliasCatalog()` and display transparent banner note outside Treeview (`G-06`). |
| R8 | **GUI & Repo Hygiene violations (`G-01..G-12`)** | High — CI / review failure | AST tests enforce zero `tkinter`/`UnityPy` in `src/cdn_explorer_tree.py`, zero `src.gui` import in `src/ui/explorer_tab.py`, zero `pack()`/`grid()` sibling mixing, zero tuple `pady` on `tk.Label`, strictly English strings, zero JP dialogue literals, and zero binary assets. |

---

## 4. Headless CI Test Plan (Windows + Ubuntu Safe, Zero Live Display, Zero Network)

### A. `tests/test_cdn_explorer_tree.py` (Pure Model Unit Tests)
1. `test_module_hygiene_zero_tkinter_unitypy_or_japanese_dialogue` — AST + regex check on `src/cdn_explorer_tree.py` and test file.
2. `test_builds_deterministic_three_root_tree_with_prefix_grouping_and_separate_hashes` — verifies `AssetBundles` / `Sound` / `Movie` roots, `storydata_movie_` precedence over `storydata`, `masterdata_cdb` bucket, catch-all subgrouping, exact `raw_path` vs `local_rel_path`, and strict separation of field-2 `content_md5` vs field-3 `pool_token`.
3. `test_raw_cdn_path_toggle_preserves_underlying_target_identity` — verifies friendly glossary labels vs raw CDN paths toggle cleanly without mutating `ExplorerTarget`.
4. `test_tri_state_selection_propagates_downward_and_upward_deterministically` — verifies `unchecked` / `partial` / `checked` across leaf, subgroup, group, and root levels plus deduplicated count and byte totals.
5. `test_tri_state_folder_toggle_under_active_filter_scopes_to_visible_leaves_only` — verifies hidden leaves are never silently toggled and `hidden_selected_count` is tracked accurately.
6. `test_alias_and_glossary_filter_resolves_romaji_features_and_numeric_ids` — tests `"karyl"`, `"s.kyouka"` (with synthetic `unit_data` DB), `"guildhouse"`, `"hatsune"`, `"subtitle"`, numeric ID `"103601"`, literal paths, and `alias_banner_text` generation.
7. `test_handoff_plan_strictly_isolates_cdb_and_sig_targets` — verifies `empty`, `cdb_only`, `single_standard`, `multi_standard`, mixed `standard + cdb` exclusion + warning, and `ValueError` in `explorer_target_to_metadata_match()` on `.cdb`/`.sig`.
8. `test_50k_synthetic_entries_build_filter_and_toggle_within_budget` — builds 50,000 synthetic `ExplorerTarget`s across all 3 roots, runs filter + folder toggle + selection summary, and asserts exact counts and bounded runtime.

### B. `tests/test_explorer_tab.py` (Headless UI Controller & `gui.py` Wiring Tests)
1. `test_explorer_tab_decoupling_and_gui_safety_guards` — AST scan on `src/ui/explorer_tab.py` confirming zero `src.gui` imports, zero `pack()`/`grid()` mixing, zero tuple `pady` on `tk.Label`, and zero Japanese characters.
2. `test_lazy_expansion_and_bounded_load_more_pagination` — drives `ExplorerTabWidgets` with `FakeTreeview` on a 650-file synthetic folder: asserts initial render inserts only roots/groups + `__placeholder__`, opening loads first `250` items + `__more__` sentinel, and activating `__more__` loads subsequent batches cleanly without duplicates.
3. `test_alias_banner_stays_outside_treeview` (`G-06`) — verifies alias resolution updates `alias_banner_var` and calls `alias_banner_label.grid()` / `grid_remove()` while inserting zero banner rows into `Treeview`.
4. `test_raw_cdn_path_toggle_and_checkbox_interaction_update_visible_rows_and_summary` — verifies `Raw CDN Path` toggle, `<space>`/click checkbox toggle, `Clear Selection`, and bottom bar count/byte updates.
5. `test_gui_send_selection_handoff_routes_single_multi_cdb_and_mixed_safely` — uses `object.__new__(KyoukaAssetExplorerApp)` to verify:
   - single standard -> `_apply_exact_download_target()`
   - multi standard -> clears Delta/CDB preset lock + calls `_queue_metadata_targets()` (preserving `"Download Metadata (N)"`)
   - `cdb_only` -> routes to CDB capability panel with notice
   - mixed -> isolates `.cdb`/`.sig` with warning and hands off only standard targets.
6. `test_gui_explorer_manifest_load_is_background_cancellable_and_drops_stale_tokens` — verifies `_run_in_background()` usage, cancellation between manifests, stale `_explorer_load_token` rejection, and zero Tkinter calls on worker thread.
7. `test_gui_alias_reload_and_provider_switch_invalidate_explorer_alias_cache` — verifies `_reload_user_aliases()`, `_save_settings_from_tab()`, and `_reset_settings_to_default()` clear the Explorer's cached `AliasCatalog`.
