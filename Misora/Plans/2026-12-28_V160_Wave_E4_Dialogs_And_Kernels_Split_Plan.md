# Implementation Plan — `v1.6.0` Wave E4: Final Dialog Monoliths & Multi-Domain Kernel Split

- **Status:** EXECUTION-READY ARCHITECTURE PLAN (Option A — Approved by Project Lead before Checkpoint 3)
- **Branch / Worktree:** Continue on `release/v160-audit-remediation` (`D:\Misora-Editor-v160`) immediately on top of Wave E3 (`82d34965b1d83b64917ea233a3d9415a7ae8c636`).
- **Objective:** Eliminate the last 3 monolithic dialog files (`options_modal.py` 3,641 L, `mtl.py` 2,689 L, `xuat.py` 2,561 L) and separate the 3 multi-domain Wave E3 kernels (`undo_replace_kernel.py` 2,377 L, `box_edit_kernel.py` 2,250 L, `glossary_xuat_kernel.py` 2,122 L) so **every single dialog and kernel module in `ui/` sits cleanly in the `~400–1,400 L` single-pass-auditable sweet spot**.
- **Governance Alignment (`DEC-20`, `DEC-23`, `MOD-04`, `MOD-05`):**
  - **ZERO behavior changes & ZERO dead-code deletions (`DEC-20`).**
  - **ZERO changes to `MisoraApp`'s 9-mixin MRO** and **ZERO callable-count changes** on any `ui/mixins/*` class.
  - **ZERO module-scope `import misora` inside `ui/**`** (retain only `if TYPE_CHECKING:` if needed; resolve all mockable host symbols dynamically through `ui/legacy_seam.py`).
  - **100% Re-Export Object-Identity Compatibility:** `ui/dialogs/mtl.py`, `ui/dialogs/xuat.py`, `ui/dialogs/options_modal.py`, `ui/dialogs/__init__.py`, and `misora.py` preserve identical exported class/helper objects (`misora.MTLSettingsDialog is ui.dialogs.mtl.MTLSettingsDialog`, `misora.ImportFromXUATDialog is ui.dialogs.xuat.ImportFromXUATDialog`, etc.) so `test_mod_04` / `test_mod_05` and all callers stay 100% compatible!

---

## 1. Part A — Split the 3 Monolithic Dialog Files (`8,891 L` -> Clean Per-Dialog / Per-Tab Modules)

### E4.1 `ui/dialogs/mtl.py` (`2,689 L` -> Thin Facade `~40 L` + 3 Focused Dialog Modules)
Create:
1. **`ui/dialogs/mtl_settings_dialog.py`** (~950 L):
   - `MTLSettingsDialog` + `AIPromptSettingsDialog` (preserving `_cleanup_and_close()`, `_on_close()`, `_on_cancel()`, `_on_save()`, `_on_test_connection()`, and all `ui.legacy_seam` lookups).
2. **`ui/dialogs/mtl_assistant_dialog.py`** (~850 L):
   - `_DialogSource`, `TranslatorAssistantDialog`, and shared helper utilities (e.g., `_DaemonMTLPool` or dialog source helpers if defined in `mtl.py`).
3. **`ui/dialogs/mtl_batch_dialog.py`** (~900 L):
   - `BatchTranslateDialog` (preserving 4-factor target identity, `_start_batch()`, `_is_target_doc_active()`, `_poll_worker_queue()`, `destroy()`).
4. **`ui/dialogs/mtl.py`** (~40 L facade):
   - Re-exports `MTLSettingsDialog`, `AIPromptSettingsDialog`, `TranslatorAssistantDialog`, `BatchTranslateDialog`, `_DialogSource`, and every private/public symbol currently imported by `ui/dialogs/__init__.py`, `misora.py`, or `tests/test_mod_04_ui_dialogs_mtl_extract.py`!
   - **Mock-interception guardrail:** If any test patches `ui.dialogs.mtl.<symbol>` (e.g., `messagebox`, `MTLEngine`, `resolve_legacy_*`), verify read-only in `tests/` and route through `ui.legacy_seam` or facade lookup so zero existing mocks break!

### E4.2 `ui/dialogs/xuat.py` (`2,561 L` -> Thin Facade `~35 L` + 3 Focused Modules)
Create:
1. **`ui/dialogs/xuat_snapshots.py`** (~160 L):
   - `_XuatBoxSnapshot`, `_XuatDocSnapshot`, and shared pure-Python snapshot/formatting helpers used by both XUAT dialogs.
2. **`ui/dialogs/xuat_import_dialog.py`** (~1,150 L):
   - `ImportFromXUATDialog` (preserving `var_archive_xuat`, 1-line × 54d Title/Subtitle/Unique Actors sections, Document Identity Guard, and `ui.legacy_seam` lookups).
3. **`ui/dialogs/xuat_cleanup_dialog.py`** (~1,280 L):
   - `XuatCleanupDialog` (preserving `_on_close(interactive=...)`, `_cancel_async_work()`, `_format_scan_progress`, batched `ttk.Treeview`, and `ui.legacy_seam` lookups).
4. **`ui/dialogs/xuat.py`** (~35 L facade):
   - Re-exports `_XuatBoxSnapshot`, `_XuatDocSnapshot`, `ImportFromXUATDialog`, `XuatCleanupDialog`, and any helper symbols currently exported by `ui/dialogs/xuat.py` (preserving exact object identity for `test_mod_05_ui_dialogs_xuat_extract.py`!).

### E4.3 `ui/dialogs/options_modal.py` (`3,641 L` -> Shell `~650 L` + `ui/dialogs/options_tabs/` Package)
Create `ui/dialogs/options_tabs/__init__.py` (pure marker, zero `import misora`) + 4–5 focused tab-builder modules:
1. **`ui/dialogs/options_tabs/appearance_tab.py`** (~600 L):
   - `_build_appearance` + theme/font/DPI/ruler preview helpers.
2. **`ui/dialogs/options_tabs/paths_tab.py`** (~450 L):
   - `_build_paths` + folder/CDN/inject/backup/external-editor browsing helpers.
3. **`ui/dialogs/options_tabs/mtl_xuat_tab.py`** (~950 L):
   - MTL engines, offline plugins (Sugoi / Custom Offline HTTP / ATLAS V14), and XUAT cache source controls inside the `mtl` category.
4. **`ui/dialogs/options_tabs/mecab_glossary_tab.py`** (~750 L):
   - MeCab Furigana (Render-Only) section + Canonical Glossary v4 folder/status controls inside the `mtl` category.
5. **`ui/dialogs/options_tabs/ai_log_tab.py`** (~450 L):
   - `_build_ai_prompt` (AI Quick Launch presets) + `_build_log` (Logging & Diagnostics) category builders.
6. **`ui/dialogs/options_modal.py`** (~650 L shell):
   - Keeps `OptionsSettingsModal` class, exact **5 `CATEGORIES`** (`appearance`, `paths`, `mtl`, `ai_prompt`, `log`), modal window chrome/scroll/grab/teardown, and thin delegation wrappers for every existing method name on `OptionsSettingsModal` so external callers and live-Tk tests call the exact same methods on `OptionsSettingsModal`!

---

## 2. Part B — Split the 3 Multi-Domain Wave E3 Kernels (`6,749 L` -> 7 Single-Responsibility Kernels)

Update thin delegation wrappers in `misora.py` (keeping exact method names & signatures on `MisoraApp`):

1. **Split `ui/kernels/undo_replace_kernel.py` (`2,377 L`) into 3 focused kernels** (then `git rm ui/kernels/undo_replace_kernel.py`):
   - `ui/kernels/undo_kernel.py` (~850 L): `on_undo`, `on_redo`, `_apply_delta` (per-delta-type handlers), `_restore_failed_undo_op`, `_evaluate_checkpoints_for_op`, `_record_saved_checkpoint`.
   - `ui/kernels/replace_kernel.py` (~950 L): `on_replace_next`, `on_replace_all` (scan/plan/confirm/write/summary helpers), `_replace_box_preserving_segments`.
   - `ui/kernels/word_wrap_kernel.py` (~550 L): `apply_auto_word_wrap` + dialogue wrap measurement/rollback helpers.
2. **Split `ui/kernels/box_edit_kernel.py` (`2,250 L`) into 2 focused kernels:**
   - `ui/kernels/box_edit_kernel.py` (~1,150 L): shared `_commit_box_edit`, `_on_dialogue_edited`, `_commit_speaker_edit`, `on_box_new`, `on_delete_artificial_box`, PA-04 continuation UI handlers.
   - `ui/kernels/box_clipboard_raw_kernel.py` (~1,100 L): `on_box_copy`, `on_box_cut`, `on_box_paste`, box selection/card clipboard helpers, `on_apply_raw_commands` / raw-v2 editing.
3. **Split `ui/kernels/glossary_xuat_kernel.py` (`2,122 L`) into 2 focused kernels** (then `git rm ui/kernels/glossary_xuat_kernel.py`):
   - `ui/kernels/glossary_host_kernel.py` (~1,000 L): Desktop Glossary v4 copy/paste, `_show_paste_preview_and_apply`, armed `XU003` save/export guards, session/config host hooks.
   - `ui/kernels/xuat_host_kernel.py` (~1,100 L): `_poll_xuat_index_queue`, `_publish_xuat`, `_refresh_xuat_index_async`, `_build_xuat_batch_targets`, `_sync_modified_boxes_to_xuat`, XUAT cleanup/import dialog host hooks.

---

## 3. Target Repository Health After Wave E4

- **Zero dialog files over ~1,300 lines** (down from 3,641 / 2,689 / 2,561 L).
- **Zero `ui/kernels/*.py` files over ~1,650 lines** (most `~550–1,250 L`).
- **`misora.py` at `~3,136` lines** (thin host shell + 9-mixin MRO untouched).
- **`core/story_workflow.py` at `~944` lines** (pure stdlib facade + 4 focused modules).
- **End-of-Wave Check (Fast Only):** BOM-safe UTF-8-SIG compile across ALL tracked `.py` files + AST zero runtime `import misora` across ALL `ui/**/*.py` + fresh-process Rule 22 + `0` new `.pyc` + 1 local checkpoint commit (`refactor(v1.6.0): wave E4 — decompose dialog monoliths and split multi-domain kernels`), NO push -> immediate handoff to **Checkpoint 3 & `v1.6.0` Release**!
