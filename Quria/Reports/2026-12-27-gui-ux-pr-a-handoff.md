# Quria GUI UX PR A handoff · 2026-12-27

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Implemented [PR A of the tempered plan](../Plans/2026-12-27-serif-ocr-github-mcp-and-gui-ux.md) in `D:\Quria-Texture-Studio-gui-ux-pr-a` on `feat/gui-usability-and-db-switch`, branched from [origin/main v0.1.10](https://github.com/ImaterialC/Quria-Texture-Studio/commit/6386a41c6e34d87e95b01668f85d262f033166cf). Source and tests are uncommitted. The original checkout, version files and translation assets were left untouched.
- Test Focus: Verify DB recovery and stale results, blocked Serif writes, native Explorer selection and copy-only dragging.
- Remaining Chores: Run the checklist below, review documentation and lint, then handle source delivery and cleanup.

## Changed files and rationale

- `src/quria/core/jp_check.py` and `src/quria/core/jp_sync.py` retain a mismatched absolute path in `JPCheck.kyouka_db_path` through `check_target`. Sync still stops. Serialized reports gain a nullable field.
- `src/quria/gui/jp_sources.py` and `src/quria/gui/main_window.py` offer passive folder discovery and an explicit DB switch. Discovery fills the field only. Switching refreshes preflight, clears obsolete reviews, saves all current settings when a config path is available and rechecks JP sources. Failed saves leave the edits marked with an asterisk. The Serif editor blocks `NO_METADATA` before writing. Table actions use the clicked row. PNG drops locate exact filenames in loaded results and clear filters only when needed.
- `src/quria/gui/widgets.py` shares reveal and clipboard actions, exports local preview URLs and validates single file or directory drops. Drops request copy only.
- `tests/test_jp_check.py`, `tests/test_jp_sync.py` and `tests/test_serif_plugin_and_gui_smoke.py` add mismatch and GUI regression coverage.

**Verification performed** — One `py -3.12 -m py_compile` invocation over all eight files passed with exit code 0. Runtime behavior remains unverified.

## Remaining Verification

- [ ] **Real Windows GUI first.** Use disposable config, output and source fixtures. Confirm detection never launches Kyouka on its own. Check edit, revert, save, reopen, unavailable DB, failed save and unconfigured config path. Verify both paths on mismatch, switch to `master_cdb_derived.db`, check preflight and JP recheck, then confirm old reviews cleared.
- [ ] On Serif rows 142001 and 142101, confirm a missing record gives guidance and leaves overrides untouched. After switching or updating JP sources and running the pipeline, check metadata and editing for recovered records.
- [ ] Check pipeline, QC and preview menus with spaces and Unicode paths. Verify Explorer selects the right file and clipboard contents match. Drag previews to a disposable folder, confirm originals remain, reject wrong picker types and locate filtered Name and Serif variants. Check unknown files and empty results.
- [ ] Run standard compileall, pytest and offscreen PySide6 unittest discovery. Review lint and docs, then handle the source commit, PR, CI, authorized merge and worktree cleanup. Leave patch versioning to automation.
