# Wurm in Quria Serif

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Added a local Markdown input at `docs/glossary/QURIA_CHARACTER_NAMES.md` in PriconneRe-TL. At `0cf7b15e`, v4 character 1006 already renders ヴルム as Wurm and excludes Wyrm. The [earlier correction](2026-12-27_Revert_Wyrm_To_Wurm_And_Hygiene.md) is reflected in master. Quria Serif’s `setup_tl_workspace.py` reads top-level Markdown through `build_shared_glossary()` and skips the JSON files. Its existing shared ballot also selects Wurm.
- Test Focus: On regeneration, check Wurm, WURM, Wurm-chan and the maid alias 撫瑠無. Keep dragon vocabulary, historical evidence, filenames and DLL search aliases intact.
- Remaining Chores: Source input is local and uncommitted. No batch regeneration or runtime test was run. Other checkouts need the new Markdown file before regeneration.
