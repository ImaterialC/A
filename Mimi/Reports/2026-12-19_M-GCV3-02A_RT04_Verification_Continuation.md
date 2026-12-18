# M-GCV3-02A (RT-04) Verification Continuation

Date 2026-12-19

## Result

**FAIL / stopped** at the native reservation-count assertion. The read-only probe observed 1,112 reserved active entries, against the specified expectation of 1,113. No source repair or retry was performed. Both batching caps and all 13 held CLI checks remain unverified.

## Inputs and prechecks

- Source D:\Leave-it-to-Mimi, branch feat/m-gcv3-02a-rt04-matcher-batching, HEAD e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4.
- Git status showed exactly four modified and four untracked files. All eight hashes matched the refreshed ledger in [the repair report](https://github.com/ImaterialC/A/blob/ce7f01d5bdeb98e58e4d2fe4ef49ff5d46971dfe/Mimi/Reports/2026-12-19_M-GCV3-02A_RT04_Repair_Report.md).
- Upstream C:\[Gacha]\PriconneRe-TL, commit 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b. Binary-safe git cat-file blob extraction returned glossary SHA-256 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756 and vectors SHA-256 589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec.
- MasterDB D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db had no WAL, SHM or journal sidecars.

## Automated gates

Environment PYTHONDONTWRITEBYTECODE=1 and PYTEST_ADDOPTS=-p no:cacheprovider. RUFF_NO_CACHE was unset.

~~~powershell
py -3.12 -m pytest -q tests/test_glossary_v3_matcher.py tests/test_workpack_v3_batching.py tests/test_workpack_split_import_validate.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py
py -3.12 -m pytest -q
py -3.12 -m ruff check --no-cache src tests
~~~

| Gate | Exit | Result |
| --- | --- | --- |
| Targeted pytest | 0 | PASS, 168 passed in 8.80s |
| Full pytest | 0 | PASS, 205 passed in 14.94s |
| Ruff | 0 | PASS, All checks passed! |

## Pinned vector projection

PASS for the executed projection, with limitations. The disposable vector probe used load_glossary_v3 and GlossaryV3Matcher. It compared resolved/source/entity IDs, slot and slot_en, matched_jp and English, stutter skips and specified active unmasked IDs. Reference ledger entries for stutters were projected to skips. The sentinel produced the expected ValueError subclass with placeholder_sentinel. An additional invalid-context check raised ValueError.

- 42 substitution projections passed, including alias-reorder compared in base entry order only. Reversed order was not exercised by this probe.
- Two gated-tie cases were non-applicable to the validated loader. Their equal-priority fixture was confirmed rejected with candidate_conflict.
- One occurrence-abstain policy case passed with only term 1902 matched and entity 1908 abstained.
- 71 other operations and 11 other policy cases were unexecuted. This is not full conformance certification.

## Native Windows probe

The CLI invocation below used disposable paths and MIMI_REPORTS_DIR pointing to the disposable reports directory.

~~~powershell
py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_v3_glossary> --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_ws_dir>\mimi.db extract
~~~

Extract exit 0. Reported glossary_sha256 matched the pin. The native probe opened the disposable workspace in SQLite read-only mode with query_only enabled, queried ACTIVE entries and the latest snapshot, and independently computed reserved IDs from last_snapshot_id and context_json. It called prepare_v3_workpack_items with that snapshot ID. The reserved ID set equality assertion passed. The next assertion failed.

~~~text
CENSUS {"snapshot_id": 1, "active": 74649, "reserved": 1112, "regex_excluded": 10931, "sentinel_hits": 0}
Traceback (most recent call last):
  File "C:\Users\Cornelia\AppData\Local\Temp\mimi-rt04-probe-4f2b06215091496288872486928649ca\native_probe.py", line 23, in <module>
    assert prepared.skipped_reserved_name_entries==len(reserved)==1113
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~

Native probe exit 1. The observed count differs from the required count by one. The cause was not investigated after the stop condition.

| Metric | Cap 60 | Cap 15 |
| --- | --- | --- |
| Batches | UNVERIFIED | UNVERIFIED |
| Maximum terms per batch | UNVERIFIED | UNVERIFIED |
| Warnings | UNVERIFIED | UNVERIFIED |
| Truncation, limits, unsafe terms and fence breakout checks | UNVERIFIED | UNVERIFIED |

Shared-key non-name linkage, full packed-row sanitization, abstention totals and batch postconditions were not reached.

## Held downstream CLI

All commands below were skipped after the native failure. Expected exit 4 and GLOSSARY_PROFILE_ERROR remain unverified.

| Command | Actual exit | Status |
| --- | --- | --- |
| index-tl | — | UNVERIFIED |
| sync-edits | — | UNVERIFIED |
| seed | — | UNVERIFIED |
| split | — | UNVERIFIED |
| env-init | — | UNVERIFIED |
| import | — | UNVERIFIED |
| validate | — | UNVERIFIED |
| approve | — | UNVERIFIED |
| export --dry-run | — | UNVERIFIED |
| effective-map | — | UNVERIFIED |
| audit | — | UNVERIFIED |
| run --backend prepare | — | UNVERIFIED |
| finish | — | UNVERIFIED |

## Postchecks

- MasterDB SHA-256 before and after: 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c.
- MasterDB sidecars before and after: -wal absent, -shm absent, -journal absent. Disposable workspace sidecars are outside this check.
- Source reports directory: four files, identical paths, sizes, UTC modification times and SHA-256 hashes before and after native extraction.
- Source branch, HEAD, status and all eight SHA-256 hashes unchanged. No source edits, commits or pushes.
- Disposable probe and log directories removed after recording results.

### Source ledger, before and after

| Status | Path | SHA-256 |
| --- | --- | --- |
| M | config/default_config.json | 6a5edb591f0ea7d60982cb444ccc7d4a268e5747a1d2eed25b3389395c877774 |
| M | src/mimi/config.py | f996ccb1ffa43486950b877a01b9d4ac69436143d030d0bcc16983cc357aa149 |
| ?? | src/mimi/extract/glossary_v3_matcher.py | f32ca34708cbecd862ac715ed7c97e0f4467612f8a9e892f8b5cbd54edcee539 |
| M | src/mimi/extract/__init__.py | 1d07cdbe38e46901eb00dc2406d418eecb88f9ef5c09086671719968db802017 |
| ?? | src/mimi/workpack/v3_batching.py | f67319a9d4f0420750517a955d48bd759538b19359ab54f7a759d606efb4f66c |
| M | src/mimi/workpack/__init__.py | a21ca8e400f95cf8a36fc0438ab638b09fda318f87a1ad46d0e6b1fdf0436343 |
| ?? | tests/test_glossary_v3_matcher.py | 110952a96802f40d00e5cff2469c04e745e6af543fbbf91f19ef6a9316592481 |
| ?? | tests/test_workpack_v3_batching.py | 3f9c9b6ca8c1d1fecb6726aa9ba601235ead3c74b999c004c70eb557145b3f92 |

## Probe invocations

The disposable scripts were invoked with py -3.12 <tmp_dir>\vectors_probe.py <tmp_dir> and py -3.12 <tmp_dir>\native_probe.py <tmp_dir>. The latter exited 1 at the count assertion before grouping, planning, sanitization and prompt rendering. The script files and extracted blobs were disposable and removed. The projected vector result is limited as described above.

