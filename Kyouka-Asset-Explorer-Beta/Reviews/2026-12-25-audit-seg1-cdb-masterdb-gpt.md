# Kyouka Asset Explorer — Focused Adversarial Audit

**Segment:** 1 — Coneshell V3 CDB Reader, 380-Table Master DB Adapter, Database Updater  
**Target:** `ImaterialC/Kyouka-Asset-Explorer-Beta`  
**Audited revision:** `v1.0.142` — `ef2ff663acd3c96d011829aa39386f44b18f6d2c`  
**Audit date:** 2026-12-25  
**Result:** 2 verified Medium findings; no Critical or High finding established in the reviewed scope.

## Executive assessment

The CDB reader and anchor/adapter pipeline are substantially defensive: bounded input/output/workspace limits, AES-GCM authentication, fail-closed RSA verification when enabled, bounded raw-LZ4 decoding, read-only SQLite access, schema/anchor validation, isolated optional-table savepoints, staged output hashing, and atomic promotion are present. The supplied real CDB successfully decoded and derived **380 real tables**. I did not establish a reproducible defect in the 380-table anchor registry, optional savepoint handling, cache-reuse fingerprint gates, SQLite read-only boundary, or updater SSRF address-pinning/redirect controls.

Two verified defects remain:

1. **Medium — fixed `.bak` destination follows a pre-existing symlink/hardlink and can overwrite its referent** during either official CDB or custom Master DB installation.
2. **Medium — the adapter's pre/post path hashes do not bind the hash to the file instance actually parsed.** A replace-and-restore race lets the builder consume a different CDB while its final immutability check passes and provenance records the other file's digest.

The focused tests produced **165 passed, 2 skipped, 3 failed**. The three failures are sample-fixture identity assertions: the uploaded CDB does not match the SHA-256/size/MD5 hard-coded by those tests. They do not demonstrate a decode regression. Independently, the uploaded CDB built successfully into a 380-table derived database.

## Findings

### F-01 — Fixed backup path can clobber a symlink or hardlink target

**Severity:** Medium  
**Affected:** `src/db_updater.py:492`, `:1332–1336`, `:1582–1584`  
**Applies to:** official CDB installation and third-party/custom downloaded Master DB installation.

`DatabaseUpdater.__init__` fixes `self.backup_path` to `<db name>.bak` (`:492`). Both install paths then call `shutil.copy2(self.db_path, self.backup_path)` without first securing the destination (`:1335` and `:1584`). `shutil.copy2` opens an existing destination normally: it follows a destination symlink and truncates/writes through it; an existing hardlink is likewise opened and its shared inode is overwritten. The CDB reader's careful link checks and unique staging are not applied to this updater backup path.

**Reproduction:** In a writable temporary DB directory, create `master.db` containing `OLD-DB`, create `victim.txt` containing `KEEP-ME`, then create `master.db.bak` as a symlink to `victim.txt` (or as a hardlink to a same-volume victim file). Run the custom update path with a stubbed successful HTTPS body and successful `validate_database_file`. The update succeeds, but `victim.txt` now contains the previous database bytes (`OLD-DB`); it no longer contains `KEEP-ME`. The same unsafe `copy2` destination is reached by the official CDB path when the existing DB validates.

**Impact:** A local actor able to create a link in the database directory can cause the updater to overwrite another file reachable by that link with the previous database's contents. This is a file-clobber primitive, not a read primitive; impact depends on the updater's filesystem privileges and which victim files the actor can link to.

**Minimal fix:** Never copy directly to the fixed backup pathname. Copy to a newly created, exclusive staging file in the same directory (`mkstemp`/exclusive create), flush and `fsync` it, then atomically `os.replace(staged_backup, self.backup_path)`. Replacing the final link itself avoids following a planted destination symlink and atomically detaches an existing hardlink. Consider rejecting an existing reparse/symlink backup path explicitly and applying the same staging helper in both install paths. Add symlink and hardlink regression tests for both call sites.

### F-02 — CDB source hash check is vulnerable to path replacement between independent opens

**Severity:** Medium  
**Affected:** `src/cdb_master_adapter.py:714`, `:788–817`, `:861–867`, `:903`  
**Conditions:** source path can be replaced during the build; no matching expected MD5/SHA-256 is supplied; signature verification is skipped (the adapter API defaults `skip_signature=True`, `:656`).

The adapter hashes the path at `:714`, then calls `inspect_cdb_v3(source, ...)` which independently opens and reads that pathname at `:788`. It adopts the reader's hash as `source_cdb_sha256` at `:816`, but never checks that this value equals `input_sha256_before`. At the end it hashes the pathname again (`:862`) and only compares that final path hash to the first one (`:863`). Those two path hashes can both describe file A while the reader parsed file B in between. The provenance records the reader's B digest at `:903`, while the final file at the path is A; the input-immutability check still passes.

**Reproduction:** Copy the sample CDB to `source.cdb` and make an alternate same-size copy with one byte changed inside the embedded 256-byte RSA-signature field (the signature begins at byte offset 60). Temporarily replace `source.cdb` with the alternate only while the adapter's `inspect_cdb_v3` call runs, then restore the original before the adapter's final `_sha256_file(source)` call. Call `build_derived_master_db(source.cdb, out.db, skip_signature=True, force=True)` without `expected_md5`/`expected_sha256`. The modified signature field is not part of the AES-GCM ciphertext/tag, so AES-GCM still authenticates; with RSA deliberately skipped, decoding proceeds. In the verified reproduction, the build completed with 380 derived tables, the final `source.cdb` SHA-256 equalled the original pre-build SHA-256, but `DerivedMasterDbResult.source_cdb_sha256` and the provenance contained the alternate file's SHA-256. Thus the claimed read-only identity check passed while the file consumed was not the file identified by the pre/post hashes.

**Impact:** The output/provenance pair can be derived from a different source file than the one the caller thought it supplied. With a valid alternate CDB, this can become silent data substitution; even the signature-field-only reproduction proves provenance/source identity inconsistency without relying on speculative payload corruption. The public API permits absent expected hashes; the official updater normally supplies manifest size/MD5, which narrows exposure on that path but does not repair the adapter's general contract.

**Minimal fix:** After `inspect_cdb_v3`, require `cdb_report.input.sha256 == input_sha256_before`; fail before table projection or promotion if it differs. Keep the final hash check too. Stronger fix: make the adapter and CDB reader operate on the same already-open file descriptor/snapshot (or pass immutable bytes) so the identity being hashed is exactly the byte stream being decoded. Where FD-sharing is not practical, compare file identity/stat metadata and the reader-reported digest, not only two independent pathname hashes. Add a replace-and-restore regression test with a signature-byte-only alternate.

## Validation performed

### Revision and source identity

The upload's 11 in-scope source files were compared against GitHub blob hashes at the full target commit. All matched byte-for-byte:

- `src/coneshell_v3.py`
- `src/cdb_master_adapter.py`
- `src/cdb_anchor_map.py`
- `src/cdb_full_extract.py`
- `src/cdb_anchor_specs.py`
- `src/cdb_adapter_anchors.py`
- `src/cdb_wave1_data.py`
- `src/cdb_wave2_data.py`
- `src/db_updater.py`
- `src/mdb.py`
- `src/path_safety.py`

### Test and sample-data results

Focused test command:

```text
python -m pytest -q tests/test_coneshell_v3.py tests/test_cdb_master_adapter.py tests/test_cdb_anchor_map.py tests/test_cdb_full_extract.py tests/test_db_updater.py tests/test_path_safety.py
```

Environment: Python 3.13.5, SQLite 3.46.1. Result: **165 passed, 2 skipped, 3 failed**. The three failures are all fixture identity assertions against a different historical CDB sample. For example, `tests/test_coneshell_v3.py:918` expects SHA-256 `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473`, while the uploaded `masterdata_master_0003.cdb` hashes to `c054fd03b01226b85f240af09799b1850800c9e01ed2f0ba019f76432ec5108d`. The fixture's expected size is 30,506,739 bytes; the uploaded file is 30,128,606 bytes. Corresponding expected MD5 also differs. The assertions fail before exercising the expected sample-specific result.

Independent sample validation:

- Ran `build_derived_master_db` against the uploaded `masterdata_master_0003.cdb` with `skip_signature=True` and force rebuild.
- Build completed successfully; AES-GCM status was `authenticated`, RSA status was `skipped_by_config`, and **380 tables** were resolved and projected.
- The uploaded prebuilt `master_cdb_derived.db` also contains 380 tables. Actual schemas/required columns in `unit_data` and `unit_enemy_data` satisfy `DatabaseUpdater.REQUIRED_TABLE_COLUMNS`.
- No standalone `master.db` was present. A glossary bundle is present (manifest and its nine JSON data files); it is not a substitute for a live standalone Master DB. The glossary's adjacent schema metadata has its own version-label inconsistency (`manifest.json` says schema version 4 while `glossary.schema.json` identifies itself and constrains `schema_version` as v3); this is outside Segment 1 and was not counted as a CDB/adapter/updater finding.

### Security and architectural checks

| Area | Result |
|---|---|
| Coneshell header parsing and crypto | No defect established. RSA uses RSA-2048/PKCS#1 v1.5 with the supplied 20-byte prehash; AES-GCM authentication failure discards plaintext. Signature-skip is explicitly represented as `skipped_by_config` and produces a partial result, not a verified-signature result. |
| Raw LZ4 and resource bounds | No defect established. Declared output, expansion ratio, workspace, literal bounds, match offsets, and exact decoded length are checked. |
| Read-only source / SQLite | No source write path found in the CDB reader or adapter. Source is opened read-only; SQLite source inspection uses read-only URI/query-only constraints. Staged output is validated and hashed before promotion. |
| Staging / output promotion | No general promotion defect established in the reader. Unique same-directory staging, final staged-file identity checks and atomic promotion are used. The updater's separate fixed `.bak` copy is the exception reported in F-01. |
| 380-table anchor map | Registry has 380 logical table specs and resolved the supplied real CDB to 380 projected tables. No drift demonstrated against this sample. |
| Optional savepoints | Optional isolated projections use `SAVEPOINT`, `ROLLBACK TO`, then `RELEASE`; only `_ProjectionMismatch` is treated as a skippable optional projection issue. No partial-table residue reproduced. |
| Adapter cache reuse | Reuse is gated by provider/source kind, input digest, adapter contract digest, truth version, derived DB digest and DB validation. No stale-cache defect reproduced. |
| Updater SSRF / redirects | No defect established in reviewed path. HTTPS endpoints and every redirect are validated, DNS results are constrained to public addresses and pinned for the connection, and proxy use is rejected. |
| Update locks | Per-process thread serialization plus POSIX `flock` / Windows `msvcrt` lock is present. No reproducible lock/replacement race found beyond F-01. |
| Zero-JP boundary | The scoped reader/adapter/anchor source and tests pass their JP-character checks. Full extraction intentionally emits extracted source text as data; this is not a source-code or diagnostic leak. |
| `src/mdb.py` | No concrete defect established. Query execution uses the shared lock and parameterized query helpers; no in-scope consumer of the exposed raw cursor was found. |
| `src/path_safety.py` | Relative path traversal, Windows device/invalid components, canonical containment and existing symlink escapes are rejected. The remaining F-01 issue is in updater backup creation, not this path resolver. |

## Recommended remediation order

1. **Fix F-01 first.** Replace direct `.bak` writes with an exclusive same-directory staging copy and atomic replacement; test both symlink and hardlink destinations on supported platforms.
2. **Fix F-02 next.** Bind the adapter's initial source identity to the exact byte stream decoded by `inspect_cdb_v3`; at minimum compare the reader-reported digest with the adapter's initial digest before using it in provenance.
3. Refresh the real-CDB fixture metadata or provide the historical reference sample expected by the tests. Do not change expected hashes merely to silence failures; first identify and pin which sample/version the test intends to validate.

## Scope limitations

This audit used the supplied v1.0.142 repository archive and the supplied CDB/derived-DB/glossary bundle. No independent standalone `master.db` was included, so no claims are made about schemas or queries against an external live Master DB. The separate v1.0.143 Windows extended-length SQLite file-URI normalization issue was excluded as requested. Findings are limited to the two reproducible issues above; “no defect established” means no defect was verified in this pass, not a proof of absence.
