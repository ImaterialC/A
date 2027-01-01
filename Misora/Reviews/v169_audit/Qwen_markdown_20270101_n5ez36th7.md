# Misora/Reviews/v169_audit/2027-01-01_Seg05_Dialogs_Options_Integrity_Lifecycle_Qwen.md

 Blind adversarial audit — Segment 05 · `ImaterialC/Misora-Editor` @ `main`
 Canonical commit: `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`) · Riri slice indexes: `83794b7d0d3e3dced41b12b1842a7c2a9c6a4187` (base `8ced16c`)
 Auditor: Qwen · Date: 2027-01-01 · Scope: dialogs / options tabs / bundle integrity / lifecycle (no UnityPy, no Windows display)

## Audit method & verification caveats (read first)

- Sandbox has no network egress and no `_tkinter`/display. Canonical sources were fetched verbatim from raw.githubusercontent.com; monoliths were read via the Riri slices (`orig_line = slice_start + local_line - 1`) and/or full raw fetch.
- `PROVEN-IN-SANDBOX` = the actual fetched source was executed in the sandbox against Tk/host stubs (logic-level probe), or a pure function was executed directly. It does NOT claim a live Windows/Tk session. `SOURCE-OBSERVED` = defect read directly from cited source, not runtime-reproduced.
- Line numbers: `bundle_tools_kernel.py`, `continuation_warning.py`, `inject_dialog.py` were AST-mapped in-sandbox (exact). Monolith lines come from the authoritative slice indexes (exact symbol ranges; sub-statement lines marked `~`). `tier2_kernel.py`, `tier2_restore_dialog.py`, `bundle_integrity_dialog.py`, `translation_inspector_dialog.py` were line-counted manually from the fetched raw text (±2). `appearance_tab.py` / `ai_log_tab.py` lines are approximate (`~`, symbol-first citation). Pasted blobs for continuation_warning/inject_dialog were 6 bytes smaller than the GitHub blobs (intra-line whitespace only; line counts/AST structure consistent), so line citations are stable.
- Cross-boundary context verified (not audited): `ui/geometry.py`, `core/tier2_backup.py`, `core/mtl_engine.py`, `core/mtl_plugins/__init__.py`.

Coverage map:
| File | Depth |
|---|---|
| appearance_tab.py, ai_log_tab.py | full read (canonical) |
| continuation_warning.py, inject_dialog.py | full read + AST map + sandbox probes |
| bundle_integrity_dialog.py, translation_inspector_dialog.py | full read |
| tier2_restore_dialog.py, tier2_kernel.py | full read + line count |
| bundle_tools_kernel.py | full read + AST map + 8 sandbox probes |
| bundle_audit_common.py (753L), options_modal.py (828L) | full raw read + index map |
| common.py | slices 1+3 (safe_grab_release, AutoWordWrapDialog) |
| lifecycle_prefs_kernel.py (1881L) | all 4 slices |
| mtl_xuat_tab.py (1345L) | slices 1+3 full, slice 2 targeted |
| mecab_glossary_tab.py (716L) | slice 2 full + index (slice 1 build-section index-only) |
| setup_wizard.py (665L) | slice 1 targeted + slice 2 full |
| paths_tab.py (852L) | INDEX-ONLY — shallow coverage, no findings claimed |

---

## 1. BUG (P0/P1/P2)

### P0 — none found.
### P1 — none proven.
No data-loss or security-bypass path was demonstrated. The two candidates that looked P1 on first read were dissolved by cross-boundary verification (see OPINION §3.1: MTL engine-ID mapping; Tier-2 fast-check path normalization). Remaining defects are P2.

### B1 · P2 · PROVEN-IN-SANDBOX — Continuation dialog jumps off the parent's monitor (multi-monitor)
- `ui/dialogs/continuation_warning.py` `ContinuationWarningDialog._fit_and_center` L333-358: clamps with `sw = max(640, self.winfo_screenwidth())` / `sh = ...screenheight()` (primary screen on Windows) and `x = max(16, min(x, sw - w - 16))`.
- Probe (fake widgets, real method source): parent at (2200,100) on a right-hand secondary monitor → dialog geometry `628x508+1276+296` (yanked to primary); parent at (-1600,100) on a left monitor → `628x508+16+296`. Primary-monitor cases center/clamp correctly.
- Contrast: `InjectDialog.__init__` (inject_dialog.py L143-157) and `BundleAuditDialog.__init__` (bundle_audit_common.py L125-153) correctly use `_get_work_area` + `sanitize_window_geometry`; the main window restore/clamp does too (lifecycle L15-37, L63-91 — probes G1/G2 pass).
- Fix: route `_fit_and_center` through `ui.geometry.sanitize_window_geometry(..., work_area_fn=...)` like InjectDialog.

### B2 · P2 · PROVEN-IN-SANDBOX — `finish_many` silently drops the closed tab set if the user touches tabs mid-job
- `ui/kernels/bundle_tools_kernel.py` `finish_many` L212-231: `if app.current_file_path != expected_current or _editing(app): return` (L218-219) skips ALL reopens.
- Probe P2d: reserve_many closed A(active)+B; user opens D while the worker runs; finish_many with full success → zero reopen calls; A and B remain closed with no status/toast. Same happens if the user merely starts a raw/speaker edit (`_editing`).
- No data loss (files on disk), but the user's open-tab set vanishes silently after a multi-bundle Revert Auto-Wrap. The guard is deliberately conservative; the defect is the silence.
- Fix: reopen without activating (or emit a status line "Reopened tabs skipped — active file changed"), and/or reopen before the activation check.

### B3 · P2 · SOURCE-OBSERVED — Unguarded `grab_set()` in Tier-2 dialogs leaves an orphan non-modal window on failure
- `ui/tier2_restore_dialog.py` `_preview` L98: `win.grab_set()` is the last statement, no try/except, no `update_idletasks`/`wait_visibility` before it. `show_xuat_backup` L274: same.
- If Tk raises `grab failed: window not viewable` (window not yet mapped; platform/timing dependent — not reproducible without a display): in `show_restore` (L200-204) the exception is caught and shown as `messagebox.showinfo("Original Data", ...)`, but the fully-built preview Toplevel stays open WITHOUT a grab, with live `commit` callbacks (L80-87) — a "modal" restore flow running non-modally beside an error popup. In `show_xuat_backup` the exception escapes to the Tk callback handler and the chooser window stays open ungrabbed.
- Fix: `win.update_idletasks()` (or `wait_visibility`) before grab; on TclError either retry once or `win.destroy()` and report — never leave the orphan.

### B4 · P2 · SOURCE-OBSERVED — Systemic silent modality degradation: `grab_set()` in `try/except: pass` with no visibility wait or fallback
- `ui/dialogs/common.py` `AutoWordWrapDialog.__init__` L881-884: grab attempted BEFORE `_build_ui` and before any `update_idletasks` (which happens later at ~L919) — highest-risk ordering in the segment. On failure the dialog is silently non-modal; `_on_apply` (L1160-1181) resolves `app.current_doc` at apply time, so a user who switches documents while the "modal" is open applies wrap/revert to a DIFFERENT document than the counts/scope previewed in `__init__` (L893-897).
- Same pattern: `OptionsSettingsModal.__init__` options_modal.py ~L200-204 (`except tk.TclError: pass` + `focus_force`); `InjectDialog.__init__` inject_dialog.py L171-178; `ContinuationWarningDialog.__init__` continuation_warning.py L322-331 (after `_fit_and_center`'s `update_idletasks`, so lower risk); `FirstRunSetupWizard.__init__` setup_wizard.py L185-193 (after `_center_on_parent`, lower risk).
- `wait_window` only blocks the calling stack, not the event loop — a failed grab means real re-entrancy into the editor while a "synchronous" dialog is up.
- Fix: one shared helper — `update_idletasks`/`wait_visibility` → `grab_set` → on failure retry once, else disable the parent or fall back to a truly blocking loop. `setup_wizard._close` (L641-665) already shows the best grab save/restore pattern; generalize it.

### B5 · P2 · SOURCE-OBSERVED — Audit dialog shutdown releases the bundle mutation lock while a non-daemon writer may still be writing
- `ui/dialogs/bundle_audit_common.py` `close` L728-753: interactive close is correctly refused while `self.reservation` or `job == "clear"` (L731-733), but the `shutdown=True` path (reached via `_destroyed` L724-726 when the window is destroyed) executes `self.app._bundle_mutating = ()` and drops the reservation (~L742-744) immediately.
- Mutation workers are non-daemon (`_start` L563-612: `daemon=job not in ACTIONS`), so a revert can still be mid-write when the lock is cleared. `_on_app_exit` (lifecycle_prefs_kernel.py L134-215, guard at ~L138-141) blocks the normal exit path while `_bundle_mutating` is set, but `destroy()` reached via OS session-end or programmatic teardown bypasses that guard (`_teardown_app_resources` L218-227 → `_close_dialogs_and_hooks` L230-276 → `dialog.close(shutdown=True)`).
- Impact is bounded (app is dying; the process still waits for the non-daemon thread), but the lock invariant "both names closed across the transaction" is broken mid-write, and `finish_many` never runs so closed tabs are never restored on that path.
- Fix: in shutdown, keep `_bundle_mutating` until the worker acknowledges cancellation, or bounded-join the worker before clearing.

### B6 · P2 · SOURCE-OBSERVED — `_on_app_exit` can wedge `_exit_in_progress=True` if `destroy()` raises
- `ui/kernels/lifecycle_prefs_kernel.py` `_on_app_exit` L134-215: `completed_destroy = True` is set BEFORE `self.destroy()`; `finally: if not completed_destroy: self._exit_in_progress = False`.
- If `destroy()` (L488-590) raises partway (its inner body is only protected by `finally`, exceptions propagate), the flag stays True and every subsequent WM_DELETE attempt returns at the top guard — a half-dead window that can no longer be closed via the normal path.
- Fix: set `completed_destroy` only after `self.destroy()` returns, or reset the flag in an `except` around destroy.

### B7 · P2 · SOURCE-OBSERVED — Config parse recovery is partial, not a reset
- `ui/kernels/lifecycle_prefs_kernel.py` `_load_user_prefs` L623-824: on ANY exception the handler logs, copies the corrupt file to `misora_config.bak_<ts>.json` (good), and returns — but everything applied before the throw remains: `self._setup_wizard_completed`, `self.backup_folder`/`project_folder`/`mtl_config`/`mecab_config`, in-place `merged_theme`/`merged_debug` mutations, etc. The resulting state is a mix of defaults, corrupt-file values, and pre-failure assignments, and the next `_save_user_prefs` re-persists it.
- Not a crash and evidence is preserved, but "recovery" is best-effort concatenation rather than a clean fallback.
- Fix: on exception, rebuild `prefs` from defaults and reset the touched `self.*` fields (or re-run the loader against defaults) before returning.

### B8 · P2 · SOURCE-OBSERVED — `reserve_many` rollback reopen loop is unguarded; a reopen failure masks the original error and strands remaining tabs
- `ui/kernels/bundle_tools_kernel.py` `reserve_many` L201-210 (except block): `for p in closed_paths: if p.is_file(): app.open_file(p)` then `app.open_file(active_closed)` — no per-path try/except. If any `open_file` raises (e.g. a target changed on disk between close and rollback), the original "could not be closed" ValueError is replaced and the rest of `closed_paths` is never reopened.
- Probe P2b confirms the happy rollback path works (tabs restored, active restored, lock cleared) and also shows `active_closed` is opened twice (closed_paths loop + explicit reactivation) — redundant, see O7.
- Fix: wrap each reopen in try/except, collect failures, re-raise the original error.

### B9 · P2 · SOURCE-OBSERVED — Options modal discards unsaved drafts on category switch for everything except MTL/Appearance
- `ui/dialogs/options_modal.py` `show_category` L377-409: the early-return draft-preservation guard (L381-386) covers only `("mtl", "appearance")`. For `paths`, `ai_quick_launch`, `debug`, every visit runs `_clear_page` (L295-375) which clears `_ql_vars`, `_story_vars`, etc.
- Consequence: Quick Launch URLs typed but not saved (ai_log_tab.py `_save_quick_launch_urls` is the only persist path) are silently lost when the user clicks another category and back. MTL drafts survive the same round-trip — inconsistent commit model inside one window.
- Fix: extend the preservation guard to all categories, or snapshot drafts per category in `_clear_page`.

### B10 · P2 (minor) · SOURCE-OBSERVED — AutoWordWrapDialog: Apply not gated on document presence; wrap flags persisted before apply
- `ui/dialogs/common.py` `AutoWordWrapDialog._build_ui` L929-1144 / `_sync_action_state` L1146-1158: with no document (`total_boxes == 0`, not Box 0) the default scope is `"current"` (L897-899) while all scope radios are disabled, yet `_btn_apply` stays enabled — the kernel is invoked on an empty document (kernel-side guard in `word_wrap_kernel.py` not verified; out of scope).
- `_on_apply` L1160-1181 (wrap branch ~L1172-1174): `app._ww_allow_tier2_tolerance` / `app._ww_auto_insert_boxes` are written BEFORE `apply_auto_word_wrap`; if apply raises, the preference-side state is already mutated and will be persisted by the next prefs save.
- Fix: disable Apply when `total_boxes == 0`; persist the two flags only after a successful apply.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### O1 · Tier-2 re-verifies the entire evidence chain far more often than the threat model needs — SOURCE-OBSERVED
- `ui/kernels/tier2_kernel.py` `current(full=True)` L211-231 re-reads pin + manifest + signature + pristine script + sidecar + the whole installed bundle (`_disk` L97-102), re-parses the script twice (`_disk` and `baseline from_binary` L225), re-runs Ed25519 (`_verify` L39-42) and `reconcile`.
- `tier2_restore_dialog._story.commit` calls `recheck()` three times (L165, L170, L175) → three full evidence passes per restore click; `attach` (L152-166) re-runs `start()` — including `_disk(path)` full-bundle re-read and `doc.to_binary() == raw` (L131) — on EVERY tab attach when the pin env is set, on the UI thread.
- The stamp fast-path (`_stamp` L44-49, `current(full=False)` L213-214) exists but the restore/attach flows bypass it. Suggest: stamp-compare first, full re-verify only on stamp mismatch or at commit boundaries.

### O2 · `_doc_lineage_state` cache key costs O(document) per call — SOURCE-OBSERVED
- `tier2_kernel.py` L176-194 builds a tuple over every record and every segment (including `id()`s) just to decide cache validity in `original_for_index` (L294-315, key at L301). The cache saves `follow_lineage` but the key itself is rebuilt on every box query — O(doc²) across a full render pass. A revision counter / dirty epoch would be O(1).

### O3 · Per-applied-box full lineage recomputation in restore commit — SOURCE-OBSERVED
- `tier2_restore_dialog.py` L183-185: `if applied and link not in backup.follow_lineage(session.links, backup.extract_groups(doc))` re-extracts groups and re-follows ALL links for EVERY applied box (collision guard). Correct, but O(applied × doc). Compute the lineage once per batch and re-check only when a replacement actually merges/splits groups.

### O4 · ~100 lines of manual widget cycle-breaking in `destroy()` — SOURCE-OBSERVED
- `lifecycle_prefs_kernel.py` `destroy` L488-590 collects every descendant, nulls `master`/`tk`/`_tclCommands`, clears `children`, nulls Misc-typed attrs, double `gc.collect()`, plus the introspective Toplevel sweep in `_release_tk_resources` L417-480 (`inspect.signature(child._on_close)` per child). This is defensive archaeology (MAP-007/008/009, BUG-32) that duplicates what Tk/CPython already do on destroy; high maintenance surface, fragile against new widget types. Consider weakrefs + a single teardown contract instead.

### O5 · 86-method delegation facade in OptionsSettingsModal — SOURCE-OBSERVED
- options_modal.py L432-751 (index): nearly every tab function gets a hand-written `return tab.fn(self, ...)` wrapper. Explicit, but ~320 lines of mechanical boilerplate that must be kept in sync with five tab modules. A `__getattr__` dispatch or mixin would cut it ~80% (tradeoff: discoverability).

### O6 · Cute-but-opaque indexing and side-effecting "pure" helpers — SOURCE-OBSERVED
- `bundle_tools_kernel.py` `DIALOGS[inspect]` with a bool (L26) and `bundle_audit_common.close` `host.DIALOGS[self.inspector]` (~L748): boolean-as-index works but reads like a bug at a glance.
- `translation_inspector_dialog.py` `counts()` mutates `self.buttons["cross"]` style as a side effect of a counting method (called from `_filter`). Separate the styling.

### O7 · Redundant double-open of the active tab — PROVEN-IN-SANDBOX
- `finish_many` (bundle_tools_kernel.py L226-231) and the `reserve_many` rollback (L201-210) open `active_closed` once inside the `closed_paths` loop and again explicitly. Probes P2b/P2c show `open_file(A)` twice. Harmless (second call reactivates) but wasteful and confusing; skip the loop entry for `active_closed`.
- Related nit: `finish_many` L216 conflates `success_paths=()` with `None` (probe P2e) → invalidates ALL paths when nothing succeeded. Conservative and safe, but the empty-vs-None distinction should be explicit.

### O8 · Dead branch + per-keystroke full-tree retheme — SOURCE-OBSERVED
- `mtl_xuat_tab.py` `_on_mtl_save_or_test` (~L1305): `xuat_snap = ... if tab_eng == xuat_cache.ENGINE else None` — "XUAT Cache" has no notebook tab, so this is always None. Dead code.
- `options_modal.py` `_refresh_modal_theme` L212-269 walks the ENTIRE widget tree and is invoked from every Quick Launch validation keystroke (ai_log_tab.py `_validate_quick_launch_row` → `_refresh_modal_theme`) and every status update. O(widgets) per keystroke; scope the walk to the affected row.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

### 3.1 Verified-safe negatives (suspicions raised and then DISMISSED — recorded for audit honesty)
- MTL tab/engine-ID mapping is CORRECT. `_MTL_TAB_SPECS` is `(tab_label, engine_id)`; canonical `MTL_ENGINES` / `OFFLINE_ENGINES` (core/mtl_engine.py, core/mtl_plugins/__init__.py) use the long labels ("Local / Sugoi", "Custom Offline HTTP", "ATLAS V14 (32-bit Bridge)", "Custom Offline CLI"). `_current_mtl_tab_engine_id` (mtl_xuat_tab.py L181-194) returns canonical IDs, so all four trust gates in `_mtl_tab_test_gate_reason` (L1120-1164) and `runtime_ref.require_consent` in `_on_mtl_save_or_test` (L1264-1345) fire correctly. Initial read suggested a label/ID mismatch; core verification dissolved it.
- `_focus_continuous_box(-1)` from `open_bundle_and_jump` (bundle_tools_kernel.py L233-273, probe P2i) is NOT a bug: `-1` is the intentional Box-0 metadata sentinel, also used by lifecycle `_on_opened_files_activate` (L1490-1544, ~L1509-1513).
- `_verify_session_fast` (tier2_kernel.py L196-209) comparisons are consistent: `checked_path` VALIDATES and returns the input path (does not transform), and `managed_root` returns the backup root itself (core/tier2_backup.py verified) — so no resolved-vs-raw false negatives.
- XUAT revert TOCTOU is covered in core: `revert_xuat` re-snapshots, re-checks fingerprint, requires lossless round-trip, backs up current, and writes atomically with guard+validate — the dialog's stale `current` snapshot (tier2_restore_dialog.py L221, L244) cannot silently clobber external edits.
- `sanitize_window_geometry` "+-N" parsing is correct for Tk's output convention (negative absolute coords on left-of-primary monitors); bare "-N" remains right/bottom-anchored (probe G3). Multi-monitor clamps, tiny-work-area clamps, and minimized/degenerate persistence guards all pass (G1/G2/G4/G5).
- `reserve_many` validates ALL targeted tabs before closing ANY (probe P2g: dirty non-active target raises with zero closes, lock unset); rename destination-open rejection is pre-lock (P2f); DPAPI failure aborts BEFORE any file write (`_save_user_prefs` L926-1095: `to_dict(secure=True)` and `json.dumps` precede tmp write; BUG-33 ordering intact); `setup_wizard._close` (L641-665) is the reference grab save/release/restore pattern.

### 3.2 Kritik — inconsistent modal & geometry policies
- Four hand-rolled modal lifecycles coexist: InjectDialog (save prev grab → release → restore → destroy), setup_wizard (release → destroy → restore, with `prev is closing_win` guard), ContinuationWarningDialog (release only, no prev-grab restore), AutoWordWrapDialog (early grab, release only). Extract ONE `ModalBase`/helper owning: visibility wait → grab → prev-grab save/restore, trace registry, tooltip registry, idempotent teardown. This eliminates B3/B4 as a class.
- Geometry policy is three different ways: work-area clamp (Inject, audit dialogs, main window), primary-screen clamp (continuation_warning → B1), no clamp beyond `max(0,…)` (setup_wizard `_center_on_parent` L231-244, can overflow small screens). Standardize on `ui.geometry.sanitize_window_geometry`.

### 3.3 Kritik — commit semantics inside Options are inconsistent
- Appearance is revertible (Cancel / category-leave restores via `_restore_original_appearance`), but Log settings (ai_log_tab `_build_debug` → `_on_debug_settings_changed` → immediate `_save_user_prefs`), XUAT cache source toggles (mtl_xuat_tab `changed` L273-276), and engine order moves persist immediately and are NOT reverted by Cancel. Pick one model per window and label it in the UI ("applies immediately" vs "Apply & Save").
- Live Preview mutates `app.prefs`/`app.theme` in place (appearance_tab `_apply_appearance`). Within the modal, category-leave restores it, so no concrete leak trigger was found; but ANY programmatic `_save_user_prefs` while preview is active would persist an uncommitted theme. Hardening: keep preview state in a scratch copy and only touch `app.prefs` on commit.
- `_save_quick_launch_urls` persists the WHOLE prefs file, not just URLs — fine today, but it couples unrelated state to a narrow button; consider a scoped save.

### 3.4 Saran — lifecycle & recovery hardening
- B2: reopen closed tabs without stealing activation, or surface a status line; silence is the defect, not the conservatism.
- B5/B6: keep the mutation lock until worker acknowledgement on shutdown; move `completed_destroy` after a successful `destroy()`.
- B7: reset-to-defaults on config parse failure (the .bak preservation is already good).
- `_poll` (bundle_audit_common.py L614-634): if `_complete` raises (e.g. a reopen error inside `finish_many`), the timer is not rescheduled and button states go stale until the next click; wrap `_complete` in try/finally that restores `_controls()`.
- `close_file` (lifecycle L1700-1780) auto-activates the first remaining tab on active-close; during `reserve_many` this causes O(n²) open/close churn (each switch re-parses a bundle). A `prepared`/batch close mode that defers activation would make multi-revert noticeably faster.

### 3.5 Saran — tests to institutionalize (mirror of the sandbox probes)
- reserve_many/finish_many matrix: validate-before-close, rollback on close failure, partial-success invalidation, tab-switch mid-job, empty success_paths (P2a-P2g).
- geometry: multi-monitor left/right clamps, "+-N" vs "-N", tiny work area, iconic/-32000 persistence guards (G1-G5).
- continuation dialog centering on secondary monitors (C1/C2) — currently fails by design.
- DPAPI abort: assert no tmp/final file touched when `to_dict(secure=True)` raises.

### 3.6 Coverage disclosure
- `paths_tab.py` was reviewed at INDEX level only (852L; symbols `_on_save_story_workflow` L502-551, `_sync_cdn_folder_row` L713-764, etc. not read line-by-line) — no findings claimed for it; recommend a follow-up slice pass.
- `mecab_glossary_tab.py` slice 1 (build section L64-274) index-only; cancellation/test/save paths (slice 2) fully read and clean.
- `mtl_xuat_tab.py` slice 2 reviewed via targeted extraction (notebook construction, DPAPI split, trust wiring) rather than full verbatim read.
- `word_wrap_kernel.py`, `document_io_kernel.py`, `persistence_kernel.py` are out of segment scope; host-side behaviors that B10/B8 depend on are flagged as unverified at the boundary.

### 3.7 Overall verdict
Segment 05 is defensively engineered and largely sound: the bundle recovery reservation protocol, DPAPI abort ordering, config atomicity, geometry clamping, and Tier-2 cryptographic evidence chain all held up under adversarial reading and logic-level probes. No P0/P1 was proven. The real debt is (a) modal grab handling that silently degrades instead of failing loudly (B3/B4), (b) multi-monitor geometry inconsistency (B1), (c) silent UX losses around tab restore and option drafts (B2/B9), and (d) verification/teardown machinery whose cost is paid on every interaction rather than at trust boundaries (O1-O4). Prioritize B1-B4; the rest are hardening and ergonomics.