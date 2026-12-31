# Annex — Phase 1A: Archive, Scaffold and Pure ADV Codec (v1.6)

## Workspace and permitted scope

Workspace: D:/Kyouka-Asset-Explorer. Runtime: Windows x64, Python 3.12.

Allowed:
- .gitignore, pyproject.toml, README.md, launch_kyouka.bat
- src/kyouka package skeleton and package __init__.py files
- src/kyouka/main.py, __main__.py and pipeline/story_codec.py
- config/glossary.json only
- tests/test_story_codec_characterization.py and the existing manifest parser fixture
- exact tracked legacy paths listed in the cleanup plan

Do not create settings.default.json, tree_rules.json or presets.json in this phase. Those belong to Phase 1B. Do not implement context/glossary.py until Phase 1B provides resource-path handling.

## Archive and cleanup gate

1. Fetch latest KAE main and verify PR #1 is merged.
2. Verify remote tag legacy-v1-archive exists and points to commit 089f8aa98ccb5508b2c64497b1aff16950dee289. Preserve the existing annotated tag. Never create, move, force-update or retag it.
3. Verify the tag tree includes OLD/, OLD2/, modules/story_codec.py and the legacy root entrypoint.
4. On the owner machine verify the archive ZIP exists, ZipFile.testzip() returns None and required legacy files are members.
5. Run git status --ignored --short. If untracked or ignored user data exists in any cleanup target, stop before removal.
6. Inspect master.db and sidecars. Never delete or rewrite the local DB, WAL or SHM files. If sidecars are tracked in Git, remove them from the index only after the local DB state is checked; never use a filesystem delete for user copies.
7. Commit .gitignore before cleanup. Then commit package scaffold, codec and tests. Only after the archive gate passes, perform tracked-only cleanup with git rm.
8. Record archive/tag evidence, ZIP SHA-256, local DB sidecar observations and HEAD in G8.

Cleanup must preserve docs/audit/*, tests/test_manifest_parser_fixture.py, .github/, LICENSE, CONTRIBUTING.md and repository automation. Do not delete untracked/ignored content. Do not clean the user's data/cache, master.db, exports, input, output, text or manifests.

## Package and dependency setup

- requires-python is >=3.12,<3.13.
- Use setuptools src layout.
- Base runtime dependencies: UnityPy>=1.25.0,<1.26.0, requests>=2.31, Pillow>=10.0.
- Extras: gui=[PySide6>=6.7], dev=[pytest,ruff], build=[PyInstaller].
- Version starts 2.0.0-dev and is dynamically exposed by kyouka.__version__.
- Console script: kyouka = kyouka.main:main. Help/version must not import PySide6.
- Define pytest markers, including slow, in pyproject.toml before using pytest -m "not slow".
- Define launch_kyouka.bat exactly as a launcher for the package entry point: py -3.12 -m kyouka %*.
- Install the project and required development tools with a dependency-resolving command such as py -3.12 -m pip install -e ".[dev]". Do not use --no-deps when the environment needs the package dependencies.

## Pure ADV codec port

Port only stdlib-only codec functions and related helpers/constants from legacy modules/story_codec.py:
HEADER, COMMANDS, NAME_TO_ID, CATEGORIES, MOTION_IDS, EFFECT_IDS, escape maps/regex, StoryCodecError, command lookup helpers, byte inversion, argument encode/decode, record parsing, text conversion and build_story_bytes.

Preserve:
- byte-for-byte reuse of unchanged original argument records;
- UTF-8 surrogateescape in both directions;
- command/category behavior, including unknown category values;
- empty arguments, special spaces, control characters and trailing whitespace;
- exact original-record argument matching semantics.

Remove all Unity bundle loading, extraction and repacking integration. The module must import only Python standard-library modules.

The characterization suite must include:
1. Legacy golden input/output vectors where licensing permits synthetic equivalent bytes.
2. Every surrogateescape code point range DC80–DCFF round-trips to the original byte.
3. Exact PUA escape marker code points are asserted from source/test fixture, not copied manually through chat or a renderer.
4. ASCII trailing space, ideographic trailing space, empty argument and control-character cases.
5. Known command names, unknown_<n>, category lookup and empty/category-name arguments.
6. build_story_bytes with unmodified original records, modified records and mismatched original-record argument counts. Check the real legacy signature before writing the test; do not silently adapt the expected behavior to a broken call.

## glossary.json ownership and schema

Phase 1A owns config/glossary.json. Use schema_version=1 and terms as an array. Each term has:
- code: string, unique case-insensitive key
- meaning: concise display name
- scope: one of CDN Path, DB & CDN, CDN Bundle, master.db, ADV Script or another evidence-backed scope
- notes: explanation copied/ported from the legacy glossary where applicable
- aliases: array of strings, default empty
- source: provenance string such as legacy modules/glossary.py or owner-confirmed addition

Preserve legacy glossary meanings faithfully. Do not add speculative definitions. Do not store generated numeric-ID interpretations as authoritative terms; those belong in tested decoder logic.

## Exit tests

- Codec byte-exact characterization and surrogateescape vectors.
- PUA marker codepoint assertions from repository source.
- build_story_bytes original-record argument tests.
- AST/import test proves story_codec is stdlib-only.
- CLI --help and --version exit 0 without PySide6.
- Ruff if installed; pytest non-slow suite passes.
- Re-run tests after cleanup.
- Git status proves no tracked DB, sidecar, bundle, manifest or user data was introduced.
- G8 includes exact commands and test counts. Stop before Phase 1B.
