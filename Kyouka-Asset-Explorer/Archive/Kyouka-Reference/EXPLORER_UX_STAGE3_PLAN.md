# Explorer UX Overhaul — Stage 3 Implementation Plan (`v1.0.115`)

**Revision:** Rev 2 — Tempered & Implementation-Ready (incorporates all 4 cross-AI tempering resolutions)  
**Title:** Explicit `Explorer -> Download` Handoff, `Browse in Explorer` Bridge & Progressive Disclosure (`▸ Advanced Filters`)  
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)  
**Baseline:** `origin/main` @ `2aa7c55b` (`v1.0.114`, Stage 2 merged) -> **Target Version:** `1.0.115`  
**Prior Stages:**
- Stage 1 (`v1.0.113`, `c3d0ddde`): Headless `IntentResolver`, census-verified Explorer groups, What/Variant chip toolbar, Glossary `Search Aliases`.
- Stage 2 (`v1.0.114`, `2aa7c55b`): Pruned 14-entry non-leaky `PRESETS` catalog, CLI `_compose_preset_extra_filter()`, `describe_filter_scope()` multi-manifest fix, Task-First `F1` Quick Guide.

**Content Boundary:** English-only architecture & UX specification containing module contracts, reducer state machines, Tk 8.6 invariants, WCAG contrast budgets, wireframes, and test plans; zero raw Japanese dialogue.

---

## Scope & Non-Negotiable Hard Invariants

1. **Strict `G-07` CDB isolation (defense-in-depth across 5 boundaries):** `.cdb`/`.sig` files NEVER enter the standard Download Queue, `Preview Queue`, or `UnityPy`. CDB-only Explorer selections route strictly to the isolated `Master Data (CDB)` panel (`_activate_cdb_panel_for_explorer()`). Mixed selections strip `.cdb`/`.sig` with an explicit warning. Fail-closed validation is enforced at **five** boundaries:
   1. `build_explorer_handoff_plan()` (`src/cdn_explorer_tree.py`)
   2. `explorer_target_to_metadata_match()` (`src/cdn_explorer_tree.py`)
   3. `is_cdb_or_sig_match()` inside `summarize_download_queue()` & `build_queue_preview_rows()` (`src/download_handoff.py`)
   4. `Dataminer.download_cdn_assets()` **pre-network input gate** (rejects `.cdb`/`.sig` and forged `kind="asset_bundle"` before fetching any manifest)
   5. `Dataminer.download_cdn_assets()` **post-manifest resolved-item gate** (rejects `CdbFile` and any `.cdb`/`.sig` item path/name before `_run_pipeline()` / `UnityPy`)
2. **Single authoritative state reducer & UI projection:** All mode (`"queue"` vs `"filter"`), highlighted-vs-applied preset, drawer expand/collapse, and parked-queue transitions run through ONE pure reducer (`reduce_download_tab_state`) in `src/download_handoff.py` and render through ONE authoritative projection (`_render_download_workspace()`). No scattered side-effect mutations inside `_validate_filters_live()`, `_on_preset_selected()`, or `_set_busy(False)`.
3. **Strict `G-12` `set_busy` synchronization:** Every interactive button/control is guarded against `_busy`, participates in `_set_busy(True/False)`, and on `_set_busy(False)` re-projects via `_render_download_workspace()` WITHOUT clobbering active Queue Mode or silently parking a failed/cancelled queue before `_download_metadata_queue._done()` reconciles unresolved targets.
4. **Non-destructive `user_presets.json` compatibility:** Zero schema changes to `src/preset_store.py`. All existing download, Delta (including legacy `delta_scope != "all"`), and CDB recipes continue loading, applying, saving, and deleting verbatim.
5. **Clean `src/ui/` boundary & Tk 8.6 safety:** Pure `grid()` / `grid_remove()` (zero `pack()` / `place()`), zero `src/gui.py` / `PIL` / `UnityPy` imports inside `src/ui/download_right_panel.py` and `src/download_handoff.py`, zero Tk widget reparenting (`advanced_drawer_frame` constructed before its `filter_box`/`except_box` children), ancestor `winfo_manager()` focus rescue, and WCAG AA (>= 4.5:1) badge contrast.
6. **`980x680` @ 150% DPI safety:** Zero horizontal clipping or off-screen action buttons at `980x680` under 150% DPI (`tk scaling 2.0`). Wraplengths measure against inner right-panel viewport width (adjusting for scrollbar map/unmap) and both `action_bar` and `action_buttons` `<Configure>` events.
7. **Delta Update & CDB right panels unaffected:** Both `delta_panel` and `cdb_panel` keep their exact layout, controls, tooltips, and Stage A / Delta execution contracts. Neither shows `▸ Advanced Filters`, leaks description text into `target_summary_box`, or runs standard Download Queue items.
8. **Raw datamining & per-target failure retention:** Original downloaded bytes remain primary; never auto-download on handoff or preset selection; partial-failure or cancelled queue runs reconcile per target using `satisfied_target_keys` and `excluded_target_keys` (mirroring Delta's exact failure gates) so unresolved targets stay visible and retryable in `Download Queue (N)`.
9. **Version & doc sync:** Bump `1.0.114` -> `1.0.115` across `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, and `docs/ledger/DELTA_AND_GUI.md`; keep `QUICK_GUIDE_SECTIONS` strict `15/15` 1:1 backticks, `8` sections / `16` labels, English-only.

---

## 1. Live Wiring Audit & Tempered Gaps

Direct inspection of `src/gui.py`, `src/ui/download_right_panel.py`, `src/preset_capabilities.py`, `src/dataminer.py`, `src/path_safety.py`, `src/delta_update.py`, and `src/cdn_explorer_tree.py` confirmed the following gaps:

| # | Live Location | Verified Gap | Tempered Stage 3 Fix |
|---|---|---|---|
| 1 | `src/gui.py:2381-2394`, `6177-6282` | Explorer multi-target selections enter `_metadata_download_queue` behind a gray button mislabeled **`Download Metadata (N)`** and log `"Added N exact Metadata target(s)"`. | Remove ghost `btn_metadata_queue` / `btn_clear_metadata_queue` widgets cleanly; present unified **`Download Queue (N)`** via primary action bar + prominent right-panel Queue card with explicit `QueuedDownloadItem.origins` provenance (`From Explorer` / `From Metadata` / `From Explorer & Metadata`). |
| 2 | `src/gui.py:2661-2711` | **Split-brain 1-vs-N Explorer handoff:** 1 file overwrites regex filter vars (`_apply_exact_download_target`), while 2+ files enter the queue. Returning to Explorer to pick a 2nd file overwrites file #1. | Route **all** standard Explorer handoffs (`single_standard` and `multi_standard`) into the unified Exact Download Queue; keep `_apply_exact_download_target()` for Manifest Browser / Metadata explicit single-target regex transfer. |
| 3 | `src/gui.py:7167-7249`, `8658-8671`, `9006-9008` | **State & lifecycle race traps:** (a) Single-clicking a preset currently alters capability without applying filters; (b) `_set_busy(False)` fires *before* `on_done()` and blindly re-enters `_on_preset_selected()`; (c) `_validate_filters_live()` mixing mode transitions causes unintended mode flips on programmatic var writes. | Separate **highlighted** vs **applied** preset in `DownloadTabState`; route all mutations through one pure reducer (`reduce_download_tab_state`) + one renderer (`_render_download_workspace`); keep `_validate_filters_live()` strictly pure; bind dedicated `_on_except_filter_edit()`; guard programmatic writes with `_suppressing_filter_traces()`. |
| 4 | `src/gui.py:8482-8570`, `6261-6280`, `6665-6737` | **Preview, TruthVersion, provenance & partial-failure traps:** (a) `_update_download_action_summary()` only checks filter preview staleness and would wipe `Preview Queue`; (b) provenance inferred from `matched_queries` can be spoofed by searching `"cdn_explorer"` in Metadata; (c) queue lacks `TruthVersion` binding on Settings change; (d) `_download_metadata_queue._done()` uses all-or-nothing retention instead of per-target `satisfied_target_keys` reconciliation. | Dedicated Queue Mode branch in `_update_download_action_summary()`; `_preview_render_generation` bump + `resolve_output_path()` in `build_queue_preview_rows()`; explicit `QueuedDownloadItem(match, origins, source_truth_version)` with `raw_path`/`content_md5` identity & origin merge; per-target `reconcile_queue_after_run()` mirroring Delta's failure gates. |
| 5 | `src/dataminer.py:1420-1609` | **Live `G-07` hardening gap:** All 4 live callers (`gui.py:5591, 5999, 6254, 8259` — Unity Inspector, Metadata, Download Queue, Delta) are standard-only (`delta_update.py` never passes `.cdb`/`.sig`; Stage A CDB uses `datamine()`), yet `download_cdn_assets()` checks `type(item).__name__` only *after* fetching manifests and never checks `.cdb`/`.sig` suffixes on forged `kind="asset_bundle"`. Reload error messages also hardcode `"metadata CDN search"`. | Add fail-closed pre-network AND post-manifest `.cdb`/`.sig` / `CdbFile` rejection gates in `Dataminer.download_cdn_assets()`, and generalize reload error wording to `"CDN Explorer or Metadata search"`. |
| 6 | `src/ui/download_right_panel.py:423-428, 943-1052`; `src/gui.py:440-459, 1989-2057, 2328-2395` | **Tk 8.6, DPI, orphaned vars & contrast traps:** (a) `preset_desc_var` and `filter_scope_var` have no visible widget; (b) `COLORS["accent"]` (`#9474C8`, 3.52:1) and `COLORS["gold"]` (`#D7B45D`, 1.99:1) fail WCAG AA for small text; (c) `download_right_panel.py` defaults to pre-Stage-2 leaky `story`/`storydata`; (d) no Left-Pane Explorer bridge on Delta startup screen. | Construct `advanced_drawer_frame` before `filter_box`/`except_box`; hide `advanced_toggle_bar` while `queue_mode_active=True`; surface `filter_scope_label` inside `filter_box` & applied/highlighted summary in `target_summary_box`; use WCAG AA >= 4.5:1 badge pairs; add Left-Pane `Browse in Explorer…` (`after_idle` focus); measure inner viewport + `action_bar`/`action_buttons` wraplengths. |

---

## 2. Clean Architecture & Module Contracts

### 2.1 New Pure Headless Module: `src/download_handoff.py`

Zero `tkinter`, zero `UnityPy`, zero `src.gui` imports. Owns all Stage 3 data models, `G-07` match validation, queue provenance/identity/reconciliation, badge computation, preview row generation, and the authoritative state reducer.

```python
TargetSourceMode = Literal["filter", "queue"]
QueueOrigin = Literal["explorer", "metadata"]
QueueSourceOrigin = Literal["empty", "explorer", "metadata", "mixed"]
AppliedFilterOrigin = Literal[
    "default", "builtin", "saved", "exact_target", "manifest", "all_cdn", "manual"
]
HighlightedPresetKind = Literal["none", "delta", "cdb", "builtin", "saved", "all_cdn"]
BadgeTone = Literal["muted", "info", "accent", "danger"]
```

#### 1. `G-07` Validation & Queue Identity / Provenance

- **`is_cdb_or_sig_path(raw_path: str, asset_name: str = "", path: str = "") -> bool`**
  - Case-insensitively checks whether any of `raw_path`, `asset_name`, `path` ends with `.cdb` or `.sig`.
- **`is_cdb_or_sig_match(match: MetadataAssetMatch) -> bool`**
  - Returns `True` if `str(match.kind or "").strip().casefold() == "cdb"` OR `is_cdb_or_sig_path(getattr(match, "raw_path", ""), match.asset_name, match.path)`.
- **`queue_item_identity(match: MetadataAssetMatch) -> tuple[str, str, str, str, str, str, str]`**
  - Canonical 7-tuple dedup key including `raw_path` and `content_md5`:
    ```python
    (
        match.manifest_name.casefold(),
        match.path.replace("\\", "/").casefold(),
        str(getattr(match, "raw_path", "") or "").replace("\\", "/").casefold(),
        str(getattr(match, "content_md5", "") or "").casefold(),
        str(match.hash or "").casefold(),
        match.asset_name.casefold(),
        match.kind.casefold(),
    )
    ```
- **`queue_target_key(match: MetadataAssetMatch) -> tuple[str, str, str]`**
  - Matches `Dataminer.download_cdn_assets()`'s exact `identity_by_item_id` / `satisfied_target_keys` format (`src/dataminer.py:1585-1597`):
    ```python
    raw_or_rel = str(getattr(match, "raw_path", "") or match.path or match.asset_name)
    return (
        match.kind.casefold(),
        match.manifest_name.casefold(),
        raw_or_rel.replace("\\", "/").casefold(),
    )
    ```
- **`QueuedDownloadItem` (frozen dataclass):**
  ```python
  @dataclass(frozen=True)
  class QueuedDownloadItem:
      match: MetadataAssetMatch
      origins: frozenset[QueueOrigin]
      source_truth_version: int | None = None
  ```
  - **Provenance is NEVER parsed from `match.matched_queries` text** (prevents spoofing when a Metadata user searches the literal string `"cdn_explorer"`).
- **`merge_queued_items(existing: Sequence[QueuedDownloadItem], incoming: Sequence[MetadataAssetMatch], *, origin: QueueOrigin, source_truth_version: int | None) -> tuple[list[QueuedDownloadItem], int]`**
  - Rejects any incoming item failing `is_cdb_or_sig_match()` or with `kind not in {"asset_bundle", "sound", "movie"}` (`ValueError`, `G-07`).
  - Deduplicates by `queue_item_identity(match)`:
    - If already present: **merges `origins`** (`old.origins | {origin}`) and preserves existing `source_truth_version` (or fills it if previously `None`, updating if refreshed).
    - If new: appends `QueuedDownloadItem(match=match, origins=frozenset({origin}), source_truth_version=source_truth_version)` and increments `added`.
  - Returns `(merged_list, added_count)`.

#### 2. Queue Summary, TruthVersion Stale Check & Preview Rows

- **`DownloadQueueSummary` (frozen dataclass) + `summarize_download_queue(items: Sequence[QueuedDownloadItem], *, active_truth_version: int | None = None) -> DownloadQueueSummary`**
  - Validates every item against `is_cdb_or_sig_match()` (`G-07`).
  - Fields:
    - `count: int`, `total_bytes: int`, `explorer_count: int`, `metadata_count: int`, `manifest_count: int`
    - `by_kind: dict[str, int]` (`asset_bundle`, `sound`, `movie`)
    - `sample_names: tuple[str, ...]` (first 3 basenames)
    - `source_origin: QueueSourceOrigin` (`"empty"` | `"explorer"` | `"metadata"` | `"mixed"`)
    - `source_badge: str`: `""`, `"From Explorer"`, `"From Metadata"`, or `"From Explorer & Metadata"`
    - `capability_kind: PresetCapabilityKind`:
      - Only `asset_bundle` -> `ASSET_BUNDLE`
      - Only `sound` -> `SOUND`
      - Only `movie` -> `MOVIE`
      - Mixed or empty -> `CUSTOM`
      - **NEVER** returns `CDB` or `DELTA`.
    - `source_truth_versions: tuple[int, ...]` (sorted unique non-`None` versions present in queue)
    - `truth_version_mismatch: bool`: `True` when `active_truth_version is not None` and any queued item has `source_truth_version is not None` and `source_truth_version != active_truth_version` (or when `len(source_truth_versions) > 1`).
    - `truth_version_notice: str`: e.g. `"Queued for TruthVersion 10071800 — active TruthVersion is 10071900. Clear Queue or re-select in Explorer/Metadata before downloading."` (empty when matching).
- **`build_queue_preview_rows(items: Sequence[QueuedDownloadItem], output_dir: Path | str) -> list[tuple[str, str, str, str]]`**
  - Enforces `G-07` (`is_cdb_or_sig_match()` -> raises `ValueError`).
  - Resolves every path strictly through **`src.path_safety.resolve_output_path(output_dir, rel_path)`**:
    - Never uses naive `Path(output_dir) / match.path`.
    - If `resolve_output_path` raises `ValueError` (e.g., `..` escape, absolute path, NUL, reserved Windows device name), formats `f"[path unavailable: {exc}]"` matching `_preview_display_rows()` (`src/gui.py:637-638`).
  - Maps kinds: `"asset_bundle"` -> `"AssetBundle (.unity3d)"`, `"sound"` -> `"Audio (.acb/.awb)"`, `"movie"` -> `"Video (.usm)"`.

#### 3. Per-Target Partial-Failure & Cancellation Reconciliation

- **`QueueReconciliationResult` (frozen dataclass) + `reconcile_queue_after_run(current_queue: Sequence[QueuedDownloadItem], run_batch: Sequence[QueuedDownloadItem], summary: DatamineSummary) -> QueueReconciliationResult`**
  - Mirrors Delta's exact failure-gate contract (`src/gui.py:8283-8331`):
    - Failure gates checked: `summary.cancelled`, `summary.failed_downloads > 0`, `summary.failed_converts > 0`, `summary.content_scan_failures > 0`, `summary.asset_inventory_failures > 0`.
    - `satisfied_keys = set(getattr(summary, "satisfied_target_keys", ()) or ())`
    - `excluded_keys = set(getattr(summary, "excluded_target_keys", ()) or ())`
    - `run_identities = {queue_item_identity(item.match) for item in run_batch}`
    - **Case A — Clean full completion** (`not cancelled` AND all 4 failure counts == 0 AND `content_filtered_bundles == 0` AND `unknown_content_skipped == 0` AND no `excluded_keys`):
      - Remove every item whose `queue_item_identity(item.match) in run_identities`.
    - **Case B — Partial completion / cancellation / failure / content-excluded:**
      - Remove **ONLY** items in `run_identities` whose `queue_target_key(item.match) in satisfied_keys` AND `not in excluded_keys`.
      - If `satisfied_keys` is empty (cancelled before any target settled, or minimal mocked summary): retain all items in `run_batch` (fail-closed!).
  - Returns `QueueReconciliationResult(remaining_items=..., resolved_count=..., retained_count=..., had_unresolved=...)`.
  - Guarantee: If 8 of 10 Explorer targets succeed and 2 fail (or 3 finish before cancel), `Download Queue (2)` / `Download Queue (7)` accurately lists only the unresolved targets for immediate retry without re-downloading settled files or losing failed items.

#### 4. Authoritative State Reducer (`DownloadTabState` + `DownloadTabEvent`)

Single source of truth for the entire Download workspace right panel & action bar:

```python
@dataclass(frozen=True)
class DownloadTabState:
    mode: TargetSourceMode = "filter"
    advanced_expanded: bool = False

    # Highlighted row in preset_tree (single-click only — NEVER implies filters were applied)
    highlighted_preset_index: int | None = None
    highlighted_preset_kind: HighlightedPresetKind = "none"
    highlighted_preset_label: str = ""
    highlighted_preset_desc: str = ""

    # Actually applied filter state (populated ONLY on startup default, double-click/Apply,
    # saved recipe restore, exact target/manifest handoff, clear-all, or manual user edit)
    applied_origin: AppliedFilterOrigin = "default"
    applied_label: str = "Story Dialogue Scripts (storydata -> .json)"
    applied_detail: str = (
        "Default Unity story script filters active. Double-click any Quick Target Preset "
        "to verify and apply its filters, or expand Advanced Filters."
    )
    applied_preset_index: int | None = None
    applied_manual_modified: bool = False
```

**Reducer `reduce_download_tab_state(state: DownloadTabState, event: DownloadTabEvent, *, queue_count: int) -> DownloadTabState`:**

| Event `kind` | `mode` | `advanced_expanded` | Highlighted State | Applied State | Notes |
|---|---|---|---|---|---|
| `queue_added` (`queue_count > 0`, incl. `added == 0`) | `"queue"` | `False` | Cleared (`None`/`"none"`) | Unchanged | Activates Queue Mode even when re-sending already-queued items! |
| `queue_resumed` (`queue_count > 0`) | `"queue"` | `False` | Cleared | Unchanged | Un-parks preserved queue. |
| `queue_cleared` | `"filter"` | Unchanged | Unchanged | Unchanged | Returns cleanly to applied filters. |
| `queue_run_finished` (`queue_count > 0`) | `"queue"` | `False` | Cleared | Unchanged | Retains Queue Mode for unresolved targets after partial fail/cancel. |
| `queue_run_finished` (`queue_count == 0`) | `"filter"` | Unchanged | Unchanged | Unchanged | All queued targets resolved -> back to Filter Mode. |
| `preset_highlighted` (**Delta or CDB**, `is_special=True`) | `"filter"` | Unchanged | Set to Delta / CDB | Unchanged (Delta/CDB panel renders own text; NEVER overwrites `applied_detail`!) | Parks any active queue safely; keeps `target_summary_box` immune to Delta/CDB text leakage! |
| `preset_highlighted` (**Standard**: `builtin`/`saved`/`all_cdn`) | **Unchanged!** | Unchanged | Set to highlighted preset | **Unchanged!** | **Never parks an active queue** and **never labels unapplied preset as Active Target!** |
| `preset_applied` (`builtin` verified) | `"filter"` | Unchanged | Matches applied | `applied_origin="builtin"`, label & verified summary set, `applied_manual_modified=False` | Parks queue only when user explicitly **applies** (double-click or inline `Apply Preset`). |
| `preset_applied` (`saved` restored) | `"filter"` | Unchanged | Matches applied | `applied_origin="saved"`, saved recipe name & summary set, `applied_manual_modified=False` | Parks queue only on explicit apply. |
| `preset_all_cdn_cleared` (`__CUSTOM__` applied) | `"filter"` | `True` | Cleared | `applied_origin="all_cdn"`, `applied_label="All CDN Targets (*)"`, `applied_manual_modified=False` | Opens `▸ Advanced Filters` for manual filtering. |
| `exact_target_applied` / `manifest_sent` | `"filter"` | `True` | Cleared | `applied_origin="exact_target"` or `"manifest"`, exact source summary, `applied_manual_modified=False` | Opens `▸ Advanced Filters` (explicit "Edit Filters"). |
| `manual_filter_edit` (from manifest/bundle/file/except/literal/cdn user edit) | `"filter"` | Unchanged | Cleared | `applied_origin="manual"`, `applied_label="Manual Filters"`, `applied_manual_modified=True` | Never triggered by programmatic writes or `_validate_filters_live()`. |
| `validation_error_on_action` | `"filter"` | `True` | Unchanged | Unchanged | Auto-expands drawer so red `filter_status_label` is immediately visible. |
| `drawer_toggled` | Unchanged | `not state.advanced_expanded` (only when `mode == "filter"`) | Unchanged | Unchanged | No-op when `mode == "queue"` (`advanced_toggle_bar` is hidden). |

#### 5. `compute_advanced_filter_badge()` (Applied & Sanitized State, Fixed Saved-Recipe Priority)

Takes the **effective sanitized filters** (`mf, bf, ff, literal, cdn_path, except_filter`) + `filters_valid` + `state.applied_origin` + `state.applied_manual_modified` (NEVER the unapplied highlighted preset!).

**Strict Priority Order:**
1. `not filters_valid`: `tone="danger"`, `is_active=True`, `badge_text="Invalid filter — click to inspect"`.
2. Count active filter terms (`active_boxes = sum(bool(x) for x in (mf, bf, ff))`, `excl = len(parse_exclude_terms(except_filter))`).
3. `state.applied_origin == "saved"` and `not state.applied_manual_modified`:
   - `tone="info"`, `is_active=True`
   - `badge_text = _fmt_badge("Saved recipe", cdn_path, active_boxes, excl, literal)` -> preserves `"Saved recipe"` even when the saved recipe uses `except_filter` or `literal=True`!
4. `state.applied_origin == "builtin"` and `not state.applied_manual_modified`:
   - `tone="info"`, `is_active=True`
   - `badge_text = _fmt_badge("Preset", cdn_path, active_boxes, excl, literal)`
5. `state.applied_origin in {"exact_target", "manifest"}` and `not state.applied_manual_modified`:
   - `tone="info"`, `is_active=True`
   - `badge_text = _fmt_badge("Exact target" if origin == "exact_target" else "Manifest", cdn_path, active_boxes, excl, literal)`
6. `active_boxes == 0 and excl == 0 and cdn_path == "*" and not literal`:
   - `tone="muted"`, `is_active=False`, `badge_text="All CDN (*)"`
7. Otherwise (`manual` / `default` / modified):
   - `tone="accent"`, `is_active=True`
   - `badge_text = _fmt_badge("Custom", cdn_path, active_boxes, excl, literal)`

---

## 3. WCAG AA Contrast Palette for Badges (`>= 4.5:1` Verified)

`COLORS["accent"]` (`#9474C8`, 3.52:1 on `#FFFFFF`) and `COLORS["gold"]` (`#D7B45D`, 1.99:1 on `#FFFFFF`) are **never used for small text**. Every badge tone uses a WCAG AA/AAA-verified `(fg, bg)` pair built from existing palette tokens (`src/gui.py:440-459`), enforced by an automated relative-luminance contrast test:

| Tone / Badge | Foreground (`fg`) | Background (`bg`) | Contrast Ratio | Usage |
|---|---|---|---|---|
| `muted` | `#59506B` (darkened muted) | `#EEE9F7` (`surface_alt`) | **6.57:1** (AA/AAA) | `All CDN (*)` |
| `info` | `#39334F` (`navy`) | `#E5DDF4` (`accent_soft`) | **9.24:1** (AAA) | `Preset · ...`, `Saved recipe · ...`, `From Metadata` |
| `accent` | `#29243A` (`text`) | `#E6EFFA` (ice-blue tint) | **12.50:1** (AAA) | `From Explorer` source pill, `From Explorer & Metadata` |
| `custom` (`accent` filter badge) | `#39334F` (`navy`) | `#F4ECDC` (warm Delta tint) | **10.48:1** (AAA) | `Custom · a/ · 2 filters · Literal` |
| `danger` | `#A33F58` (`danger_hover`) | `#FDEEEF` (soft rose tint) | **5.66:1** (AA) | `Invalid filter`, TruthVersion mismatch warning |

---

## 4. `G-07` Hardening in `Dataminer.download_cdn_assets()` (`src/dataminer.py`)

Audit of all 4 live callers (`src/gui.py:5591`, `5999`, `6254`, `8259`):
- Unity Inspector (`5591`), Metadata CDN search (`5999`), Download Queue (`6254`), and Delta Update (`8259` — confirmed `src/delta_update.py` has zero `.cdb`/`.sig` targets).
- Stage A CDB acquisition uses `Dataminer.datamine()`, NEVER `download_cdn_assets()`.

**Exact `src/dataminer.py` changes inside `download_cdn_assets()`:**
1. **Pre-network fail-closed gate (right after `if not matches:` at line 1438):**
   ```python
   for match in matches:
       if is_cdb_or_sig_match(match):
           raise ValueError(
               f"Refusing to download Master Data CDB/signature target '{match.asset_name}' "
               "through standard CDN queue (G-07 isolation). Use the Master Data (CDB) panel."
           )
   ```
   Stops forged `MetadataAssetMatch(kind="asset_bundle", asset_name="masterdata_master_0003.cdb", ...)` before a single HTTP/manifest call runs.
2. **Post-manifest fail-closed gate (at line 1566, right next to `expected_class` check):**
   ```python
   if isinstance(item, CdbFile) or is_cdb_or_sig_path(
       str(getattr(item, "raw_path", "") or ""),
       str(getattr(item, "name", "") or ""),
       str(getattr(item, "path", "") or ""),
   ):
       _emit_unmatched_failed(match)
       raise ValueError(
           f"Refusing to route Master Data CDB/signature manifest entry '{getattr(item, 'name', '')}' "
           "into Unity/media pipeline (G-07 isolation)."
       )
   ```
3. **Generalize reload error & log wording (`src/dataminer.py:1512-1524, 1561-1564, 1693`):**
   - `"Reload the metadata CDN search and try again."` -> `"Refresh CDN Explorer or Metadata search for the active TruthVersion and try again."`
   - `"No files were queued. Refresh the metadata CDN search and retry."` -> `"No files were queued. Refresh CDN Explorer or Metadata search for the active TruthVersion and retry."`
   - `"[METADATA CDN] Downloading ..."` -> `"[EXACT CDN QUEUE] Downloading ..."`

---

## 5. Detailed UI & Wiring Specification

### 5.1 `src/ui/download_right_panel.py` (Pure `grid()`, Zero `src/gui.py` Imports, Zero Reparenting)

1. **Widget Construction Order inside `standard_panel` (pure `grid()`, parent-before-child):**
   - `row 0`: `queue_card` (`ttk.Frame`, `grid_remove()` initially) AND `queue_parked_bar` (`ttk.Frame`, `grid_remove()` initially) — mutually exclusive; never both mapped at once.
     - `queue_card`:
       - Row 0: `queue_source_badge_label` (`tk.Label`, WCAG pill) + `queue_headline_label` (`"Download Queue (N) · 42.8 MiB"`)
       - Row 1: `queue_detail_label` (kind breakdown + sample names + truthful all-bundle-content note when `by_kind["asset_bundle"] > 0`)
       - Row 2: `queue_version_warn_label` (`tk.Label`, danger WCAG style, `grid_remove()` unless `summary.truth_version_mismatch` is `True`)
       - Row 3: action row (`btn_queue_return` dynamically `"Return to Explorer"` when `explorer_count > 0` else `"Return to Metadata"`, + `btn_queue_clear` `"Clear Queue"`)
     - `queue_parked_bar`:
       - Col 0 (`weight=1`): `queue_parked_label` (`"Paused: Download Queue (N) · 42.8 MiB (From Explorer)"`)
       - Col 1: `btn_queue_resume` (`"Use Queue (N)"`)
       - Col 2: `btn_queue_parked_clear` (`"Clear"`)
   - `row 1`: `target_summary_box` (`ttk.LabelFrame`, text=`"Active Target"`) — mapped ONLY when `mode == "filter"`:
     - Row 0: `target_summary_title_label` (`applied_label`)
     - Row 1: `target_summary_desc_label` (`applied_detail` — NEVER fed Delta/CDB descriptions!)
     - Row 2: `selected_preset_notice_frame` (`grid_remove()` unless a **different** standard preset is highlighted without being applied):
       - Col 0 (`weight=1`): `selected_preset_notice_label` (`"Selected (not applied): <label>"`)
       - Col 1: `btn_apply_selected_preset` (`"Apply Preset"`, calls `on_apply_selected_preset`)
   - `row 2`: `advanced_toggle_bar` (`ttk.Frame`) — **HIDDEN (`grid_remove()`) whenever `queue_mode_active=True`!**
     - Col 0: `btn_advanced_toggle` (`"▸ Advanced Filters"` / `"▾ Advanced Filters"`, calls `on_toggle_advanced`)
     - Col 1 (`weight=1`, `sticky="e"`): `advanced_badge_label` (`tk.Label`, WCAG pill from `AdvancedFilterBadgeState`)
   - `row 3`: **`advanced_drawer_frame` (`ttk.Frame(standard_panel)`) constructed BEFORE its children** (`grid_remove()` initially, zero Tk reparenting!):
     - `filter_box = ttk.LabelFrame(advanced_drawer_frame, text="Target Filters", ...)` at `row=0`:
       - Existing `filter_header` (`regex_check` + `filter_status_label`), `cdn_path_combo`, `manifest_filter`, `bundle_filter`, `file_filter`
       - Row 5 (`columnspan=2`): `filter_scope_label` (`ttk.Label`, `textvariable=filter_scope_var`, `style="Muted.TLabel"`, wrapped dynamically) — visibly exposes `describe_filter_scope()`!
     - `except_box = ttk.LabelFrame(advanced_drawer_frame, text="Exclude Download Targets", ...)` at `row=1`:
       - Bound to dedicated `on_except_filter_edit` callback (NOT `on_validate_filters`!).
2. **Default Initial Filter Values:**
   - `manifest_filter_var = tk.StringVar(value=r"^storydata2_assetmanifest$")`
   - `bundle_filter_var = tk.StringVar(value=r"^storydata_\d+\.unity3d$")`
   - `initial_filter_scope = describe_filter_scope(r"^storydata2_assetmanifest$", "a/")`
3. **Combo DPI Safety & Dynamic Wraplengths:**
   - `asset_content_profile_combo` nominal `width=24` (with `sticky="ew"`, `columnconfigure(1, weight=1)`).
   - `update_wraplengths(available_width: int)` updates ALL wrapped labels (`queue_headline_label`, `queue_detail_label`, `queue_version_warn_label`, `queue_parked_label`, `target_summary_title_label`, `target_summary_desc_label`, `selected_preset_notice_label`, `filter_scope_label`, plus existing Delta/CDB/flatten labels).
4. **Explicit Tooltips (100% Wave 5A Audit Coverage):**
   - Call `bind_tooltip(...)` explicitly on `btn_queue_return`, `btn_queue_clear`, `btn_queue_resume`, `btn_queue_parked_clear`, `btn_apply_selected_preset`, `btn_advanced_toggle`, and `advanced_badge_label` — zero generic/banned phrases.

### 5.2 `src/gui.py` Single-Renderer Wiring, Focus Rescue & DPI Plumbing

1. **Left Pane (`_build_tab_download`):**
   - Add `self.btn_browse_explorer = ttk.Button(left, text="Browse in Explorer…", command=self._open_explorer_tab)` at `row=1, column=0, columnspan=2, sticky="ew", pady=(5, 0)`; move `preset_actions` to `row=2`.
   - `_open_explorer_tab()`: busy-guarded, calls `self.notebook.select(self.explorer_tab)`, and schedules focus via **`self.root.after_idle(_focus_explorer_control)`** (checks `winfo_exists()` and active tab, then focuses `search_entry` if `model is not None` else `btn_load_manifests`; zero surprise network I/O).
2. **Persistent Bottom `action_bar` (Zero Ghost Widgets, Dynamic `<Configure>` Wraplengths):**
   - **Remove `self.btn_metadata_queue` and `self.btn_clear_metadata_queue` completely** (zero unmapped ghost widgets!).
   - Keep only `self.btn_preview` (`row=0, column=0`) and `self.btn_download` (`row=0, column=1`) in `action_buttons`.
   - Bind `<Configure>` on **BOTH** `action_bar` and `action_buttons` to recompute `wraplength = max(200, action_bar.winfo_width() - action_buttons.winfo_reqwidth() - 36)` on `action_target_summary_label` and `action_preview_summary_label`.
   - Dynamic tooltip providers on `btn_preview` and `btn_download` handle CDB, Queue Mode (`From Explorer` / `From Metadata`), and Standard Filter Mode accurately.
3. **Inner Viewport Width Measurement (`_sync_right_filter_scroll` / `_resize_right_filter_content`):**
   - Measure inner width as `max(1, right_canvas.winfo_width())` (since `right_canvas` sits in column 0 next to `right_scroll` in column 1, `right_canvas.winfo_width()` automatically shrinks when `right_scroll` maps!); trigger `panel.update_wraplengths(inner_width)` whenever `right_scroll` maps or unmaps inside `_sync_right_filter_scroll`!
4. **Authoritative Projection `_render_download_workspace()`:**
   - Single method invoked by `_dispatch_download_event()` and `_set_busy(False)`:
     1. Compute `queue_summary = summarize_download_queue(self._queued_download_items, active_truth_version=self._resolve_active_truth_version_int())`.
     2. Compute `active_profile = self._active_capability_profile(queue_summary=queue_summary)` (returns Delta/CDB if special preset highlighted/override; returns `capability_profile_for_kind(queue_summary.capability_kind)` if `queue_mode_active`; else highlighted/applied standard capability).
     3. Compute `queue_mode_active = (self._download_state.mode == "queue" and queue_summary.count > 0 and active_profile.panel_mode == "standard")`.
     4. Call `panel.apply_capability(active_profile, queue_mode_active=queue_mode_active)` (hides `content_box`, `target_summary_box`, `advanced_toggle_bar`, and `advanced_drawer_frame` while `queue_mode_active=True`).
     5. Call `panel.update_queue_strip(queue_summary, mode="queue" if queue_mode_active else "filter")`.
     6. When `not queue_mode_active and active_profile.panel_mode == "standard"`:
        - Render `target_summary_box` from `self._download_state.applied_label` / `applied_detail` + optional `selected_preset_notice_frame` (`Apply Preset` button) when a different standard preset is highlighted.
        - Sync `panel.set_advanced_expanded(self._download_state.advanced_expanded, notify=False)`.
        - Run pure `filters_valid = self._validate_filters_live()` and feed **effective sanitized filters** + `applied_origin` + `applied_manual_modified` to `compute_advanced_filter_badge()` -> `panel.update_advanced_badge(...)`.
     7. Update `btn_preview` (`"Preview Queue"` vs `"Preview Targets"` / hidden in Delta) and `btn_download` (`f"Download Queue ({queue_summary.count})"` vs `"Download / Update Raw CDB"` vs `"Start Download"` / hidden in Delta).
     8. Update `_update_download_action_summary(queue_summary=queue_summary, queue_mode_active=queue_mode_active)` with its **dedicated Queue Mode branch** BEFORE any filter-staleness check!
     9. **Scroll-to-top reset** whenever `(active_profile.panel_mode, active_profile.kind, queue_mode_active)` changes -> `right_canvas.yview_moveto(0.0)`.
     10. **Ancestor `winfo_manager()` focus rescue** (`_move_focus_from_unmapped_widget`) + `_schedule_download_panel_refresh()`.
5. **Ancestor `winfo_manager()` Focus Rescue:**
   - Helper `_is_widget_effectively_visible(widget, stop_at)` walks `widget` up to `stop_at` (`root` / `notebook`), returning `False` immediately if `not widget.winfo_exists()`, `not widget.winfo_ismapped()`, or any intermediate frame has `ancestor.winfo_manager() == ""`.
   - Candidate focus targets checked in order:
     - `delta`: `[panel.delta_include_media_check, panel.btn_run_delta]`
     - `cdb`: `[panel.cdb_mode_combo, panel.btn_cdb_local_run]`
     - `standard` + `queue_mode_active`: `[panel.btn_queue_return, panel.btn_queue_clear, self.btn_download]`
     - `standard` + `filter`: `[panel.btn_apply_selected_preset, panel.btn_advanced_toggle, panel.manifest_filter_entry, panel.cdn_path_combo]`
     - Fallback: `[self.btn_browse_explorer, self.preset_tree]`
6. **Settings `TruthVersion` & `output_dir` Change Hooks (`_save_settings_from_tab`, `_reset_settings_to_default`, `_handle_ui_event("version", ...)`):**
   - If `output_dir` changed: bump `_preview_render_generation += 1`, clear `_last_queue_preview_sig = None`, clear `_last_preview = None`, clear `preview_tree`, and call `_render_download_workspace()`.
   - If `TruthVersion` changed and `self._queued_download_items` is non-empty: bump `_preview_render_generation += 1`, clear `_last_queue_preview_sig = None`, clear `preview_tree`, and call `_render_download_workspace()` so `queue_version_warn_label` immediately warns of the exact version mismatch!
7. **Programmatic Filter Trace Suppression & Dedicated Callbacks:**
   - Context manager `self._suppressing_filter_traces()` sets `self._suppress_filter_var_traces = True` (and keeps `self._applying_preset = True` for compatibility) around every programmatic filter write.
   - `_on_manual_filter_edit()` (manifest, bundle, file, `literal_search_var`, `cdn_path_combo`) and `_on_except_filter_edit()` (`except_filter_var`) both return immediately when `self._suppress_filter_var_traces` is `True`; otherwise dispatch `DownloadTabEvent(kind="manual_filter_edit")` -> `_render_download_workspace()`.
   - `_validate_filters_live()` is strictly pure: compiles effective filters, updates `filter_status_label`, returns `bool` — ZERO mode transitions!
8. **Backward-Compatible Internal Attribute Bridge:**
   - Keep `self._queued_download_items: list[QueuedDownloadItem]` as authoritative storage and expose `@property def _metadata_download_queue(self) -> list[MetadataAssetMatch]` (with setter wrapping bare `MetadataAssetMatch` lists into `QueuedDownloadItem(match, frozenset({"metadata"}), None)` so legacy test fixtures setting `app._metadata_download_queue = []` keep working effortlessly!).
9. **`QUICK_GUIDE_SECTIONS` Update (`src/gui.py:300-360`):**
   - Section 1: mention `Browse in Explorer…` in the Download tab and the explicit `From Explorer` Download Queue (`Preview Queue`, `Download Queue (N)`, `Return to Explorer`, `Clear Queue`).
   - Section 7: mention expanding `Advanced Filters` to edit CDN Path, RegEx/Literal filters, and Exclude keywords with live badge & filter-scope hint.
   - Preserve exact 8 sections / 16 labels, strict `15/15` 1:1 backticks (ONLY `DELTA_PRESET["label"]` and the 14 `PRESETS[i]["label"]`), English-only.

---

## 6. Edge-Case Verification Matrix

| # | Scenario | Expected Tempered Behavior | Automated Test |
|---|---|---|---|
| 1 | Single-click a standard preset while Queue Mode is active | Highlights preset row only; **does NOT park active Queue**; `Download Queue (N)` & `Preview Queue` stay active. | `test_download_handoff.py`, `test_preset_capabilities_and_ui.py` |
| 2 | Single-click a standard preset in Filter Mode (without applying) | Applied filters & badge stay truthful (no fake `"Preset"` label!); `target_summary_box` shows `"Selected (not applied): <label>"` + inline **`Apply Preset`** button. | `test_download_handoff.py`, `test_preset_capabilities_and_ui.py` |
| 3 | Double-click / click `Apply Preset` on a Saved recipe with `except_filter` & `literal=True` | Parks any queue; badge reads **`Saved recipe · ... · 1 excl. · Literal`** (NOT `"Custom"`!). | `test_download_handoff.py` |
| 4 | Single-click **Delta Update** or **Master Data (CDB)** while Queue Mode is active | Switches immediately to Delta/CDB panel; parks queue non-destructively; Delta/CDB descriptions NEVER leak into `target_summary_box` when switching back! | `test_preset_capabilities_and_ui.py` |
| 5 | Explorer sends **1** file -> return to Explorer -> send **2nd** file -> re-send same 2 files (`added == 0`) | Accumulates `1 -> 2` cleanly; re-sending (`added == 0`) still activates Queue Mode & un-parks if parked; never overwrites hidden filters. | `test_download_handoff.py`, `test_explorer_tab.py`, `test_gui_settings_and_presets.py` |
| 6 | Metadata search for literal text `"cdn_explorer"` queued to Download | `QueuedDownloadItem.origins == frozenset({"metadata"})` -> badge says **`From Metadata`** (cannot spoof `From Explorer`!). Adding same item from Explorer merges origins -> **`From Explorer & Metadata`**. | `test_download_handoff.py` |
| 7 | Queue run with partial failure (3 of 5 settled in `satisfied_target_keys`, 2 failed) or cancel | `_set_busy(False)` does NOT clobber Queue Mode; `_done()` reconciles per target -> `Download Queue (2)` stays active in Queue Mode with exact 2 unresolved targets retryable! | `test_download_handoff.py`, `test_gui_settings_and_presets.py` |
| 8 | `Preview Queue` clicked -> then user toggles mode, adds/clears item, or changes `output_dir` | Queue preview uses batched `_populate_preview_tree()` + `resolve_output_path()`; `_update_download_action_summary()` preserves valid queue preview without filter-staleness wipe; any queue/mode/`output_dir` mutation bumps `_preview_render_generation` and clears stale rows. | `test_download_handoff.py`, `test_gui_settings_and_presets.py` |
| 9 | Settings changes `TruthVersion` while items are queued | `DownloadQueueSummary.truth_version_mismatch == True`; danger warning banner appears in `queue_card`; `Preview Queue` cleared; `Download Queue (N)` warns explicitly before running. | `test_download_handoff.py`, `test_gui_settings_and_presets.py` |
| 10 | Forged `.cdb`/`.sig` passed to `Dataminer.download_cdn_assets()` with `kind="asset_bundle"` | Rejected fail-closed BEFORE any manifest fetch AND at post-manifest gate (`ValueError`, `G-07`); Delta and Stage A CDB unaffected. | `test_download_handoff.py`, `test_cdb_acquisition.py` |
| 11 | Invalid regex in collapsed `▸ Advanced Filters`, user clicks `Preview Targets` / `Start Download` | Reducer dispatches `validation_error_on_action` -> auto-expands drawer; `_validate_filters_live()` stays pure; badge shows WCAG-passing danger style. | `test_gui_settings_and_presets.py` |
| 12 | Collapse drawer / clear queue while focus is inside drawer or queue button | Ancestor `winfo_manager()` focus rescue moves focus immediately on the same tick to a visible control; scroll resets to top on `queue_mode_active` toggle. | `test_preset_capabilities_and_ui.py` |
| 13 | Real Tk `980x680` @ 150% DPI (`tk scaling 2.0`) across all states | Zero clipping on `action_bar` (`btn_download.winfo_x() + winfo_width() <= 980`), `reqwidth <= 980`, `advanced_toggle_bar` hidden in Queue Mode, all WCAG contrast >= 4.5:1, 100% Wave 5A explicit tooltip compliance. | `test_preset_capabilities_and_ui.py` |

---

## 7. File & Test Impact Inventory

| File | Change Type | Exact Scope |
|---|---|---|
| `src/download_handoff.py` | **NEW** | Pure headless module: `QueuedDownloadItem`, `is_cdb_or_sig_path`, `is_cdb_or_sig_match`, `queue_item_identity`, `queue_target_key`, `merge_queued_items`, `DownloadQueueSummary`, `summarize_download_queue`, `build_queue_preview_rows` (`resolve_output_path`), `reconcile_queue_after_run`, `DownloadTabState`, `DownloadTabEvent`, `reduce_download_tab_state`, `AdvancedFilterBadgeState`, `compute_advanced_filter_badge`, WCAG badge style table. |
| `src/dataminer.py` | **MODIFY** | Fail-closed pre-network & post-manifest `G-07` `.cdb`/`.sig` / `CdbFile` gates in `download_cdn_assets()` + source-neutral reload error & log wording. |
| `src/ui/download_right_panel.py` | **MODIFY** | Parent-before-child `advanced_drawer_frame` (default collapsed) + `filter_scope_label`, `advanced_toggle_bar` (hidden in Queue Mode) + WCAG badge, `queue_card` (with TruthVersion warning) + `queue_parked_bar`, `target_summary_box` + `selected_preset_notice_frame` (`Apply Preset`), non-leaky default filters, `width=24` combo, full `update_wraplengths()`, explicit `bind_tooltip()` coverage. |
| `src/gui.py` | **MODIFY** | Single reducer + `_render_download_workspace()`, remove ghost `btn_metadata_queue`/`btn_clear_metadata_queue`, Left-Pane `Browse in Explorer…` (`after_idle` focus), `action_bar`/`action_buttons` `<Configure>` wraplengths, Queue Mode branch in `_update_download_action_summary()` + batched `Preview Queue` + `_preview_render_generation` bumps, per-target queue reconciliation in `_download_metadata_queue._done()`, `_set_busy(False)` queue-safe re-projection, `_suppressing_filter_traces()` + dedicated `_on_except_filter_edit()`, `Save Preset…` queue guard, Settings `TruthVersion`/`output_dir` invalidation hooks, ancestor `winfo_manager()` focus rescue, scroll-to-top on `queue_mode_active`, `QUICK_GUIDE_SECTIONS` updates. |
| `tests/test_download_handoff.py` | **NEW** | Exhaustive headless suite for `src/download_handoff.py`, `Dataminer.download_cdn_assets()` `G-07` forged-`kind` rejection, `resolve_output_path` traversal containment, WCAG >= 4.5:1 badge contrast, reducer transitions, provenance spoof immunity, origin merge, TruthVersion mismatch, and per-target partial-failure reconciliation. |
| `tests/test_explorer_tab.py` | **MODIFY** | Update `single_standard` handoff assertions (`465-474`, `846-888`) to unified queue handoff (keeping `cdb_only`, mixed CDB stripping, `>500` confirm); add `_open_explorer_tab()` `after_idle` focus tests. |
| `tests/test_gui_settings_and_presets.py` | **MODIFY** | Replace legacy `btn_metadata_queue` mock assertions (`998-1018`) with Stage 3 queue projection & `btn_download` CTA checks; add Queue Mode `Preview Queue` / `Start Download` / partial-failure retry / `TruthVersion` mismatch / `output_dir` invalidation / `Save Preset…` guard / `added == 0` re-activation / invalid-regex auto-expand tests. |
| `tests/test_preset_capabilities_and_ui.py` | **MODIFY** | Update `_make_fake_panel` / `_make_capability_app` (removing ghost `btn_metadata_queue`/`btn_clear_metadata_queue` setup); add tests for highlighted-vs-applied preset separation, `Apply Preset` button, Delta/CDB text non-leakage, `advanced_toggle_bar` hidden in Queue Mode, ancestor `winfo_manager()` focus rescue, `G-12` `_set_busy` round-trip, Wave 5A 100% explicit tooltip audit, and real-Tk `980x680` @ 150% DPI geometry checks. |
| `tests/test_quick_guide_dialog.py` & `tests/test_gui_localization.py` | **MODIFY** | Assert Stage 3 keywords (`Browse in Explorer`, `Download Queue`, `Advanced Filters`) while enforcing strict `15/15` 1:1 backticks, `8` sections / `16` labels, and English-only guard. |
| `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md` | **MODIFY** | Sync version `1.0.114` -> `1.0.115` and owning documentation per `AGENTS.md`. |

---

## 8. Execution & Verification Sequence

1. **Branch from live `origin/main` (`2aa7c55b`, `v1.0.114`):**
   - `git fetch origin && git checkout -b feat/explorer-ux-stage3-1.0.115 origin/main`
   - Confirm `src/__init__.py` is `1.0.114` before bumping to `1.0.115`.
2. **Implement in dependency order:**
   1. `src/download_handoff.py` + `src/dataminer.py` (`G-07` gates + generalized wording) + `tests/test_download_handoff.py`.
   2. `src/ui/download_right_panel.py` (parent-before-child drawer, queue card/parked bar, Active Target + Selected notice, WCAG badges, wraplengths, tooltips).
   3. `src/gui.py` (single reducer + `_render_download_workspace()`, ghost widget removal, Left-Pane Explorer bridge, Preview Queue + reconciliation + TruthVersion hooks, focus rescue, `QUICK_GUIDE_SECTIONS`).
   4. Update existing tests (`test_explorer_tab.py`, `test_gui_settings_and_presets.py`, `test_preset_capabilities_and_ui.py`, `test_quick_guide_dialog.py`, `test_gui_localization.py`).
   5. Sync `1.0.115` across `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, and `docs/ledger/DELTA_AND_GUI.md`.
3. **Mandatory Verification Gates:**
   - Bytecode compile, version & import-boundary check:
     ```bash
     python -m compileall -q src tests pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py
     python -c "import src, src.download_handoff, src.ui.download_right_panel, src.gui; assert src.__version__ == '1.0.115'"
     ```
   - Static boundary checks: zero `tkinter` in `src/download_handoff.py`; zero `src.gui` / `pack(` / `place(` in `src/ui/download_right_panel.py`; zero ghost `btn_metadata_queue` / `btn_clear_metadata_queue` in `src/gui.py`.
   - Focused Stage 3 test suite:
     ```bash
     python -m unittest tests.test_download_handoff tests.test_explorer_tab tests.test_preset_capabilities_and_ui tests.test_gui_settings_and_presets tests.test_quick_guide_dialog tests.test_gui_localization tests.test_scroll_helper tests.test_cdb_acquisition tests.test_preset_store tests.test_preset_resolver tests.test_delta_update tests.test_metadata_asset_links -q
     ```
   - Full CI-equivalent discovery suite:
     ```bash
     KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ python -m unittest discover -s tests -q
     ```
4. **Open focused PR & verify exact-head CI** on both `Validate (windows-latest)` and `Validate (ubuntu-latest)` before merge.
