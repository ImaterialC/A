# CODEX PROMPT — PHASE 1A: Archive, Scaffold and Pure ADV Codec

**Prerequisite:** Owner has completed the local preflight in 00_README.md.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_1A.md and this prompt only.

**Allowed files:** .gitignore, pyproject.toml, README.md, launch_kyouka.bat; package skeleton and entrypoints; pipeline/story_codec.py; config/glossary.json; tests/test_story_codec_characterization.py; exact tracked legacy paths listed in the annex. Preserve tests/test_manifest_parser_fixture.py. Do not create settings.default.json, tree_rules.json or presets.json.

## Tasks

1. Verify the existing remote legacy-v1-archive tag and its target. Do not create, move, force-update or retag it.
2. Verify the local backup ZIP, working tree, ignored files and MasterDB/sidecars. Stop before cleanup if any safety gate fails.
3. Add anchored .gitignore and commit it first.
4. Create Python 3.12 setuptools src layout, pyproject metadata, pytest slow marker, launcher and package entrypoints. CLI help/version must not import PySide6.
5. Install project/development dependencies with a dependency-resolving editable install. Do not use --no-deps.
6. Port only the pure ADV codec. Preserve byte behavior; remove Unity bundle integration.
7. Add characterization tests for original-record argument compatibility, surrogateescape, PUA markers, trailing spaces, empty args and unknown command categories.
8. Create glossary.json using the schema in ANNEX_PHASE_1A. Do not create settings/tree/presets.
9. After tests pass and archive gates pass, perform tracked-only cleanup. Never remove user files or local MasterDB.
10. Keep logical commits small: package/ignore, codec/data/tests, tracked-only cleanup.

## Exit tests

Codec byte identity, surrogateescape and PUA vectors; original-record argument cases; stdlib-only imports; CLI help/version without PySide6; non-slow suite; post-cleanup suite; git status and archive proof. Produce the G8 report and stop before Phase 1B.
