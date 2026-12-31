# Annex — Phase 1A: Archive, Scaffold and Pure ADV Codec (v1.7)

## Hard prerequisite

Phase 0 G8 must be PASS and the owner must explicitly authorize Phase 1A. Read the accepted Phase 0 evidence report. Do not reopen already accepted Phase 0 probes unless new contradictory evidence appears.

## Workspace and file scope

Workspace: D:/Kyouka-Asset-Explorer. Runtime: Windows x64, Python 3.12.

Allowed:
- .gitignore, pyproject.toml, README.md, launch_kyouka.bat
- src/kyouka package skeleton and package __init__.py files
- src/kyouka/main.py, __main__.py and pipeline/story_codec.py
- config/glossary.json only
- tests/test_story_codec_characterization.py
- exact tracked legacy paths listed in the cleanup plan

Do not create settings.default.json, tree_rules.json or presets.json in this phase. Those belong to Phase 1B. Do not create context/glossary.py until Phase 1B provides resource-path handling.

## Archive and cleanup gate

1. Fetch latest KAE main and verify PR #1 remains merged.
2. Verify remote tag legacy-v1-archive exists and points to commit 089f8aa98ccb5508b2c64497b1aff16950dee289. Preserve the annotated tag. Never create, move, force-update or retag it.
3. Verify its tree includes OLD/, OLD2/, modules/story_codec.py and the legacy root entrypoint.
4. On the owner machine verify the external backup ZIP exists, ZipFile.testzip() returns None and required legacy files are members.
5. Run git status --ignored --short. If untracked or ignored user data exists in any cleanup target, stop before removal.
6. Inspect master.db and sidecars. Never delete/rewrite the local DB, WAL or SHM. If sidecars are tracked in Git, remove them from the index only after owner-local DB state is checked; do not delete user copies.
7. Commit .gitignore before cleanup. Then commit scaffold, codec and tests. Only after every safety gate passes, perform tracked-only cleanup with git rm.
8. Record archive/tag evidence, ZIP SHA-256, local DB sidecar observations and HEAD in G8.

Cleanup must preserve docs/audit/*, tests/test_manifest_parser_fixture.py, .github/, LICENSE, CONTRIBUTING.md and repository automation. Do not clean untracked/ignored content or user data directories.

## Package and dependency setup

- requires-python = >=3.12,<3.13.
- Use setuptools src layout.
- Base runtime dependencies: UnityPy>=1.25.0,<1.26.0, requests>=2.31, Pillow>=10.0.
- Extras: gui=[PySide6>=6.7], dev=[pytest,ruff], build=[PyInstaller].
- Version starts 2.0.0-dev and is dynamically exposed by kyouka.__version__.
- Console script: kyouka = kyouka.main:main. Help/version must not import PySide6.
- Define pytest markers including slow before using pytest -m "not slow".
- Define launch_kyouka.bat as a launcher for py -3.12 -m kyouka %*.
- Install with dependency resolution, e.g. py -3.12 -m pip install -e ".[dev]". Do not use --no-deps when dependencies are required.

## Pure ADV codec port

Port only stdlib-only codec functions/constants from legacy modules/story_codec.py. Preserve byte-level behavior:
- exact reuse of unchanged original argument bytes;
- UTF-8 surrogateescape in both directions;
- command/category behavior, unknown IDs and empty values;
- special spaces, control characters, empty arguments and trailing whitespace;
- original-record parameter/count semantics.

Remove Unity bundle loading/extraction/repacking integration. The module must import standard-library modules only.

## Characterization requirements

- Byte-exact synthetic ADV fixtures, including unchanged and modified records.
- Full surrogateescape round-trip for non-UTF-8 byte cases.
- Assert exact PUA marker codepoints from source/fixture; do not paste invisible markers manually.
- ASCII trailing space, ideographic trailing space, empty args and control characters.
- Known and unknown command names/categories.
- build_story_bytes tests for unmodified records, modified records and mismatched original-record counts. Inspect the actual legacy signature first; preserve its contract or document a proven defect.

## glossary.json

Phase 1A owns config/glossary.json with schema_version=1 and a terms array. Each term contains code, meaning, scope, notes, aliases and source. Preserve legacy meanings; do not add speculative definitions. Numeric ID interpretations belong to tested decoder logic, not guessed glossary rows.

## Exit tests

Codec byte identity, surrogateescape/PUA vectors, original-record argument cases, stdlib-only imports, CLI help/version without PySide6, Ruff if installed, non-slow pytest suite and post-cleanup suite. G8 must cite the accepted Phase 0 report and exact local archive evidence. Stop before Phase 1B.
