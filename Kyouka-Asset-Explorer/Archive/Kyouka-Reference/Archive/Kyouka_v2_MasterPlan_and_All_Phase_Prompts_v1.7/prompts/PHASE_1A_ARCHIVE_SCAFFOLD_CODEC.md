# CODEX PROMPT — PHASE 1A: Archive, Scaffold and Pure ADV Codec

**Prerequisite:** Phase 0 G8 PASS plus explicit owner authorization.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_1A.md, this prompt and accepted Phase 0 G8 only.

**Allowed files:** .gitignore, pyproject.toml, README.md, launch_kyouka.bat; package skeleton/entrypoints; pipeline/story_codec.py; config/glossary.json; characterization tests; exact tracked legacy paths listed in annex. Preserve manifest parser fixture and docs/audit evidence.

## Tasks

1. Reconfirm the accepted Phase 0 report and existing remote legacy-v1-archive tag target. Do not create or move the tag.
2. Verify the local backup ZIP, ignored/untracked data, MasterDB and sidecars. Stop before cleanup on any uncertainty.
3. Commit anchored .gitignore first.
4. Build Python 3.12 setuptools src scaffold and pytest markers; CLI help/version cannot import PySide6.
5. Install dependencies with a dependency-resolving editable install.
6. Port only the pure ADV codec, preserving source bytes, surrogateescape and original record behavior.
7. Create glossary.json using the annex schema. No settings/tree/presets.
8. Add characterization tests for original-record argument contracts, PUA marker codepoints, trailing spaces and unknown command categories.
9. Only after all archive/Phase 0 gates pass, perform tracked-only cleanup. Never delete user files or MasterDB.

## Exit

Byte-exact codec tests, import boundary, CLI help/version, full non-slow suite, post-cleanup suite, archive proof and G8. Stop before Phase 1B.
