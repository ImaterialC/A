# Misora Editor `v1.6.2` — Batch 2 Detailed Implementation Plan: Desktop GUI Modals, Host Kernel & Closing Gate

- **Date:** 2026-12-29 (Asia/Jakarta)
- **Status:** TEMPERED IMPLEMENTATION PLAN (High-Detail Baseline; Senior AI Retains Full Freedom to Refine, Challenge & Expand)
- **Target Repo & Worktree:** `ImaterialC/Misora-Editor` in `D:\Misora-Editor-v162` (`release/v162-integrity-and-inspection`)
- **Verified Parents:**
  - `origin/main@0f818e3109186f630ce5b6cd44b72ec155fc2dff` (`v1.6.1`, 47 CI suites)
  - Batch 1 local checkpoint: `17c539cdc2daef3e09b4cc738fa0ab3bd6b38299` (`__version__ = "1.6.2"`, 11 files: `core/installed_bundles.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`, `core/story_family.py`, `core/story_config.py`, `core/inject_workflow.py`, `core/story_workflow.py`, `core/story_launcher.py`, `ui/dialogs/inject_dialog.py`, `ui/kernels/document_io_kernel.py`, `__init__.py`)
- **Master `v1.6.2` Plan Reference:** `Misora/Plans/2026-12-29_V162_Bundle_Integrity_Repair_And_AutoRename_Plan.md` (`a47d778aee34f2bb2b713bcfe577cc46a66aecad`)

> **Important Source Discipline Note:** Because Batch 1 (`17c539cd`) is a local-only checkpoint in `D:\Misora-Editor-v162`, exact function/dataclass names inside `core/installed_bundles.py`, `core/bundle_integrity.py`, and `core/translation_inspector.py` MUST be read directly from disk in `D:\Misora-Editor-v162` rather than assumed. Smart Agent is explicitly encouraged to adapt, simplify, or improve any detail below when the live Batch 1 API offers a cleaner fit.

---

## 1. Non-Negotiable Architecture & Safety Invariants

1. **Zero Destructive Asset Deletion:** Never delete, move, or reject user datamine/research assets (`assets/AtlasAdv [48D3C5B6AD].png`, local CDN files, etc.). Broken/incomplete installed bundles are backed up/quarantined, never permanently unlinked.
2. **Single Root & AST Locks:**
   - Single `tk.Tk()` root (`MisoraApp`); both new windows are `tk.Toplevel(parent=app)`.
   - Zero runtime module-scope `import misora` inside `ui/**` (use `ui/legacy_seam.py` where host patching must remain observable).
   - Preserve exact 9-mixin MRO and ALL `MOD-01..13` `ui/mixins/*` AST locks — **especially `ChromeMixin` (16 callables / 16 `tk.*Var`)**: add ONLY the two `tools_menu.add_command(...)` calls inside `ChromeMixin._build_menu()`, and host all callbacks in `ui/kernels/bundle_tools_kernel.py` + thin wrappers on `MisoraApp`.
   - Preserve Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`), 0 `core.*` imports in `core/story_worker.py`, `PYTHONDONTWRITEBYTECODE=1`, and `py -3.12 -B -W error::SyntaxWarning` (`0` new `.pyc`).
3. **Rule 15 Thread Boundary & Weakref Teardown:**
   - Background scan/sync/recovery workers NEVER touch Tk widgets or mutate `MisoraApp` state directly; marshal immutable progress/result tuples through `queue.Queue` to a single `after(40, ...)` UI poller.
   - Cancel active workers and `after()` timers deterministically on dialog close and in `MisoraApp._teardown_app_resources()`, preserving `weakref.ref(app)() is None`.

---

## 2. Module Breakdown (Clean Separation, Zero Duplication)

| Module | Ownership | Key Responsibilities |
|---|---|---|
| `ui/kernels/bundle_tools_kernel.py` *(NEW)* | Host integration kernel | Open/focus singleton dialogs, resolve default `RedirectedResources` / `cdn_root` / `backup_dir` / `ledger_path` / `kyouka` config, **open-document conflict guard** before disk mutations, **search cache + inspection ledger invalidation**, **open-and-jump to first offending box/cue**, cross-tool handoff, and `story.bat` re-translate command handoff. |
| `ui/dialogs/bundle_audit_common.py` *(NEW)* | Shared UI dialog base/helpers | Non-modal singleton `tk.Toplevel(parent=app)` lifecycle, monitor work-area clamping, DWM dark title bar + live `apply_theme()` (Dark/Daylight parity, `Treeview`, `TCombobox`, `TCheckbutton`, `TProgressbar`, `ttk.Scrollbar`, WCAG >= 4.5:1 status tags), monotonic `_scan_gen` + `threading.Event` cancel + `queue.Queue` poller, DPI-safe bottom action bar packed BEFORE paned window, and busy-state action locking. |
| `ui/dialogs/bundle_integrity_dialog.py` *(NEW)* | Tool 1 GUI modal | Scope/Family/Kyouka CDN sync controls, filterable Treeview, CDN diff/error detail pane, and recovery buttons (`Auto-Rename`, `Repair vs CDN`, `Restore Backup`, `Quarantine & Re-translate`, `Open in Editor`, cross-link `Inspect Translations…`). |
| `ui/dialogs/translation_inspector_dialog.py` *(NEW)* | Tool 2 GUI modal | Scope/Family/Kyouka CDN sync/`Force full re-scan (--deep)`/`Clear Proven Cache` controls, cached-skip summary banner, filterable Treeview (`JP Left`, `Missing Empty`, `Legit JP Empty`), box-by-box JP-vs-current preview pane, and recovery buttons (`Open & Jump`, `Auto-Fill XUAT/Backup`, `Restore Backup`, `Quarantine & Re-translate`, cross-link `Check Integrity…`). |
| `ui/mixins/chrome.py` | Menu bar wiring only | Add `Check Installed Bundle Integrity...` and `Inspect Installed Translations...` to `self.tools_menu` (0 new methods, 0 new `tk.*Var` inside `ChromeMixin`!). |
| `ui/kernels/theme_style_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py`, `misora.py` | Thin host delegation & lifecycle | Delegate `on_open_bundle_integrity_checker()`, `on_open_translation_inspector()`, live theme refresh on open dialogs, and teardown cleanup in `_teardown_app_resources()`. |

---

## 3. High-Detail Engineering Contracts (Pre-Empting Common GUI Bugs)

### 3.1 Non-Modal Singleton Lifecycle (Side-by-Side Editing Workflow)
- **Why non-modal (`grab_set()` NOT used on the main audit windows):** Translators need to click **`Open in Editor`** on an incomplete or suspicious bundle, inspect/fix lines directly in Misora's main editor, save/inject, and click `Refresh` / `Re-scan` in the audit window without closing and re-running a full folder scan! (Short confirmation prompts like `messagebox.askyesno` or backup-picker sub-dialogs may still be modal with `parent=self.window` and `safe_grab_release`.)
- **Singleton focus behavior:** Store `app._bundle_integrity_dialog` and `app._translation_inspector_dialog` (weakref or cleared on close). Re-invoking the `Tools` menu lifts and focuses the existing window (`deiconify()`, `lift()`, `focus_set()`) instead of opening duplicate scanners.
- **DWM & Live Theme Sync:**
  - Call `app._apply_windows_title_bar_theme(win)` on creation and inside `apply_theme()`.
  - Hook `_apply_theme_and_fonts_live()` in `ui/kernels/theme_style_kernel.py` to call `dlg.apply_theme()` on both dialogs if open, so switching `Light <-> Dark` live while either dialog is open leaves **zero** white glares or sticky dark widgets!
  - Configure WCAG AA >= 4.5:1 Treeview row tags for both themes:
    - Light: `status_ok` (`#14532D`), `status_cached` (`#475569`), `status_warn` (`#92400E` — `MISNAMED`, `REPAIRABLE`, `UNTRANSLATED_JP`, `UNVERIFIED_EMPTY_NO_CDN`), `status_err` (`#991B1B` — `CORRUPT`, `MISSING_EMPTY`, `DUPLICATE_CONFLICT`, `NEEDS_INTEGRITY_CHECK`).
    - Dark: `status_ok` (`#86EFAC`), `status_cached` (`#A6A0B8`), `status_warn` (`#FCD34D`), `status_err` (`#FCA5A5`).

### 3.2 DPI-Safe Responsive Layout (Zero Clipping at 768p / 125% DPI)
- Geometry: default `980x640`, `minsize(740, 480)`, clamped inside active monitor work area via `ui/geometry.py`.
- **Mandatory Packing Order (Lessons from `PA-02b` / `OptionsSettingsModal`):**
  1. `top_bar` (`side="top", fill="x"`) — Scope (`All Installed in RedirectedResources` / `Current File` / `Custom Folder` + Browse), Family (`All` / `ADV` / `LipSync` / `Movie`), checkboxes (`Sync missing CDN via Kyouka`, plus Tool 2's `Force full re-scan (--deep)`), and primary `Scan` / `Cancel` button.
  2. `summary_bar` (`side="top", fill="x"`) — Status filter pills/combobox (`All`, `Problems Only`, `Clean`, `Cached` for Tool 2), compact count summary (e.g., Tool 1: `Total 120 · OK 114 · Misnamed 2 · Repairable 3 · Corrupt 1`; Tool 2: `Total 120 · 108 skipped (already proven clean) · 12 inspected · 2 JP left · 1 missing empty`), and `ttk.Progressbar` (`mode="determinate"` / `"indeterminate"` during Kyouka sync).
  3. `action_bar` (**packed `side="bottom", fill="x"` BEFORE the center pane!**) — Recovery buttons on the left, cross-tool button + `Close` on the right, so action buttons are **never** clipped off the bottom edge on 768p or 125% DPI screens.
  4. `center_paned` (`ttk.PanedWindow(orient="vertical")`, packed `side="top", fill="both", expand=True`):
     - **Top pane (~65%):** `ttk.Treeview` + vertical & horizontal `ttk.Scrollbar` (using `clam` flat styles from `v1.6.1`).
     - **Bottom pane (~35%):** Read-only `tk.Text` (`wrap="word"`, `state="disabled"`) + vertical `ttk.Scrollbar` showing exact error/CDN diff/backup candidates (Tool 1) or offending Box/Slot numbers + original JP vs current text (Tool 2).

### 3.3 Host Safety Guards Before Any Disk Mutation (`ui/kernels/bundle_tools_kernel.py`)
This is the #1 source of Windows bugs (`PermissionError` / stale memory) if missed — pre-empt it centrally in `bundle_tools_kernel.py`:
1. **Open-Document Conflict Guard (`prepare_open_document_for_disk_mutation(app, path)`):**
   - Look up `path` in `app.open_documents` using `canonical_path_key()`.
   - If **open AND dirty**: refuse disk mutation cleanly and inform the user (`"This file has unsaved edits open in Misora. Save or discard it before repairing/restoring/quarantining."`).
   - If **open AND clean**: record whether it was open/active, close it cleanly (disposing its `UnityPy.Environment` handle so Windows releases file locks!), run the atomic core recovery (`auto_rename`, `repair`, `restore`, `autofill`, `quarantine`), and if the file was replaced/renamed (not quarantined), optionally reopen it cleanly from disk!
2. **Cache Invalidation After Mutation (`invalidate_after_bundle_mutation(app, paths)`):**
   - Call `app._invalidate_search_cache_path(p)` (or `ProjectSearchEngine.invalidate_path(p)`) for both old and new paths so `PERF-01` search LRU cache never serves stale bytes.
   - Invalidate the corresponding entry in Tool 2's persistent `translation_inspection_ledger.json` (if not already invalidated by Batch 1's core recovery function).
3. **Open & Jump to First Offending Box (`open_bundle_and_jump(app, path, *, target=None)`):**
   - Calls `app.open_file(path)`.
   - Handles all 3 families cleanly:
     - **ADV (`StoryDocument`):** If first finding is Box 0 metadata -> set `app.is_box0_active = True`; if dialogue box `idx` -> set `app.is_box0_active = False`, clamp `0 <= idx < len(doc.boxes)`, set `app.current_box_idx = idx`; call `app._update_views()` and lift main window.
     - **LipSync (`LipSyncOthersDocument`):** Navigate to the matching box index and refresh views.
     - **Movie (`SubtitleSession`):** Select & scroll to the matching cue row in `app._subtitle_workspace` when mounted.
4. **Re-Translate Handoff (`handoff_retranslate(app, quarantined_items)`):**
   - After `quarantine_for_retranslate()` safely moves the broken/incomplete bundle(s) to quarantine, present a concise choice dialog:
     - **`Open Pristine CDN in Editor`** (for single file or first selected file, when CDN original exists — opens straight in Misora Editor, where Batch 1's Inject auto-rename guarantees canonical `storydata_<id>.unity3d` on save!).
     - **`Copy Auto Story Command`** (copies exact `story.bat new --type <family> --ids <comma_ids>` to clipboard via `app.safe_clipboard_set()` and shows toast + exact command; never spawns unrequested background shells!).
     - **`Cancel / Close`**.
5. **Graceful Unconfigured Path Handling:**
   - Resolve defaults via existing `resolve_redirected_resources_dir()` + `story_workflow` config (`cdn_root`, `kyouka_root`, `work_dir`, `backup_folder`).
   - If `RedirectedResources` is unset/missing: do NOT crash; open the dialog cleanly with an inline guidance banner + `Browse Folder…` button so the user can still inspect any folder immediately.
   - If `cdn_root` is unset or `kyouka_root` is unconfigured: disable/warn gracefully on `Sync missing CDN via Kyouka` while still allowing full offline container/AST/JP inspection!

### 3.4 Button Enablement Matrix (Prevent Confusing Dead Clicks)
- **Tool 1 (`BundleIntegrityDialog`):**
  - `Auto-Rename`: enabled when >=1 selected row is `MISNAMED` (or batch-rename all `MISNAMED` when none selected and user clicks `Auto-Rename All Misnamed`).
  - `Repair vs CDN`: enabled when selected row is `REPAIRABLE` (and CDN original is available); disabled on `CORRUPT` with tooltip showing why (`"Container/AST unreadable — restore from backup or re-translate"`).
  - `Restore Backup`: enabled when selected row has >=1 verified candidate backup (opens clean backup chooser if multiple backups exist, showing timestamp/source/verified status).
  - `Quarantine & Re-translate`: enabled on any non-`OK` row (except `MISNAMED`-only unless user explicitly wants it; or enabled on `CORRUPT` / `REPAIRABLE` / `DUPLICATE_CONFLICT`).
  - `Open in Editor`: enabled whenever the file is readable (`OK`, `MISNAMED`, `REPAIRABLE`, `DUPLICATE_CONFLICT`).
  - `Inspect Translations…`: always enabled (cross-links directly to Tool 2 with current scope/folder!).
- **Tool 2 (`TranslationInspectorDialog`):**
  - `Open & Jump to First Issue`: enabled on any readable row (`UNTRANSLATED_JP`, `MISSING_EMPTY`, `MIXED_INCOMPLETE`, `UNVERIFIED_EMPTY_NO_CDN`, `CLEAN`).
  - `Auto-Fill from XUAT / Backup`: enabled on `UNTRANSLATED_JP` / `MISSING_EMPTY` / `MIXED_INCOMPLETE` (calls Batch 1's XUAT/backup autofill after previewing how many slots matched, never mutating if 0 matches!).
  - `Restore Backup`: enabled when verified backup exists.
  - `Quarantine & Re-translate`: enabled on `UNTRANSLATED_JP` / `MISSING_EMPTY` / `MIXED_INCOMPLETE` (respecting Batch 1's safety rule that `UNVERIFIED_EMPTY_NO_CDN` alone cannot trigger blind quarantine!).
  - `Check Integrity…`: always enabled, and visually emphasized when any row has `NEEDS_INTEGRITY_CHECK` / `PARSE_ERROR` / `MISNAMED` (opens Tool 1 scoped to those paths/folder!).
  - `Clear Proven Cache`: clears `verified_bundles` (with optional checkbox/choice to also clear `pristine_empty_slots`) after a 1-line confirmation, refreshing the summary banner.

---

## 4. Open Engineering Freedom for Senior AI (Smart Agent)

Smart Agent is explicitly free to refine, challenge, or improve:
1. Whether `bundle_audit_common.py` is cleaner as a composition helper vs a base class, and exact Treeview column widths / sorting (e.g., clicking column headers to sort by Status or JP count).
2. Exact integration with Batch 1's actual dataclasses/callbacks in `core/installed_bundles.py`, `core/bundle_integrity.py`, and `core/translation_inspector.py` (including any small missing helper or hook on the core side if GUI wiring reveals a cleaner seam — safe to refine within Batch 2).
3. Whether batch multi-select recovery (e.g., selecting 5 `MISNAMED` or `REPAIRABLE` rows at once in Treeview with `selectmode="extended"`) can be supported cleanly in one pass without complicating the busy-state lock.
4. Any subtle `SubtitleWorkspaceController` or `DarkMenuBar` interaction spotted when adding the two `Tools` menu items.

---

## 5. Verification Plan (Batch 2 Fast Gate -> Final Consolidated Gate)

- **Batch 2 Fast Gate (Smart Agent):**
  1. BOM-safe UTF-8-SIG in-memory compile on all modified/added `.py` files (`py -3.12 -B -W error::SyntaxWarning`).
  2. AST zero-runtime-`import misora` across `ui/**` + verify `ChromeMixin` stays at exact **16 callables / 16 Tk vars** + 9-mixin MRO intact.
  3. Fresh-process Rule 22 check (`import core` + Batch 1 modules load neither `tkinter` nor `UnityPy`; `core/story_worker.py` has `0` `core.*` imports).
  4. `0` new `.pyc` files -> 1 local checkpoint commit (`feat(v1.6.2): batch 2 — GUI dialogs for Bundle Integrity Checker & Installed Translation Inspector`).
- **Final Consolidated Gate (Chores Agent — 1× After Batch 2):**
  - Add pure-headless suite #48 (`tests/test_v162_integrity_and_translation_inspection.py`) covering Batch 1 + Batch 2 contracts (Kyouka auto-rename in Inject & scanner, all 5 Tool 1 verdicts & 3-way recovery, Tool 2 `UNTRANSLATED_JP`/`MISSING_EMPTY`/`LEGIT_JP_EMPTY` + persistent `pristine_empty_slots` & `verified_bundles` fast-skip cache + invalidation + `--deep`, open-doc conflict guard, and `ChromeMixin` 16/16 lock) + compact live-Tk dialog smoke (`Light <-> Dark` + open/close teardown weakref check).
  - Run all **48** headless CI suites + isolated Live Windows Tk suites, sync release docs (`CHANGELOG.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, `TECHNICAL_SPEC.md`, `MILESTONES.md`, `FEATURES.md`, `MANUAL_QA.md`), regenerate N-4 (`CHECK PASS`), push `release/v162-integrity-and-inspection` -> PR -> Hosted CI 3/3 GREEN -> merge!
