# Independent Adversarial Audit — Scope S03
## CDN pipeline, downloader, delta update, workers, retry, and local reuse

**Project:** `ImaterialC/Kyouka-Asset-Explorer`  
**Audited version:** v1.1.6  
**Pinned source:** `main` at `81fcce33c4fa2f508e6f746d76a61c97ddfa2016`  
**Commit:** [81fcce33c4fa2f508e6f746d76a61c97ddfa2016](https://github.com/ImaterialC/Kyouka-Asset-Explorer/commit/81fcce33c4fa2f508e6f746d76a61c97ddfa2016)  
**Audit date:** 2027-01-01  
**Scope:** `src/dataminer.py`, `src/dataminer_workers.py`, `src/retry_planner.py`, `src/downloader.py`, `src/delta_update.py`, `src/download_handoff.py`, `src/failed_task_store.py`, `src/raw_cleanup.py`, `src/local_bundle_reuse.py`, `src/local_convert_planner.py`, `src/version_finder.py`, `src/process_control.py`, `src/config.py`, `src/progress_telemetry.py`, `src/protocols.py`, `src/manifests/*`, and `src/abc/*`.

---

## Executive summary

The v1.1.6 pipeline has more defensive engineering than its size initially suggests. Downloads use unique same-filesystem part files, bounded worker submission, per-thread HTTP sessions, integrity checks, cancellation-aware retry sleeps, and atomic publication. Raw cleanup is deliberately parent-owned and fail-closed. Local bundle reuse re-hashes the bytes while copying into the destination staging file, which closes the most obvious stale-MD5-cache/TOCTOU avenue. The v1.1.6 `DataminePreview.resolved_version` change is correctly threaded through the preview key in the inspected source.

There are, however, **three actionable correctness defects**:

1. **High — Delta completion is keyed only by stable CDN path identity.** A stale plan can remove a newer content generation from the persistent pending queue after another process has refreshed the plan. The state lock serializes writes, but it does not make resolution conditional on the generation that was actually completed.
2. **Medium — sound/movie retry targets are reconstructed at a different local path from the manifest parser's canonical layout.** A valid local `.awb`/`.usm` can be treated as missing, downloaded again, and placed outside the expected `awb/` or `usm/` subdirectory.
3. **Medium — the regular filter-based datamine path does not apply the duplicate-destination guard used by exact-target CDN downloads.** Distinct manifest rows with the same output path can race through independent `.part` files and the last valid `os.replace` wins; conversion can then read bytes belonging to another row.

Four lower-severity issues were also identified: a Delta SQLite connection leak if a caller's records iterable raises during materialization; valid empty manifest baselines being mistaken for uninitialized baselines; a non-frozen first-run state migration lost-update race; and invalid NUL-containing path strings being accepted from config and failing later during path resolution.

No concrete raw-file deletion/data-loss bug was demonstrated in `RawCleanup`; its checks are conservative, and cancellation is gated against the first irreversible delete. No local-reuse integrity bypass was found: the digest cache can return a stale candidate hit, but the copy/publish pass hashes the bytes actually copied and rejects a mismatch. The Windows lock implementation and all UnityPy-dependent worker behavior remain runtime-unverified in this Linux sandbox.

**Overall assessment:** retain the bounded pipeline and the safety checks, but fix target-generation semantics and target-path canonicalization before adding more abstractions. The primary maintainability risk is not the executor itself; it is the number of distinct identities and state representations that must remain consistent across `Dataminer`, retry planners, Delta state, handoff reconciliation, telemetry, and cleanup.

## Findings at a glance

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| S03-01 | **High** | Stale Delta plan can resolve a newer pending CDN generation | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S03-02 | **Medium** | Sound/movie retries rebuild the wrong local path | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S03-03 | **Medium** | Ordinary datamine lacks the duplicate-output-path guard | [STATIC-VERIFIED] |
| S03-04 | **Low** | Delta translation export leaks SQLite connection on iterable failure (G-07 leak check) | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S03-05 | **Low** | Empty manifest baseline is treated as “no baseline” | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S03-06 | **Low** | Concurrent legacy-state migration can overwrite newly written KyoukaData state | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S03-07 | **Low** | NUL-containing config paths survive load-time sanitization | [SANDBOX-PROVEN] [STATIC-VERIFIED] |

Severity reflects impact and reachability, not code size. No Critical finding was established.

---

## 1. Real bugs

### S03-01 — High: stale Delta plan can delete a newer pending CDN generation

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED]`  
**Locations:**
- `src/delta_update.py:130-135` — `ManifestTarget.identity`
- `src/delta_update.py:291-293` — `_target_state_key`
- `src/delta_update.py:1138-1151` — carry-forward of pending targets by stable identity
- `src/delta_update.py:1198-1222` — persisted baseline and pending state
- `src/delta_update.py:1282-1313` — `resolve_delta_targets`
- `src/gui.py:6528-6536`, `6851`, `6900` — plan creation and resolution call sites

**Problem**

`ManifestTarget.identity` and `_target_state_key` intentionally identify a logical CDN entry by `(kind, manifest_name, cdn_path)`. Excluding hash and size is reasonable for a diff key: the same CDN path may have changed bytes, and that should be represented as a changed target.

The problem is that `resolve_delta_targets()` uses that same *logical* identity as its completion token. It loads the current persisted `pending_targets` and removes every record whose path identity appears in the selected targets. It does not compare the generation that the caller reviewed and downloaded (content hash, size, TruthVersion, or plan generation).

A cross-process schedule can therefore lose work:

1. Process A prepares a Delta plan for path `P`, generation `hash-A / size-A`.
2. Process B prepares a newer plan for the same path, generation `hash-B / size-B`, and persists it as pending.
3. Process A finishes its older download and calls `resolve_delta_targets(old_plan, [old_target], successful=True)`.
4. The function removes the current pending entry by path identity alone. The newer `hash-B / size-B` record is deleted even though A never downloaded it.

The state lock prevents simultaneous file mutation, but it does not prevent this stale-plan lost update because the comparison inside the lock is still against the wrong key. The baseline snapshot has already advanced to the new manifest at `prepare_delta_plan()` (`src/delta_update.py:1198-1222`), so the newer generation is not guaranteed to reappear as an “added/changed” item on the next scan.

The same pattern is present in `resolve_master_translation_records()` (`src/delta_update.py:1245-1279`): selection and removal are keyed only by `(table, row_key)`. A stale export completion can therefore clear a re-observed pending row with the same primary key if the export's database snapshot is stale relative to the newer state.

**Sandbox reproduction**

An isolated Python harness mirrored the persisted-key comparison: `old = (P, hash-A, size-A)`, `pending = [(P, hash-B, size-B)]`, then resolve `old`. The newer item was removed. Repeating the same test with translation records showed that a newer source-text generation at the same `(table, row_key)` was also removed. This verifies the keying flaw; it is not an end-to-end multi-GUI integration test.

**Impact**

A concurrent Delta run can silently erase pending CDN work. This is a correctness/data-coverage defect, not just a stale progress display.

**Fix**

Persist and compare a **generation fingerprint** for every pending item, for example `(kind, manifest, CDN path, content hash, size, TruthVersion)` or a monotonic plan revision. `resolve_delta_targets()` should remove an item only when the current persisted item has the exact generation that the completion result proves. Apply equivalent source-revision/digest checks to Master DB translation rows; `(table, row_key)` alone is not a completion token. Add a deterministic two-process regression test that prepares generation A, prepares generation B, then resolves A and asserts B remains pending.

---

### S03-02 — Medium: sound/movie retry reconstructs the wrong local path

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED]`  
**Locations:**
- `src/manifests/sound_manifest.py:35-47` — `SoundManifest._parse_lines`
- `src/manifests/movie_manifest.py:35-47` — `MovieManifest._parse_lines`
- `src/retry_planner.py:117-181` — `build_retry_target`
- `src/retry_planner.py:226-242` — `_raw_is_current`
- `src/retry_planner.py:369-475` — `plan_cdn_conversion_retry_group`
- `src/dataminer.py:2259-2283`, `2315-2341` — retry execution paths

**Problem**

Manifest parsing deliberately inserts local storage subdirectories:

- Sound manifest path `a/audio/battle.awb` becomes local `a/audio/awb/battle.awb`.
- Movie manifest path `a/movie/opening.usm` becomes local `a/movie/usm/opening.usm`.

The original CDN path is preserved separately as `raw_path`. Retry reconstruction does not reapply that layout. `build_retry_target()` constructs `SoundFile(raw_path, ...)` and `MovieFile(raw_path, ...)` directly, so the reconstructed `.path` resolves to `a/audio/battle.awb` or `a/movie/opening.usm`, not the manifest's canonical local path.

`_raw_is_current()` checks the wrong path. Consequently, a perfectly valid existing raw file at the canonical `awb/` or `usm/` location can be classified as missing. Conversion retry can then trigger an unnecessary CDN recovery and publish another file in the wrong directory. Download retry uses the same reconstruction helper, so the issue is not limited to conversion-only retry.

**Sandbox reproduction**

The manifest-layout and retry-constructor path calculations were compared for both kinds. The resulting paths differed in both cases (`.../awb/...` vs `.../...`, and `.../usm/...` vs `.../...`).

**Impact**

Duplicate downloads, unexpected raw-file placement, and repeated failure to recognize the actual local file on subsequent retries. It can also leave a retry-created file outside the directory used by ordinary manifest-based downloads.

**Fix**

Persist both canonical `local_path` and source `raw_path` in failed-task records. Rebuild from the canonical local path while retaining the CDN path for telemetry/identity. If backward compatibility requires old records, centralize the sound/movie local-path mapping in one constructor/helper shared by manifest parsing and retry planning; do not duplicate the layout rule.

---

### S03-03 — Medium: standard datamine path can race duplicate destinations

**Tags:** `[STATIC-VERIFIED]`  
**Locations:**
- `src/manifests/manifest.py:63-107` — rows appended as independent objects
- `src/dataminer.py:2078-2162` — ordinary `datamine()` call to `_run_pipeline`
- `src/dataminer.py:3041-3051` — destination collision guard
- `src/downloader.py:464-467`, `587` — unique part file and final `os.replace`
- `src/asset_bundle.py:171-185` — `AssetBundle.path` derived from bundle name

**Problem**

`_run_pipeline()` contains a useful guard that rejects multiple targets resolving to the same output path. However, the guard is conditional on `target_identities` being truthy. Exact CDN queue downloads pass `target_identities` (`src/dataminer.py:1350-1364`); ordinary filter-based `datamine()` does not (`src/dataminer.py:2140-2162`).

Manifest parsing keeps rows as separate target objects and does not globally deduplicate their resolved output paths. For AssetBundles, local path placement is derived from the exposed bundle name, not the manifest identity. Two rows from different manifests can therefore map to the same local path even though they are distinct records.

The downloader's unique `.part` files prevent partial-file overlap, but final publication uses `os.replace(part_path, dest)` without a per-destination arbitration step. Two independently verified downloads can both succeed; the last replacement wins. A conversion scheduled for the first item can then read the second item's bytes from the shared destination.

**Impact**

Conditional on duplicate path mappings in the selected manifests, the ordinary datamine path can silently associate a completed target with another target's bytes. Atomic replace guarantees that the visible file is complete; it does not guarantee which logical target owns it.

**Fix**

Run the output-path uniqueness check for **every** `_run_pipeline()` invocation, regardless of whether the targets came from an exact queue. Fail closed when the same destination has conflicting expected size/hash/manifest provenance. If identical targets are deduplicated, do so before scheduling and retain a one-to-many identity mapping for telemetry. A destination lock alone is insufficient if the expected content differs; collision validation must happen before downloads are dispatched.

---

### S03-04 — Low: Delta translation export leaks its SQLite connection if records iteration fails (G-07 leak check)

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED]`  
**Locations:** `src/delta_update.py:508-525`, `635-638` — `export_changed_master_translation_entries`

**Problem**

The function opens its read-only SQLite connection at line 518, then materializes the public `Iterable[ChangedMasterRecord]` with `records = list(records)` at line 522. The `try/finally` that closes the connection starts only after that materialization (line 525). If a generator raises while being consumed, or materialization is interrupted by another exception, control never enters the close-protected region and `connection.close()` is skipped.

This is a real ownership gap because the signature accepts an `Iterable`, not only a pre-materialized list.

**Sandbox reproduction**

An isolated control-flow harness used a generator that yields one record and then raises. Mirroring the current ordering leaves the already-open tracked connection unclosed because the exception occurs before the `try/finally`.

**Impact**

A leaked read-only DB handle for that invocation. It is low severity because it requires a failing/interrupting iterable, but repeated calls can accumulate handles and complicate replacement/deletion of the DB file, especially on Windows.

**Fix**

Materialize `records` before opening the connection, or move the `list(records)` operation inside the existing `try/finally`. Prefer the first option: validate caller input before acquiring external resources.

---

### S03-05 — Low: an empty but valid manifest baseline is treated as uninitialized

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED]`  
**Locations:** `src/delta_update.py:951-954`, `966-971`, `1198-1222` — `prepare_delta_plan`

**Problem**

`manifest_baseline_available` is computed as `bool(old_targets)`. A valid baseline whose manifest contained zero non-CDB targets is therefore treated as if no baseline exists. The next scan will not diff against that empty baseline; it will initialize the baseline from the current target set and persist the new snapshot without reporting those targets as additions.

**Sandbox reproduction**

The empty-list truthiness path was exercised with an empty saved baseline followed by a nonempty current target set. The code's `manifest_baseline_available` predicate is false, so `diff_manifest_targets()` is bypassed and the new target is not classified as added.

**Impact**

A one-time missed Delta report when the prior completed snapshot was genuinely empty. On the next scan, the state already contains the new manifest snapshot, so the missed addition may not be recovered.

**Fix**

Track baseline initialization explicitly (for example, a schema field or presence of a completed `truth_version` + `manifest_targets` field) rather than inferring it from the list length. Preserve the distinction between “valid empty baseline” and “no baseline has ever been recorded.”

---

### S03-06 — Low: concurrent legacy-state migration can overwrite newly written KyoukaData state

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED]`  
**Locations:** `src/config.py:246-288` — `runtime_state_path`

**Problem**

In non-frozen mode, `runtime_state_path()` checks whether the canonical file exists, then copies a legacy CWD file into the application root through a unique temporary file and `replace()`. The migration sequence has no process lock and does not re-check whether another process has already migrated or updated the canonical file before replacing it.

Two app processes can both observe the canonical file as missing and read the same legacy snapshot. Process A migrates it, then writes fresh state under the normal state-file lock. Process B can subsequently replace that new canonical file with its stale migration copy. The later version-cache publication lock cannot prevent this because the overwrite happens in the migration helper before the normal `versions.json` publication transaction.

**Sandbox reproduction**

A deterministic interleaving matching the source order was exercised: both callers pass the initial existence check; A migrates and writes fresh canonical content; B then publishes the stale legacy bytes. The final canonical file contains the stale value.

**Scope limitation**

This affects the non-frozen migration path when a legacy CWD state file exists. Frozen builds return the `KyoukaData` canonical path immediately and do not enter this migration branch.

**Fix**

Serialize migration with the same persistent sidecar-lock convention as other state files. After acquiring the lock, re-check `canonical.exists()` and only migrate if it is still absent. Never replace an existing canonical state file as part of a first-run migration.

---

### S03-07 — Low: NUL-containing path strings survive config loading and fail later

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED]`  
**Locations:** `src/config.py:509-527` — config field sanitization; `421-427` — `RuntimeSettings.resolve_output_dir`

**Problem**

Config loading checks that path fields are strings but does not reject embedded NUL characters or validate that the path can be resolved. A string such as `"output\\u0000bad"` is therefore retained in `RuntimeSettings`; `resolve_output_dir()` later raises `ValueError` from `Path.resolve()`.

This is narrower than a traversal vulnerability: user-selected output directories are intentionally allowed to be external to the application root. The issue is that malformed persisted configuration passes the advertised independent field-sanitization step and fails only when a later action resolves the path.

**Sandbox reproduction**

Python's `Path.resolve()` was exercised with an embedded NUL and raises `ValueError: embedded null character in path`.

**Impact**

A malformed or manually edited config can cause a later output-directory operation to fail outside the config loader's fallback path. It is a reliability/hardening issue, not evidence of an arbitrary file-write primitive.

**Fix**

Validate NUL-free path strings during `RuntimeSettings.load()` (per field, restoring only the invalid field to its default). Keep the existing support for explicitly external absolute output/tool paths.

---

## 2. Requested risk checks with no confirmed defect

### Local bundle reuse: MD5 + size cache / TOCTOU

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED]`  
**Locations:** `src/local_bundle_reuse.py:58-90`, `92-128`, `130-156`, `158-192`

No digest-bypass defect was found.

The cache key is `(path, size, mtime_ns)`, so a same-size content mutation with a restored timestamp can make `_probe()` return a stale cached MD5 (`117-128`). That is a candidate-selection weakness, but not an integrity bypass: `_publish()` opens the source again and hashes the exact bytes as they are copied into the staged destination (`130-156`). If those bytes do not match the expected digest, publication returns false and the staged file is cleaned up. The destination is installed only after that copy-time check.

**Sandbox reproduction:** change a candidate from `A…A` to same-size `B…B`, restore its original mtime, and retain the cached digest for A. The cached probe still matches A, but the publish-time copy digest does not; publication is rejected and the destination remains absent.

**Recommendation:** keep the second-pass hash. Optionally include inode/device in the probe cache key as a performance filter, but do not weaken copy-time verification. Add this exact same-size/same-mtime mutation as a permanent regression test.

### RawCleanup: risk of deleting raw files after a bad/partial conversion

**Tags:** `[STATIC-VERIFIED]`  
**Locations:** `src/raw_cleanup.py:16-39`, `50-55`, `96-117`, `134-172`, `194-258`

No raw-loss defect was established in the inspected deletion path. The design has several good properties:

- Cleanup is parent-owned; workers nominate output metadata but do not delete raw files.
- A raw download is tracked only after integrity validation and a stable file stamp.
- Outputs must be newly written, nonempty, regular, non-symlink files with a single hard link.
- Duplicate/shared raw and output destinations veto deletion.
- Conversion errors or unverifiable output metadata do not count as success.
- Before deletion, the raw digest and output stamps are rechecked; current failed-task records are re-read under the queue writer lock.
- `RunCancellation.commit_cleanup()` makes cancellation and the first irreversible deletion mutually exclusive.

The `_stamp()` path still performs separate filesystem metadata calls, so a hostile process that can mutate the output tree concurrently is outside the strongest possible race-free guarantee. I did not demonstrate a reachable raw deletion from that condition. Keep cleanup fail-closed and add tests for concurrent output replacement, hard links, symlink/reparse substitution, and cancellation at the commit boundary.

### `DataminePreview.resolved_version` (v1.1.6 edge cases)

**Tags:** `[STATIC-VERIFIED] [UNVERIFIED-RUNTIME]`  
**Locations:**
- `src/dataminer.py:175-197` — `DataminePreview`
- `src/dataminer.py:1734-1750`, `1786-1791` — resolved version captured into preview and request key
- `src/gui.py:2621-2651` — `_current_preview_key`
- `src/gui.py:7753-7787` — `_get_dataminer`
- `src/gui.py:8027-8053` — preview worker and `_done`
- `src/gui.py:8531-8559` — reviewed-version validation and cached preview handoff

The v1.1.6 fix appears correct in the pinned source. `preview_targets()` constructs its request key using `self.version` and records that same version in `DataminePreview.resolved_version` before manifest traversal. The GUI completion handler replaces the initially captured automatic-version slot with the preview's resolved version when constructing `_last_preview_key`. On a reviewed-version path, the download action requires the current preview key to match exactly before reuse.

No static edge was found where the real `preview_targets()` implementation returns a `None` resolved version: the constructor is passed the already-resolved `self.version`. Empty/cancelled previews also retain that value because it is assigned at construction. A `None` fallback remains in GUI code for compatibility, but it is not the normal implementation path.

The remaining uncertainty is runtime ordering across Tk's queued `foreground_version` event, preview completion, and a user action during automatic discovery. This GUI event sequence was not exercised in a display-backed integration test. Keep the regression tests for: cold auto-discovery, pinned version, empty preview, cancelled preview, version switch between preview and download, and automatic version advancing after preview.

### Windows/POSIX locks: failed-task queue, version cache, Delta state

**Tags:** `[SANDBOX-PROVEN] [STATIC-VERIFIED] [UNVERIFIED-RUNTIME]`  
**Locations:**
- `src/config.py:32-63` — `process_file_lock`
- `src/failed_task_store.py:25-32`, `86-131`, `134-171`
- `src/version_finder.py:354-359`, `427-455`
- `src/delta_update.py:31-39`, `1282-1313`

The POSIX lock implementation uses `fcntl.flock` around a persistent sidecar file. The Windows branch uses `msvcrt.locking` on byte zero, retries expected contention errors, and unlocks in `finally`. The persistent lock-file convention is correct: deleting a lock file after release could let concurrent writers lock different inodes, so these sidecars should remain.

Failed-task queue writes use thread and process locks and publish through `os.replace`; queue loads do not take the process lock, but read an atomically replaced whole-file snapshot and treat a concurrent unlink as an empty queue. Version publication and Delta read/modify/write transactions both take their sidecar lock around the state transaction. No lock-order inversion or missing unlock on an ordinary exception path was identified in the inspected code.

**Sandbox scope:** the POSIX `flock` primitive was exercised with multiple independent processes updating a shared counter under one persistent sidecar; no lost updates occurred. This was an isolated primitive test, not a full package-level test.

**Not tested:** the Windows `msvcrt.locking` branch could not be run in this Linux environment. Its control flow is statically plausible, but this audit does not certify its Win32 behavior. Add a Windows CI test with competing processes that update each of the three state files, plus a process-termination test while a lock is held.

### Delta resource ownership / G-07 check

The `export_changed_master_translation_entries()` iterator-before-`try/finally` issue above is the concrete connection leak. The other reviewed master-snapshot and state paths close their read-only connections in `finally` blocks, and the state-lock context releases its file lock through context-manager exit. No additional Delta SQLite connection leak was confirmed in the inspected functions.

---

## 3. Pipeline and worker review

### What is working well

- `src/downloader.py:180-218`, `227-236`: HTTP sessions are isolated per worker thread and tracked for close; the downloader refuses new session creation after close.
- `src/downloader.py:464-467`, `528-587`, `616-620`: each transfer uses a unique part file on the destination filesystem; size/MD5 are checked before atomic publish; part files are cleaned in `finally`, including interrupt paths.
- `src/downloader.py:596-613`: retry attempts are bounded, cancellation-aware, and sleep in short slices.
- `src/dataminer_workers.py:265-349`: the list-based worker iterator bounds outstanding process work rather than submitting an entire library at once.
- `src/dataminer_workers.py:354-453`: the streaming stage pool is lazy, bounded, and has an explicit cancellation signal.
- `src/dataminer.py:2915-3080` onward: the pipeline separates download, inspect, and conversion stages; the inspection stage is capped at two workers and conversion/download counts are separately bounded.
- `src/raw_cleanup.py`: cleanup stays in the parent and requires multiple independent proofs before deleting raw data.

These choices favor bounded memory and data integrity over maximum peak throughput. They are generally the right defaults for a desktop asset extraction tool.

### UnityPy worker branch status

**`[STATIC-VERIFIED]`:** `src/dataminer_workers.py:51-131` wraps bundle inspection in `try/finally`, calls `bundle.release()`, and invokes garbage collection after the job. `src/dataminer_workers.py:134-159` captures output records around conversion. `src/dataminer_workers.py:243-263` scopes the thread-local cancellation event and optional in-process UnityPy lock and resets thread-local state in `finally`. The streaming stage pool uses an in-process lock in the thread-executor path and process isolation for spawned process pools.

**`[UNVERIFIED-RUNTIME]`:** UnityPy was not installed in the audit sandbox, so no actual UnityPy environment load, TypeTree inspection, AssetBundle release, or UnityPy thread-safety/lock behavior was executed. The source passes cancellation into the worker and bundle APIs, but a UnityPy call that does not cooperate with cancellation can still delay executor shutdown; there is no demonstrated hard kill for a stuck Python process-pool worker in this path. This needs a real UnityPy test corpus and a deliberately slow/blocked worker test.

### Throughput and resource trade-offs

The pipeline bounds *in-flight work*, but preview and planning still materialize target collections and metadata in memory. `DataminePreview` stores bundle/sound/movie lists, `_run_pipeline()` builds `targets`, and the scheduler keeps several parallel queues and future maps. For ordinary library sizes this is an acceptable trade-off; for very large manifests, total memory remains proportional to the number of selected targets even though the worker backlog is bounded.

The two-worker inspection cap is conservative and should protect memory-heavy UnityPy work. It can also become the throughput ceiling when every target requires inventory/content inspection. Conversion can proceed independently, but inspection and conversion may each read/decode bundle data, while per-bundle `gc.collect()` (`src/dataminer_workers.py:129-131`) can add latency. Benchmark resident-set size, wall time, and disk throughput before increasing concurrency or removing collection; do not tune only by CPU count.

The downloader's atomic replace is a good integrity boundary, but it is not a target-ownership boundary. The duplicate-path finding above should be fixed before adding more download workers.

---

## 4. Overengineered / impractical areas

### `dataminer.py` is an application subsystem, not a focused service

At the pinned revision, `src/dataminer.py` is approximately **197.8 KB and 4,538 lines**. It contains metadata search/cross-reference, manifest discovery, preview planning, standard download, exact queue downloads, retry, local conversion, inventory/content indexing, a three-stage scheduler, failed-task persistence, cleanup coordination, and compatibility APIs.

The issue is not merely file length. Several responsibilities have their own orchestration model while still depending on private helpers and state inside `Dataminer`. That makes a change to an identity, terminal status, or worker payload likely to require synchronized edits across multiple distant sections of the same file and neighboring modules.

**Recommendation:** keep `Dataminer` temporarily as a facade, but move behavior behind cohesive services:
- `ManifestResolver` for versioned manifest loading and canonical target creation.
- `PipelineRunner` for scheduling and stage lifecycle.
- `RetryService` for queue grouping/reconstruction and execution.
- `DeltaService` for snapshot planning and generation-safe completion.
- `LocalConversionService` for local discovery and conversion-only jobs.

Do not simply split the current file into more modules while preserving every private callback and shared mutable dictionary. Move ownership of state with the code that mutates it.

### Multiple overlapping worker/orchestration abstractions

`dataminer_workers.py` has both `_iter_worker_results()` (list-driven process jobs) and `_StreamingStagePool` (lazy stage workers). The main datamine scheduler separately maintains per-stage queues and in-flight futures. Retry builds a list of jobs and runs a separate iterator again. There are legitimate differences between batch retry and streaming datamine, but the cancellation, result/error, and worker-count policies are duplicated enough to drift.

A smaller common executor contract should accept typed jobs, submit bounded work, yield typed results, and own shutdown/cancellation. The pipeline should decide *when* a stage can consume a job; it should not need to know whether the executor is a thread pool or process pool.

### Too many representations of “the same target”

The code has several useful but overlapping target keys: `ManifestTarget.identity`, retry task keys, failed-record identity, queue item identity, queue target keys, and canonical telemetry IDs. They have different purposes, but the distinctions are mostly encoded in tuple shape and helper names rather than a single documented identity model. The stale Delta resolution bug and sound/movie retry path mismatch are examples of the resulting drift.

Introduce one immutable `TargetSpec` that contains at least:
- kind and manifest name;
- original CDN path;
- canonical local path;
- TruthVersion;
- expected size, pool token, and content MD5;
- a content-generation fingerprint.

Then derive purpose-specific keys from explicit named fields. Persist the canonical local path separately from the CDN path. Do not use display name or path-only identity as a completion token.

### Telemetry and handoff add state that must be manually reconciled

`progress_telemetry.py` owns a separate pipeline state model driven by event dictionaries. `download_handoff.py` owns UI queue identity and reconciliation. `DatamineSummary` also tracks satisfied/excluded targets and queue identities. The architecture makes progress responsive, but a pipeline branch must emit the right terminal event and summary identity or telemetry and UI queue state can disagree.

The UI handoff reducer itself is a reasonable separation boundary. The fragility comes from maintaining multiple independent interpretations of the same task lifecycle. Prefer deriving telemetry snapshots from typed `TargetStarted/TargetSettled` events emitted by one runner; the handoff layer should consume final `TargetResult` records rather than reconstructing completion from several fallback key schemes.

### Worker payloads use positional conventions and mode sentinels

`dataminer_workers.py:139-159` interprets an eight-element tuple and a final sentinel (`True`, `"capture_paths"`, or `"cleanup_and_paths"`) to decide which result metadata to capture. It works, but it is brittle: changing tuple length or sentinel spelling silently changes result behavior. Use a typed `WorkerTask` / `WorkerOptions` dataclass and a typed `WorkerResult` with optional output evidence. This is a small refactor with a high testability payoff.

### `progress_telemetry.py` and `local_convert_planner.py`

These modules are not inherently unjustified. Keeping UI progress projection and deterministic local file discovery outside `Dataminer` is sensible. The criticism is that these clean boundaries are undermined when `Dataminer` still owns the stage scheduler, terminal states, retry persistence, and cleanup handoff. Complete the separation by moving orchestration ownership, rather than adding more thin planners.

---

## 5. Opinions and concrete simplification plan

The pipeline's overall trade-off is defensible: network downloads are concurrent, content inspection is conservative, conversion is isolated, and raw deletion is postponed until the parent can verify the output. I would not replace it with a single unbounded executor or make UnityPy concurrent without measurement. The design is over-abstracted at the *state coordination* layer, not at the resource-safety layer.

Recommended order:

1. **Fix target correctness:** generation-aware Delta completion, canonical sound/movie retry paths, and duplicate path rejection in every pipeline entry point.
2. **Make resource ownership exception-safe:** move Delta record materialization before opening SQLite and lock legacy-state migration.
3. **Centralize target construction:** manifests, retry, exact queue, and Delta should all produce the same immutable target value with separate CDN/local paths and a content generation.
4. **Use one executor contract:** one bounded executor abstraction for thread/process scheduling, cancellation, and result delivery; let the pipeline own backpressure.
5. **Make task lifecycle explicit:** a small target state machine (`planned → downloading → downloaded/verified → inspecting → converting → settled`) with typed terminal outcomes. Derive summary and telemetry from those outcomes rather than incrementing parallel counters in many branches.
6. **Keep cleanup as an independent safety subsystem:** the current parent-only, proof-based deletion is valuable. Add adversarial filesystem tests instead of simplifying away its checks.
7. **Benchmark before tuning:** measure stage utilization, bytes/sec, per-bundle RSS, conversion throughput, time spent in `gc.collect()`, and queue memory on representative small/large libraries. Raise inspection concurrency only if peak memory and UnityPy thread/process behavior remain acceptable.
8. **Add platform CI:** Windows multi-process state-lock tests and Linux lock tests; plus a UnityPy integration lane with known bundles, failed/cancelled jobs, and process-pool teardown.

## 6. Sandbox and verification matrix

The sandbox did not contain UnityPy. Python-level harnesses exercised the critical non-UnityPy algorithms and primitive contracts. Tests that mirror a small source algorithm are identified as harness reproductions, not claimed as full application integration tests.

| Area | Test | Result |
|---|---|---|
| Delta pending targets | Resolve generation A after generation B is persisted at the same logical path | **Reproduced:** B is removed by path-only identity |
| Delta translation records | Resolve an older `(table, row_key)` selection after a newer record is persisted | **Reproduced:** newer key-equivalent record is removed |
| Sound/movie retry | Compare manifest local layout with `build_retry_target` constructor layout | **Reproduced:** both omit the inserted `awb/` / `usm/` segment |
| Local bundle reuse | Same-size source mutation with restored mtime after cached MD5 probe | **Reproduced:** cache hit is stale; copy-time digest rejects publication |
| Delta SQLite lifetime | Records generator raises after connection acquisition but before the `try/finally` | **Reproduced:** connection-close path is bypassed |
| Empty Delta baseline | Empty prior target list followed by nonempty current target list | **Reproduced:** empty baseline predicate evaluates false |
| Legacy state migration | Two first-run migrations interleave with a fresh canonical write | **Reproduced:** later stale migration can replace fresh content |
| Config path validation | Embedded NUL in string path field | **Reproduced:** `Path.resolve()` raises `ValueError` |
| POSIX file lock | Competing processes update shared state under one persistent `flock` sidecar | **Passed in isolated primitive test** |
| Windows file lock | `msvcrt.locking` contention and process-death behavior | **Not run — [UNVERIFIED-RUNTIME]** |
| UnityPy inspection/conversion | Bundle load, TypeTree access, release, cancellation and lock behavior | **Not run — [UNVERIFIED-RUNTIME]** |
| Tk preview/version lifecycle | Cold auto-discovery through preview completion and download action | **Static source review only — [UNVERIFIED-RUNTIME]** |

### Scope and confidence notes

- Source was fetched from the exact pinned commit, not inferred from prior summaries or mutable branch docs.
- Python harnesses tested isolated key comparisons, path reconstruction, filesystem publication behavior, and exception/resource-ordering patterns. They did **not** constitute an end-to-end GUI or full `Dataminer` integration suite.
- UnityPy was unavailable, so all UnityPy-dependent execution conclusions remain `[UNVERIFIED-RUNTIME]`; only their source control flow is `[STATIC-VERIFIED]`.
- Windows-specific locking and process teardown were not executed. No claim of Windows runtime compatibility is made here.
- No external CDN session was used and no live game asset was downloaded or modified during these tests.

---

## Final verdict

The resource-safety foundation is good: bounded workers, thread-local HTTP sessions, unique part files, integrity checks, atomic downloads, and parent-only raw cleanup are all worth keeping. The biggest failure mode is inconsistent target identity across the layers that plan, retry, complete, and report work. Fix the three actionable correctness issues first, harden the small state/resource edges, then consolidate the orchestration around one canonical target model and one bounded runner.

**Suggested release gate:** do not call S03 clean until S03-01 through S03-03 have regression tests and are fixed. Treat S03-04 through S03-07 as small reliability fixes suitable for the same maintenance cycle.
