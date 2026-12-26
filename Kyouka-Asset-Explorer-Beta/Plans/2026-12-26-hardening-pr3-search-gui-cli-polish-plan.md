# Kyouka Implementation Plan (Rev 2 — Source-Verified Blueprint) — Hardening PR 3: Search/Explorer G-07, Intent Precision & Post-M-09 GUI/CLI Polish (`v1.0.147`)

- **Date:** 2026-12-26
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer — Core & GUI Only) → Chores Agent (Verification, Sync & Push) → Lead Web AI (PR, Hosted CI & Merge)
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `3100820932960811a950fcf30c9d30c01f6bf813` (`v1.0.146`, post Hardening PR 2 `#201`)
- **Audit References (All in `ImaterialC/A`):**
  - Adjudication & Remediation Plan: `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-26-dual-ai-audit-adjudication-v1-0-142.md` (`20df6759`)
  - Segment 4 GPT Audit (A-04, A-14): `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-25-audit-seg4-search-explorer-gpt.md` (`a1377d40`)
  - Segment 5 GPT Audit (A-15, A-16, A-17, A-21): `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-25-audit-seg5-gui-cli-gpt.md` (`326b9a07`)
- **Target Version:** `1.0.147` (allocated and synced by **Chores Agent only**, never during Smart Agent pass)
- **Status:** **Rev 2 — Source-Verified Blueprint Ready for One-Pass Smart Agent Coding** — every exact widget field, trace site, method seam, and owning test module below has been verified directly against source commits (`71084b0f`, `8483ee68`, `a5d9f853`, `8c143b7e`, `ddb3218e`, `168744fa`, `69cf0a98`, `acd484d1`). Smart Agent is invited to verify live files and push back or refine any internal seam if live source reveals a cleaner design, while strictly obeying the Stop-After-Coding handoff boundary to Chores Agent.

---

## 1. Objective & Strict Role Separation (Zero Merangkap)

Complete the final PR (**Hardening PR 3**, `v1.0.147`) of the 3-PR dual-AI audit hardening cycle (**A-04, A-14, A-15, A-16, A-17, A-18**, plus co-located **A-19..A-22** and **A-23** `MAX_RESOLVED_UNIT_IDS` parity), closing all adjudicated P1/P2/P3 defects before starting `M-08` (All-in-One Atlas Utility).

### Strict 3-Stage Ownership (Do NOT Cross Boundaries)
1. **Smart Agent (Tier 4 — This Pass):** Core & GUI code changes + lean focused regressions in the owning test files only → `py -3.12 -m py_compile` + targeted `unittest` on the modified test modules only → **STOP** (uncommitted in `D:\Kyouka-pr3`, zero `git commit`/`push`/PR/merge, zero version/doc bump, zero Ruff/full-discovery sweep) → publish handoff report on `main` of `D:\A` (`ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-26-hardening-pr3-implementation-report.md`).
2. **Chores Agent (Tier 3 — Next Pass):** Runs all focused suites + real-Tk smoke + Ruff (`0` added findings) + G-09 AST scan + zero-JP scan + `compileall` + full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`) + `1.0.147` version/doc sync + `git commit` + `git push` branch (never opens PR or merges).
3. **Lead Web AI (Tier 1 — Final Pass):** Audits exact pushed head, opens PR, waits for hosted `Validate (windows-latest)` + `Validate (ubuntu-latest)` + `publish / publish` green, squash-merges `v1.0.147`, and drafts `M-08`.

### Files Strictly In Scope
1. `src/cdn_explorer_tree.py` (A-04, A-14)
2. `src/intent_resolver.py` (A-14)
3. `src/alias_catalog.py` (A-14 `matched_feature_key` + short-alias guard check)
4. `src/metadata_catalog.py` (A-14 UB slot filtering + A-23 `MAX_RESOLVED_UNIT_IDS`)
5. `src/gui.py` (A-15 Options G-12, A-16 startup screen clamp, A-17 metadata inventory dialog traces, A-18 close-drain deadline & escape hatch, A-19 dead `_set_preview_text()`, A-22 `_dropped_ui_events` lock & auto-probe re-arm)
6. `src/ui/settings_tab.py` (A-16 responsive scrollable Settings layout + fixed bottom Save/Reset row; strict G-09 zero `src.gui`/`config`/`dataminer`/`UnityPy`/`PIL`/`pystray` imports)
7. `src/ui/download_right_panel.py` & `src/ui/download_tab.py` (A-17 6 right-panel `StringVar` trace teardown)
8. `src/ui/spine_tab.py` (A-17 `unit_var` trace ownership + `dispose()` + `<Destroy>`)
9. `pae_gui.py` (A-20 English text + dependency hint alignment)
10. `src/cli.py` & `priconne_asset_extractor.py` (A-21 `--workers 0` check + `--gui` fallback narrowing)
11. Lean focused regressions in the exact verified owning test files:
    - `tests/test_cdn_explorer_tree.py` (A-04, A-14)
    - `tests/test_intent_resolver.py` (A-14)
    - `tests/test_metadata_catalog.py` (A-14, A-23)
    - `tests/test_settings_tab.py` (A-16 standalone + full-shell viewport fit at `980x680` @ `tk scaling 2.0`)
    - `tests/test_download_tab.py` (A-17 all 6 right-panel traces detached after `dispose()` / `<Destroy>`)
    - `tests/test_spine_tab.py` (A-17 `unit_var` trace detached after `dispose()` / `<Destroy>`)
    - `tests/test_gui_settings_and_presets.py` (A-15 Options G-12, A-16 screen clamp, A-17 both inventory dialog traces, A-22)
    - `tests/test_completion_popup_and_tray.py` (A-18 close-drain deadline & second-close / `force_quit` escape hatch)
    - `tests/test_cli_exit_codes.py` (A-20 `pae_gui.py` English check + A-21 `--workers 0` clamp)

### Files Strictly Out of Scope
- `src/coneshell_v3.py`, `src/cdb_*`, `src/db_updater.py`, `src/asset_bundle.py`, `src/story_deserializer.py`, `src/cysp2skel.py`, `src/dataminer*.py`, `src/delta_update.py`.
- `src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*` (reserved for Chores Agent's `1.0.147` sync).

---

## 2. Source-Verified Implementation Specifications

### 2.1 A-04 — Explorer G-07 Exclusion on Alias/Glossary Fallback (`src/cdn_explorer_tree.py`)

**Verified root cause (`a1377d40` S4-01, `ddb3218e`):**
- In `CdnExplorerTree.filter_tree()`, `exclude_cdb_unconditionally` currently evaluates only `active_facet != "all"` or `selected_variant_ids` (variant selection).
- When the query falls through to the global literal/glossary branch (`active_facet == "all"`), `skill` (`resolution.has_expansion == True`) and `storydata` (`bool(glossary_tokens) == True`) hit the raw literal check (`kw in raw_lower`) BEFORE the `not is_cdb` expansion guard and surface `.cdb` / `.cdb.sig` leafs.

**Exact fix:**
1. Compute `exclude_cdb_unconditionally` **after** `resolution` and `glossary_tokens` are resolved:
   ```python
   exclude_cdb_unconditionally = (
       active_facet != "all"
       or bool(selected_variant_ids)
       or bool(resolution is not None and resolution.has_expansion)
       or bool(glossary_tokens)
   )
   ```
2. Apply `if exclude_cdb_unconditionally and leaf_id in cdb_set: continue` at the top of the global fallback leaf loop (before raw literal matching!).
3. **Preserved escape hatch:** Plain literal lookup like `"0003"` on `All` facet has `active_facet == "all"`, `selected_variant_ids is None`, `resolution.has_expansion == False`, and `glossary_tokens == ()` → `exclude_cdb_unconditionally == False` → `a/masterdata_master_0003.cdb` remains visible (preserving `tests/test_cdn_explorer_tree.py::test_stage1_g07_cdb_exclusion_on_facets_variants_and_50k_composite_budget`).

---

### 2.2 A-14 (+ A-23) — Intent Precision, Honest Candidate Provenance & Union Burst Slot Filtering

#### 2.2.1 `IntentResolver(sqlite_path=...)` Default Catalog Loading (`src/intent_resolver.py`)
- Inspect `IntentResolver.__init__()` (around line 1015).
- Currently, when a caller invokes `IntentResolver(sqlite_path=db_path)` without passing `alias_catalog=...`, `self._catalog` defaults to an empty `AliasCatalog()` (zero loaded units) even though `self._db_cache` loads `db_path` cleanly (`self._db_cache.db_available == True`). Subsequent character lookups hit L1919 (`not patterns.has_who_patterns` and `not char_res.resolved_unit_ids`) and emit a false `"Master DB not loaded: playable unit IDs for ... are unavailable"` notice!
- **Exact fix:** When `alias_catalog is None`:
  - If `sqlite_path is not None` and `Path(sqlite_path).expanduser().is_file()` (or `self._db_cache.db_available` is True), construct `AliasCatalog.from_sqlite(sqlite_path, user_path=...)` (catching `OSError`/`ValueError`/`sqlite3.Error` into `self._warnings` and falling back to `AliasCatalog()`).
  - Preserve explicit `alias_catalog=AliasCatalog(units=[])` passed by unit tests (such as `test_events_truncated_appends_table_notice`) untouched!

#### 2.2.2 `hatsune`/`shiori` Honest Candidate Evidence & Conflict Handling (`src/intent_resolver.py`, `src/cdn_explorer_tree.py`)
Verified in `ddb3218e` (`src/intent_resolver.py:1343-1388, 1556-1616`):
1. **Filename-prefix Candidate evidence:** In `IntentResolver._build_event_patterns(events, *, collision_codename_prefixes=())`:
   - When `collision_codename_prefixes` is non-empty and `not events` (Event Registry has no matching rows), include `"filename prefix (Candidate; heuristic)"` in `evidence_notes` so `candidate_evidence_label` is ALWAYS non-empty (`"Candidate (filename prefix (Candidate; heuristic))"` or `"Candidate (filename prefix heuristic)"`).
   - In `resolve_intent()` collision Rule 2 branch (L1556–1596): when `not matched_events`, use honest Candidate wording in `disambiguation_note` / `summary_note` (e.g., `f"Matched filename candidates for '{who_part}' as Event / Side Story codename (no Event Registry entry); pick a character chip (e.g. Unit / Icon, UB / Char, CG / Still) for the character."`) rather than definitive `"Resolved '...' as Event / Side Story codename"`.
   - In `src/cdn_explorer_tree.py::_build_intent_banner()`: ensure `[Candidate ...]` renders whenever `intent.candidate_evidence_label` is non-empty and never drops Candidate framing on filename-prefix-only hits.
2. **`hatsune`/`shiori` + Event chip + variant/6★ conflict:**
   - Currently at L1556: `if self._is_char_vs_event_collision(who_part) and effective_facet == "event" and rarity_hint is None and selected_variant_ids is None:` handles Rule 2, while if `rarity_hint is not None or selected_variant_ids is not None` it falls through to `_resolve_character_intent(...)` WITHOUT `character_plus_event_conflict=True`!
   - **Exact fix:** Immediately after the Rule 2 `if` block, when `self._is_char_vs_event_collision(who_part) and effective_facet == "event"` (meaning `rarity_hint is not None` or `selected_variant_ids is not None` was active), invoke `_resolve_character_intent(..., effective_facet="event", character_plus_event_conflict=True)` so `is_character_plus_event_conflict == True` yields clean 0 matches + explicit G-06 conflict notice!
   - *(Note: verify `tests/test_explorer_tab.py::test_polish_what_chip_lock_variant_tristate_sync_and_hatsune_event_clear` still passes: clicking Event chip in `ExplorerTabWidgets.select_facet("event")` clears `selected_variant_ids` first when `collision_kind == "char_vs_event"`, so Rule 2 still works from the UI while direct `resolve_intent("6* hatsune", facet_filter="event")` or `resolve_intent("hatsune", facet_filter="event", selected_variant_ids=frozenset({101001}))` reports conflict honestly!)*

#### 2.2.3 Union Burst Slot Filtering & `MAX_RESOLVED_UNIT_IDS` (`src/alias_catalog.py`, `src/metadata_catalog.py`)
Verified in `8c143b7e` (`src/metadata_catalog.py:1432-1495, 1734-1931`) & `69cf0a98` (`src/metadata_catalog.py:1304` & `src/alias_catalog.py:249`):
1. **`src/alias_catalog.py`:**
   - Add `matched_feature_key: str = ""` to frozen dataclass `AliasResolution` (default `""` preserves 100% compatibility; include in `to_dict()` via `asdict(self)`).
   - Set `matched_feature_key=spec.key` in the Layer 3 feature-match return inside `AliasCatalog.resolve()`.
2. **`src/metadata_catalog.py`:**
   - Define `_UNION_BURST_SKILL_SLOTS: frozenset[str] = frozenset({"union_burst", "union_burst_evolution", "sp_union_burst"})`.
   - Extend `_search_unit_skills()` with optional keyword `allowed_slots: AbstractSet[str] | None = None`:
     - When `allowed_slots` is provided:
       - If `not query` and `not bounded_unit_ids`: query `unit_skill_data` directly for rows where any column in `allowed_slots` (present in schema) is `IS NOT NULL AND > 0` (bounded by `limit`), and emit ONLY matching slots in `allowed_slots`!
       - In the slot-matching loop (`for mapping in unit_skill_rows:`): skip any `slot_name not in allowed_slots`!
   - In `MetadataCatalog.search(..., category="Unit skills")`:
     - Resolve `alias_resolution = self.get_alias_catalog().resolve(needle) if needle else None`.
     - Detect Union Burst feature intent:
       - Case A (pure UB feature query, e.g., `"ub"`, `"union burst"`, `"unionburst"`, `"cutin"`, `"cut-in"`, `"cut in"`): `alias_resolution is not None and alias_resolution.matched_feature_key == "union_burst"`. Call `_search_unit_skills("", skill_level=skill_level, limit=active_limit, allowed_slots=_UNION_BURST_SKILL_SLOTS)` directly (skipping raw-text `"ub"` scan so zero `main_skill_*` rows leak!) and tag results with `"Matched via alias": alias_note`.
       - Case B (combined character + UB query, e.g., `"kyouka ub"` or `"pecorine union burst"`, optional nice-to-have if cleanly supported by stripping trailing/leading UB alias token when `alias_resolution` had no direct hit): resolve unit IDs and pass `unit_ids=..., allowed_slots=_UNION_BURST_SKILL_SLOTS`.
       - Generic `"skill"` (`matched_feature_key == "skill"`) keeps existing behavior unchanged.
   - **Co-located A-23 (`_query_table_for_unit_ids`):** Replace `unit_ids[:8]` with `unit_ids[:MAX_RESOLVED_UNIT_IDS]` (already imported at top of `src/metadata_catalog.py`!).

#### 2.2.4 Short 2-Char Alias Boundary (`src/cdn_explorer_tree.py` / `src/alias_catalog.py`)
- Verify in `src/cdn_explorer_tree.py::filter_tree()` what happens when a short 2–3 char character alias (`an`, `ram`, `rem`) resolves to unit IDs (`patterns.has_who_patterns == True`) vs falls into literal OR:
  - When `patterns.has_who_patterns` is `True` (playable unit IDs resolved), verify the character branch does NOT also OR-match raw 2-char ASCII substrings like `"an"` against unrelated paths (`a/banner_...`, `a/bg_land_...`). Only exact unit-ID/Bond/CG patterns should match when `has_who_patterns` is active; preserve `tests/test_alias_catalog.py` and `tests/test_intent_resolver.py` tests for `"an"` / `"rin"`!

---

### 2.3 A-15 — G-12 Busy-Locking on `Options` Menu (`src/gui.py`)

Verified from `326b9a07`:
- `_build_menubar()` creates `self.options_menu` with state-changing entries `Edit User Aliases (user_aliases.json)...` and `Reload Aliases`, alongside read-only folder entries (`Open Alias Folder...`, `Open Output Folder...`) and safe `Exit Kyouka`.
- **Exact fix:**
  1. Store the exact menu entry labels (or indices) for the two state-changing commands in `self._busy_locked_options_entries: tuple[str, ...] = ("Edit User Aliases (user_aliases.json)...", "Reload Aliases")` (matching exact labels created in `_build_menubar()`).
  2. In `_set_busy(busy: bool)`:
     - When `busy=True`: snapshot each entry's pre-busy state via `self.options_menu.entrycget(label, "state")` into `self._saved_options_menu_states` and call `self.options_menu.entryconfigure(label, state="disabled")` (wrapped safely for headless/mock tests where `options_menu` may be absent).
     - When `busy=False`: restore saved states via `self.options_menu.entryconfigure(label, state=saved_state)` and clear `self._saved_options_menu_states`.
     - Leave `Open Alias Folder...`, `Open Output Folder...`, and `Exit Kyouka` unlocked!
  3. Add defensive `if getattr(self, "_busy", False): return` guards at the top of `_edit_user_aliases()` and `_reload_aliases()`.

---

### 2.4 A-16 — Responsive Scrollable Settings Viewport & Startup Screen Clamp (`src/ui/settings_tab.py`, `src/gui.py`)

Verified directly against `src/ui/settings_tab.py` (`71084b0f`) and `tests/test_settings_tab.py`:
1. **`src/ui/settings_tab.py` (Strict G-09: allowed internal imports are ONLY `.palette` and `.scroll_helper` — ZERO `src.gui`, `src.config`, `src.dataminer`, `PIL`, `pystray`, `UnityPy`!):**
   - Structure `self.frame` (`padding=(8, 6)`, `columnconfigure(0, weight=1)`, `rowconfigure(0, weight=1)`, `rowconfigure(1, weight=0)`):
     - **Row 0 (expanding scrollable viewport):** `scroll_host` frame containing `self.canvas = tk.Canvas(scroll_host, background=COLORS["bg"], highlightthickness=0, borderwidth=0)` (`col=0`, `sticky="nsew"`) + `self.scrollbar = ttk.Scrollbar(scroll_host, orient="vertical", command=self.canvas.yview)` (`col=1`, `sticky="ns"`).
     - Inside `self.canvas`, create `self.content = ttk.Frame(self.canvas)` via `self._content_window = self.canvas.create_window((0, 0), window=self.content, anchor="nw")`, hosting `self._left_card` (`left`) and `self._right_card` (`right`).
     - **Responsive 2-column ↔ 1-column reflow:** On `<Configure>` of `self.canvas`:
       - Set `self.canvas.itemconfigure(self._content_window, width=width)`.
       - Compute `two_col_needed = left.winfo_reqwidth() + right.winfo_reqwidth() + 18`.
       - When `width >= max(860, two_col_needed)`: place `left` at `(row=0, col=0, padx=(0, 6), pady=0)` and `right` at `(row=0, col=1, padx=0, pady=0)` with `columnconfigure(0, weight=1)` and `columnconfigure(1, weight=1)`.
       - When `width < max(860, two_col_needed)` (e.g., `980x680` at `tk scaling 2.0` where `left + right` wants `~1246px`): stack `left` at `(row=0, col=0, padx=0, pady=(0, 6))` and `right` at `(row=1, col=0, padx=0, pady=0)` with `columnconfigure(0, weight=1)` and `columnconfigure(1, weight=0)`!
       - Also ensure `typetree_btns` fits comfortably inside `right` without overflowing `956px` at `scaling 2.0`.
     - Attach `self.scroll_controller = attach_subtree_mousewheel(self.canvas, self.content)` and toggle `self.scrollbar` via `grid()` / `grid_remove()` when `content.winfo_reqheight() > canvas.winfo_height() + 2` (resetting `yview_moveto(0.0)` when all content fits).
     - **Row 1 (fixed bottom action bar OUTSIDE scroll canvas):** `btn_save_row` holding `self.btn_save_settings` and `self.btn_reset_settings` (`row=1, column=0, sticky="ew", pady=(4, 0)`). This guarantees `Save Settings` and `Reset to Defaults` are ALWAYS mapped and reachable inside `980x680` @ `scaling 2.0`, even in the full shell where the notebook page only gets `956x331`!
     - **Cleanup:** In `SettingsTab.dispose()`, also cancel any pending scroll `after_idle` handle and call `self.scroll_controller.cleanup()`.
     - **Compatibility:** Keep every existing public attribute on `SettingsTab` (`frame`, `widgets`, `set_*`, `btn_*`, `master_db_*`, `audio_codec_label`, `video_codec_label`, `typetree_label`, `update_custom_url_state()`, `dispose()`) unchanged.
     - **Check `tests/test_settings_tab.py::test_standalone_fit_inside_980x680_at_tk_scaling_2`:** Notice at `980x680` @ `scaling 2.0` if `left` and `right` stack vertically, `btn_clear_typetree` is inside `right` below `left` — verify `btn_clear_typetree` has zero horizontal clipping (`clear_right <= 980`), is reachable by scrolling (`canvas.yview_moveto(1.0)`), AND `btn_save_settings` is IMMEDIATELY inside `<= 680` without scrolling! Update `test_standalone_fit_inside_980x680_at_tk_scaling_2` cleanly to verify BOTH standalone and realistic full-shell (`956x331` notebook page) viewports!
2. **`src/gui.py` startup screen clamp:**
   - Add a pure testable helper `_compute_clamped_window_geometry(screen_w: int, screen_h: int) -> tuple[int, int, int, int]` returning `(init_w, init_h, min_w, min_h)`:
     - When `screen_w <= 0` or `screen_h <= 0`: return `(1180, 820, 980, 680)`.
     - Otherwise:
       - `avail_w = max(320, screen_w - 40)`, `avail_h = max(240, screen_h - 80)`
       - `min_w = min(980, avail_w)`, `min_h = min(680, avail_h)`
       - `init_w = min(1180, max(min_w, avail_w))`, `init_h = min(820, max(min_h, avail_h))`
   - Call it in `KyoukaAssetExplorerApp.__init__` using `root.winfo_screenwidth()` / `root.winfo_screenheight()`.

---

### 2.5 A-17 — Complete `StringVar` Trace Ownership & Teardown

Verified directly in `326b9a07`, `8483ee68`, `168744fa`, and `a5d9f853`:
1. **`src/gui.py` (`_show_metadata_inventory()` and `_show_metadata_comment_inventory()`):**
   - Create `filter_var = tk.StringVar(master=win)` and store `trace_id = filter_var.trace_add("write", _refill)`.
   - Guard `_refill` with `if not tree.winfo_exists(): return` (inside `try ... except tk.TclError: return`).
   - Add an idempotent `_cleanup_trace()` removing `trace_id` (`filter_var.trace_remove("write", trace_id)` inside `try/except (tk.TclError, ValueError)`), wired to both `win.bind("<Destroy>", lambda e: _cleanup_trace() if getattr(e, "widget", None) is win else None, add="+")` and the Close button command before `win.destroy()`.
2. **`src/ui/download_right_panel.py` & `src/ui/download_tab.py`:**
   - Add `_trace_bindings: list[tuple[tk.Variable, str]] = field(default_factory=list)` and `_disposed: bool = field(default=False, init=False)` to `DownloadRightPanelWidgets`.
   - Record all **6** `trace_add("write", ...)` tokens created in `build_download_right_panel()`:
     1. `manifest_filter_var`
     2. `bundle_filter_var`
     3. `file_filter_var`
     4. `except_filter_var`
     5. `cdb_export_scope_var`
     6. `cdb_local_input_var`
   - Implement idempotent `DownloadRightPanelWidgets.dispose(self) -> None` removing every `(var, trace_id)` in `self._trace_bindings` safely and clearing the list.
   - In `DownloadTab.dispose()` (`src/ui/download_tab.py:449-484`), invoke `self.right_panel.dispose()` alongside existing cleanup!
3. **`src/ui/spine_tab.py`:**
   - Capture `self._unit_trace_id: str | None = self.unit_var.trace_add("write", lambda *_: self.update_hint())` (replacing the discarded call at line 37).
   - Add `self._disposed = False`, `self.frame.bind("<Destroy>", self._on_destroy, add="+")`, and idempotent `dispose(self) -> None` removing `self._unit_trace_id` cleanly.

---

### 2.6 A-18 — Cancel-and-Exit Bounded Deadline & Escape Hatch (`src/gui.py`)

Verified from Qwen S5 M-2 (`20df6759`):
- Define `CLOSE_DRAIN_TIMEOUT_SECONDS = 15.0` at module level in `src/gui.py`.
- In `_on_close(self, *, force_quit: bool = False)`:
  - If `self._close_when_idle` is ALREADY `True`:
    - If `force_quit`: immediately stop tray (if still active) and call `self.root.destroy()`!
    - Else (user clicked `X` a second time while waiting): ask `messagebox.askyesno("Force Exit", "A background task is still shutting down. Force-close Kyouka now?", parent=self.root)`; if Yes, immediately stop tray and destroy root!
    - Return without losing the active wait loop if user chose No.
  - When entering `_close_when_idle = True` for the first time: record `self._close_wait_started_at = time.monotonic()` and schedule `_wait_for_cancelled_task_before_close()`.
- In `_wait_for_cancelled_task_before_close()`:
  - Check whether worker is still alive (`thread is not None and thread.is_alive()` or `self._busy`).
  - If NOT busy/alive -> stop tray + destroy root cleanly (existing path).
  - If elapsed `time.monotonic() - self._close_wait_started_at >= CLOSE_DRAIN_TIMEOUT_SECONDS`:
    - Log a warning (`"Background worker did not stop within drain timeout; forcing exit."`), stop tray (if active), and call `self.root.destroy()` so the GUI can never hang permanently.
  - Otherwise reschedule `self.root.after(100, self._wait_for_cancelled_task_before_close)`.
- Keep all existing close-state-machine tests in `tests/test_completion_popup_and_tray.py` 100% green.

---

### 2.7 A-19..A-22 — Co-Located Low Hygiene Fixes

1. **A-19 (`src/gui.py`):** Remove orphaned dead method `_set_preview_text()` (referencing deleted `self.preview_text`; confirm zero callers/tests via grep).
2. **A-20 (`pae_gui.py`, verified in `acd484d1`):**
   - Replace `"lalu klik dua kali 'run_gui.bat'."` with `"then double-click 'run_gui.bat'."`.
   - Align the pip install hint (`python -m pip install requests Pillow` vs `_check_core_dependencies()`) so checked packages and printed install command match accurately.
3. **A-21 (`src/cli.py`, `priconne_asset_extractor.py`):**
   - In `src/cli.py::_run_noninteractive()`, change `if args.workers:` → `if args.workers is not None:` so `--workers 0` clamps to `1` (`max(1, min(MAX_DOWNLOAD_WORKERS, args.workers))`), consistent with `--convert-workers`.
   - In `priconne_asset_extractor.py`: when launching GUI without `--gui`, only fall back to interactive CLI on GUI/Tk availability errors (`ImportError`, `ModuleNotFoundError`, `tk.TclError` / `RuntimeError` from missing display) rather than swallowing unrelated runtime bugs — while keeping existing `--gui` failure exit `1` and headless fallback tests passing!
4. **A-22 (`src/gui.py`):**
   - Guard `_dropped_ui_events` increments/resets with `self._ui_drop_lock = threading.Lock()` (lazily safe via `getattr` for `object.__new__(KyoukaAssetExplorerApp)` unit tests!).
   - Inspect `_start_automatic_probe()`: when `_AUTOMATIC_SLOT.acquire(blocking=False)` fails because a foreground check holds slots, check whether setting `self._refresh_requested = True` conflicts with `tests/test_startup_probe.py::test_foreground_10_workers_blocks_gui_automatic_probe_without_exceeding_budget` (remember that test asserts `self.assertIsNone(app._automatic_probe)` and `app.version_status_var.set.assert_called_with("(Check failed · Retry)")` — keep those assertions green while ensuring double-click retry and idle re-arm stay clean!).

---

## 3. Lean Verification & Test Plan (Smart Agent Targeted Suite)

Reuse existing fixtures in the exact owning test modules (zero raw Japanese characters, zero live network):
1. `tests/test_cdn_explorer_tree.py` (A-04, A-14): `skill` and `storydata` exclude `.cdb` and `.cdb.sig`; plain literal `0003` on `All` facet retains `a/masterdata_master_0003.cdb`; short alias `"an"` does not false-match unrelated substring paths when resolved as unit.
2. `tests/test_intent_resolver.py` (A-14): `IntentResolver(sqlite_path=db_path)` loads default `AliasCatalog` without emitting `"Master DB not loaded"`; `hatsune event` / `shiori event` with empty Event Registry emit Candidate evidence label & non-definitive Candidate banner; `6* hatsune` + Event chip sets `is_character_plus_event_conflict=True`.
3. `tests/test_metadata_catalog.py` (A-14, A-23): `MetadataCatalog.search(..., category="Unit skills")` returns ONLY UB slots (`union_burst`, `union_burst_evolution`, `sp_union_burst`) for `ub`, `union burst`, `unionburst`, `cut-in`, with zero `main_skill_*` leakage; `_query_table_for_unit_ids` honors `MAX_RESOLVED_UNIT_IDS` (12).
4. `tests/test_settings_tab.py` (A-16): standalone AND realistic full-shell (`956x331` notebook page inside `980x680` @ `tk scaling 2.0`) tests verifying `btn_save_settings` is visible without scrolling (`<= 680`), `btn_clear_typetree` has zero horizontal clipping (`<= 980`) and is reachable via vertical scroll, plus `dispose()` detaches traces & scroll controller.
5. `tests/test_download_tab.py` (A-17): destroying `DownloadTab` leaves `trace_info() == []` on all 6 `DownloadRightPanelWidgets` variables (`manifest_filter_var`, `bundle_filter_var`, `file_filter_var`, `except_filter_var`, `cdb_export_scope_var`, `cdb_local_input_var`) and fires zero callbacks post-destroy.
6. `tests/test_spine_tab.py` (A-17): destroying `SpineTab` leaves `unit_var.trace_info() == []` and triggers zero callbacks post-destroy.
7. `tests/test_gui_settings_and_presets.py` (A-15, A-16, A-17, A-22): `_set_busy(True)`/`(False)` disables & restores `Edit User Aliases` and `Reload Aliases` in `options_menu` while keeping folder/Exit enabled and guarding direct calls; `_compute_clamped_window_geometry` clamps small screens; both `_show_metadata_inventory()` and `_show_metadata_comment_inventory()` leave `filter_var.trace_info() == []` after Toplevel destroy with zero `TclError` on post-destroy writes.
8. `tests/test_completion_popup_and_tray.py` (A-18): wedged worker hits `CLOSE_DRAIN_TIMEOUT_SECONDS` (patched small) and destroys root cleanly; `force_quit=True` during `_close_when_idle=True` exits immediately.
9. `tests/test_cli_exit_codes.py` (A-20, A-21): `--workers 0` clamps `settings.max_workers` to `1`, `--workers -1` -> `1`, `--workers 99` -> `MAX_DOWNLOAD_WORKERS`, omitted preserves existing value; `pae_gui.py` has zero Indonesian fragment (`"lalu klik"`).

---

## 4. Mandatory Stop-After-Coding Handoff Contract

- **Smart Agent MUST STOP** after:
  1. Implementing Sections 2–3 in worktree `D:\Kyouka-pr3` on branch `fix/hardening-pr3-search-gui-cli-polish` (branched from `origin/main` `3100820932960811a950fcf30c9d30c01f6bf813`).
  2. Running `py -3.12 -m py_compile` on touched `.py` files and targeted `py -3.12 -m unittest -v` on ONLY the modified test modules.
  3. Publishing the handoff report to `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-26-hardening-pr3-implementation-report.md` (on `main` branch of `D:\A`, NOT a side branch) ending with `[HANDOFF: READY FOR TESTING & CHORES]`.
- **Smart Agent MUST NOT:** run full discovery, run Ruff sweeps, bump version to `1.0.147`, edit docs/ledger/README, commit or push the Kyouka source branch, open a PR, or merge! Those belong strictly to **Chores Agent** and **Lead Web AI**.
