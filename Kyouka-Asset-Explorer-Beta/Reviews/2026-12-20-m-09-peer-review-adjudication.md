# Kyouka M-09 — Peer Review Adjudication & Execution Amendments

Date: 2026-12-20
From: Lead Web AI
To: Owner / Smart Agent / Chores Agent
Topic: Adjudicate two independent peer reviews of the M-09 decomposition blueprint and lock execution amendments before PR 1
References:
- Plan: `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`)
- Peer Review 1: `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-20-m-09-plan-peer-review.md` (`0f89f2e9`)
- Peer Review 2: Independent static + headless import review (owner-supplied Qwen pass against `266ad448`)
- Baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `266ad448a62965ab39aa3a31ab85f1730578c20d` (`v1.0.122`)

## Final Adjudication

Both independent reviews verified the M-09 blueprint's core claims against live `266ad448` source and approved the GUI -> CDB -> Dataminer responsibility boundaries and opening sequence (`PR 1 -> PR 2 -> Checkpoint`). Lead Web AI adopts the following binding amendments before PR 1 starts:

### 1. Versioning Policy (Lead Self-Correction — Follow Repo & Plan Rule)
- **Decision:** **Bump one patch version per merged PR**, recalculated from live `main` in `src/__init__.py`, `README.md`, and `LEDGER.md` (PR 1 targets `1.0.123`).
- **Basis:** Kyouka's repository rule requires one patch increment per merged PR, the ratified M-09 plan explicitly states this under Promotion, and `__version__` is embedded into Parser Lab and CDB provenance reports. Lead's earlier suggestion to freeze `1.0.122` is withdrawn. Release overhead will be controlled by consolidating/dropping low-value slices at checkpoints rather than suppressing version identity.

### 2. PR 1 Lock (`src/ui/palette.py` + `src/ui/tooltips.py`)
- Preserve exact object identity across old and new imports (`src.gui.HoverTooltip is src.ui.tooltips.HoverTooltip`, `src.gui.COLORS is src.ui.palette.COLORS`, plus `DANGER_TOOLTIP_COLORS` and `is_danger_tooltip`).
- Prove cross-import `HoverTooltip.hide_all()` cancels tips created through either path, stale pending `_show` callbacks after `_hide`/destroy produce no popup, and provider rebinding remains idempotent.
- Keep `src/ui/tooltips.py` and `src/ui/palette.py` import-light so both the AST G-09 guard (`tests/test_preset_capabilities_and_ui.py`) and the subprocess `sys.modules` guard (`tests/test_completion_popup_and_tray.py`) stay green.
- Keep all 24 constructor sites, the per-app provider registry, and the single `gui.py:2224` `hide_all` wiring unchanged (do not add new scroll wirings in PR 1).

### 3. PR 2 Lock (`src/ui/local_converter_tab.py`) & Checkpoint Gate
- **Hard precondition:** Characterize current Converter behavior on the parent before moving code (defaults, duplicate paths, empty submit, clear-after-dispatch retaining `targets = list(self._local_paths)`, and `_set_busy` root widget-tree lockout).
- Controller emits a **frozen/plain request snapshot** (ordered tuple of paths, trimmed filter, 6 toggles, overwrite) with zero reference to `KyoukaAssetExplorerApp`, Tk variables, `RuntimeSettings`, or `Dataminer`. App retains settings copy, `DownloadMode` mapping, and `_run_in_background`.
- Checkpoint after PR 2 remains a hard stop/go gate for PR 3+ GUI slices (and will actively prune forwarding-only slices such as PR 17/18 if extraction adds no real boundary). Note: shell inventory has **11** top-level tabs (not 10) for closeout accounting.

### 4. Track Ordering & CDB Amendments
- **Unlock CDB after PR 1:** Because CDB has zero UI dependency, the CDB interlude may start immediately after PR 1 merges (disjoint write scope from PR 2) rather than waiting on PR 2 Tk verification.
- **Consolidate PR 10 + PR 11** (spec types/validation leaf + base tuple verbatim); keep **PR 12** (Option A + default 39/12) and **PR 13** (adapter 34: 22 shared / 7 enriched / 15 identical) strictly separate.
- Preserve `CdbError` exception type/stage in `_validate_unique_anchor_specs`, keep `__version__` in the resolver/export side (not the data leaf), preserve `cdb_master_adapter.MASTER_ADAPTER_ANCHOR_SPECS` patch seam, and extend zero-JP / localization file scans in every GUI and CDB PR that moves strings or specs.

### 5. Dataminer Pre-Gate (Before PR 22–26)
- Elevate `dataminer.py:3499` (`use_patched_iter = _iter_worker_results is not _DEFAULT_ITER_WORKER_RESULTS`), `_ORIG_*` worker sentinels (`516–517`), `_StreamingStagePool.submit` identity-based UnityPy lock check, and `spawn` importability into a mandatory pre-PR-22 **lookup-site & monkeypatch-seam audit table**.
- Require real Windows child-process (`spawn` + `msvcrt` lock) verification on PR 26; do not refactor `use_patched_iter` into a new injection seam inside M-09.
