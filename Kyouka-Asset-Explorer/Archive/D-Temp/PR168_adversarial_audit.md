# PR #168 — Adversarial Read-Only Code Audit

**Repository:** [`ImaterialC/Kyouka-Asset-Explorer-Beta`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta)  
**PR:** [#168 — Explorer UX Overhaul Stage 3](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/168)  
**Reviewed head:** `864855d9` (`feat/explorer-ux-stage3-1.0.115`; target `v1.0.115`)  
**Compared base:** `8f4fdce8da260341c0b401a6a17a7ca6e6bf257c`  
**Reference contract:** [Stage 3 Plan, Rev 2](https://github.com/ImaterialC/Kyouka-Reference/blob/main/EXPLORER_UX_STAGE3_PLAN.md)  
**Audit date:** 2026-12-14  
**Mode:** Read-only; no repository modification, PR comments, pushes, or external downloads.

## Executive verdict

**Request changes before merge** for the two exact-identity/completion defects and the version-cache invalidation defect. The UI overhaul has meaningful safeguards, but these defects can violate the central promise that a queued file is *the exact manifest target selected* and that unresolved targets remain retryable.

| Severity | Findings | IDs |
|---|---:|---|
| P0 | 0 | — |
| P1 | 3 | F-01, F-02, F-03 |
| P2 | 2 | F-04, F-05 |

**Important qualification:** This is an independently inspected, **static** audit of the pinned GitHub source, diff and available tests. It is **not** a claim that the full suite or an interactive Tk session was executed here. The PR description reports **245 focused tests passed** and a real Tk geometry run; those are author-reported, not independently reproduced in this audit. Issues are identified against the reviewed head, including paths that may originate in earlier code but remain relevant to Stage 3's new guarantees.

### Scope and evidence method

- Confirmed the `8f4fdce8` → `864855d9` comparison is **one commit modifying/adding 16 files**, with principal changes in `src/download_handoff.py`, `src/dataminer.py`, `src/ui/download_right_panel.py`, and `src/gui.py`.
- Read the complete 286-line `src/download_handoff.py`; inspected the exact affected GUI, data-miner, UI, settings, safety and test ranges. Read `src/gui.py` using bounded ranges rather than trusting truncated monolithic excerpts.
- Obtained the commit's recursive tree (**65 Python files under `src/`, 56 under `tests/`**). Scanned **all 121** against the five removed names. The large GUI was separately scanned in bounded sections covering `1–10650`.
- Used the Rev 2 plan as a behavioral contract. Inspected the headless regression tests, source of `DatamineSummary.satisfied_target_keys`, live `_set_busy()` and queued `done/error/version` dispatch, and the 980×680 Tk regression test.

## Findings (ordered by impact)

### F-01 — P1 — Newly detected TruthVersion does not invalidate the cached Dataminer

**Locations:**

- [`src/gui.py:6212–6226`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6212-L6226) — `_resolve_active_truth_version_int()` and `_set_detected_truth_version()`.
- [`src/gui.py:9193–9212`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L9193-L9212) — `_get_dataminer()` cache/reuse condition.
- [`src/gui.py:1855–1876`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L1855-L1876) and [`src/gui.py:9244–9248`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L9244-L9248) — user-triggerable redetection and result handling.
- [`src/gui.py:6276–6302`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6276-L6302) — queue run uses the returned miner.

**Failure scenario:** With **automatic** version selection (`settings.version is None`), the application first creates and caches `self._dm` at TruthVersion `V1`. The user double-clicks the displayed TruthVersion and detection returns `V2`. `_set_detected_truth_version(V2)` updates `version_var`, invalidates the preview and rerenders, so queue badges now compare against `V2`. However, `_get_dataminer()` only recreates a cached miner when **`self.settings.version is not None` and the versions differ**. In automatic mode, that condition is permanently false: `self._dm.version` can remain `V1`. A subsequent queue, metadata search, preset verification, or download can resolve manifests for `V1` while the UI represents `V2` as active.

**Why it matters:** A fresh item selected or labelled as `V2` is not assured to be resolved against `V2`. This undermines the TruthVersion freshness check, and failure messages can misleadingly tell users to reselect from the active version even though the data miner itself is stale.

**Recommended correction:** Introduce one authoritative *effective resolved TruthVersion* used both for UI comparison and miner construction. On detected-version change, either discard `self._dm` under `_dm_lock` or compare its `version` against the newly resolved version even when `settings.version is None`. Ensure in-flight workers are not mutated; replace cached instances only for subsequent runs.

**Targeted regression:** Create a fake miner at `V1`, emit a successful redetection to `V2` with auto version settings, then assert the next `_get_dataminer()`/queue run uses `V2` and a queued `V1` item is flagged stale. Cover pinned-version mode separately so redetection does not silently override the pinned setting.

### F-02 — P1 — Manifest resolution ignores `raw_path` and `content_md5` from the promised seven-field identity

**Locations:**

- [`src/download_handoff.py:48–55`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L48-L55) — seven-field queue identity includes both fields.
- [`src/dataminer.py:1529–1558`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L1529-L1558) — actual post-manifest candidate predicates.
- [`src/dataminer.py:1560–1591`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L1560-L1591) — accepted candidate and narrower `seen` identity.
- [`src/metadata_asset_links.py:48–62`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/metadata_asset_links.py#L48-L62) — source record fields and field-2 digest semantics.

**Failure scenario:** Enqueue a previously discovered `MetadataAssetMatch` carrying `content_md5="old_digest"` and `raw_path="old/raw/key"`. The latest manifest exposes one candidate with the **same** `asset_name`, `path`, `size`, and `hash`, but a **different** `content_md5` and/or underlying raw path. The candidate passes all checks at `1529–1558`: only name, optional size, pool token/hash, and output path are compared. The run downloads the different manifest object instead of failing closed and asking for a new Explorer/Metadata selection. Also, multiple queue entries that differ only by content MD5 can be represented separately by the new seven-field key but be collapsed by the four-field `seen` set in the miner.

**Why it matters:** Queue storage/deduplication treats the attributes as authoritative identity while its execution path does not. The mismatch is particularly important across version changes or regenerated manifests, precisely the conditions the Stage 3 plan intends to guard.

**Recommended correction:** At resolution, compare `match.raw_path` to the candidate's *canonical raw CDN path* when populated and compare `match.content_md5` to the manifest's field-2 content MD5 when available; reject mismatches before `_run_pipeline()`. Clarify media-manifest exceptions (their digest is intentionally absent). Make the resolved-target deduplication key consistent with the executor's full contract or explicitly fail on a conflicting duplicate. Do not confuse the CDN pool URL token (`hash`) with the content MD5.

**Targeted regression:** Mock a one-entry manifest where name, relative path, size and pool token match but MD5 or raw CDN path differs; expect a fail-closed `ValueError`, **no** `_run_pipeline()`, and no item consumed from the queue. Add a same-display-path/distinct-digest collision test.

### F-03 — P1 — Partial-failure reconciliation can mark distinct seven-field queue targets complete through one three-field key

**Locations:**

- [`src/download_handoff.py:48–61`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L48-L61) — distinct `queue_item_identity()` vs non-injective `queue_target_key()`.
- [`src/download_handoff.py:171–188`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L171-L188) — entire completion/retry calculation.
- [`src/dataminer.py:1583–1605`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L1583-L1605) and [`src/dataminer.py:3345–3350`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/dataminer.py#L3345-L3350) — executor's three-field per-item telemetry mapping.
- [`src/gui.py:6304–6307`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6304-L6307) — GUI applies resulting removals.

**Failure scenario:** The queue contains items **A** and **B** from one manifest sharing `kind`, `manifest_name`, and `raw_path`, but with **different `hash` or content MD5** (the seven-field key explicitly permits this). A partial run satisfies **A**, fails **B**, and reports `failed_downloads > 0` plus A's three-field `satisfied_target_key`. Because `queue_target_key(A) == queue_target_key(B)`, lines `181–185` place **both distinct seven-field identities** into `done`. The GUI then removes **both**, so the failed **B** disappears instead of remaining retryable.

This is reproducible directly at the pure function boundary with two `QueuedDownloadItem`s differing only by `hash`, and `DatamineSummary(failed_downloads=1, satisfied_target_keys=[queue_target_key(A)])`. The current regression [`tests/test_download_handoff.py:94–111`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/tests/test_download_handoff.py#L94-L111) uses distinct raw paths and therefore does **not** exercise the collision.

**Why it matters:** It is a data-loss bug in the queue's state (not necessarily deleted bytes), directly violating the Rev 2 guarantee that unresolved targets are retained for retry. It can also arise from one target returning an excluded key when another with the same three-key is satisfied.

**Recommended correction:** Carry a correlation ID that is injective over the queued run batch through candidate resolution and all `satisfied`/`excluded` completion records. Reconcile using the original seven-field identity, or reject/coalesce ambiguous collisions **before** executing them and never treat one three-field result as proof of multiple successes. Avoid changing `queue_target_key()` on one side alone; the producer and consumer must evolve together.

**Targeted regression:** Two 7-key-distinct objects with one 3-key collision, one successful and one failed, plus exclusion/cancellation variants. Assert only the truly satisfied object leaves the queue. Confirm that clean full completion and distinct paths still work.

### F-04 — P2 — Empty preset-tree selection leaves an old highlighted special preset and command state

**Locations:**

- [`src/gui.py:7232–7262`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7232-L7262) — `if not selection: return` skips clearing the reducer and control states.
- [`src/gui.py:6958–6976`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6958-L6976) — highlighted Delta/CDB drives active capability.
- [`src/download_handoff.py:243–246`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/download_handoff.py#L243-L246) — reducer already has `selection_cleared`.
- [`src/gui.py:2043–2045`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L2043-L2045) — Treeview selection-change binding.

**Failure scenario:** Select the Delta preset, then clear the Treeview selection (for example, a deselection event or programmatic `selection_remove()` without a separate explicit reducer event). `<<TreeviewSelect>>` arrives with `selection()==()`. `_on_preset_selected()` returns immediately; `highlighted_preset_kind` remains `"delta"`, `_active_capability_profile()` still returns Delta, and `btn_run_delta` may remain enabled even though no row is highlighted. The same stale state is possible for CDB or a saved preset, including a stale Delete command state.

**Why it matters:** The selected row and authoritative state machine disagree. The reducer was introduced to eliminate precisely this split-brain state.

**Recommended correction:** In the empty-selection branch, dispatch `DownloadTabEvent("selection_cleared")`, normalize Delta/Delete selection-dependent controls, and render without touching actually applied filters or a parked queue. Retain the existing `_busy` early return semantics.

**Targeted regression:** After `preset_highlighted(delta)` or `preset_highlighted(cdb)`, clear the tree selection and call `_on_preset_selected()`. Assert no highlighted index/kind, no stale special-only enabled action, and preserved applied preset/filter values. Repeat with a queued batch.

### F-05 — P2 — A mid-run version event can re-enable CDB fields after G-12 disabled them

**Locations:**

- [`src/gui.py:8688–8759`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L8688-L8759) — `_set_busy(True)` disables controls and snapshots states.
- [`src/gui.py:9048–9050`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L9048-L9050) and [`src/gui.py:6221–6226`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L6221-L6226) — version update can trigger a render while work is in progress.
- [`src/gui.py:7108–7126`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/gui.py#L7108-L7126) — each render reapplies the capability.
- [`src/ui/download_right_panel.py:393–405`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/ui/download_right_panel.py#L393-L405) and [`src/ui/download_right_panel.py:360–390`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/864855d9/src/ui/download_right_panel.py#L360-L390) — CDB capability calls `sync_cdb_option_states()` which directly sets several entry/button states to `"normal"`/`"readonly"` with no busy check.

**Failure scenario:** Begin a CDB job. `_set_busy(True)` disables CDB certificate/tally, SQLite output, export, and browse controls. A `"version"` event reflecting a different detected TruthVersion is processed while the worker remains busy (for example, a new miner publishes its resolved version). `_set_detected_truth_version()` calls `_render_download_workspace()`, which calls `panel.apply_capability()`; in CDB mode, that calls `sync_cdb_option_states()`, setting option entries and browse buttons back to enabled. The worker is **still active**, and these settings can now be edited/open dialogs despite the G-12 lock.

**Why it matters:** Disabling everything once at run start is insufficient if rendering can re-enable controls. This is a concrete re-entrancy path introduced/exposed by render-on-version and the single renderer.

**Recommended correction:** Make `sync_cdb_option_states()` busy-aware (or reapply the busy mask at the end of any mid-run render). Keep the CDB widget ownership clean: pass/derive `busy` explicitly instead of importing GUI logic into `src/ui/`. Do not allow changes that could affect the current run to be silently accepted.

**Targeted regression:** With the real panel or faithful Tk widgets, activate CDB options, call `_set_busy(True)`, simulate a *changed* version event, assert every previously locked CDB entry, button and combobox remains disabled until `_set_busy(False)`. Test the `version` event from the UI queue, not just a bare busy toggle.

## Checks completed without a defect finding

| Area | Evidence and conclusion |
|---|---|
| **Removed names / dangling callers** | **PASS.** Searched all 65 `src/` Python files and all 56 `tests/` Python files at head, including every range of `src/gui.py`. **Zero references** to `_sync_download_capability_ui`, `_refresh_metadata_queue_controls`, `_selected_preset_entry`, `btn_metadata_queue`, or `btn_clear_metadata_queue`. Existing `_metadata_download_queue` compatibility property (`src/gui.py:6182–6188`) and `_clear_metadata_queue()` (`6268–6274`) are **not** the removed widget/caller names. |
| **Queue and highlighted-vs-applied preset** | **Mostly PASS, with F-04.** `src/download_handoff.py:217–258` distinguishes queue, highlight, applied, manual, and parked transitions. `src/gui.py:6993–7009` dispatches events and invalidates preview on material transitions; `7108–7178` is the central projection. Standard-row single-click does not apply its filters (`7232–7330`, `6958–6976`). Saved-standard, All-CDN, Delta, and CDB dispatch paths are guarded in `7333–7369`; active CDB/Delta rows are separate special panels. |
| **Saved recipe compatibility / legacy Delta scope** | **PASS on static path.** Existing recipe field loading in `src/gui.py:7468–7524`, save format in `7526–7650`, legacy `delta_scope` normalization in `7207–7230`, and `src/preset_capabilities.py:156–189` retain the legacy path; the PR does not change `src/preset_store.py`. *UX watch:* highlighting a saved CDB/Delta recipe also writes its live panel options (`src/gui.py:7272–7292`); this may be intended for special-panel selection but is different from the ordinary preset highlight-only model. Confirm the distinction in tests/help copy rather than assuming it is a new regression. |
| **CDB/SIG G-07 before network** | **PASS.** `src/dataminer.py:1437–1440` checks the complete input list with `validate_queue_match()` **before** downloader construction/manifest fetch at `1454–1468`. `src/download_handoff.py:27–41` rejects CDB/SIG suffixes or `kind="cdb"` and unsupported kinds; queue merge, summary and preview also validate. |
| **CDB/SIG G-07 after manifest** | **PASS.** `src/dataminer.py:1569–1581` rejects `CdbFile` and `.cdb`/`.sig` item path/name **before** `_run_pipeline()` (`1706–1721`). Tests at `tests/test_download_handoff.py:54–80` mock both gates. Stage A CDB remains on the separate `datamine()` path, and Delta uses the standard-target path. No observed new code reroutes CDB/SIG into standard UnityPy. |
| **G-12 completion ordering** | **PASS for the specific `_set_busy(False)` → `_done()` ordering, except F-05.** `src/gui.py:9054–9096` runs both synchronously within one Tk queue-event handler. `_set_busy(False)` rerenders at `8752–8753` but does not trigger a preset selection or park/discard the queue; `src/gui.py:6304–6313` reconciles afterward and renders again. No intervening Tk event loop is explicitly entered on this path. Error handling (`9097–9127`) leaves the queue intact. |
| **Manual edits while queued** | **PASS on ordinary interactive paths.** Queue mode hides the Advanced drawer in `src/ui/download_right_panel.py:414–420`, and `src/gui.py:6848–6858` dispatches a `manual_filter_edit` event if an available filter widget changes; `src/download_handoff.py:249–258` parks the queue without deleting it. `literal_search_var` is driven by a checkbutton command (`src/ui/download_right_panel.py:1153–1160`) and CDN path by a combobox event (`1179–1186`); programmatic preset writes use suppression. No evidence that ordinary hidden controls can be edited through the visible Queue UI. |
| **Preview Queue batching / output path** | **PASS.** Queue preview is a separate early branch (`src/gui.py:9321–9336`), using `src/download_handoff.py:148–160` and `src/path_safety.py:65–94` for contained output paths. Invalid relative paths render `[path unavailable: …]`. The preview generation counter (`src/gui.py:9286–9319`) aborts stale batched inserts, and `_update_download_action_summary()` has an early queue branch (`8573–8582`) rather than deleting queue preview rows. |
| **TruthVersion/output-dir invalidation** | **PARTIAL PASS; F-01 remains.** Settings Save and Reset invalidate previews and clear the miner on changed version or output path (`src/gui.py:6699–6721`, `6748–6767`). A *detected* automatic version change invalidates the preview but fails to clear/recreate cached miner; see F-01. |
| **Tk 8.6, DPI, focus and scroll** | **Code and test coverage inspected; runtime not reproduced.** `src/ui/download_right_panel.py:1133–1147` constructs the advanced parent before children and uses grid/grid_remove. `272–336` budgets button widths and wraps labels, and `src/gui.py:2092–2128` measures the canvas viewport. Ancestor-aware focus rescue is at `src/gui.py:7063–7095`. `tests/test_preset_capabilities_and_ui.py:2326–2416` creates a **980×680, `tk scaling 2.0`** window, asserts button bounds through queued, parked and busy transitions, and tests focus restoration; the test skips if no display. This audit does not independently certify that physical-DPI layout. |
| **WCAG badge contrast** | **PASS by inspected algorithm and test.** Badge color pairs are in `src/ui/download_right_panel.py:86–92`; `tests/test_download_handoff.py:146–158` calculates WCAG relative luminance and checks all pairs against **4.5:1**. No measured contrast failure identified. |
| **`_start_preview(confirm_download=True)` in Queue Mode** | **Dormant contract gap, not ranked as a reachable defect.** When queued, `src/gui.py:9324–9336` previews and returns regardless of `confirm_download`; filter mode alone has a post-preview confirmation (`9402–9423`). A call with `confirm_download=True` while queued will **not** download. However, scanning the present `src/` and `tests/` found **no caller** passing `confirm_download=True`, so this is not an observed user workflow. Prefer removing the unused flag or explicitly defining/guarding its queue semantics before future reuse. |

## Prioritized remediation and verification plan

1. **Resolve full execution identity (F-02) and result correlation (F-03) as one coordinated change.** Validate `raw_path` and field-2 content MD5 when available, then propagate an injective run identity to satisfaction/exclusion records; avoid merely changing queue keys without the corresponding dataminer pipeline contract.
2. **Fix effective-version/miner cache coherence (F-01).** Exercise automatic redetection with a pre-existing miner and queued items; assert no old-manifest execution masquerading as the new TruthVersion.
3. **Close selection/lock transition gaps (F-04, F-05).** Add the deselection reducer event and version-during-busy CDB lock regression.
4. **Run the full suite and real Tk test at the exact head.** Specifically run the regression at `980x680` and `tk scaling 2.0` on Tk 8.6/Windows, including scroll, focus, both footer actions and long translated/expanded labels. Check Windows and Ubuntu CI rather than inferring results from the PR description.
5. **Recheck compatibility invariants:** loaded legacy `user_presets.json` (saved download/Delta with non-`all` `delta_scope`/CDB), standard-only explicit queue via Explorer and Metadata, Stage A CDB through `datamine()`, and normal Delta execution. Test queue cancellation after partial successes **and** two distinct queue identities sharing a three-field pipeline key.

## Final decision

**Not merge-ready at the audited head** because F-01 can run against a stale TruthVersion while claiming a new one, F-02 weakens exact-target validation, and F-03 can discard an unresolved target from the queue. No P0 findings, no remaining references to the removed widgets/methods, and no newly observed CDB-to-UnityPy bypass. F-04/F-05 warrant focused patches and tests but do not require redesigning the Stage 3 UI architecture.

---

*Evidence links are pinned to the audited commit. Findings describe executable code paths or pure-function counterexamples, not claims of completed live reproduction. No repository contents were modified.*
