<!-- Misora/Reviews/v169_audit/2027-01-01_Seg03_Workspace_Mixins_Dual_Subtitle_Qwen.md -->
# Seg03 Blind Adversarial Audit — Workspace Mixins / Dual / Subtitle
**Repo:** `ImaterialC/Misora-Editor` @ `main` · canonical `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`) · Riri slice base `83794b7d0d3e` (same `8ced16c` content; `orig_line = slice_start + local_line − 1`)
**Scope:** no UnityPy, no Windows display. Headless Linux sandbox (no `_tkinter`); Tk semantics verified against CPython 3.10 stdlib source and Tk 8.6 `tkPanedWindow.c`.
**Method:** raw-source fetch + AST audit + headless logic execution with stub `tkinter`/`ui.*` + property tests + micro-benchmarks. Git-blob SHA-1 cross-check attempted.

> **Line-number provenance / honesty note.** Monolith citations use the repo's own slice-index symbol spans (authoritative). Canonical-file line numbers are from the fetched raw text: `debug_console.py` reconstructs to 22 295 B vs API 22 296 B (±1, within-line delta → line numbers stable); `side_drawer.py` raw fetch strips backslashes inside glossary string literals (byte delta 57, **no line-count change** → method line numbers stable). Two would-be findings were **killed by verification** (see §3): the glossary `\n` entry is correct in the real blob, and `Text.count(...,"displaylines")` returns a tuple on CPython (so the height-sync branch is fine).

---

## 1. BUG (P0/P1/P2)

### P1-A · DebugConsole: one transient view exception permanently kills the feed — `PROVEN-IN-SANDBOX`
`ui/dialogs/debug_console.py` · `DebugConsoleController._broadcast` **L125–133**, `set_paused` **L135–150**.
`_broadcast`/`set_paused` call `self.detach(view)` on **any** `Exception` from `set_entries`/`set_paused`. A transient `TclError` (theme swap mid-render, momentary widget state) permanently removes a *live* docked view; nothing ever re-attaches it → console silently goes dead.
Sandbox: attach healthy view → make `set_entries` raise once → next `_append` detaches → heal view → further `_append` never delivers. `views after transient error: 0... permanently detached: True`.
Fix: distinguish "widget gone" (`winfo_exists` false) from transient render errors; retry/skip instead of detach.

### P1-B · DualView snapshot "cache" invalidation is O(document) on every call — `PROVEN-IN-SANDBOX`
`ui/dual_view.py` · `DualViewController._snapshot_for_index` **L605–660** (slice 02).
The cache key embeds `id(snapshot), id(doc), len(boxes)` **plus a full tuple of every box's uid/speaker/kind/voice_cue and every seg's text + record.args + continuation flag**. This key is rebuilt and compared on **every** call — including cache hits — and the function is invoked per recycled pool card during All Script scroll (`_bind_as_pool_card` → `populate_pool_card_source` → `_snapshot_for_index`).
Benchmark (1200 boxes × 2 segs × 54 chars): **~3.98 ms/call on a pure cache HIT**, ≈ **39.8 ms per 10-card scroll frame before any resolve work** → scroll jank that scales with document size. The invalidation check costs more than re-resolving.
Fix: invalidate via a monotonic document/snapshot version counter (O(1)); keep the content tuple only as a debug assertion.

### P1-C · Side-drawer "Pin" (#6) is a placebo — `SOURCE-OBSERVED`
`ui/mixins/side_drawer.py` · `_toggle_side_drawer_pin` **L457–462**; button built in `_build_side_drawer` **L166–209**.
`_side_drawer_pinned` is written/read **only** by its own toggle. Exhaustive search of `ui/pa01_layout.py` (`sync_right_rail_visibility`, `collapse_left_panel_if_narrow`) returns **zero** references; no reader exists in any Seg03 canonical file or fetched slice. The pin changes an icon + toast but no layout/behavior consumes the flag → dead feature.
Fix: wire the flag into rail/drawer persistence (e.g. suppress auto-collapse / `sync_right_rail_visibility` when pinned) or remove the control.

### P2-A · Pin icon/state inversion; first pin click is a visual no-op — `PROVEN-IN-SANDBOX`
`side_drawer.py` · `_build_side_drawer` (pin button `text="📌"`) + `_toggle_side_drawer_pin` **L457–462**.
Button is built showing 📌 while `_side_drawer_pinned` defaults **False**. Sandbox: `toggle1 → (pinned=True, icon='📌')` (no change), `toggle2 → (pinned=False, icon='📍')`. Icon is inverted relative to state and the first "pin" produces no visual feedback.
Fix: initial icon 📍; derive icon from state at build time.

### P2-B · `exportselection=False` coverage gaps — `PROVEN-IN-SANDBOX` (AST) + `SOURCE-OBSERVED`
Charter requires coverage on all `tk.Text`/`tk.Entry`.
- `side_drawer.py` **L223** `ent_glossary_filter = tk.Entry(...)` — **missing** (AST: `exportselection=False` absent). `txt_glossary` L245 ✓.
- `debug_console.py` **L316** `_search_entry = tk.Entry(...)` — **missing**. `self.text` L362 ✓.
- `ui/dual_view.py` `source_box0_title` / `source_box0_subtitle` `tk.Entry(state="readonly")` in `__init__` **L50–269** — missing (readonly entries still select/export).
- `ui/subtitle_editor.py` `self.find` / timing `ttk.Entry` (`__init__` **L49–149**) — missing (`_scroll_text`/`self.original` do set it ✓).
Impact bounded on Windows (no PRIMARY) but violates the charter and leaks selection on X11.

### P2-C · TkVar `master=` passed positionally, not explicitly — `PROVEN-IN-SANDBOX` (AST) + `SOURCE-OBSERVED`
Charter: explicit `master=` on all `tk.*Var`.
- `debug_console.py` **L285–286** `tk.StringVar(self, value=...)` ×2 — positional (AST: `master_kw=False`).
- `ui/mixins/bottom_dock.py` `var_raw_text_transform = tk.StringVar(self, value="Original")` (`_build_bottom_dock` **L40–384**).
- `ui/subtitle_editor.py` `self.query/filter/source_column/start/end = tk.StringVar(frame,...)` / `BooleanVar(frame,...)` (**L49–149**).
Functionally bound; hygiene violation only. (`side_drawer.py` L221 and chrome search/replace/scope vars use `master=` correctly ✓.)

### P2-D · Ghost `"sel"` survives keyboard navigation in All Script — `SOURCE-OBSERVED`
`ui/mixins/all_script_view.py` · `_on_as_card_click` **L1722–1761** / `_on_as_box0_click` **L1686–1712** clear `"sel"` on *other* cards + Box 0, but `_focus_continuous_box` **L1863–1926** (arrow-key / search-jump path) does **not**. Selecting text in card A then pressing Down leaves A's selection highlighted while the active card moves → multiple highlighted cards. Recycling clears it only via full delete on rebind.
Fix: sweep `"sel"` in `_focus_continuous_box` / `_set_as_active_card`.

### P2-E · `<Shift-Button-1>` unguarded on read-only click lists — `PROVEN-IN-SANDBOX` (bind set) + `SOURCE-OBSERVED`
`side_drawer.py` `_build_glossary_tab` **L211–290** binds `Button-1`, `B1-Motion`, `Shift-B1-Motion`, `Triple`, `Double` — **not** `Shift-Button-1` (sandbox bind-set confirms). Same pattern in `panels.py` `txt_results` / `txt_opened_files` (`_build_main_panels`, slice 01). Shift-click can extend a ghost selection on disabled Text (class binding). `exportselection=False` limits clipboard impact; visual artifact remains.

### P2-F · DebugConsole auto-scroll yanks to bottom; full rebuild per poll/keystroke — `PROVEN-IN-SANDBOX`
`debug_console.py` · `DebugConsoleView._render` **L482–509**.
`self.text.see("end")` runs unconditionally whenever entries exist — no tail-follow gate. Sandbox with `yview()=(0.05,0.25)` (user reading history): `see() calls: ['end','end']`. Every 200 ms broadcast (and every search-trace keystroke) does `delete("1.0","end")` + reinsert up to 2000 lines (`deletes:2, inserts:100` for 2 renders of 50 entries). User cannot inspect history without Pause.
Fix: only `see("end")` when already at tail; incremental append instead of full rebuild.

### P2-G · `open_popout()` after `shutdown()` resurrects an implicit root — `PROVEN-IN-SANDBOX`
`debug_console.py` · `open_popout` **L161–202**, `shutdown` **L250–268**.
`shutdown` nulls `app`/`logger` but `open_popout` has no `_stopped` guard: `tk.Toplevel(master or self.app)` → `Toplevel(None)`. Sandbox: `Toplevel master arg after shutdown: None | _stopped: True`. Post-teardown call creates a default root.
Fix: early-return when `_stopped`.

### P2-H · Controller robustness cluster — `PROVEN-IN-SANDBOX`
`debug_console.py`:
- `_append` **L119–123**: `if items:` is always truthy for a generator → broadcasts on empty iterator (`broadcasts after empty generator: 1`).
- `set_paused`/`_paused_pending` (`deque(maxlen=2000)`): pause overflow silently drops oldest (`2500 → kept 2000, first kept m500`).
- `start` **L88–103**: seed dedupe by `(timestamp,level,category,message)` drops a *distinct* queued event identical to history (`history=1 queued=1 → entries:1`).
- `attach` **L64–72**: setter exception propagates unguarded (unlike `_broadcast`), leaving the view registered (`RuntimeError propagated... view left in views: True`).

### P2-I · All Script caret restore condition inverted — `SOURCE-OBSERVED`
`all_script_view.py` · `_on_toggle_continuous_view` **L624–692** (slice 02).
Exit branch extracts `char_offset` from `txt_continuous` only `if not self.current_doc and hasattr(self,"txt_continuous")`. With a document open (virtual pool, not `txt_continuous`), offset stays 0 → caret returns to `1.0`; the active card's `txt_body` offset is never captured. Caret position lost when leaving All Script with a doc.

### P2-J · Dual `_set_active` requested/active desync on pane-add failure — `SOURCE-OBSERVED`
`ui/dual_view.py` · `_set_active` **L481–546**. `toggle()` sets `requested=True` then `_set_active`; if `split.add` raises, `enabled=False` → `active=False` but `requested` stays True → next toggle sets `requested=False` (no-op) → user must toggle twice to recover.

### P2-K · Hidden Dual source pane still fully populated on every scroll rebind — `SOURCE-OBSERVED`
`ui/dual_view.py` · `populate_pool_card_source` **L1160–1341** + `all_script_view.py` `_bind_as_pool_card` **L1340–1363**.
Even when Dual is inactive, each rebind resolves the snapshot, formats text, and `delete/insert`s the (then `pack_forget`-ten) `txt_source`. Async MeCab is correctly gated by `self.active`, but the synchronous format cost is paid per card per scroll frame.
Fix: skip source population when `not (self.active and all_script)`.

### P2-L · Subtitle defensive gaps — `SOURCE-OBSERVED` (UI-gated, low)
`ui/subtitle_editor.py`:
- `restore_original` **L512–521**: `s.original.by_uid[self.row.uid]` direct index → `KeyError` for added cues (button disabled in `inspect`, but no internal guard).
- `populate` **L296–323**: `passes[s.filter]` → `KeyError` if a stale/unknown filter value is restored from persistence.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- **Legacy-seam ceremony** (`SOURCE-OBSERVED`): `resolve_legacy_callable("create_tooltip", create_tooltip)` / `resolve_legacy_symbol("NGUI_GLOSSARY_ITEMS", NGUI_GLOSSARY_ITEMS)` re-resolve symbols already imported at module top, on every build/filter call (`side_drawer.py`, `panels.py`, `chrome.py`, `all_script_view.py`). Runtime indirection with no demonstrated alternate provider in-segment.
- **`_ReplaceRowProxy`** (`chrome.py` **L15–41**, slice-index): 27-line pack/grid adapter, yet `_show_replace_row`/`_hide_replace_row` (**L633–653**) grid the widgets directly. The proxy is a compat shim whose methods forward to logic that bypasses it.
- **Dead WCAG computations** (`SOURCE-OBSERVED`): `hl_fallback`/`hl_fg` computed but never used in `_apply_as_card_visual_state` (**L1150–1234**), `_bind_as_box0_card` (**L1048–1148**), `_populate_as_card_body` (**L1278–1338**).
- **Snapshot cache** (see P1-B): the invalidation machinery is heavier than the work it avoids — textbook over-engineering with negative payoff.
- **Mid-file `import tkinter` + comment** (`debug_console.py` **L273–276**): "importing it does not create a root" is true of *any* tkinter import; the deferred placement + comment is cargo-cult (only `tk.Tk()` creates a root).
- **`_on_destroy` Tooltip internals** (`debug_console.py` **L542–581**): manually nulls `tip.widget/_label/tip_window` and `widget._tooltip` — fragile coupling to `ui.widgets.ToolTip` private shape; should be a single `tip.destroy()`.
- **`refresh_source` re-themes every navigation** (`dual_view.py` **L790–991**): calls `apply_theme(sync_pool=False)` (≈20 widget reconfigures + `ttk.Style`) on every box change.
- **Tripled MeCab stale-gen guard stacks** (`bottom_dock.py` `_refresh_raw_text_panel` **L838–1034**, `dual_view.py` `refresh_source`/`populate_pool_card_source`): three near-identical gen/inflight/epoch/doc/idx/transform guard ladders. Correct (see §3) but ripe for a shared helper.
- *(Not overeng — credit where due)* `_CardBoolState` (`all_script_view.py` **L181–193**) is a sensible zero-Tcl-handle boolean for ≤1000 pool cards; `_compute_as_shift_selection` is a clean pure helper.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

**False positives killed by verification (blind-audit discipline):**
- **Glossary "Explicit Line Break" is CORRECT.** Raw fetch shows `"tag":"n"` / `"First linenSecond line"`, but the git-blob base64 decodes to `"tag": "\\n"`, `"syntax": "First line\\nSecond line"`, `"insert_open": "\\n"` → real source is `"\\n"` (literal backslash-n, the correct NGUI tag). The raw extractor strips backslashes. **No bug.** *Saran:* add a regression test asserting `insert_open == "\\n"` so tooling/serialization can't silently regress it.
- **`Text.count(...,"displaylines")` height-sync is fine.** CPython 3.10 `tkinter.Text.count` returns `(res,)` for a single option → `disp[0]` valid; `_sync_box0_meta_widget_height` (**L77–108**) / `_recompute_as_box0_height` (**L945–1014**) work. *Do not "fix" the subscript.*
- **`tk.PanedWindow.paneconfigure(hide=True)` is valid.** Tk 8.6 `tkPanedWindow.c` `paneOptionSpecs` includes `{TK_OPTION_BOOLEAN,"-hide","hide","Hide",...}` → `SubtitleWorkspaceController.show` (**L204–221**) is correct.

**Verified-correct (keep):**
- **Shift range math** — `_compute_as_shift_selection` (**L40–65**): 20 000 randomized cases vs an Excel model, **0 mismatches**; anchor-crossing/shrink/disjoint-preservation all hold (`PROVEN-IN-SANDBOX`).
- **Glossary line-map** — `_render_glossary_list` (**L402–424**): 18 items → 54 mapped lines, every non-blank line mapped, no blank mapped, no off-by-one (`PROVEN-IN-SANDBOX`). Blank separators are intentional dead-zones.
- **MeCab stale-gen guards** (raw_text / dual_source / pool): gen + inflight req_key + config_epoch + doc-identity + index + box0 + transform + (pool) bound uid checks are comprehensive; recycle-after-dispatch is correctly rejected.
- **Subtitle import-preview re-entrancy** (`preview`/`import_cues` **L674–816**): digest+locked+timing before/after guard around the modal, locked-cue skip in text mode, `grab_set`/`wait_window`/finally-destroy — solid.

**Kritik / Saran (prioritized):**
1. Fix P1-A (detach-on-transient) and P1-B (O(1) snapshot invalidation) first — both are silent, scale with usage, and have cheap fixes.
2. Wire or delete the pin (P1-C/P2-A); a toast-only control erodes trust.
3. Charter sweep: add `exportselection=False` to the four Entry sites (P2-B) and convert positional TkVar masters to `master=` (P2-C). One lint rule (`tk.*Var`/`Entry`/`Text` kwargs) would prevent recurrence.
4. Add a tail-follow gate + incremental append to the console (P2-F); gate `see("end")` on `yview()[1] >= ~0.999`.
5. Centralize `"sel"` clearing in the active-card transition (P2-D) and guard `Shift-Button-1` on disabled click lists (P2-E).
6. Capture per-card caret offset when leaving All Script (P2-I); skip hidden-source population (P2-K).
7. **Fragile index-based menu restore** (`subtitle_editor.py` `movie_menus` **L181–202**, `chrome.py` `_sync_edit_menu_states` hardcodes entries 0/1): label/index capture breaks if menus rebuild while movie mode is active. Prefer label-keyed restore.
8. **`export_script` open-doc collision guard** (`subtitle_editor.py` **L818–860**): `path.resolve() in self.app.open_documents` assumes resolved-`Path` keys; verify against `_find_open_doc_key` normalization or the guard can silently miss.
9. Tooling: the raw extractor mangles backslashes and base64; for future blind audits, anchor byte-exact claims on git-blob SHA-1 (attempted here; canonical reconstructions are within 1 B / line-stable, monolith spans taken from the repo's own indexes).

**Verdict:** No P0. Three P1 (console feed death, snapshot-cache scroll jank, dead pin) plus a cluster of P2 hygiene/UX issues. Core selection math, glossary mapping, MeCab staleness, and subtitle import-preview are sound. The dominant systemic risks are *exception-means-detach* semantics and *O(n) invalidation on hot paths*.