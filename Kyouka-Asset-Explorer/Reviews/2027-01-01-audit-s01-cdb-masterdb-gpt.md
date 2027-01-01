# Independent Adversarial Audit — Scope S01
## Kyouka Asset Explorer v1.1.6: Coneshell V3, CDB Anchors, Master DB Adapter & Updater

**Audit date:** 2027-01-01 (Asia/Jakarta)  
**Repository:** https://github.com/ImaterialC/Kyouka-Asset-Explorer  
**Audited baseline:** 81fcce33c4fa2f508e6f746d76a61c97ddfa2016  
**Branch state at audit start:** main compared identical to the audited SHA.  
**Auditor posture:** independent, adversarial, source-first. No prior project documentation or summaries were treated as evidence.

---

## 1. Executive assessment

I found **no confirmed Critical or High severity issue** in the inspected scope. I did find five Medium issues, four Low issues, and several design/maintenance concerns worth addressing before the next large game-data transition.

The most consequential findings are:

1. The 10072000 single-copy layout classifier hashes the **entire physical v1 table-name inventory**. One unrelated table addition/removal/rename disables single-copy mode. Because several baseline “optional” specs still require twins and are not projection-isolated, this can turn a harmless game patch into a failed Master DB build.
2. **MDB** opens the main database with SQLite mode=ro but does not set PRAGMA query_only=ON. A caller can attach another database and write to it through the supposedly read-only connection. This was reproduced with the sandbox SQLite runtime.
3. The full extractor is not truly memory-bounded for duplicate nullable primary keys: it buffers every row sharing a PK token before yielding. SQLite permits multiple NULLs in many non-integer primary-key declarations; a 12,000-row fixture produced one 12,000-row in-memory group.
4. The external merge-sort has no bounded merge fan-in. It opens one file per run via heapq.merge; a sandbox reproduction with 100 run files and a 48-descriptor soft limit failed with EMFILE.
5. Several SQLite validators perform no-follow/path checks, then close the checked handle and reopen the database by pathname. resolve_output_path similarly validates containment and returns a path to be opened later. These are pathname TOCTOU boundaries, not descriptor-pinned opens.

The updater’s ordinary update path does use an OS-level lock. The exception is check_only: it skips the lock entirely when the lock file is absent, creating a first-run race with a concurrent updater. The optional-projection SAVEPOINT path itself is sound for its designated _ProjectionMismatch handling; I did not reproduce a partial-table rollback leak there.

### Finding count

| Severity | Count |
|---|---:|
| Critical | 0 confirmed |
| High | 0 confirmed |
| Medium | 5 |
| Low | 4 |

This count is for issues established from the inspected source and targeted sandbox tests, not a claim that every runtime path or every game patch was exercised.

---

## 2. Scope and method

### Source reviewed

The pinned source was inspected directly for:

- src/coneshell_v3.py
- src/cdb_master_adapter.py
- src/cdb_anchor_map.py
- src/cdb_anchor_specs.py
- src/cdb_base_anchors.py
- src/cdb_export_anchors.py
- src/cdb_adapter_anchors.py
- src/cdb_skill_anchors.py
- src/cdb_provenance.py
- src/cdb_full_extract.py
- src/db_updater.py
- src/mdb.py
- src/path_safety.py
- Reference anchor data: src/cdb_wave1_data.py, src/cdb_wave2_data.py

Source links below are pinned to the audited commit, rather than the moving branch.

### Evidence tags

- **[SANDBOX-PROVEN]** — a targeted reproduction was run in the available Python/SQLite sandbox. Where a harness mirrors a source algorithm instead of importing the whole application, that limitation is stated.
- **[STATIC-VERIFIED]** — the behavior follows directly from the pinned source control flow and line references.
- **[UNVERIFIED-RUNTIME]** — the code path or platform behavior could not be exercised against the actual game artefact/runtime.

### Sandbox and limitations

The sandbox reported Python 3.13.5, SQLite 3.46.1, and cryptography 46.0.4. UnityPy was not installed. No real 0003.cdb, certificate/tally, decoded 10072000 SQLite fixture, or Windows host was available. Accordingly:

- The V3 RSA/AES-GCM/LZ4 pipeline was reviewed statically but not run end-to-end against a real CDB.
- The 10072000 inventory digest was reviewed as code, but I did not independently recompute the pinned digest from a real 10072000 database.
- Windows drive/UNC URI strings were exercised through a faithful URI-builder reproduction, not through the Windows SQLite VFS.
- Resource and SQLite behavior was tested with minimal reproductions of the exact algorithms/SQLite semantics. These tests do not replace application integration tests.

---

## 3. Findings — real bugs and reliability risks

### F-01 — MEDIUM — 10072000 single-copy recognition is globally brittle

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [cdb_master_adapter.py:61-64](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L61-L64), [cdb_master_adapter.py:840-847](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L840-L847), [cdb_anchor_map.py:988-994](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_map.py#L988-L994), [cdb_anchor_map.py:1105-1121](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_map.py#L1105-L1121)

The special-case digest is computed over:

SHA256("\n".join(sorted(all_v1_table_names)))

That is a fingerprint of the **entire v1 inventory**, not just the tables whose twin/copy behavior matters to the adapter. The adapter supplies the pinned digest whenever callers use the default anchor registry (anchor_specs is None). If one unrelated v1_... table is added, removed, or renamed in a future game patch, the hash no longer matches and single_copy_layout becomes false.

The resolver then falls back to its ordinary two-copy expectation. For a spec with require_twins=True, one surviving physical table becomes missing_twin and is unresolved. This interacts badly with the baseline optional policy: the optional content set is marked optional=True, require_twins=True, but not isolate_optional=True (see F-09). A benign inventory change can therefore block the derived Master DB even though the affected table is not a required consumer dependency.

This is especially brittle because the comment at the constant describes a known 10072000 layout (“one member of each of the 380 previous pairs survives”), while the actual classifier is sensitive to every physical v1 name, including names not used by any active anchor spec.

**Impact:** avoidable full adapter/update failure on a future patch that changes the unrelated table inventory. This is an availability/maintenance failure, not a demonstrated wrong-row export.

**Recommended fix:** classify copy layout from the set of successfully matched logical specs and explicit per-spec cardinality policy. Permit unrelated/unowned v1 tables without changing the copy-mode decision. If a whole-inventory fingerprint remains useful as a diagnostic, do not make it the sole switch between one-copy and two-copy behavior. Add tests for one extra unrelated v1 table, one missing unrelated v1 table, and a renamed unrelated v1 table.

Also include the single-copy policy input in the adapter contract fingerprint and provenance, so a change to the classifier invalidates an old derived DB (see F-08).

---

### F-02 — MEDIUM — MDB's “read-only” connection can write through an attached database

**Evidence:** [SANDBOX-PROVEN] [STATIC-VERIFIED]  
**Locations:** [mdb.py:14-26](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/mdb.py#L14-L26), [mdb.py:32-43](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/mdb.py#L32-L43), [mdb.py:45-72](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/mdb.py#L45-L72)

MDB.__init__ opens the main database with mode=ro, but unlike the CDB adapter/anchor/extractor readers, it does not execute PRAGMA query_only=ON. SQLite's mode=ro applies to the main database; it does not make every database subsequently attached to the connection read-only.

I reproduced the following against SQLite 3.46.1:

1. Open a main SQLite database using a file URI with mode=ro.
2. Execute ATTACH DATABASE with a writable auxiliary path.
3. Execute CREATE TABLE and INSERT against the attached database.

The auxiliary file was created and modified. Repeating the test after PRAGMA query_only=ON caused the write to fail with “attempt to write a readonly database”.

This is a real capability mismatch for a class whose fetchall docstring says “Execute a read-only query”. The query argument is passed directly to Connection.execute, and the raw cursor is also exposed through .c. The actual exploitability depends on whether a caller can influence SQL text or the ATTACH path; I did not establish such a tainted caller in this scope. Nevertheless, the current abstraction does not enforce its advertised read-only invariant.

**Recommended fix:** execute PRAGMA query_only=ON immediately after connecting. Consider removing .c or replacing it with a locked query facade; as written, .c also bypasses the class's serialization lock. Add a regression test proving that ATTACH followed by DDL/DML is rejected.

---

### F-03 — MEDIUM — duplicate nullable primary keys make full export buffering unbounded

**Evidence:** [SANDBOX-PROVEN] [STATIC-VERIFIED]  
**Locations:** [cdb_full_extract.py:229-263](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_full_extract.py#L229-L263), [cdb_full_extract.py:1310-1352](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_full_extract.py#L1310-L1352)

For tables with declared primary-key columns, _iter_table_export_rows groups every row with the same pk_token in pending_group, then sorts and emits the whole group. There is no row-count or byte limit on that list.

_format_pk_tokens serializes a NULL PK value as JSON null; rows with the same NULL PK tuple therefore receive the same token. SQLite permits multiple NULL values in many non-integer primary-key declarations (for example, id TEXT PRIMARY KEY on an ordinary rowid table without an explicit NOT NULL constraint).

I reproduced that SQLite behavior with 12,000 rows whose TEXT PRIMARY KEY was NULL. All 12,000 rows were accepted, and a faithful reproduction of the export grouping loop formed one 12,000-row pending group. The source then retains the record key and Japanese-value tuple for every row in that group before yielding any of them.

**Impact:** the “streaming” export can consume memory proportional to the size of a single duplicate-key group. A malformed-but-valid SQLite table, imported data, or future game schema quirk can turn an export into a memory spike or process termination.

**Recommended fix:** make duplicate-key occurrence ordering spillable. For example, stream one PK group into a bounded temporary run and sort/merge it externally, or apply a hard byte/row cap and fail with an explicit resource-limit error. Add fixtures for repeated NULL single-column and composite PK tuples.

---

### F-04 — MEDIUM — external merge-sort has unbounded file-descriptor fan-in and a soft byte cap

**Evidence:** [SANDBOX-PROVEN] [STATIC-VERIFIED]  
**Locations:** [cdb_full_extract.py:84-89](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_full_extract.py#L84-L89), [cdb_full_extract.py:826-897](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_full_extract.py#L826-L897)

_iter_sorted_canonical_rows spills chunks after 20,000 rows or 16 MiB, but the merge step is a single heapq.merge over every run reader. Each _read_run opens its file and holds it open while yielding. heapq.merge primes all input iterators, so the number of simultaneously open run files grows with len(run_paths). There is no maximum fan-in or multi-pass merge.

I reproduced the source's length-prefixed run-reader/heapq.merge pattern with 100 run files under a 48-descriptor soft limit; it failed with OSError: [Errno 24] Too many open files. The exact application module was not imported, but the harness mirrored the run-reader and merge structure.

There is a second bound issue: the row is appended and its bytes counted before the 16 MiB test. One oversized encoded row can therefore exceed the configured chunk budget by the full row size. The input SQLite ceiling is 512 MiB (ReadLimits.max_output_bytes), so the 16 MiB value is not a hard per-row memory ceiling.

**Impact:** valid large inputs can fail with EMFILE, while one large cell/row can create a substantially larger-than-configured memory chunk. This contradicts the intended bounded external-sort design.

**Recommended fix:** use a multi-pass merge with fixed fan-in (for example, 32 or 64), explicitly close run iterators, validate every length-prefixed read (len(payload) must equal size), and enforce a maximum encoded-row size before retaining it in the in-memory chunk. Add tests that force hundreds/thousands of runs and one row larger than the configured byte budget.

---

### F-05 — MEDIUM — SQLite path checks are not bound to the file SQLite actually opens

**Evidence:** [SANDBOX-PROVEN] [STATIC-VERIFIED]  
**Locations:** [path_safety.py:66-95](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/path_safety.py#L66-L95), [coneshell_v3.py:597-626](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/coneshell_v3.py#L597-L626), [cdb_anchor_map.py:254-280](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_map.py#L254-L280), [db_updater.py:680-698](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/db_updater.py#L680-L698)

There is good defensive work here: _reject_link_components, lstat, O_NOFOLLOW where available, descriptor/path identity checks, and file snapshot checks. The gap is the handoff to SQLite:

- validate_obfuscated_sqlite opens a no-follow file descriptor, checks identity and reads the SQLite magic, closes that descriptor, and then calls sqlite3.connect(_sqlite_uri(path), uri=True) by pathname.
- The anchor mapper similarly checks the path and reads its header, then opens it again by pathname.
- The updater validates the header with Path.open, then reconnects by URI.
- Other scoped readers use the same pathname-based SQLite connection pattern after path checks.

A concurrent writer to the containing directory can swap the pathname between the check and sqlite3.connect. The final path snapshot check in the V3 validator does not prove that the SQLite connection read the same inode: a replacement can be installed for the SQLite open and restored before the final lstat.

resolve_output_path has the analogous output-side gap: it resolves the candidate to test containment, but returns the original candidate path for later opening. A faithful sandbox reproduction validated a path, replaced a parent component with a symlink to an outside directory, then wrote through the returned path; the write landed outside the chosen root.

**Threat boundary:** this generally requires another process able to mutate the same user-writable directory during the operation. It is not a remote path-traversal bypass by itself, but it matters for shared/temp directories and for any design that treats these checks as a hard symlink/TOCTOU boundary.

**Recommended fix:** make the opened object, not the pathname, the security boundary. Prefer a private, permission-restricted staging copy for SQLite inputs and use that same immutable snapshot for validation, anchor resolution, copying, discovery, deduplication, and export. For output promotion, use directory-handle-relative operations and no-follow semantics where supported, or revalidate through the final open handle. Do not claim descriptor-level TOCTOU protection when the later SQLite open is path-based.

#### SQLite URI note

I found no defect in the ordinary URI encoding path for common drive, extended-drive, UNC, and extended-UNC spellings. The builder percent-encodes path spaces and #, and strips the standard extended prefixes before constructing the URI. These cases were checked as string transformations only; Windows SQLite VFS behavior remains **[UNVERIFIED-RUNTIME]**.

---

### F-06 — LOW — check_only can bypass the updater lock during lock-file creation

**Evidence:** [SANDBOX-PROVEN] [STATIC-VERIFIED]  
**Locations:** [db_updater.py:367-398](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/db_updater.py#L367-L398), [db_updater.py:1283-1307](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/db_updater.py#L1283-L1307)

The mutating update paths correctly use _master_db_update_lock, which combines a process-local RLock with an OS file lock (flock on POSIX, msvcrt.locking on Windows). However, ensure_latest_detailed(check_only=True) only enters that context if the lock file already exists. If it does not exist, it uses nullcontext().

The race is straightforward: check-only observes that the file is absent; a writer then creates and locks it; check-only continues without either the OS lock or the process-local RLock. I reproduced that interleaving with a deterministic sandbox harness. The race is most relevant on a clean/first-run path or after external deletion of the persistent lock file. It can cause a check-only operation to inspect the database/metadata while an updater is promoting them; it is not a demonstrated write-through by check-only.

**Recommended fix:** always acquire the lock for check-only as well. If creating a persistent lock file is considered an unacceptable side effect, implement a race-free acquisition protocol rather than using exists() as the synchronization decision. Keep the lock file persistent; do not unlink it after unlock.

---

### F-07 — LOW — value-anchor canonicalization is not type-exact and loses float precision

**Evidence:** [SANDBOX-PROVEN] [STATIC-VERIFIED]  
**Locations:** [cdb_anchor_map.py:152-165](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_map.py#L152-L165), [cdb_anchor_map.py:571-608](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_map.py#L571-L608)

_normalize_anchor_scalar converts booleans and integers to decimal strings, converts integral floats to the same representation, formats other floats with .12g, and converts strings with str(value). Consequently, 1, 1.0, True, and "1" all normalize to "1". I also reproduced two distinct floats, 1.23456789012341 and 1.23456789012349, collapsing to the same .12g text.

The value-anchor matcher searches all physical columns (schema.all_cols) and uses this digest to find a candidate value column. This deliberately allows heterogeneous SQLite scalar values, but it means the fingerprint is not a type-preserving identity. A numeric-looking TEXT field can potentially satisfy a numeric anchor, and two nearby floats can collide before SHA-256 is applied. SHA-256 cannot restore information discarded during canonicalization.

**Impact:** a candidate column can be ambiguous or, in an unlucky schema, incorrectly selected. I did not demonstrate a wrong mapping in a real game table; this is a false-match risk in the anchor primitive.

**Recommended fix:** use type-tagged canonical encodings (int, float IEEE-754 bytes or float.hex(), text UTF-8, blob bytes) and declare which source types each anchor accepts. Add tests for bool/int, int/float, number/text, negative zero, large magnitudes, and floats that differ beyond 12 significant digits.

---

### F-08 — LOW — adapter cache contract omits behavior that can change the derived result

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [cdb_master_adapter.py:61-64](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L61-L64), [cdb_master_adapter.py:161-219](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L161-L219), [cdb_master_adapter.py:227-246](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L227-L246), [cdb_master_adapter.py:908-928](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L908-L928)

compute_adapter_contract_sha256 fingerprints the adapter schema version and anchor-spec data. It does not include the single-copy inventory digest or an explicit resolver/normalization algorithm revision. Provenance records application_version, but the reuse predicate checks the adapter schema version and contract SHA rather than requiring an application-version match.

Therefore, a behavior fix to the resolver, type normalization, inventory classifier, or projection logic can still reuse an old derived DB when the input hash and anchor specs remain unchanged unless maintainers remember to bump ADAPTER_SCHEMA_VERSION or force a rebuild. That manual convention is easy to miss precisely when fixing a resolver bug.

**Recommended fix:** include a deliberate resolver_algorithm_revision and all layout-policy inputs in the contract digest. Store them in provenance and compare them during reuse. Keep application_version informational; do not rely on the application release number as the only invalidation trigger.

---

### F-09 — LOW — “optional” and “isolated optional” are materially different policies

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [cdb_anchor_specs.py:35-68](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_specs.py#L35-L68), [cdb_adapter_anchors.py:128-157](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_adapter_anchors.py#L128-L157), [cdb_master_adapter.py:443-487](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L443-L487), [cdb_master_adapter.py:624-635](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L624-L635)

The code has two separate concepts: optional and isolate_optional. The baseline _OPTIONAL_CONTENT_TABLES are marked optional=True, require_twins=True, but _baseline_policy does not set isolate_optional=True. Thus complete absence is tolerated, while a one-sided twin failure or divergent twin for the same optional table remains fatal. The comment “New baseline tables stay strict unless explicitly reviewed” suggests this may be deliberate, but it is not obvious from the optional flag alone.

For isolated optional specs, _apply_adapter_policy also only consumes a whitelist of mapping failure reasons. mapping_review_required and unexpected_copy_count, for example, are not in _LOCAL_MAPPING_FAILURES; those remain fatal even if a future spec combines those conditions with isolate_optional=True.

**G-07 assessment:** I did not find a demonstrated partial projection escaping its SAVEPOINT or contaminating a required table. The local schema-mismatch path rolls back the optional table correctly (see below). The risk is policy leakage/ambiguity: the flag name sounds broader than the actual failure classes it isolates, and some optional baseline specs are intentionally not isolated.

**Recommended fix:** define an explicit optional-failure policy enum or table documenting (a) absence, (b) mapping ambiguity, (c) twin divergence, (d) value-type mismatch, and (e) SQLite/I/O failure. Add tests proving exactly which conditions skip one projection and which abort the entire build. Keep hard SQLite/I/O failures fatal.

---

## 4. SAVEPOINT and rollback review

**No defect confirmed in the normal optional projection mismatch path.**

_copy_resolved_tables_to_derived starts one outer transaction, creates a SAVEPOINT for specs where both optional and isolate_optional are true, catches _ProjectionMismatch, executes ROLLBACK TO optional_projection, and then releases the SAVEPOINT. The next projection is processed after release. A sandbox SQLite test of that exact transaction pattern left the required tables intact and removed the optional table/rows.

Other exception classes (for example, SQLite I/O, disk-full, or IntegrityError) are not swallowed as optional mismatches. They escape and cause the staged destination connection to close without the outer transaction being committed; promotion is later and happens only after validation. That is conservative fail-closed behavior, not an observed partial-final-database leak.

The main weakness is policy breadth, described in F-09, rather than SAVEPOINT mechanics.

---

## 5. Overengineered / impractical areas

These are architectural criticisms, not additional confirmed correctness bugs.

### O-01 — anchor registry and matching logic have a high maintenance surface

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [cdb_anchor_specs.py:11-68](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_specs.py#L11-L68), [cdb_adapter_anchors.py:160-170](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_adapter_anchors.py#L160-L170), and the anchor data modules listed in the scope.

The anchor system is solving a real problem: hashed/obfuscated physical table names and changing table layouts. Structural constraints plus content digests, twin verification, and a strict projection layer are defensible. The maintenance cost comes from the combination of multiple anchor kinds (integer, composite, string-key, value-column), shared base specs, export specs, skill specs, adapter-specific transformations, and wave data builders. A new game patch can require edits across declarations, data rows, policy sets, and contract semantics.

Do not remove the anchor verification wholesale. Simplify the source of truth instead: use one declarative manifest format for logical schema, accepted PK types, anchor samples, twin policy, optionality, and export columns. Keep a small generator/validator that compiles this manifest into the runtime structures. Record where each sample came from and make re-baselining a repeatable tool operation rather than hand-editing long tuples.

### O-02 — registry validation is repeated across trusted internal stages

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [cdb_adapter_anchors.py:983-990](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_adapter_anchors.py#L983-L990), [cdb_master_adapter.py:710-715](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L710-L715), [cdb_anchor_map.py:951-954](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_anchor_map.py#L951-L954), [cdb_master_adapter.py:604-607](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L604-L607)

The spec tuple is validated when the default registry is built, then validated again at the public adapter boundary, again by resolve_cdb_anchor_map, and again by the trusted projection copier. Validation at public boundaries is appropriate, especially for caller-supplied specs. Rewalking the same immutable tuple at every internal handoff adds maintenance noise.

A simpler shape is: validate once when building the registry and once at each public API boundary for custom input; pass a validated internal type/object to internal helpers.

### O-03 — the updater's local thread lock serializes unrelated database paths

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [db_updater.py:298](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/db_updater.py#L298), [db_updater.py:381-395](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/db_updater.py#L381-L395)

The process-local RLock is a single module-global object. The OS lock is already keyed by canonical database path, but the global RLock means two unrelated DatabaseUpdater instances targeting different DB paths still serialize inside one process. A keyed lock registry (with lifecycle management) would preserve same-path exclusion without blocking unrelated databases.

### O-04 — security defenses are spread across multiple pathname-based helpers

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [path_safety.py:66-95](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/path_safety.py#L66-L95), [coneshell_v3.py:474-584](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/coneshell_v3.py#L474-L584), [cdb_full_extract.py:294-327](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_full_extract.py#L294-L327)

The project has several good, overlapping safety primitives: path-component rejection, regular-file checks, size/hash checks, no-follow opens where available, SQLite URI building, and atomic promotion. The problem is not that there are too many checks; it is that a few modules reimplement slightly different subsets and then re-open by path. Centralize the primitive around an explicit “validated immutable snapshot” and “safe output destination” abstraction. That reduces drift and makes the TOCTOU guarantee testable.

### O-05 — validation is layered, but the cost/contract boundaries need profiling

**Evidence:** [STATIC-VERIFIED]  
**Locations:** [coneshell_v3.py:634-699](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/coneshell_v3.py#L634-L699), [cdb_master_adapter.py:864-872](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cdb_master_adapter.py#L864-L872), [db_updater.py:680-748](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/db_updater.py#L680-L748)

The source appropriately validates different artifacts at different trust transitions: decoded SQLite, derived DB, then the updater's consumer-facing schema. Do not simply delete one quick_check. Instead, document which layer owns each invariant and measure whether the same full-table integrity scan is repeated unnecessarily on the normal official-CDB update path. Keep the consumer contract checks even if a lower layer has already validated SQLite file format.

---

## 6. Architecture critique and practical hardening plan

My overall view: **the cryptographic/container reader is the cleanest part of this scope; the risk concentrates in filesystem handoffs, optional-policy semantics, and the “bounded” full extractor.** The anchor machinery is elaborate but mostly justified by the obfuscated game schema. The surrounding orchestration has become more ceremonial than necessary.

### Priority 0 — close concrete read-only and resource gaps

1. Add PRAGMA query_only=ON to MDB; stop exporting a raw cursor unless the caller truly needs it.
2. Replace unbounded duplicate-PK groups with a spillable group sort.
3. Replace all-runs-at-once merge with bounded multi-pass merge; make the byte cap apply before retaining an oversized record.
4. Always acquire the updater lock for check-only runs.
5. Add tests for the 10072000 inventory drift and the optional baseline twin policy.

### Priority 1 — make file identity and snapshot semantics explicit

1. Copy or securely stage source SQLite into a private, non-shared temporary directory after checking its identity/hash. Use that exact snapshot for validation, anchor mapping, copying, discovery, dedup, and export.
2. Avoid separate independent “check pathname, then SQLite opens pathname” handoffs.
3. For output files, promote from private staging using same-directory atomic operations and revalidate the destination directory at the final operation. Where supported, use directory descriptors/relative no-follow operations.
4. Keep lock files persistent and use one keyed in-process lock per canonical DB path.

### Priority 2 — make anchor contracts reproducible

1. Use type-tagged value digest encodings.
2. Include the layout classifier and resolver algorithm revision in the adapter contract hash.
3. Make copy cardinality, optionality, and isolation independent explicit policy fields. Document “optional but twin-required” separately from “optional and isolatable”.
4. Generate or validate anchor data from one declarative manifest. Add an automated manifest-diff report for the next game patch.

### Priority 3 — regression suite

Minimum cases I would require before signing off the next release:

- 10072000 inventory with one extra unrelated v1 table, one missing unrelated v1 table, and a renamed unrelated v1 table.
- Optional baseline table absent, one-sided, ambiguous, divergent, projection-type mismatch, and SQLite I/O failure.
- SAVEPOINT rollback after table creation and after several inserted batches.
- MDB ATTACH writes blocked by query-only mode; direct cursor access either removed or locked.
- TEXT PRIMARY KEY with many NULL rows and composite PKs with repeated NULL components.
- External sort forced to hundreds of runs under a low file-descriptor limit; one encoded row over 16 MiB; truncated run file.
- Check-only and update operations contending on a previously nonexistent lock file.
- Symlink replacement between output validation and open; source pathname replacement between no-follow validation and SQLite open.
- Windows-native drive, extended-drive, UNC, and extended-UNC SQLite URI integration tests.

---

## 7. What looked sound / no bug confirmed

- **V3 cryptographic gates:** signature verification is explicit, RSA-2048 is enforced, AES-GCM authentication failure discards plaintext, and skipping RSA is represented as skipped_by_config/partial rather than a false verified status. Static review only; no real cryptographic fixture was available.
- **LZ4 bounds:** decompressed output length, expansion ratio, output cap, and estimated workspace are checked. No concrete overrun was identified in the inspected decoder.
- **Raw CDB input read:** _validate_input_file uses lstat, O_NOFOLLOW where available, fstat identity checks, bounded reads, and before/after metadata checks. This is materially stronger than the later SQLite pathname handoff.
- **Normal SAVEPOINT mismatch handling:** rollback-to then release removes the partial optional projection. The sandbox transaction test passed.
- **Mutating updater lock:** ordinary update paths use a process-local lock plus an OS-level per-database file lock. The confirmed gap is the check_only lock-file-existence shortcut, not a wholesale absence of cross-process locking.
- **URI encoding:** common drive/UNC/extended prefix transformations and percent encoding for spaces/# appear correct at the string-construction layer. Native Windows behavior remains untested.

---

## 8. Final verdict

**Do not treat S01 as “no issues”.** The most practical blockers are the full-inventory single-copy sentinel, the non-enforced read-only contract in MDB, and the extractor's unbounded memory/file-descriptor paths. These are fixable without replacing the core design.

I would prioritize F-02 through F-05 for code changes and regression tests, then fix F-01/F-09 together so a routine game patch cannot silently change the resolver's copy-mode assumptions. Keep the anchor approach, but make its data and version contract less fragile.

**Audit confidence:** medium for the source-level findings; low for platform-specific Windows behavior and real 10072000/game-patch behavior because no Windows host or real game fixture was available.