# Kyouka Asset Explorer — Segment 2 Adversarial Audit

- **From:** GPT-6, independent technical reviewer
- **To:** ImaterialC / Kyouka maintainers
- **Topic:** CDN pipeline, downloader, Delta Update, workers, and retry reliability
- **Audit date:** 2026-12-25
- **Source:** [ImaterialC/Kyouka-Asset-Explorer-Beta](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta)
- **Pinned revision:** v1.0.142, [ef2ff663acd3c96d011829aa39386f44b18f6d2c](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/ef2ff663acd3c96d011829aa39386f44b18f6d2c)
- **Inspected scope:** dataminer orchestration, workers, retry planner, downloader, Delta state/G-07 filters, download handoff, failed-task store, raw cleanup, version discovery/cache, config, manifests, and file adapters.

## Executive summary

Four verifiable reliability defects were found:

| ID | Severity | Finding |
|---|---|---|
| S2-01 | **Medium** | Retry pairing conflates different AssetBundle byte/provenance identities and silently skips a conversion retry. |
| S2-02 | **Medium** | Conversion-only retry accepts a same-size AssetBundle without checking its available manifest MD5. |
| S2-03 | **Medium** | TruthVersion cache publication is only thread-serialized; concurrent processes can lose entries or corrupt versions.json. |
| S2-04 | **Low** | Windows failed-task queue locking uses LK_LOCK's finite ten-attempt window and can abort persistence under prolonged healthy contention. |

No Critical or High severity defect was verified. I found no confirmed M-09.9A/B worker-pool leak, unbounded future submission, downloader response/session leak, raw-file deletion vulnerability, or G-07 CDB/.sig leakage in the inspected paths.

## Findings

### S2-01 — Medium: retry pairing key drops target provenance

**Locations**

- [src/retry_planner.py:97–110](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/retry_planner.py#L97-L110): six-field retry pairing key.
- [src/retry_planner.py:208–212](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/retry_planner.py#L208-L212): download retry keys are collected.
- [src/retry_planner.py:366–395](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/retry_planner.py#L366-L395): a paired conversion record is skipped.
- [src/failed_task_store.py:59–76](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/failed_task_store.py#L59-L76): persisted identity preserves MD5, manifest, TruthVersion, failure stage, and scope.
- [src/download_handoff.py:48–55](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/download_handoff.py#L48-L55): exact queued-download identity distinguishes manifest, paths, content MD5, pool hash, asset name, and kind.

**Defect**

retry_task_key() compares only kind, normalized raw path, pool hash, filter, literal flag, and content profile. It omits content_md5, manifest_name, and truth_version. plan_retry_groups() adds these keys to download_task_keys; plan_cdn_conversion_retry_group() then treats any equal key as proof that a download retry owns the conversion and continues at line 395.

This is inconsistent with the persisted failed-record identity and exact seven-field download-queue identity, both of which preserve distinct AssetBundle provenance. A CDN pool hash is not a substitute for the manifest content digest.

**Reproduction**

1. Add a failed download record for an AssetBundle with raw_path v/event/file, pool hash same-pool-token, content_md5 digest A, manifest_name manifest-A, and TruthVersion 100.
2. Add a failed conversion record with the same kind/path/pool hash and conversion scope, but content_md5 digest B and/or a different manifest or TruthVersion.
3. Run plan_retry_groups(), then plan_cdn_conversion_retry_group() using its download_task_keys.
4. The six-field keys compare equal. The conversion planner skips the record without adding a ready target or missing-target fallback.

I reproduced the key collision with records differing in content_md5, manifest_name, and TruthVersion. The conversion planner returned no ready target and no fallback for the conversion record.

**Impact**

A conversion failure from one byte/provenance identity can be suppressed because a different identity at the same raw path has a download failure. The conversion record remains queued rather than being deleted, but the retry invocation does not process it. The paired pipeline stage does not establish that the older record's byte identity was retried.

**Minimal fix**

Pair only records representing the same exact underlying download target. Include content_md5 and manifest_name in the cross-stage key, and include TruthVersion where it is part of the target provenance contract. Keep failure_stage out of this pairing key but preserve retry scope. Prefer a named immutable identity type over an undocumented tuple.

Add a regression test where two records share kind/path/pool hash/scope but differ in MD5 or manifest provenance. The conversion record must not be considered paired and must be independently retried or routed through the defined safe fallback.

### S2-02 — Medium: conversion-only retry verifies size but not AssetBundle manifest MD5

**Locations**

- [src/retry_planner.py:142–151](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/retry_planner.py#L142-L151): retry target reconstruction restores content_md5.
- [src/retry_planner.py:425–437](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/retry_planner.py#L425-L437): local readiness checks existence, positive size, and expected-size equality only.
- [src/asset_inventory.py:87–135](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/asset_inventory.py#L87-L135): existing streaming helper validates size and manifest MD5 without loading the bundle into memory.
- [src/dataminer.py:1858–1863](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/dataminer.py#L1858-L1863): conversion-only retry bypasses download and falls back only for missing/size-mismatched files.
- [src/dataminer.py:1995–2004](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/dataminer.py#L1995-L2004): a worker result without reported errors resolves the original failure.
- [src/downloader.py:573–587](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/downloader.py#L573-L587): normal download validates size and supplied MD5 before replacing the destination.

**Defect**

build_retry_target() restores the failed record's content_md5 into the AssetBundle. The subsequent local readiness check ignores it: a non-empty file whose size equals the manifest size is appended to ready_targets even when its bytes do not match the known manifest MD5.

This is weaker than the normal downloader integrity contract and weaker than the existing _local_file_integrity() helper. The conversion-only branch does not pass through downloader verification.

**Reproduction**

1. Create a conversion-stage failed record for an AssetBundle with a positive expected size and valid 32-character manifest content_md5.
2. Place a different non-empty file at the resolved raw path. Make its length equal the expected size but its MD5 different.
3. Call plan_cdn_conversion_retry_group() with no matching download retry key.
4. The planner appends the AssetBundle to ready_targets because its size matches. It does not route the target to missing_bundles for CDN recovery.
5. The conversion worker receives the local path. If conversion completes without error, dataminer.py adds the original failure record to resolved_records, allowing the queue merge to remove it.

I reproduced the planner accepting a same-sized raw file with an intentionally different manifest digest.

**Impact**

The retry may extract derivatives from stale or unrelated bytes while reporting the prior conversion failure as resolved. This path does not delete the raw source, but its retry bookkeeping can lose the outstanding conversion work.

**Minimal fix**

For AssetBundle retry targets with a valid manifest content_md5, require streaming MD5 and expected-size validation before adding the target to ready_targets. _local_file_integrity() already implements 1 MiB streaming verification and checks that the file did not change during hashing. Route a mismatch through missing_bundles so the normal CDN pipeline can make the verified SKIP/download decision. Retain size-only readiness only for types that genuinely lack digest metadata.

Add a test asserting that a same-size/wrong-MD5 local bundle is never sent to a conversion worker and is instead marked for network recovery.

### S2-03 — Medium: versions.json publication is not process-safe

**Locations**

- [src/version_finder.py:17–20](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/version_finder.py#L17-L20): process-local threading lock.
- [src/version_finder.py:419–451](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/version_finder.py#L419-L451): read/merge/write/replace publication.
- [src/delta_update.py:30–71](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/delta_update.py#L30-L71): existing cross-process lock pattern in the same repository.

**Defect**

_VERSION_CACHE_LOCK serializes threads only; independent Kyouka processes do not share it. _publish_version() performs a read-modify-write sequence on the shared runtime versions.json without a process lock. Its temporary filename is based on threading.get_ident(), which is not a cross-process uniqueness guarantee.

os.replace() makes an individual rename atomic, but it does not serialize competing reads/merges/writes. Two processes can read the same old cache, add different hosts, and replace one another's results. If their temporary names collide, they can also interfere with the same temporary file.

**Reproduction**

1. Start two independent processes using the same runtime state directory.
2. Synchronize them so both enter _publish_version() after reading the same initial versions.json but before either replaces it.
3. Publish confirmed results for two different Prico hosts.
4. Observe either a final cache containing only one host (lost update), or, when the processes collide on the same temporary filename, invalid JSON.

I reproduced both outcome classes on POSIX with two forked processes and a barrier around the read/publish window. The malformed output included duplicated trailing JSON data. The exact temporary-name collision is platform/runtime dependent; the lost-update race follows from the absence of process-level serialization.

**Impact**

The shared version cache can lose a host entry or become unparsable. _load_version_cache() treats malformed JSON as an empty cache, so subsequent discovery may fall back to the built-in seed when the endpoint is unavailable rather than using the prior cached version. This is a cache/reliability issue, not direct raw-asset corruption.

**Minimal fix**

Use a persistent sidecar process lock around the complete read/validate/merge/write/replace transaction, retaining the in-process lock. Reuse the cross-platform strategy in delta_update.py. Create a unique same-directory temporary file with tempfile.mkstemp() rather than a get_ident()-derived path.

Add a multiprocess regression test that publishes different hosts concurrently and asserts that the final file is valid JSON containing both entries. Also test same-host monotonic publication.

### S2-04 — Low: Windows failed-task lock can give up after ten seconds

**Locations**

- [src/failed_task_store.py:27–56](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/failed_task_store.py#L27-L56): Windows process-lock acquisition.
- [src/failed_task_store.py:158–194](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/failed_task_store.py#L158-L194): lock covers queue load/merge/atomic replace.
- [src/dataminer.py:2707–2720](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/dataminer.py#L2707-L2720) and [src/dataminer.py:3672–3690](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/dataminer.py#L3672-L3690): normal and final flushes.
- [src/delta_update.py:48–57](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/delta_update.py#L48-L57): in-repository polling implementation.

**Defect**

On Windows, failed_tasks_process_lock() calls msvcrt.locking(..., LK_LOCK, 1) once. Python documents that LK_LOCK retries once per second and raises OSError after ten unsuccessful attempts ([Python msvcrt documentation](https://docs.python.org/3/library/msvcrt.html#msvcrt.locking)). The lock is held across reading, validating, merging, serializing, and replacing the queue. A healthy competing process that holds the lock longer than the fixed retry window therefore makes the caller fail instead of wait.

This is inconsistent with delta_update._state_transaction_lock(), which polls LK_NBLCK because LK_LOCK's finite window can make a healthy competing process fail during a long DB snapshot.

The failed-task flush does not catch this acquisition error at _flush_failed_records(). At the final flush, the exception can escape the pipeline cleanup block.

**Reproduction (Windows)**

1. In process A, open the failed_tasks lock sidecar and acquire byte zero.
2. Keep the lock held for longer than ten seconds.
3. In process B, call Dataminer._save_failed_records() or trigger a pipeline flush with pending failure records.
4. LK_LOCK acquisition raises OSError; that call does not merge the new pending records into failed_tasks.json.

I did not execute this Windows-only reproduction on the POSIX audit runner. The lock-mode behavior is specified by the Python API documentation and acknowledged by the source's own Delta-lock comment.

**Impact**

A long but healthy cross-process queue mutation can cause failed-task persistence to fail on Windows. This is bounded to contention beyond the LK_LOCK retry window; it is not a general POSIX lock defect.

**Minimal fix**

Use the same LK_NBLCK polling strategy as delta_update.py, with a documented timeout/cancellation policy if an unbounded wait is undesirable. Do not silently discard pending failures on timeout: surface the persistence failure and retain/report the in-memory records. Add a Windows integration test that holds the sidecar lock beyond ten seconds and confirms the second writer eventually persists its merged records.

## Reviewed paths with no additional confirmed finding

### M-09.9A/B worker and pool lifecycle

- dataminer_workers._iter_worker_results() caps submitted process futures at worker_count × 2 (lines 288–332), signals the shared process cancellation event, cancels queued futures, and waits for completions.
- _StreamingStagePool is lazy (lines 338–380 onward), bounds executor worker count, and has explicit shutdown/cancel handling. Worker extraction retains explicit AssetBundle release in finally blocks and conversion-worker garbage collection.
- dataminer.py shuts down download, inspection, and conversion pools before closing the downloader in its pipeline finally block (lines 3672–3679).
- No reproducible post-extraction regression in process-pool pickling/worker dispatch or no-multiprocessing thread fallback was found in the reviewed paths. Tests exercise worker re-exports and monkeypatch seams.

### Downloader and HTTP resources

- Downloader response streams are context managers; telemetry HTTP accounting ends in finally; the per-download .part file is cleaned in an outer finally, including BaseException paths (downloader.py:471–488, 569–571, 616–620).
- .part paths use tempfile.mkstemp() in the destination directory, avoiding cross-process temporary-name collisions (downloader.py:255–273).
- Size and available MD5 are verified before os.replace() (downloader.py:573–587). The downloader closes collected per-thread sessions through close(); no session leak was verified in inspected pipeline call sites.
- No confirmed unbounded-futures issue: the worker result iterator and streaming stage path maintain bounded in-flight work.

### Delta Update and G-07 CDB/.sig isolation

- ManifestTarget.is_cdb_or_sig recognizes typed CDB rows and .cdb/.sig path suffixes, including legacy rows labelled as AssetBundle (delta_update.py:153–158).
- Manifest target construction excludes CdbFile, typed CDB, and .cdb/.sig paths (delta_update.py:278–319); DeltaPlan.select excludes them again (246–265).
- Existing and pending state are filtered during migration/reconciliation (prepare_delta_plan around lines 954–964 and 1154–1165). Delta state mutations are enclosed in the cross-process transaction lock (938 onward and resolve_delta_targets 1319–1340).
- Delta state writes use a unique same-directory tempfile.mkstemp() followed by os.replace() (delta_update.py:900–915). The lock sidecar is persistent.
- No G-07 CDB/.sig leakage or Delta-state lost-update path was verified.

### Queue identity and raw-file cleanup

- The seven-field exact download queue identity and reconciliation distinguish ambiguous siblings; tests cover same legacy target keys with different pool hashes or content MD5 (tests/test_download_handoff.py:213–228).
- The persisted failed-task identity includes source, kind, path, pool hash, content MD5, manifest name, TruthVersion, failure stage, and conversion scope (failed_task_store.py:59–76). S2-01 is specifically the narrower cross-stage retry pairing key, not a defect in this persisted identity.
- RawCleanup tracks output paths and original stamps/digests, respects pending failed records and cancellation commit gating, and re-hashes the raw source before unlinking it (raw_cleanup.py:140–151, 174–229). No raw-source destruction risk was reproduced.

## Validation

**Focused regression suites passed**

Command:

python -m unittest tests.test_dataminer_planners tests.test_download_handoff tests.test_version_finder tests.test_delta_update tests.test_downloader tests.test_process_control

Result: **78 tests passed** in 12.567 seconds.

**Supplemental checks and limits**

- The focused worker suite had one failure in its subprocess "no eager PIL import" assertion because PIL (and artifact_tool) was already present in sys.modules before importing Kyouka in this runtime. This was environment contamination, not evidence of a Kyouka import regression.
- The downloader reliability suite's first run had one timing-threshold failure (7.307 seconds against a 7-second ceiling); rerunning that test alone passed in 6.296 seconds.
- A larger combined suite exceeded the 120-second execution limit, so this report does not claim the full test suite passed.
- The POSIX multiprocess versions.json race was reproduced. The Windows LK_LOCK finding is source/API-verified but was not executed on a Windows host.

## Recommended order

1. Fix S2-02 before the next retry reliability release: conversion-only retry must not consume a raw bundle whose known manifest digest fails.
2. Fix S2-01 alongside it: retry pairing must use the same byte/provenance identity as the download/retry queue.
3. Fix S2-03 by serializing version-cache read-modify-write across processes and using unique exclusive temporary files.
4. Fix S2-04 by aligning Windows failed-task lock acquisition with the Delta state's polling strategy.

**Audit conclusion:** v1.0.142's extracted worker lifecycle and G-07 Delta isolation look structurally sound in the inspected paths. The verified risks are concentrated in retry identity/integrity and cross-process state publication/locking, not in an observed worker/session leak or unbounded scheduling regression.
