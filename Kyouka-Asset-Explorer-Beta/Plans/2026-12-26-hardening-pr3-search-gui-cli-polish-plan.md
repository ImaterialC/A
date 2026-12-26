# Kyouka Implementation Plan — Hardening PR 3: Search/Explorer G-07, Intent Precision & Post-M-09 GUI/CLI Polish (`v1.0.147`)

- **Date:** 2026-12-26
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer) & Chores Agent
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `3100820932960811a950fcf30c9d30c01f6bf813` (`v1.0.146`, post Hardening PR 2 `#201`)
- **Audit References (All in `ImaterialC/A`):**
  - Adjudication & Remediation Plan: `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-26-dual-ai-audit-adjudication-v1-0-142.md` (`20df6759`)
  - Segment 4 GPT Audit (A-04, A-14): `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-25-audit-seg4-search-explorer-gpt.md` (`a1377d40`)
  - Segment 5 GPT Audit (A-15, A-16, A-17, A-21): `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-25-audit-seg5-gui-cli-gpt.md` (`326b9a07`)
- **Target Version:** `1.0.147` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)
- **Status:** **Ready for Smart Agent critique & one-pass execution** — every finding, reproducer, and Tk/G-09 constraint below is verified against the dual-AI audit reports and live source contracts. This PR completes the full 3-PR dual-AI audit hardening cycle and unlocks `M-08` (All-in-One Atlas Utility) on a clean baseline.

---

## 1. Objective & Strict Scope Boundary

Resolve **Hardening PR 3** (`v1.0.147`) covering the remaining adjudicated Search/Explorer/GUI/CLI findings (**A-04, A-14, A-15, A-16, A-17, A-18**) plus the co-located Low hygiene fixes (**A-19, A-20, A-21, A-22**, and `A-23` `MAX_RESOLVED_UNIT_IDS` parity):
- **A-04 (P1 Med-High, Reproduced):** Close the Explorer G-07 leak on alias/glossary fallback searches (`src/cdn_explorer_tree.py`) so queries like `skill` or `storydata` never surface `.cdb`/`.cdb.sig` leafs while keeping plain-literal lookup (`0003` on `All` facet) working.
- **A-14 (P2 Med, Dual-confirmed on real DB):**
  - Fix `IntentResolver(sqlite_path=...)` leaving default `AliasCatalog` unloaded and emitting false `"Master DB not loaded"` notices when `db_available=True`.
  - Label `hatsune`/`shiori` filename-prefix-only Event matches as **Candidate** (never definitive `"Resolved ... as Event / Side Story codename"` without `[Candidate ...]`) and set `character_plus_event_conflict=True` when `hatsune`/`shiori` + Event chip + variant/6★ are combined.
  - Honor the `union_burst` feature alias (`ub`, `union burst`, `unionburst`, `cutin`, `cut-in`, `cut in`) as a slot filter (`union_burst`, `union_burst_evolution`, `sp_union_burst`) in `MetadataCatalog` `Unit skills` search (fixing 0-row long-form queries and non-UB slot leakage on `ub`), and align `unit_ids[:8]` with `MAX_RESOLVED_UNIT_IDS` (`12`) if present.
  - Guard short 2-character aliases (`an`/`ram`/`rem`) against unbounded literal-substring over-matching when alias resolution is active.
- **A-15 (P2 Med, Dual-confirmed):** Enforce G-12 busy-locking on state-changing `Options` menu entries (`Edit User Aliases`, `Reload Aliases`) in `src/gui.py`, plus defensive `_busy` guards in both handlers.
- **A-16 (P2 Med, Reproduced on Xvfb):** Fix Settings viewport clipping at `980x680` @ `tk scaling 2.0` inside the full `KyoukaAssetExplorerApp` shell (not just standalone) in `src/ui/settings_tab.py` / `src/gui.py`, and clamp startup geometry / `minsize` against the actual display screen size.
- **A-17 (P2 Med, Reproduced on Xvfb):** Fix all unowned `StringVar` write-trace leaks across `_show_metadata_inventory()`, `_show_metadata_comment_inventory()` (`src/gui.py`), `DownloadRightPanelWidgets` (6 traces -> `dispose()` wired into `DownloadTab.dispose()`), and `SpineTab` (`dispose()` + `<Destroy>`).
- **A-18 (P2 Med):** Add a bounded deadline + second-close / `force_quit` escape hatch to the cancel-and-exit wait loop in `src/gui.py` so a wedged worker can never trap the app in an unclosable `after(100)` loop.
- **A-19..A-22 (Low Hygiene):**
  - **A-19:** Delete orphaned dead method `_set_preview_text()` in `src/gui.py`.
  - **A-20:** Fix the Indonesian fragment `"lalu klik dua kali 'run_gui.bat'."` and dependency mismatch in `pae_gui.py`.
  - **A-21:** Change `if args.workers:` -> `if args.workers is not None:` in `src/cli.py` so `--workers 0` clamps to `1..12` consistently with `--convert-workers` (and verify `--gui` fallback narrowing in `priconne_asset_extractor.py`).
  - **A-22:** Synchronize `_dropped_ui_events` safely and ensure automatic TruthVersion probe acquire-failure re-arms cleanly in `src/gui.py`.

### Files Strictly In Scope
1. `src/cdn_explorer_tree.py` (A-04, A-14)
2. `src/intent_resolver.py` (A-14)
3. `src/metadata_catalog.py` (A-14, A-23 `MAX_RESOLVED_UNIT_IDS`)
4. `src/alias_catalog.py` (A-14 short-alias guard only if needed; preserve existing contracts)
5. `src/gui.py` (A-15, A-16 clamp, A-17 inventory dialogs, A-18, A-19, A-22)
6. `src/ui/settings_tab.py` (A-16 — preserve strict G-09 zero-`src.gui` imports!)
7. `src/ui/download_right_panel.py` & `src/ui/download_tab.py` (A-17)
8. `src/ui/spine_tab.py` (A-17)
9. `pae_gui.py` (A-20)
10. `src/cli.py` & `priconne_asset_extractor.py` (A-21)
11. Lean focused regressions reusing existing fixtures in:
    - `tests/test_cdn_explorer_tree.py` (A-04, A-14)
    - `tests/test_intent_resolver.py` (A-14)
    - `tests/test_metadata_catalog.py` (A-14)
    - `tests/test_settings_tab.py` & `tests/test_gui_settings_and_presets.py` (A-15, A-16, A-17, A-18, A-22)
    - `tests/test_download_tab.py` & `tests/test_spine_failed_tabs.py` (or owning tab test module for A-17)
    - `tests/test_cli_exit_codes.py` (or owning CLI test module for A-21 `--workers 0`)

### Files Strictly Out of Scope
- `src/coneshell_v3.py`, `src/cdb_*`, `src/db_updater.py`, `src/asset_bundle.py`, `src/story_deserializer.py`, `src/cysp2skel.py`, `src/dataminer*.py`, `src/delta_update.py`. (Already hardened in PR #198–#201.)
- Zero new major GUI tabs or `M-08` Atlas Utility work.

---

## 2. Source-Verified Design Details

### 2.1 A-04 — Explorer G-07 Exclusion on Alias/Glossary Fallback (`src/cdn_explorer_tree.py`)

Current verified defect (`a1377d40` S4-01):
- In `CdnExplorerTree.filter_tree()` (around lines 2547–2550 and 2717–2742), `exclude_cdb_unconditionally` only checks `active_facet != "all"` or variant selection, omitting `resolution.has_expansion` and `bool(glossary_tokens)`.
- Consequently, queries such as `skill` (alias expansion active) or `storydata` (glossary token active) fall into the raw literal check before the `not is_cdb` expansion guard and surface `.cdb` / `.cdb.sig` leafs.

Required fix:
- Compute the G-07 exclusion flag AFTER alias and glossary resolution are available:
  ```python
  exclude_cdb_unconditionally = (
      active_facet != "all"
      or bool(selected_variant)  # match exact existing variant variable in live code
      or bool(resolution is not None and resolution.has_expansion)
      or bool(glossary_tokens)
  )
  ```
- Preserve the intended plain-literal inspection escape hatch (e.g., searching `0003` with `All` facet and zero alias/glossary expansion still matches `a/masterdata_master_0003.cdb`).
- Verify `tests/test_cdn_explorer_tree.py` stays green and add regressions for both `.cdb` and `.cdb.sig` under `skill` and `storydata`, plus plain literal `0003`.

---

### 2.2 A-14 (+ A-23) — Intent Precision, Honest Candidate Provenance & Union Burst Slot Filtering

1. **`IntentResolver(sqlite_path=...)` default catalog loading (`src/intent_resolver.py`):**
   - Inspect `IntentResolver.__init__()` around line 1015. When `sqlite_path` is provided and `alias_catalog is None`, construct `AliasCatalog` using the loaded units from `sqlite_path` (matching `AliasCatalog.from_sqlite(...)` / `load_units_from_sqlite(sqlite_path)`), rather than instantiating an empty `AliasCatalog()` that emits a false `"Master DB not loaded"` notice while `self.db_available` is `True`.
2. **`hatsune`/`shiori` Candidate provenance & `character_plus_event_conflict` (`src/intent_resolver.py`, `src/cdn_explorer_tree.py`):**
   - In `IntentResolver.resolve_intent()` (around lines 1548–1616):
     - Whenever `collision_codename_prefixes` is non-empty and `matched_events` is empty (no Event Registry rows), include an explicit heuristic evidence note (e.g., `"filename prefix (Candidate; heuristic)"`) so `candidate_evidence_label` is always non-empty!
     - In `src/cdn_explorer_tree.py::_build_intent_banner()`, when Event matching relies on filename-prefix heuristics without Event Registry confirmation, use honest Candidate wording (e.g., `"Matched filename candidates for ..."` + `[Candidate ...]`) rather than definitive `"Resolved '...' as Event / Side Story codename"` with no Candidate marker.
     - When `hatsune` or `shiori` is queried with the Event chip active AND a character variant / `6*` token is also present, detect the conflict and set `character_plus_event_conflict=True` cleanly (preventing silent 0-match with a contradictory banner).
3. **Union Burst feature alias slot filtering (`src/metadata_catalog.py`):**
   - Inspect `MetadataCatalog.search()` (lines ~1432–1495) and `_search_unit_skills()` (lines ~1803–1931):
   - When `AliasCatalog.resolve(query)` matches the `union_burst` feature (`"union_burst"` in matched feature keys — covering `ub`, `union burst`, `unionburst`, `cutin`, `cut-in`, `cut in`), constrain `_search_unit_skills()` to the Union Burst slot columns (`union_burst`, `union_burst_evolution`, `sp_union_burst`):
     - If the user queried ONLY the Union Burst feature (e.g., `"union burst"`, `"unionburst"`, `"cut-in"`, `"ub"` with no additional unit/skill filter), return matching Union Burst skill mappings from `unit_skill_data` (capped by `limit`) rather than requiring raw Japanese text to contain the literal English substring `"union burst"` (which returned 0 rows!) and rather than returning incidental `"ub"` matches in `main_skill_1`/`main_skill_3`/`main_skill_5`.
     - If combined with a character/unit query (e.g., `"kyouka ub"` or `"pecorine union burst"`), intersect the resolved unit IDs with the UB slots!
     - Keep generic `skill` searches returning all skill slots unchanged.
   - Check `src/metadata_catalog.py` around line 1304 for `unit_ids[:8]` vs `MAX_RESOLVED_UNIT_IDS` (`12`) and align cleanly if inconsistent.
4. **Short 2-character alias boundary (`an`/`ram`/`rem`) (`src/alias_catalog.py` / `src/cdn_explorer_tree.py`):**
   - Inspect live short-token handling (`len <= 2` / `len <= 3`) in `src/alias_catalog.py` and `src/cdn_explorer_tree.py`: ensure short aliases like `an` (Anne) do not match unrelated filenames via raw substring OR (e.g. `banner`, `bg_land`, `animation`) when resolved as a character alias — require resolved unit IDs or token-boundary matching, while preserving all existing alias tests.

---

### 2.3 A-15 — G-12 Busy-Locking on `Options` Menu (`src/gui.py`)

Current verified defect (`326b9a07`):
- `_build_menubar()` creates `self.options_menu` with state-changing entries (`Edit User Aliases`, `Reload Aliases`), plus read-only folder actions and `Exit Kyouka`.
- `_set_busy()` disables/restores widget controls, but never disables or restores those `self.options_menu` entries, and `_edit_user_aliases()` / `_reload_aliases()` lack `_busy` guards.

Required fix:
- Track the state-changing `Options` menu entry indices (or labels) created in `_build_menubar()`.
- In `_set_busy(busy)`:
  - When entering busy (`busy=True`): snapshot the pre-busy state of `Edit User Aliases` and `Reload Aliases` menu entries (via `entrycget(idx, "state")`) and set them to `"disabled"`.
  - When exiting busy (`busy=False`): restore their saved states via `entryconfigure(idx, state=...)`.
  - Keep read-only `Open Output Folder...` and safe `Exit Kyouka` enabled!
- Add defensive `if getattr(self, "_busy", False): return` guards at the top of `_edit_user_aliases()` and `_reload_aliases()`.

---

### 2.4 A-16 — Responsive Scrollable Settings Viewport & Startup Screen Clamp (`src/ui/settings_tab.py`, `src/gui.py`)

Current verified defect (`326b9a07`):
- At `980x680` with `tk scaling 2.0`, the full `KyoukaAssetExplorerApp` shell allocates `956x331` to the Settings notebook page while Settings requests `1246x725`, clipping `TypeTree Clear` (right edge `1039`, bottom `737`) and `Save Settings` (bottom `975`) completely outside the visible viewport!
- Startup geometry (`1180x820`, `minsize(980, 680)`) never clamps against `winfo_screenwidth()` / `winfo_screenheight()`.

Required fix:
1. **`src/ui/settings_tab.py` (strictly G-09 compliant — zero `src.gui` imports):**
   - Place the two-column Settings form inside a clean scrollable `tk.Canvas` + vertical `ttk.Scrollbar` (reusing `src/ui/scroll_helper.py` subtree mousewheel binding — the same proven pattern used in `download_right_panel.py`!), with responsive column reflow (e.g., stacking left/right columns vertically or clamping entry widths when canvas width is narrow so horizontal width stays `<= viewport` with zero right-edge clipping of `TypeTree Clear`!).
   - Anchor the action bar (`Save Settings to kyouka_config.json`, `Reset to Defaults`) in a **fixed bottom row outside the scroll canvas** (`grid` row below the expanding canvas row) so Save and Reset are ALWAYS visible and clickable inside `980x680` @ `tk scaling 2.0` without even needing to scroll!
   - Keep all existing widget attribute names on `SettingsTab` / `KyoukaAssetExplorerApp` intact so `tests/test_settings_tab.py` and `tests/test_preset_capabilities_and_ui.py` continue to bind seamlessly.
2. **`src/gui.py` startup screen clamp:**
   - Compute clamped startup dimensions using `root.winfo_screenwidth()` and `root.winfo_screenheight()` (guarding for mocked/small headless values `> 0`):
     - `min_w = min(980, max(320, screen_w - 40))`, `min_h = min(680, max(240, screen_h - 80))`
     - `init_w = min(1180, max(min_w, screen_w - 40))`, `init_h = min(820, max(min_h, screen_h - 80))`
     - Apply `root.geometry(f"{init_w}x{init_h}")` and `root.minsize(min_w, min_h)`.

---

### 2.5 A-17 — Complete `StringVar` Trace Ownership & Teardown (`src/gui.py`, `src/ui/download_right_panel.py`, `src/ui/download_tab.py`, `src/ui/spine_tab.py`)

Current verified defect (`326b9a07`):
- `_show_metadata_inventory()` and `_show_metadata_comment_inventory()` in `src/gui.py` register untracked `filter_var.trace_add("write", _refill)` callbacks that outlive Toplevel destruction, retaining up to 5,000 rows and throwing `TclError` if `filter_var` is touched after close.
- `DownloadRightPanelWidgets` creates 6 `StringVar` traces (`manifest_filter_var`, `bundle_filter_var`, `file_filter_var`, `except_filter_var`, `cdb_export_scope_var`, `cdb_local_input_var`) that `DownloadTab.dispose()` does not remove.
- `SpineTab` registers an untracked `unit_var.trace_add(...)` with no `dispose()` or `<Destroy>` cleanup.

Required fix:
1. **`src/gui.py`:** In both `_show_metadata_inventory()` and `_show_metadata_comment_inventory()`:
   - Capture `trace_id = filter_var.trace_add("write", _refill)`.
   - Guard `_refill` with `if not tree.winfo_exists(): return` (catching `tk.TclError`).
   - Add an idempotent `_cleanup_trace()` called on both `<Destroy>` (filtering `event.widget is win`) and the Close button, removing `trace_id` via `filter_var.trace_remove("write", trace_id)` safely inside `try/except tk.TclError`.
2. **`src/ui/download_right_panel.py` & `src/ui/download_tab.py`:**
   - Record every `(var, trace_id)` pair registered by `build_download_right_panel()` in a field on `DownloadRightPanelWidgets` (e.g., `_trace_bindings: list[tuple[tk.Variable, str]]`).
   - Add idempotent `DownloadRightPanelWidgets.dispose(self) -> None` removing all recorded traces safely.
   - Call `self.right_panel.dispose()` (or equivalent field name in live `DownloadTab`) inside `DownloadTab.dispose()`.
3. **`src/ui/spine_tab.py`:**
   - Store the `unit_var` trace token on `SpineTab`, implement idempotent `dispose()`, and bind `<Destroy>` (checking `event.widget is self.frame`) to invoke `self.dispose()`.

---

### 2.6 A-18 — Cancel-and-Exit Bounded Deadline & Escape Hatch (`src/gui.py`)

Current verified defect (Qwen S5 M-2 in `20df6759`):
- `_on_close()` sets `_close_when_idle = True`, stops tray before waiting, then ignores subsequent `X` / `force_quit=True` presses while `_wait_for_cancelled_task_before_close()` reschedules `after(100)` indefinitely if a background worker wedges.

Required fix:
- Define a sensible constant `CLOSE_DRAIN_TIMEOUT_SECONDS = 15.0` (easy to override in unit tests!).
- Track `self._close_wait_started_at: float | None = None` when entering `_close_when_idle`.
- If `_on_close()` is invoked AGAIN while `_close_when_idle` is already `True`:
  - If `force_quit=True`, exit immediately (`_finalize_destroy()`).
  - If user clicks `X` a second time, prompt (or if past deadline, allow immediate forced exit) via `messagebox.askyesno("Force Exit", ...)` so the user is never trapped.
- In `_wait_for_cancelled_task_before_close()`:
  - Keep draining while the worker thread is alive AND `time.monotonic() - self._close_wait_started_at < CLOSE_DRAIN_TIMEOUT_SECONDS`.
  - If the worker finishes cleanly before deadline -> stop tray (if still active) and destroy root cleanly as today.
  - If the deadline expires while the worker is still wedged -> log a warning and destroy root cleanly (daemon thread exits with interpreter) instead of spinning forever!
- Keep `tests/test_completion_popup_and_tray.py` close-state-machine tests 100% green.

---

### 2.7 A-19..A-22 — Co-Located Low Hygiene Fixes

1. **A-19 (`src/gui.py`):** Delete dead method `_set_preview_text()` (verify via grep that zero callers/tests reference it).
2. **A-20 (`pae_gui.py`):**
   - Replace `"lalu klik dua kali 'run_gui.bat'."` with `"then double-click 'run_gui.bat'."`.
   - Align the install hint in `main()` with `_check_core_dependencies()` (if `_check_core_dependencies()` checks `requests`, show `python -m pip install -r requirements.txt` or `requests`, matching `priconne_asset_extractor.py`).
3. **A-21 (`src/cli.py`, `priconne_asset_extractor.py`):**
   - In `src/cli.py::_run_noninteractive()`, change `if args.workers:` to `if args.workers is not None:` so `--workers 0` clamps to `1` (`max(1, min(MAX_DOWNLOAD_WORKERS, args.workers))`), matching `--convert-workers`.
   - Check `priconne_asset_extractor.py` `--gui` fallback: only fall back to interactive CLI on display/Tk availability errors (`ImportError`, `tk.TclError`, missing display) rather than masking arbitrary unexpected bugs when `--gui` is absent or present (verify `tests/test_startup_splash.py` / `tests/test_cli_exit_codes.py` compatibility).
4. **A-22 (`src/gui.py`):**
   - Guard `_dropped_ui_events` mutations with a lightweight `threading.Lock()` (e.g., `self._ui_drop_lock`) so worker-thread increments and Tk-thread resets cannot race.
   - Inspect `_start_automatic_probe()` around acquire failure of `version_finder._AUTOMATIC_SLOT`: ensure retry/re-arm state (`_refresh_requested` / status label) remains consistent without deadlocking or stranding future retries (verify `tests/test_startup_probe.py`).

---

## 3. Lean Verification & Test Plan

Keep tests concise, deterministic, zero-network, and zero-JP, reusing existing fixtures:
1. **A-04 (`tests/test_cdn_explorer_tree.py`):** `skill` and `storydata` filter queries exclude both `.cdb` and `.cdb.sig` leafs; plain literal `0003` on `All` facet retains `a/masterdata_master_0003.cdb`.
2. **A-14 (`tests/test_intent_resolver.py`, `tests/test_cdn_explorer_tree.py`, `tests/test_metadata_catalog.py`):**
   - `IntentResolver(sqlite_path=...)` loads units into default `AliasCatalog` and does NOT emit `"Master DB not loaded"`.
   - `hatsune event` / `shiori event` with empty Event Registry emit Candidate evidence label and non-definitive Candidate banner; `hatsune` + Event chip + variant/6★ sets `character_plus_event_conflict=True`.
   - `MetadataCatalog.search(..., category="Unit skills")`: `union burst`, `unionburst`, `cut-in`, and `ub` return ONLY Union Burst slots (`union_burst`, `union_burst_evolution`, `sp_union_burst`) and zero `main_skill_*` rows.
   - Short 2-char alias (`an`) does not false-match unrelated literal substrings when resolved as alias.
3. **A-15 (`tests/test_gui_settings_and_presets.py`):** Real/mocked `_set_busy(True)` disables `Edit User Aliases` and `Reload Aliases` entries in `options_menu`, `_set_busy(False)` restores them, and direct `_edit_user_aliases()` / `_reload_aliases()` no-op while busy.
4. **A-16 (`tests/test_settings_tab.py`):** Real-Tk test at `980x680` with `tk scaling 2.0` (both standalone AND inside a realistic header+notebook+footer shell allocation!) verifying `TypeTree Clear` and `Save Settings` stay within visible viewport bounds, plus startup screen-clamp unit test.
5. **A-17 (`tests/test_gui_settings_and_presets.py`, `tests/test_download_tab.py`, `tests/test_spine_failed_tabs.py`):** Real-Tk teardown tests verifying `trace_info()` is empty after destroying both Metadata inventory dialogs, `DownloadTab`, and `SpineTab`, and writing those `StringVar`s post-destroy triggers zero callbacks / zero `TclError`.
6. **A-18 (`tests/test_completion_popup_and_tray.py`):** Wedged worker hits `CLOSE_DRAIN_TIMEOUT_SECONDS` (patched small in test) and exits cleanly; `force_quit=True` while `_close_when_idle=True` exits immediately.
7. **A-20 & A-21 (`tests/test_cli_exit_codes.py`):** `--workers 0` clamps `settings.max_workers` to `1`; `--workers -1` -> `1`; `--workers 99` -> `MAX_DOWNLOAD_WORKERS`; omitted -> preserves existing setting; `pae_gui.py` contains zero Indonesian fragment (`"lalu klik"`).

---

## 4. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core & GUI Engineering):**
  - Fetch `origin/main` and create a clean worktree/branch `fix/hardening-pr3-search-gui-cli-polish` from `3100820932960811a950fcf30c9d30c01f6bf813` (`v1.0.146`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched).
  - Critically review this plan against live source (especially `src/ui/settings_tab.py`, `src/gui.py`, `src/intent_resolver.py`, `src/metadata_catalog.py`, `src/cdn_explorer_tree.py`), implement Sections 2–3 cleanly while preserving G-09 (`0` `src.gui` imports under `src/ui/`), run `py -3.12 -m py_compile` + targeted `unittest` on the modified test modules only (leave full discovery, Ruff, `1.0.147` version/doc sync, commit, and push to Chores Agent).
  - Publish implementation handoff report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-26-hardening-pr3-implementation-report.md` (on `main` branch after `git pull --rebase` in `D:\A`).
- **Phase 2 — Chores Agent (Tier 3):**
  - Run all focused GUI/Search/CLI suites (including real native Windows Tk checks for Settings `980x680` @ `2.0`, Options G-12 menu, inventory/DownloadTab/SpineTab trace teardown, and close-drain timeout), Ruff (`0` added findings), G-09 AST check (`0` `src.gui` imports in `src/ui/*`), zero-JP scan (`0`), `compileall`, CLI smoke, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Sync version to `1.0.147` (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/INVENTORY_AND_EVIDENCE.md` if needed), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, verify exact-head Windows + Ubuntu CI, squash-merge `v1.0.147`, close out the 3-PR Dual-AI Audit Hardening cycle, and immediately write the Implementation Plan & prompt for **`M-08` (All-in-One Atlas Utility)**.
