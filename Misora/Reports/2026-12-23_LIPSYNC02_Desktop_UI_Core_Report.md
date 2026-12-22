# LIPSYNC-02 Desktop Editor Integration — Core Implementation Report

- **Date:** 2026-12-23
- **Slice:** `LIPSYNC-02` — Desktop Editor UI integration for `LipSyncOthersDocument` (`Elements.LipSyncOthersData`)
- **Worktree:** `D:\Misora-Editor-lipsync-02`
- **Branch:** `feat/lipsync-02-desktop-ui` (created off `origin/main@7aa16e851f2b67a52b5412c01fc77e04815a9f77`; uncommitted for Chores Agent)
- **Main Checkout:** `D:\Misora-Editor` left untouched (`M core/story_packet.py` preserved)
- **Approved Plan / Lead Audit:** `Misora/Plans/2026-12-23_LipSyncOthers_Support_Plan.md` (`89074f76` / `c6545f89`), `Misora/Reviews/2026-12-23_LipSync_And_MovieSubtitle_Plans_Lead_Audit.md` (`8ebf8d15`)
- **Version Lock:** `__version__ = "1.4.15.38"` untouched

---

## Summary of Changes (8 files, `+427 / -92`)

| File | Key Changes |
|---|---|
| `misora.py` | Added host-owned helpers on `MisoraApp` (preserving 9-mixin MRO & `ChromeMixin` locks): `_is_lipsync_doc()`, `_lipsync_context_tag()`, `_snapshot_box()`, `_doc_checkpoint_content()`, `_load_supported_bundle()` (calls `load_bundle_story` first, falls back to `load_bundle_lipsync_with_fingerprint(..., require_japanese=False)` ONLY on `NoTextAssetBundleError`), `_save_bundle_for_doc()`, `_sync_speaker_controls_for_doc()`, and `_reject_unsupported_structural_op()`. Wired across `open_file()`, `_reload_diverged_entry_from_disk()`, `_sync_open_bundle_after_disk_restore()`, `on_save()`, `_save_document_entry()`, `on_replace_all()`, `_update_raw_view()` (read-only inspector), `_sync_raw_edit_buttons()`, `on_enter_raw_edit_mode()`, `_record_saved_checkpoint()` / `_evaluate_checkpoints_for_op()`, `_sync_clean_view_to_current_box()`, `_sync_header_controls_for_card()`, `_box_structural_signature()` (uses `record_index` when `cmd_id` is absent), `_show_box_paste_mode_dialog()`, `on_box_new()`, `on_insert_continuation_box()`, `on_box_cut()`, `on_box_copy()`, `on_box_paste()`, `on_clear_dialogue_skeleton()`, `_commit_speaker_edit()`, `_show_paste_preview_and_apply()`, and Quick Edit snapshot creation/flush. Imports `MonoBehaviourNotFoundError` in both `try:` and `except ImportError:` blocks. |
| `core/search_engine.py` | Extended `NoTextAssetBundleError -> load_bundle_subtitle -> MonoBehaviourNotFoundError` chain to call `load_bundle_lipsync(file_path)`. Added `_search_lipsync_document()` (`file_type="lipsync_bundle"`, `speaker="[lipsync_<cat>_<id>]"`, raw-to-clean span mapping) and in-memory `LipSyncOthersDocument` snapshot support in `search_file()`. Added optional `on_skipped_lipsync` callback (default `None`) on `search_file()` and `search_directory()` so `UnsupportedLipSyncBundleError` (`DummyLipSyncBundleError` / `EmptyLipSyncBundleError`) and `MonoBehaviourNotFoundError` are skipped silently without invoking `on_error`. |
| `ui/mixins/search_replace.py` | Snapshots open `LipSyncOthersDocument` entries via `LipSyncOthersDocument.from_typetree(orig_doc.to_typetree(), ...)` for race-free background search (Rule 15). Tracks and logs a summary count of skipped dummy/empty `LipSyncOthers` bundles via `on_skipped_lipsync` when `isinstance(self.search_engine, ProjectSearchEngine)` (preserves existing mock doubles and keeps `_legacy_put_queue_cancellable` count at 3 for MOD-13). |
| `core/script_codec.py` | Updated `apply_to_document()` to use `snapshot_state()` / `restore_state()` for atomic rollback when available (falling back to `records`/`removed_records`/`_rebuild_boxes()` for ADV `StoryDocument`). Guards `has_metadata()` before metadata writes; respects `supports_structural_edits` (fails closed on `insert` and `overflow="create"`) and `supports_speaker_edit` (preserves `box.speaker == ""` in model/CSIF/XUAT). |
| `core/raw_text_snapshot.py` | Docstring update noting `capture_raw_text_snapshot()` supports `LipSyncOthersDocument` as well as `StoryDocument`. |
| `ui/mixins/all_script_view.py` | Displays `[lipsync_<cat>_<id>]` bold header tag in All Script cards for `LipSyncOthersDocument` while keeping `box.speaker == ""` in the model. |
| `ui/mixins/bottom_dock.py` | Uses `box.snapshot()` when present (falling back to `BoxSnapshot.from_box(box)`) in `_restore_raw_text_dialogue_box()`. |
| `ui/mixins/chrome.py` | Minimal gating inside existing `_sync_edit_menu_states()`: disables `Edit -> Insert Continuation Box (Experimental)...` when `supports_structural_edits` is `False`. Zero new methods or `tk.*Var`s added to `ChromeMixin`. |

---

## Key Design Choices & Edge Cases Flagged

1. **Legacy `misora.load_bundle_story` monkey-patch safety:** Every bundle load site (`open_file`, `_reload_diverged_entry_from_disk`, `_sync_open_bundle_after_disk_restore`, `on_replace_all` scan/replace/refresh) calls `misora.load_bundle_story()` first via `_load_supported_bundle()` and falls back to `load_bundle_lipsync_with_fingerprint(..., require_japanese=False)` strictly on `NoTextAssetBundleError`. Generic `OSError`/`RuntimeError` and corrupted-story `BundleIOError` are never swallowed.
2. **Coexistence with `SUB-01` & Existing Test Compatibility Flag:**
   - **Important for Chores Agent:** `tests/test_sub01_subtitle_io_and_search.py::TestSearchEngineSubtitleFallback::test_non_subtitle_monobehaviour_is_silently_skipped` (lines 188–202) creates a fake placeholder file `b"placeholder"` and patches `load_bundle_story` -> `NoTextAssetBundleError` and `load_bundle_subtitle` -> `MonoBehaviourNotFoundError`, **without** patching `load_bundle_lipsync`. Now that `search_engine.py` chains into `load_bundle_lipsync`, that test will hit `UnityPy` on `b"placeholder"` and record an error unless updated to also mock `load_bundle_lipsync` (raising `MonoBehaviourNotFoundError` or `UnsupportedLipSyncBundleError`).
3. **Read-only Speaker & Structural Locks:**
   - `entry_speaker` is disabled and displays `[lipsync_<cat>_<id>]`, `btn_speaker_dropdown` is disabled, and `box.speaker` remains strictly `""` in the model, CSIF (`@@_` / `@@#N|_`), and XUAT.
   - Structural mutations fail closed with user feedback and zero mutation: `New`, `Cut`, `Insert` paste (dialog button disabled + handler guard), `Insert Continuation Box` (menu disabled + handler guard), `Clear Dialogue Skeleton`, `Raw Commands` edit (`btn_edit_raw` disabled + handler guard), `Metadata` paste, and speaker edits (`_commit_speaker_edit` + `on_save` guards).
   - CSIF export (`on_export_script` / `on_box_copy`) remains enabled; there is no standalone v2 `.txt` export command (Raw Commands v2 edit is blocked).
4. **Replace-All & Search Skips:**
   - Folder Search silently skips `UnsupportedLipSyncBundleError` and `MonoBehaviourNotFoundError` without calling `on_error`, logging one summary line (`"Folder search skipped N dummy/empty LipSyncOthers bundle(s)."`).
   - Bulk `Replace All` skips `UnsupportedLipSyncBundleError` (counted and logged + included in no-match/completion messages) and `MonoBehaviourNotFoundError` (e.g., `SubtitleData`/`UIAtlas` bundles in mixed folders) without polluting `scan_errors`.
5. **Note on `on_box_paste(..., mode="replace")` & `BoxEditDelta` Undo:**
   - For `LipSyncOthersDocument`, `on_box_paste(confirm=False, mode=None)` defaults to `"replace"` instead of `"insert"`, accepts `snap.kind == "lipsync"`, uses `snapshot_state()`/`restore_state()` for rollback, and captures `BoxSnapshot` via `_snapshot_box()` (because `LipSyncOthersDocument.replace_box()` returns `LipSyncBox`, not `BoxSnapshot`).
   - Note: `on_clear_dialogue_skeleton` is blocked via `_reject_unsupported_structural_op()` because `LipSyncOthersDocument.inject_box()` rejects blank/placeholder text.
6. **Hard Locks Preserved:**
   - `MisoraApp` 9-mixin MRO unchanged.
   - `ChromeMixin` callable/Tk-var locks unchanged (0 new methods, 0 new `tk.*Var`s).
   - `__version__ = "1.4.15.38"`, `core/story_ast.py`, `core/glossary_plugin/__init__.py` (85 exports), and `core/story_batch/` untouched.
   - Zero hardcoded personal/local paths; zero `.pyc` files generated.

---

## Verification Executed

- **BOM-safe in-memory `compile()` check (only check run per quota rules):**
  ```powershell
  py -3.12 -B -W error::SyntaxWarning -c "import pathlib; files = ['misora.py', 'core/search_engine.py', 'core/script_codec.py', 'core/raw_text_snapshot.py', 'ui/mixins/chrome.py', 'ui/mixins/search_replace.py', 'ui/mixins/all_script_view.py', 'ui/mixins/bottom_dock.py']; [compile(pathlib.Path(f).read_text(encoding='utf-8-sig'), f, 'exec') for f in files]; print('COMPILE OK:', len(files), 'files')"
  ```
  Result: `COMPILE OK: 8 files` (exit 0, zero warnings).
- **Worktree isolation verified:**
  - `git -C D:/Misora-Editor status --short` -> `M core/story_packet.py` (untouched).
  - `git -C D:/Misora-Editor-lipsync-02 status --short` -> only the 8 modified files listed above.
- **Unverified:** Full test suites, live Tk GUI smoke tests, real CDN bundle round-trips, N-4 symbol index regeneration, and live game client loading under `PrincessRedirector 2.0.0`.

---

## Remaining Verification Checklist (For Chores Agent)

- [ ] Update `tests/test_sub01_subtitle_io_and_search.py::test_non_subtitle_monobehaviour_is_silently_skipped` to mock `load_bundle_lipsync` raising `MonoBehaviourNotFoundError` / `UnsupportedLipSyncBundleError`.
- [ ] Author `tests/test_lipsync_editor_integration.py` covering:
  - Opening `LipSyncOthersDocument` (`load_bundle_story` -> `NoTextAssetBundleError` -> `load_bundle_lipsync_with_fingerprint`) and verifying legacy `misora.load_bundle_story` monkey-patch behavior (generic `RuntimeError` / `BundleIOError` NOT swallowed).
  - Disabled `entry_speaker` & `btn_speaker_dropdown` showing `[lipsync_<cat>_<id>]` while `box.speaker == ""` in model, CSIF (`@@_` / `@@#N|_`), and XUAT.
  - All structural/raw/speaker/metadata mutation guards fail closed with zero mutation (`on_box_new`, `on_insert_continuation_box`, `on_box_cut`, `on_box_paste(mode="insert")`, `on_enter_raw_edit_mode`, `on_clear_dialogue_skeleton`, `_commit_speaker_edit`, `@@!` metadata-only paste, `_sync_edit_menu_states()`).
  - Edit -> Undo/Redo (`BoxEditDelta` and `BoxSnapshotReplaceDelta`), checkpoint clean/dirty parity via `to_checkpoint_text()`, CSIF copy/replace/export, Quick Edit, and `on_save()` / `_save_document_entry()` atomic repack dispatch.
  - `ProjectSearchEngine` fallback chain: `story -> subtitle -> lipsync`, in-memory `LipSyncOthersDocument` snapshot search, `on_skipped_lipsync` count without calling `on_error`, and `Replace All` skipping dummy/empty `LipSyncOthers` and `MonoBehaviourNotFoundError` bundles cleanly.
  - `Rule 22` check: `import core` loads neither `UnityPy` nor `tkinter`.
- [ ] Run full headless CI suite (42 suites + `test_mod_*`, especially `test_mod_06`, `test_mod_10`, `test_mod_13`, `test_s1_open_file_safety`, `test_p3_s02_hygiene`, `test_p3_s09_replace_all_backups`, `test_stab_w1_01/02/08`, `test_pa04_*`).
- [ ] Live CDN bundle checks (using `MISORA_CDN_ROOT`, never hardcoded paths):
  - `lipsyncothers_lipsync_love_1812.unity3d` (including row #8 mixed LF + literal `\n` preservation on untouched edit + desktop reopen of English-translated copy with `require_japanese=False`).
  - `gacha` mixed bundle + zero-JP/empty `gacha` bundle (e.g. `1036`, `1323`) rejected on direct open and silently skipped in folder search / Replace-All with summary log count.
  - `home` dummy bundle rejected on direct open (`UnsupportedLipSyncBundleError`) and silently skipped in folder search / Replace-All with summary log count.
- [ ] Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (`generate_symbol_index.py` + `--check`).
- [ ] Commit and push `feat/lipsync-02-desktop-ui` from `D:\Misora-Editor-lipsync-02` and open PR targeting `main`.
- [ ] Live *Princess Connect! Re:Dive* client QA under `PrincessRedirector 2.0.0` remains `UNVERIFIED` until manually tested.

---

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: misora.py, core/search_engine.py, ui/mixins/search_replace.py, core/script_codec.py, core/raw_text_snapshot.py, ui/mixins/all_script_view.py, ui/mixins/bottom_dock.py, ui/mixins/chrome.py
- Test Focus: SUB-01 search fallback test mock update, legacy load_bundle_story monkey-patch compatibility, read-only speaker tag vs empty model/CSIF speaker, fail-closed structural/raw/speaker guards, edit/undo/redo/CSIF/save round-trip, folder search & Replace-All dummy/empty skip summary, Rule 22, MOD-06/10/13 locks, live love_1812/gacha/home checks
- Remaining Chores: update test_sub01_subtitle_io_and_search.py mock, author tests/test_lipsync_editor_integration.py, run full CI + test_mod_* suites, N-4 symbol-index sync, commit & push branch feat/lipsync-02-desktop-ui
```
