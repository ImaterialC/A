# CODEX PROMPT — PHASE 1A: Archive, Scaffold and Pure Codec

**Prerequisite:** Owner completed README preflight.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_1A.md, this prompt only.

**Allowed files:** .gitignore, pyproject.toml, README.md, launch_kyouka.bat; src/kyouka/__init__.py, __main__.py, main.py, pipeline/story_codec.py; package __init__.py files listed in ANNEX_PHASE_1A; config/settings.default.json, glossary.json, tree_rules.json, presets.json; tests/test_story_codec_characterization.py; exact tracked legacy paths listed in ANNEX_PHASE_1A. Preserve tests/test_manifest_parser_fixture.py. No other files.

## Tasks

1. Run archive/tag/ZIP/working-tree gate. If incomplete, stop before removing anything.
2. Add anchored .gitignore and commit it first.
3. Add pyproject metadata and src package skeleton. Python range exactly >=3.12,<3.13. PySide6 remains optional and is not installed in this phase.
4. Check setuptools>=68, then run the single editable install command in ANNEX_PHASE_1A.
5. Port pure ADV codec and related helpers/constants exactly. Remove Unity bundle integration and unused imports. Migrate characterization tests to kyouka.pipeline.story_codec.
6. Create glossary.json. Do not create context/glossary.py until Phase 1B.
7. After codec tests pass, perform tracked-only cleanup. Preserve test_manifest_parser_fixture.py and all user files. Never delete local master.db.
8. Keep three logical commits: package/ignore, codec/data/tests, tracked-only cleanup.

## Exit tests

- Byte-exact ADV characterization and surrogateescape.
- AST/import test proves stdlib-only story_codec.
- CLI --help/--version exits 0 without importing PySide6.
- py -3.12 -m pytest -m "not slow" -q --tb=short.
- Repeat tests after cleanup; git status confirms no tracked data/sidecars/game assets.
- G8 report with verified archive evidence. Stop before Phase 1B.
