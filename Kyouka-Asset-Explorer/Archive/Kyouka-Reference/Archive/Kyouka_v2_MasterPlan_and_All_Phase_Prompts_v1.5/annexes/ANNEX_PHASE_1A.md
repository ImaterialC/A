# Annex — Phase 1A: Archive, Scaffold and Pure ADV Codec

## Target and file scope

Workspace: D:\\Kyouka-Asset-Explorer. Runtime: Python 3.12 x64 / Windows.

Allowed: .gitignore, pyproject.toml, README.md, launch_kyouka.bat; src/kyouka/__init__.py, __main__.py, main.py, pipeline/story_codec.py; __init__.py for core, cdn, db, context, delta, pipeline and ui; config/settings.default.json, glossary.json, tree_rules.json, presets.json; tests/test_story_codec_characterization.py; exact tracked legacy paths listed here. Do not create context/glossary.py yet; it needs get_resource_path from Phase 1B.

## Archive and cleanup contract

- Pull current KAE main. PR #1 is merged.
- Verify local legacy-v1-archive tag and ZIP before any cleanup. Expected pre-cleanup remote baseline is 19a30be830a5a9d926762c2a7fca0183ad4edbe1. If no local archive tag exists, tag this exact fetched commit only after confirming its tree contains the complete legacy paths; do not tag the current working HEAD or a post-cleanup tree.
- ZIP test: ZipFile.testzip() is None; members OLD/ and modules/story_codec.py exist.
- Run git status --ignored --short. Stop if any untracked/ignored user data exists in cleanup paths.
- Commit .gitignore before cleanup. Ignore anchored /data/, /workspace/, /tools/, /dist/, /build/, /config/settings.json and /config/user_labels.json plus DB/sidecar/media/cache/build artifacts.
- Cleanup uses git rm only on these tracked paths when present: OLD/, OLD2/, modules/, Kyouka-Asset-Explorer.py, Kyouka-Asset-Explorer.bat, requirements.txt, docs/TUTORIAL_ID.md, docs/TUTORIAL_EN.md, exports/.gitkeep, input/.gitkeep, output/.gitkeep, text/.gitkeep and manifests/README.md. Preserve .github/, CONTRIBUTING.md, .gdrive-sync-filter, LICENSE, docs/audit/* and tests/test_manifest_parser_fixture.py unchanged; the manifest fixture is self-contained.
- If master.db-shm/master.db-wal are tracked, use git rm --cached only after examining local sidecars. Never remove/move local master.db or any user data.
- Commit order: (1) ignore/package scaffold, (2) codec + data + tests, (3) tracked-only cleanup. Failed archive gate blocks commit 3.

## Python/package contract

- requires-python = ">=3.12,<3.13"; setuptools build backend; src package layout.
- Base dependencies: UnityPy>=1.25.0,<1.26.0, requests>=2.31, Pillow>=10.0.
- Extras: gui=[PySide6>=6.7], dev=[pytest,ruff], build=[PyInstaller].
- Version is dynamic from kyouka.__version__, initially 2.0.0-dev.
- Console script: kyouka = kyouka.main:main. Help/version must not import PySide6.
- Check setuptools>=68, then run exactly one editable install: py -3.12 -m pip install --no-deps --no-build-isolation -e . Do not repeat a conflicting dev-extra install in exit gates.

## Pure codec whitelist

Port stdlib-only ADV functions and their related helpers/constants from legacy modules/story_codec.py:
HEADER, COMMANDS, NAME_TO_ID, CATEGORIES, MOTION_IDS, EFFECT_IDS, _ESC_MAP, _UNESC_MAP, _ESC_RE, StoryCodecError, command_name, command_id, command_category, _invert_every_third_byte, decode_arg, encode_arg, parse_story, escape_arg, unescape_arg, story_to_text, text_to_recs, build_story_bytes.

Preserve byte-level behavior, including surrogateescape, unchanged-original-byte reuse, escaping of special spaces/control chars and command category handling. Remove Unity integration: _require_unitypy, _get_script_field, load_unity_bundle, extract_bundle, repack_bundle, env.file.save and all UnityPy imports. Remove imports made unused by this extraction (for example json, warnings, Path and Any when no longer required). Assert story_codec imports stdlib only.

## Config responsibility

Create config/glossary.json in Phase 1A. Create default settings/tree/presets files with the schema in ANNEX_PHASE_1B. Include cdn.truth_version_override=null and pipeline.unity_fallback_version. Do not create/track user_labels.json. glossary.py is deferred to Phase 1B when get_resource_path exists.
