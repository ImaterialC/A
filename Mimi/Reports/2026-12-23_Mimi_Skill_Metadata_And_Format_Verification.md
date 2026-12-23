# Mimi skill metadata and formatting verification

- Source [95d9ba40597d1e56c6a97d8607183f3a6556dc98](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/95d9ba40597d1e56c6a97d8607183f3a6556dc98), branch `fix/skill-metadata-and-format`, based on `fbd0e1690141554b54fa70e498d52cef23bb07e6`.
- Updated state metadata versioning, skill prompts and normalization, and focused worker regression tests.
- PASS `py -3.12 -m py_compile src/mimi/skill/metadata.py`.
- PASS `py -3.12 -m ruff check --no-cache` on the four changed files.
- PASS `py -3.12 -m pytest -q --tb=short --ignore=tests/archive`, 74 passed.
- PASS disposable real-DB sync, version refresh retaining VERIFIED and content hash, worker batch/step skill rule, normalization with placeholder preservation and .NET regex replacement (PowerShell 7.6.9).

## Real DB

Read-only `master_cdb_derived.db`; temporary state and worker files only. 1,372 groups, 7,392 actions. 3,382 labeled durations, 97 radii, 932 local ranges. Zero ranges >=2160 and zero actions containing both range and radius. Counts are action counts.

Selected extracted samples (skill slot / action slot, seconds for duration)

| Unit | Metadata |
| --- | --- |
| Aglaia 140901 | Union burst 1/2/3 duration 18; special 4/5 radius 2160, duration 180/10.5 |
| Daring Tact 141301 | Union burst 3/4 duration 18; main 1 slots 2/3 duration 12 |
| Gold Ship 141001 | Main 1 slot 8 range 300; slots 9/10 range 300, duration 12 |
| Matsuri 100501 | Evolved main 1 slot 2 stun duration 2, range 300 |
| Kasumi 101401 | Union burst slot 5 bind duration 16, range 300; evolved slot 6 duration 18, range 300 |
| Neneka (Summer) 126601 | Main 1 slots 5/6 heal/TP fields duration 12.5, radius 315 |
| Jun 104701 | Union burst slot 1 barrier duration 18; evolved slots 2/3 fields duration 18, radius 300 |

Source pushed only to the requested branch. No merge or source DB writes.
