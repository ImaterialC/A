# PR #168 — Independent Adversarial Audit

**Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`  
**PR:** [#168 — Explorer UX Stage 3](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/168)  
**Exact audited head:** `864855d9e53792db002ad5efed960e1c195b4e6f`  
**Exact base:** `8f4fdce8da260341c0b401a6a17a7ca6e6bf257c`  
**Authoritative requirements:** [EXPLORER_UX_STAGE3_PLAN.md, Rev 2, pinned at `dd64aadca`](https://github.com/ImaterialC/Kyouka-Reference/blob/dd64aadca/EXPLORER_UX_STAGE3_PLAN.md)  
**Audit date:** 2026-12-14 (Asia/Jakarta)  
**Scope:** Read-only source inspection and exact-head GitHub Actions evidence. No repository files were changed.

## Verdict: **POLISH REQUIRED**

**Confirmed findings:** **P0: 0 | P1: 1 | P2: 1.** The five specified G-07 isolation boundaries are present and correctly ordered for the inspected code paths; the queue reducer, partial-failure reconciliation and busy-unlock ordering largely implement Rev 2. However, **both exact-head CI platforms fail their full unit suite due to the same regression**, and a preset-selection transition is left unhandled. Do **not** approve until the CI blocker is resolved and the regression suite is green.

**Confidence:** High for source wiring and CI facts; medium for interactive GUI behavior. A Windows real-Tk 980×680 / scaling-2.0 CI test passed, but an independent local live-Tk run and a complete locally executed headless suite were not possible (see Verification).

## Actionable findings

### P1 — Full Ubuntu and Windows CI fail in Settings reset path

**Evidence**

- [`src/gui.py:6740–6754`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6740-L6754): `_reset_settings_to_default()` unconditionally executes `self.version_var.set(...)` at **line 6751**.
- [`tests/test_cdb_master_adapter.py:1673–1687`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/tests/test_cdb_master_adapter.py#L1673-L1687): the existing CDB/provider-cache regression invokes the reset method on a minimally constructed app fixture without `version_var`.
- [Exact-head Actions run `49143782119`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49143782119): **Ubuntu** `851 tests`, `errors=1`, `skipped=44`; **Windows** `851 tests`, `errors=1`, `skipped=25`. Both fail `test_reset_settings_and_dataminer_provider_switch_invalidate_cached_mdb` with `AttributeError: 'KyoukaAssetExplorerApp' object has no attribute 'version_var'`, from `src/gui.py:6751`.
- Both jobs passed dependency installation, Python compilation, and GUI import before the failing **Run unit tests** step. This failure is **different from the older `test_db_updater` Windows process-serialization failure mentioned in the PR description**.

**Impact:** The exact PR head is red on both required platforms; the existing provider-cache reset regression no longer completes. The observed failure is in a headless fixture; this evidence **does not** by itself prove that a normally initialized live GUI lacks `version_var`.

**Required correction:** Make the version-widget update conditional on the widget actually existing (while always updating `self.settings`), or explicitly initialize the widget in the headless fixture. Prefer a robust reset implementation that supports existing headless callers. Add/retain an assertion covering reset without `version_var`, then rerun the **full** cross-platform CI, not just the Stage 3 focused tests.

### P2 — Clearing Quick Target selection leaves stale highlighted state and special-panel projection

**Evidence**

- [`src/gui.py:2044–2045`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L2044-L2045): preset `Treeview` emits `<<TreeviewSelect>>` to `_on_preset_selected`.
- [`src/gui.py:7232–7249`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7232-L7249): when `self.preset_tree.selection()` is empty, the handler simply `return`s; it does not emit `selection_cleared` or disable selection-dependent actions.
- [`src/download_handoff.py:217–248`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L217-L248): the reducer explicitly supports `selection_cleared`, but the empty-selection event never reaches it via this handler.
- [`src/gui.py:6958–6976`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6958-L6976) and [`7108–7150`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7108-L7150): active capability and selected-not-applied notice are projected from reducer-highlight state, not the actual empty tree selection.

**Reproduction from control flow:** Select a standard Quick Target row (or Delta/CDB), then clear selection by a user-driven `Treeview` selection change. The empty-selection handler returns without updating state. A standard preset can remain advertised as **“Selected (not applied)”**; a special Delta/CDB panel can remain the projected panel even when no preset row is selected. Programmatic queue resume separately clears reducer state and is not the failing path.

**Correction:** Dispatch `DownloadTabEvent('selection_cleared')` on an actual empty selection, with appropriate selection-action state restoration; avoid dispatch when busy-state rejection is intended. Cover standard and special presets, including a parked queue. The reducer already has the required event.

## G-07 — Five-boundary isolation audit

| Boundary | Exact source evidence | Verdict |
|---|---|---|
| **1. Explorer plan partition** | [`src/cdn_explorer_tree.py:869–925`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/cdn_explorer_tree.py#L869-L925): checks `is_cdb_or_sig`, `kind == 'cdb'` and suffix; CDB-only has `cdb_only` action; mixed selections strip CDB/SIG with a warning. | **PASS** |
| **2. Explorer-to-Metadata conversion** | [`src/cdn_explorer_tree.py:928–956`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/cdn_explorer_tree.py#L928-L956): raises on CDB/SIG and unsupported kinds before creating `MetadataAssetMatch`. | **PASS** |
| **3. Queue summary / preview** | [`src/download_handoff.py:27–41`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L27-L41), [`109–162`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L109-L162): `validate_queue_match()` rejects `kind='cdb'`, `.cdb`, `.sig` or unsupported kinds; summary and preview validate every item. Preview uses `resolve_output_path()` with a safe unavailable-path message. | **PASS** |
| **4. Dataminer pre-network input gate** | [`src/dataminer.py:1420–1460`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L1420-L1460): validates **all** `matches` before constructing `RobustDownloader` or fetching manifests. A forged `kind='asset_bundle'` with CDB/SIG path/name is rejected. | **PASS** |
| **5. Dataminer post-manifest gate** | [`src/dataminer.py:1569–1581`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L1569-L1581): rejects `CdbFile` and `.cdb`/`.sig` `raw_path`/`name`/`path` on the resolved item, before classification and the pipeline call at [`1705–1721`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L1705-L1721). Downloader is closed by `finally` at [`1616–1617`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L1616-L1617). | **PASS** |

**Stage A CDB and Delta regression checks:** Stage A uses the distinct `dm.datamine()` path at [`src/gui.py:9832–9846`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L9832-L9846) and does not enter `download_cdn_assets()`. Delta uses `ManifestTarget.to_metadata_match()` at [`src/delta_update.py:188–200`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/delta_update.py#L188-L200) and standard exact CDN downloader at [`src/gui.py:8296–8349`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L8296-L8349). Exact-head CI reports existing CDB/Delta focused cases **passing**, including `test_cdb_manifest_filter_matches_only_masterdata_assetmanifest`, `test_cdb_toggle_sync_off_on_off`, `test_legacy_delta_scope_badge_and_execution_compatibility`, and `test_delta_content_filtered_bundles_stay_pending_while_satisfied_targets_resolve`. These checks support **no detected execution-contract regression** in these paths, not an end-to-end CDN network guarantee.

## Queue, reducer, preset and lifecycle wiring

| Contract | Evidence | Assessment |
|---|---|---|
| **Seven-field exact identity and explicit origin** | [`src/download_handoff.py:48–89`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L48-L89): 7-field key includes raw path and MD5; `origins` is explicit rather than parsed from `matched_queries`. | **PASS** |
| **Highlighted vs. applied preset** | [`src/download_handoff.py:191–260`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L191-L260): standard highlight does not change applied state or park queue; explicit application and manual edits return to filter mode; Delta/CDB highlight parks queue. [`src/gui.py:7232–7330`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7232-L7330) dispatches highlight; [`7333–7433`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7333-L7433) applies built-in preset after verification. | **PASS except P2 empty-selection path** |
| **Single authoritative projection** | [`src/gui.py:6993–7009`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6993-L7009) dispatches reducer events and preview invalidation; [`7108–7178`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7108-L7178) renders queue/filter panels, applied target, selected notice, badges, footer CTA. | **PASS** |
| **Per-target cancellation and partial failure** | [`src/download_handoff.py:171–189`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L171-L189): clean runs remove run identities; partial/cancelled/failed/filtered runs remove only satisfied, non-excluded keys. [`src/gui.py:6276–6315`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6276-L6315) snapshots batch and reconciles before `queue_run_finished` rendering. | **PASS** |
| **Busy-unlock ordering (`G-12`)** | [`src/gui.py:8688–8754`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L8688-L8754): `_set_busy(False)` re-renders without reselecting preset; [`9054–9096`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L9054-L9096): unlock happens before `on_done`, after which queue `_done()` reconciles and dispatches final state. An unresolved queue is never automatically cleared by the intermediate unlock render. | **PASS by source ordering** |
| **Preview Queue and invalidation** | [`src/gui.py:6982–7009`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6982-L7009) clears key/rows and bumps generation for meaningful mode/queue events; [`9286–9336`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L9286-L9336) batches rows, guards stale callbacks and stores output-directory signature; [`8566–8582`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L8566-L8582) protects Queue Preview from Filter Preview's stale-row wipe; [`6699–6707`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6699-L6707) and [`6748–6754`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6748-L6754) invalidate on Settings output/TruthVersion changes. | **PASS by inspected transitions** |
| **Removed ghost references** | Exact-token check of complete `src/gui.py`, changed `tests/test_explorer_tab.py`, `tests/test_gui_settings_and_presets.py`, `tests/test_preset_capabilities_and_ui.py`, and `tests/test_download_handoff.py`: **no callers** of `_sync_download_capability_ui`, `_refresh_metadata_queue_controls`, `_selected_preset_entry`, `btn_metadata_queue`, `btn_clear_metadata_queue`. | **PASS in inspected files** |

**Note:** `_start_preview(confirm_download=True)` does not trigger download when Queue Mode is active ([`src/gui.py:9321–9336`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L9321-L9336)); this is safe, consistent with explicit no-auto-download handoff. The searched GUI contains **no caller** passing `confirm_download=True`, so this is *not* raised as a defect.

## Tk 8.6, DPI, focus and WCAG

- **Geometry manager discipline — PASS (static):** `src/ui/download_right_panel.py` uses `grid()`/`grid_remove()`; inspection found zero `pack()`/`place()` calls in that module. [`ui/download_right_panel.py:1124–1147`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/ui/download_right_panel.py#L1124-L1147) constructs `advanced_drawer_frame` before child `filter_box`/`except_box` (see also [`1235–1252`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/ui/download_right_panel.py#L1235-L1252)). No GUI/PIL/UnityPy import in that UI module or the headless queue module.
- **Row stacking — PASS for implemented cases; residual coverage caveat:** [`ui/download_right_panel.py:272–335`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/ui/download_right_panel.py#L272-L335) measures button requested widths and stacks parked-queue, selected-not-applied and advanced-toggle rows on narrow available width. The separate **queue-card Return/Clear buttons** at [`1092–1098`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/ui/download_right_panel.py#L1092-L1098) are fixed on one row; exact-viewport Windows CI geometry assertions passed, but test narrower-than-980 widths or longer localized button text before asserting a universal no-clipping guarantee.
- **DPI and scrolling — PASS with platform limit:** [`src/gui.py:2092–2128`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L2092-L2128) uses the *inner canvas* width and schedules scrollbar remeasure; [`2355–2401`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L2355-L2401) binds footer rewrap to both action-bar and action-button configure. [`tests/test_preset_capabilities_and_ui.py:2326–2379`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/tests/test_preset_capabilities_and_ui.py#L2326-L2379) sets `980x680` and `tk scaling 2.0`, checks action containment, and **passed on Windows** exact-head CI; Ubuntu headless display skipped real-Tk tests.
- **Focus rescue — PASS by source:** [`src/gui.py:7063–7095`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7063-L7095) traverses widget ancestors, checks mapping and geometry-manager state, then selects a visible focus candidate after panel transition.
- **WCAG small-text badges — PASS, independently recalculated in sandbox:** [`ui/download_right_panel.py:86–97`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/ui/download_right_panel.py#L86-L97) has foreground/background contrast ratios **muted 6.33:1**, **info 9.08:1**, **accent 12.85:1**, **custom 10.16:1**, **danger 5.47:1** by the WCAG relative-luminance calculation; all are **≥ 4.5:1**. Ratios here were independently computed from the actual head color tokens (not copied from the plan's approximate table).

## Verification record and limits

| Check | Result | Source / limitation |
|---|---|---|
| Exact head/base comparison | **Verified** | GitHub compare: one commit (`864855d9`) ahead of `8f4fdce8`, 16 changed files. |
| `tests/test_download_handoff.py` (8 tests) | **8/8 PASS, Ubuntu CI; 8/8 PASS, Windows CI** | [Exact-head Actions run `49143782119`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49143782119); each of `test_badge_priority`, `test_guard_after_resolution_closes_session`, `test_guard_before_network_and_queue_operations`, `test_identity_origin_and_version`, `test_partial_and_cancelled_runs_do_not_drop_unresolved_targets`, `test_preview_containment_and_media`, `test_reducer_highlights_parking_and_resume`, `test_wcag_badge_contrast` reported `ok`. |
| Full unit suite | **FAIL, both platforms** | The P1 regression above; 851 tests each, one identical error. |
| Real Tk 980×680, scaling 2.0 | **PASS, Windows CI** | `test_stage3_tk_inner_viewport_and_busy_transitions`; display-dependent real Tk skipped on Ubuntu. |
| Direct sandbox run of repo `tests/test_download_handoff.py` | **NOT RUN: source checkout unavailable** | `tests/test_download_handoff.py` is available **upstream**, but not as a local sandbox checkout; sandbox `git ls-remote` could not resolve `github.com`, and app dependencies (notably UnityPy) were absent. GitHub CI results above are a **separate, directly observed** execution, not presented as local results. |
| Independent sandbox numeric check | **PASS** | Executed WCAG relative-luminance calculator on the five source badge pairs; all ≥ 4.5:1. |
| Direct CDN or real user-data download | **NOT RUN** | Read-only audit; no CDN transfer, manifests, Settings or output files modified. |

## Required before approval

1. **P1:** Fix `src/gui.py:6751` headless Settings-reset compatibility and obtain **green full `851`-test-class equivalent** results on both `ubuntu-latest` and `windows-latest` for the updated head.
2. **P2:** Handle user-driven empty `Treeview` selection with reducer `selection_cleared`; add an explicit test for clearing standard and Delta/CDB highlighted rows, including a parked queue.
3. Reconfirm Stage A CDB and Delta regression tests, `tests/test_download_handoff.py`, and the Windows real-Tk `980x680` / scaling-2.0 checks after the corrections. Treat the currently passing focused checks as supporting evidence, **not** a substitute for the full CI gate.

**Final decision: POLISH REQUIRED.** No P0 isolation bypass was identified in the inspected entry points. The immediate blocker is the **reproduced cross-platform CI failure**, with one separately verified preset-state UI defect to polish.
