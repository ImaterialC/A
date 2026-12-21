# Mimi Agent Comment Voices Verification

## Result
Passed and committed. Source commit: Leave-it-to-Mimi main at 8379ff1.

## Fix and regression coverage
Changed _matches_comment to require raw unit IDs to exist in the canonical owner map. Added tests for an unknown raw ID, canonical base and listed variants, exclusions, ambiguous ownership and homonym isolation. Worker Protocol tests cover mixed voiced and neutral packs in either order, long guidance and the wire-byte ceiling. The existing RT-05 test file is unchanged.

## Live smoke
Using a Python TemporaryDirectory workspace built from the read-only MasterDB and v3 glossary, Mimi extracted, split units 101001 and 139301, dispatched Agent jobs and drained worker.py batch turns. Maho 101001 received the four canonical v3 fields and voice markers on HomeScreen and GuildHouse rows. GuP Maho 139301 had zero speaker hints and zero voice markers across its dispatched sections. Maximum captured turn output was 4,654 bytes, below 12,000 bytes.

## Checks
- Ruff passed: py -3.12 -m ruff check --no-cache src/mimi/ops tests/test_m_ops_01_dispatch_collect.py tests/test_worker_protocol_v2.py
- Full suite passed: 367 passed using Python 3.12 with UTF-8 mode and cache provider disabled.
- diff check passed before commit.
- Disposable workspace was cleaned by Python tempfile. Upstream glossary and MasterDB were read-only.

## Commits
- Leave-it-to-Mimi main: 8379ff1 feat(ops): surface canonical v3 character_voices for Agent comment turns
- ImaterialC/A main: this report update
