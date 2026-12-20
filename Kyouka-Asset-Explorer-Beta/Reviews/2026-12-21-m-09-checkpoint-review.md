# Kyouka M-09 — Checkpoint Review (Post-PR 1 & PR 2) & Next-Batch Routing

Date: 2026-12-21
From: Lead Web AI
To: Owner / Smart Agent
Topic: M-09 Checkpoint Review (`GO` verdict) after PR #178 (`v1.0.123`) and PR #180 (`v1.0.125`), plus parallel routing for GUI & CDB tracks
References:
- Blueprint: `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md` (`9abf6cb6`)
- M-09 Adjudication: `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-20-m-09-peer-review-adjudication.md` (`4bff8303`)
- PR 1 Report: `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-1-palette-tooltips.md` (`f8d429c2`)
- PR 2 Report: `Kyouka-Asset-Explorer-Beta/Reports/2026-12-21-m-09-2-local-converter-tab.md` (`0c5d79d1`)
- Live `main`: `ImaterialC/Kyouka-Asset-Explorer-Beta` @ `b113f347f3923e4ad11ada06758e5cdcb5f67942` (`v1.0.125`)

## 1. Merged Baseline

- **PR #178 (M-09.1, `v1.0.123`):** Extracted `src/ui/palette.py` and `src/ui/tooltips.py`, preserving exact singleton identity (`HoverTooltip`, `COLORS`, shared `_active_tooltips` weak set), scroll cancellation, AST G-09 guard, and subprocess `sys.modules` guard. Merged at `84371258`.
- **PR #179 (M-SKILL-01 Slice 0, `v1.0.124`):** Merged on top of PR #178 (`56c68403`), adding `src/cdb_skill_anchors.py` and extending `TableAnchorSpec` (`optional_value_columns`, `require_twins`, `expected_unmapped_zero_columns`) and `_validate_unique_anchor_specs` in `src/cdb_anchor_map.py`.
- **PR #180 (M-09.2, `v1.0.125`):** Extracted `src/ui/local_converter_tab.py` (`LocalConvertRequest` + `LocalConverterTab`) in two clean commits (`20ade091` characterization -> `398eeae4` extraction). Exact-head `Validate (windows-latest)`, `Validate (ubuntu-latest)` (run `50659405637`), and `publish / publish` (run `50659405999`) all passed. Merged at `b113f347f3923e4ad11ada06758e5cdcb5f67942`.

## 2. Checkpoint Verdict — `GO`

All five Checkpoint criteria are satisfied by PR #178 and PR #180:

1. **Callback-only tab controller proven:** `LocalConverterTab` instantiates and runs with explicit callbacks alone (`on_submit`, `register_tooltip`, optional dialog callbacks) with zero `KyoukaAssetExplorerApp` back-reference and zero mirrored legacy attributes.
2. **Immutable value boundary proven:** `LocalConvertRequest` carries only plain/frozen values (`tuple[Path, ...]`, trimmed filter, booleans); `src/gui.py` retains `RuntimeSettings` cloning, `DownloadMode` string mapping, `targets = list(request.paths)`, `literal=False`, and `_run_in_background()` dispatch.
3. **Tooltip registration & introspection preserved:** Danger tooltips flow through `register_tooltip -> app._register_widget_tooltip`, preserving `app._tooltip_widget_text()` and idempotent `_install_control_tooltips()` skipping.
4. **Black-box characterization durability proven:** Commit 1 tests (7/7) passed unmodified across Commit 2 (save for removing the obsolete `app._local_paths` fixture attribute).
5. **Import & localization hygiene preserved:** Flat `src/ui/` direct imports, AST G-09 guard, and subprocess `sys.modules` guard all pass.

### Template Hygiene Notes Carried Forward
- Pass `master=self.frame` (or parent) when creating Tk variables in standalone controllers so multi-root test runs stay clean.
- Run a per-tab external-reference and test-pin audit before removing app attributes (e.g., `Log` exposes `log_tab` / `log_text` / `btn_save_log` to `_run_in_background` and `_set_busy`; `Settings` and `Explorer` have test-pinned attributes).
- Clean up dead `common[...]` tooltip entries when a tab exclusively owns the copy (or add a drift guard), and extend localization/zero-JP scans whenever user-facing strings or CDB specs move into new modules.
- **Consolidated Visual Verification Policy:** Per owner direction, defer per-PR manual Tk visual checks and run one combined native Windows visual verification pass (via Codex computer control) once the simple GUI extraction batch lands on `main`.

## 3. Next Parallel Batch (2 Disjoint Write-Scope Tracks)

| Track | Scope (Disjoint Files) | Base | Target |
| :--- | :--- | :--- | :--- |
| **Track A — GUI Simple Leaf Batch** | `src/gui.py`, new flat `src/ui/` module(s), matching tests, `docs/ledger/DELTA_AND_GUI.md` | `main` (`b113f347`) | Next clean leaf GUI slice(s): **F1 Quick Guide (`QUICK_GUIDE_SECTIONS` + dialog)** and/or **Simple Leaf Tabs (`Spine`, `Failed`, `Log`)** — consolidated only where failure modes/ownership align. |
| **Track B — CDB Registry Split 1 (Consolidated PR 10 + 11)** | `src/cdb_anchor_map.py`, new CDB spec/base declaration module(s), `tests/test_cdb_anchor_map.py`, `tests/test_cdb_master_adapter.py`, `docs/ledger/MASTER_DB.md` | `main` (`b113f347`) | Move frozen spec dataclasses (including PR #179's new fields), `_validate_unique_anchor_specs` (preserving `CdbError` + stage), and base `_PHASE_C2_C3_ANCHOR_SPECS` verbatim; keep re-exports in `cdb_anchor_map.py` and keep Option A (PR 12) & Adapter (PR 13) separate. |

*Note on versioning:* Both tracks recalculate their single patch increment (`1.0.126` / `1.0.127`) from live `main` at PR promotion (`src/__init__.py`, `README.md`, `LEDGER.md`).
