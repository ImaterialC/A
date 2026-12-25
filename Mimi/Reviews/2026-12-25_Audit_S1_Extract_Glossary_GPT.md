# Leave-it-to-Mimi — Segment 1 Adversarial Audit

**Scope:** Extraction, Glossary v4, Global MasterDB Import, and deterministic materialization  
**Audit date:** 2026-12-25  
**Repository under review:** `ImaterialC/Leave-it-to-Mimi` (uploaded archive snapshot)  
**Requested report destination:** `ImaterialC/A/Mimi/Reviews/2026-12-25_Audit_S1_Extract_Glossary_GPT.md`  
**Auditor runtime:** Linux sandbox, Python 3.13.5, SQLite stdlib  
**Project target:** Python `>=3.12`; stdlib-only runtime dependencies

---

## 1. Executive summary

The supplied derived database and Glossary v4 tree are internally consistent against the checked-in extraction schema. A real extraction completed successfully in an isolated temporary workspace. The focused test selection passed, and targeted adversarial reproductions exposed six concrete integrity defects in paths that are not triggered by the supplied snapshot's ordinary data shape.

The most consequential finding is in Global MasterDB import: rows excluded because of semantic JP drift (and, by the same control flow, Global quality exclusions) remain in the shared-key propagation target list. A valid sibling can therefore cause the importer to write the very translation that the exclusion was intended to block.

The next most important findings concern Glossary v4 integrity. The resolved-unit cache trusts its stored snapshot digest without recomputing it from the payload; staged activation also reuses an existing content-addressed revision directory without verifying that directory before switching `active.json` to it. A third Glossary issue is that the resolver reads SQLite WAL state while the cache identity hashes only the main database file.

Two additional identity/attribution hazards were reproduced: delimiter collisions in composite string primary keys, and cross-revision relation-owner union when `ref_master_conn` is enabled and a skill ID is reused across source/reference revisions.

No defect was reproduced in the basic optional table/field preservation path. Deterministic literal matching is narrowly field-scoped and uses full matches; the tested protected human, worker, v4 deterministic, and APPROVED rows were not overwritten.

### Findings at a glance

| ID | Severity | Status | Area | Finding |
|---|---|---|---|---|
| S1-01 | High | Confirmed by synthetic end-to-end reproduction | Global import | Shared-key propagation bypasses semantic-drift / quality exclusions |
| S1-02 | Medium | Confirmed by direct reproduction; not present in scanned sample | Extraction identity | Composite/string PK serialization is not injective; entry IDs collide |
| S1-03 | Medium | Confirmed by cache-tamper reproduction | Glossary v4 units | Resolved-unit cache payload digest is never verified |
| S1-04 | Medium | Confirmed by staged-directory corruption reproduction | Glossary v4 staging | Existing revision directory is trusted solely because it exists |
| S1-05 | Medium | Confirmed by SQLite WAL reproduction | Glossary v4 units | Resolver reads WAL state while cache identity hashes only the main DB file |
| S1-06 | Medium | Confirmed in opt-in reference-DB mode; live applicability unverified | Relation graph | Skill/action ownership is unioned across revisions by reused numeric IDs |
| S1-07 | Low | Confirmed API/CLI mismatch; not a data-corruption defect | Global import | `force_overwrite_protected` is accepted and passed through but ignored |

**No confirmed defect found** in the tested `preserved_optional_tables` / `preserved_optional_fields` transitions, baseline stale/removed handling, or deterministic materializer protection rules. “No defect found” here is limited to the supplied source, tests, and reproduction cases described below; it is not a proof over every possible database state.

---

## 2. Scope, inputs, and methodology

### Reviewed implementation files

- `config/extraction_schema.json`
- `src/mimi/extract/extractor.py`
- `src/mimi/extract/readonly.py`
- `src/mimi/extract/relations.py`
- `src/mimi/extract/global_masterdb.py`
- `src/mimi/extract/text_utils.py`
- `src/mimi/db/schema.sql`
- `src/mimi/db/store.py`
- `src/mimi/db/readonly_snapshot.py`
- `src/mimi/glossary/catalog.py`
- `src/mimi/glossary/staged.py`
- `src/mimi/glossary/units.py`
- `src/mimi/glossary/contexts.py`
- `src/mimi/glossary/validator.py`
- `src/mimi/workpack/materialize.py`
- `src/mimi/workpack/deterministic_rules.py`

### Supplied inputs inspected

- `master_cdb_derived.db`
- `glossary/` (native Glossary v4 tree)
- extraction schema and application configuration
- repository tests available as source in the archive

The archive did **not** contain the Global MasterDB EN and historical JP-reference database files configured in `local_config.json`. The paths in that file point outside the archive (`D:/Leave-it-to-Mimi/GlobalMasterData/...`). Accordingly, Global import was inspected statically and exercised against synthetic databases; no claim is made about the number or distribution of affected rows in the missing real Global datasets.

The source `masterdata_master_0003.cdb` is not a directly queryable SQLite input in this sandbox. The audit therefore uses the supplied derived SQLite database as the real extraction input. The extraction emitted the expected warning that `cdb_master_provenance.json` was absent and applied the code's documented permissive fallback. This means the derived DB's schema/data consistency was checked, but its Kyouka provenance metadata and skipped-optional-table history could not be independently authenticated.
### Reproduction approach

All reproductions used disposable temporary directories / in-memory SQLite connections. The supplied derived DB and glossary source tree were not modified. No mutation was made to the user's working database or repository. The focused pytest run was:

```bash
PYTHONPATH=src pytest -q \
  tests/test_glossary_v4_core.py \
  tests/test_pr5b_deterministic_materializer.py \
  tests/test_kyouka_v3_provenance_and_pks.py \
  tests/test_runner_pipeline.py \
  tests/test_pr4a_regex_and_templates.py
```

Result: **49 passed, 1 skipped**. The sandbox runtime was Python 3.13.5, whereas the project declares Python `>=3.12`; the audited runtime path is stdlib-compatible, but this was not a literal Python 3.12 run. Some test assets in the archive are bytecode-only rather than source, so this focused result should not be represented as a full repository test-suite pass.

---

## 3. Real-data baseline and integration results

### Schema / database comparison

`config/extraction_schema.json` declares schema version 3 and **345 tables**: 342 text-bearing tables plus 3 relation-only tables. The configured text-field count is **490**.

A real SQLite scan of `master_cdb_derived.db` found:

| Check | Result |
|---|---:|
| SQLite `PRAGMA integrity_check` | `ok` |
| Configured tables missing | 0 |
| Configured fields missing | 0 |
| Configured primary-key declaration mismatches | 0 |
| Rows scanned in configured text-bearing tables | 181,050 |
| `format_record_key()` collisions in scanned data | 0 |

The zero-collision result is important: S1-02 is a demonstrated algorithmic defect, but it was not observed in this supplied database snapshot.

### Glossary v4 parity and validation

- `EXPLICIT_FIELD_CONTEXTS` contains 490 field mappings.
- The configured `(table, field)` set and explicit context set are exactly equal: **490/490 parity**.
- `validate_tree(glossary)` returned 0 errors and 0 warnings.
- Tree SHA-256: `fb229410cb1abf4204fc140ec8a8bd5037cc03d1a5e7269388d736f63238e143`.
- Database SHA-256: `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d`.
- Resolver output: 467 units, 472 comment sources, 10 comment-member groups; zero unknown suffixes, unresolved sources, unresolved dialogue, unresolved targets, or missing guidance.
- Resolved snapshot SHA-256: `493b01388f17d8f0c449cae52bdeafe4b488eae6fec45512d3fc5676a973909b`.

### Full real extraction

The real extraction path was run through `load_active_glossary()`, `WorkspaceStore`, and `extract_derived_db()` using a new temporary workspace DB:

```json
{
  "snapshot_id": 1,
  "tables_processed": 342,
  "total_extracted": 200796,
  "new_entries": 200796,
  "unchanged_entries": 0,
  "changed_entries_marked_stale": 0,
  "removed_entries": 0,
  "unit_count": 467,
  "quarantined_non_jp": 2518,
  "preserved_optional_tables": [],
  "preserved_optional_fields": {},
  "naming_summary": {
    "reserved_from_llm_workpack_total": 1111,
    "requires_manual_review_total": 18,
    "unknown_suffixes_count": 0,
    "unresolved_sources_count": 0,
    "unresolved_dialogue_count": 0,
    "unresolved_targets_count": 0,
    "missing_guidance_count": 0
  }
}
```

The workspace contained 200,796 `entries`, 47,210 `entry_unit_links`, 467 `units`, 0 `translations`, and 1 `snapshots`. This is a successful baseline extraction of the supplied data, not evidence that the edge cases below are safe.

---

## 4. Confirmed / reproduced defects

### S1-01 — Global shared-key propagation bypasses semantic-drift and quality exclusions

**Severity: High**  
**Status: Confirmed by synthetic end-to-end importer reproduction. Real dataset impact is unmeasured because the Global EN/JP databases were not supplied.**

#### Code path

In `src/mimi/extract/global_masterdb.py`:

- Lines **709–720**: every non-explicitly-excluded row is appended to `eligible` before source EN and JP-reference checks finish.
- Lines **735–755**: a row with a Global quality exclusion increments the skip counter and `continue`s, but it remains in `eligible`.
- Lines **757–776**: semantic JP drift increments `skipped_semantic_drift` and `continue`s, but the row also remains in `eligible`.
- Lines **829–833**: when `propagate_shared_keys=True`, the target set is `eligible`, not the subset that passed all exclusions.
- Lines **931–961**: all targets are staged for write after target validation and protection checks.

The code comment at lines **735–736** says the defective Global copy is excluded before shared-key propagation, but the `eligible.append(row)` occurs earlier. The actual target construction therefore contradicts that intent.

#### Reproduction

A synthetic end-to-end fixture was created with two entries in different tables sharing the same JP normalized key:

- Entry A: live JP `プリン`; archive/reference JP `旧語`; Global EN `Pudding`.
- Entry B: live JP `プリン`; archive/reference JP `プリン`; Global EN `Pudding`.
- `skip_semantic_drift=True`.
- `propagate_shared_keys=True`.

The importer correctly classified Entry A as a semantic-drift skip, and Entry B as a PK-matched candidate. However, because A remained in `eligible`, it was included in `targets` and received the translation propagated from B.

Observed result:

```text
skipped_semantic_drift = 1
imported_pk = 1
propagated_siblings = 1

entry A: Pudding, REVIEWED, origin=global_masterdb  # wrongly imported despite drift skip
entry B: Pudding, REVIEWED, origin=global_masterdb  # expected PK import
```

This is not merely a counter-reporting issue: the excluded row receives a persisted translation.

#### Scope of the bypass

The same ordering also affects `check_global_quality_exclusion()` at lines **735–755**. A row rejected for a known defective Global copy (for example a `?` placeholder, American/US-timezone wording, a stripped required popup newline, or the configured extended-ellipsis mismatch) remains in `eligible`. If another sibling in the normalized key group provides a valid `pk_candidate`, shared-key propagation can target the rejected row as well.

The reproduction above used semantic JP drift. The quality-exclusion bypass follows the same demonstrated control flow; it should be covered by a separate regression test.

#### Impact

The importer can write `REVIEWED` `global_masterdb` translations into entries whose source row was deliberately rejected. That defeats the safety semantics of `skip_semantic_drift` and quality exclusions, and can cause old-version or known-defective English to be accepted as current source text.

#### Recommended fix

Maintain three distinct collections:

1. `eligible_candidates`: rows with a valid, extractable Global EN row that pass every quality and JP-drift gate.
2. `propagation_targets`: siblings allowed to inherit after all per-row safety gates are considered.
3. `blocked_targets`: explicit exclusions, quality exclusions, semantic-drift rows, and any other row-level hard veto.

Do not append a row to the propagation target pool before its safety gates complete. At minimum, remove drifted/quality-excluded rows from `eligible`; do not rely only on `pk_candidates` being filtered.

Add regression tests for both `skip_semantic_drift=True` and each quality exclusion with a same-JP sibling that has a valid Global candidate. Assert that the skipped row's translation remains byte-for-byte unchanged and its entry ID is absent from staged writes.

---

### S1-02 — Composite/string PK serialization is not injective; entry IDs can collide

**Severity: Medium**  
**Status: Confirmed by direct reproduction; zero collisions found in the supplied real DB scan.**

#### Code path

`src/mimi/extract/text_utils.py:53–69` builds a record key with `f"{col}={text}"` and joins components using `", "`, without quoting or escaping delimiters. `compute_entry_id()` at lines **44–46** hashes:

```python
f"{source_table}|{record_key}|{field_path}"
```

The workspace schema makes `entry_id` the primary key (`src/mimi/db/schema.sql:31–35`). Extraction creates keys at `src/mimi/extract/extractor.py:267–268` and writes entries with `ON CONFLICT(entry_id) DO UPDATE` at lines **563–595**. Global import uses the same formatter and stores source rows in a Python dict keyed by the resulting record key (`src/mimi/extract/global_masterdb.py:406–445`).

#### Direct reproduction

```python
from mimi.extract.text_utils import format_record_key, compute_entry_id

pk = ["a", "b"]
left = format_record_key(pk, ["x, b=y", "z"])
right = format_record_key(pk, ["x", "y, b=z"])

assert left == right == "a=x, b=y, b=z"
assert compute_entry_id("probe", left, "text") == compute_entry_id("probe", right, "text")
```

The two composite tuples are distinct, but their serialized record keys and `entry_id`s are identical.

#### Impact

If such values occur in the same table, two distinct source rows collapse into one workspace entry. Since the extraction insert is an upsert, the later row can overwrite the earlier row's Japanese text/context. Global import can also overwrite one row in `table_map` (`table_map[rk] = mapped`) before matching, silently losing the earlier source row. This is a data identity collision, not a cryptographic SHA-256 collision.

The supplied schema's current rows did not trigger the issue: 181,050 rows were scanned across configured text-bearing tables with zero collisions. The risk becomes relevant for string/composite PKs, schema evolution, or future datasets.

#### Recommended fix

Use an injective canonical encoding for key components, such as JSON array serialization with explicit type tags and stable UTF-8 settings, or length-prefixed bytes. Preserve the canonical PK column order. Include type tags if SQLite storage classes can vary within a column. Add round-trip and adversarial property tests containing comma-space, equals signs, delimiter-like column names, Unicode, and mixed SQLite types. Before migrating existing workspaces, provide a deterministic key-version migration or retain a `record_key_version` marker so identifiers do not silently change.

---

### S1-03 — Resolved-unit cache payload is accepted without validating `snapshot_sha256`

**Severity: Medium**  
**Status: Confirmed by direct cache-tamper reproduction.**

#### Code path

`src/mimi/glossary/units.py:185–202` deserializes the cached payload and copies `snapshot_sha256` without validating it. The canonical digest helper is present at lines **205–207**. `load_or_build_resolved_snapshot()` at lines **479–499** checks only the cached `glossary_sha256` and `db_sha256`, then immediately returns `ResolvedUnitsSnapshot.from_cache_dict(cached)`.

Thus, the two cache-key fields may be correct while the actual `units`, `comment_sources`, or other payload members have changed.

#### Reproduction

1. Build a fresh resolved snapshot from the supplied database and Glossary v4 tree.
2. Open the resulting `resolved_units_<glossary-prefix>_<db-prefix>.json`.
3. Change `units["100101"]["display"]` from `Hiyori` to `POISONED_CACHE_DISPLAY`.
4. Leave `glossary_sha256`, `db_sha256`, and the original `snapshot_sha256` untouched.
5. Call `load_or_build_resolved_snapshot()` again with the unchanged source files.

Observed:

```text
unit_id:               100101
original display:      Hiyori
loaded display:        POISONED_CACHE_DISPLAY
stored snapshot hash:  493b01388f17d8f0c449cae52bdeafe4b488eae6fec45512d3fc5676a973909b
recomputed hash:       c9bc467ae057b887df32bf3c605be310147b569a493b81186436867b29e4a069
```

The loader accepted the tampered payload and returned the poisoned display.

#### Impact

Resolved-unit display and ownership data are used beyond reporting. `extractor.py:401–434` places the resolved display into `context_json.glossary_v4_name` as a reserved candidate or review condition. `relations.py:304–328` also derives unit file stems from resolved display names. A corrupted cache can therefore change name reservations and file naming while both source input hashes remain unchanged.

This requires a corrupted or modified cache file; it is not a claim that an attacker can modify the source DB through this read-only code path. Cache integrity nevertheless is part of the contract implied by the stored payload digest.

#### Recommended fix

Before returning a cache hit, reconstruct the exact raw cache payload, recompute the canonical snapshot hash, and require it to match `snapshot_sha256`. Also verify that the snapshot's embedded glossary/database hashes equal the expected hashes. On mismatch, discard the cache and rebuild from the source DB; do not silently trust or partially salvage the data. Add a test that mutates each top-level payload collection while keeping the two source hashes unchanged.

---

### S1-04 — Staging reuses an existing revision directory without validating its content

**Severity: Medium**  
**Status: Confirmed by staged-directory corruption reproduction.**

#### Code path

`src/mimi/glossary/staged.py:116–120` validates the newly copied staging tree. However, lines **129–149** branch only on whether `target_rev_dir.is_dir()`:

- If absent, the validated staging tree is installed.
- If already present, the staging directory is deleted without validating the existing revision directory or comparing its computed tree hash with `tree_sha`.

The subsequent active-pointer write at lines **154–166** unconditionally points `active.json` to `target_rev_dir`. The loader later detects corruption at `staged.py:254–259` when it compares the directory hash with the pointer hash.

#### Reproduction

1. Call `stage_and_activate_glossary()` against the supplied valid glossary tree with a fresh temporary cache directory.
2. Modify `active_dir/characters.json` in the generated revision directory to `[]`.
3. Call `stage_and_activate_glossary()` again with the same unchanged source glossary.
4. The function removes the newly validated staging directory because the target revision directory already exists, then points `active.json` at the now-corrupt target.
5. Call `load_active_glossary(..., allow_stage=False)`.

Observed:

```text
second stage returned the same content-addressed revision directory
revision characters.json content: []
load_active_glossary error:
  GlossaryV4Error [active_corrupt]
  Active Glossary v4 revision directory failed integrity check
```

The second staging call appears successful and returns `rule_view_data` from the new temporary staging copy, but `active_dir` points to the damaged immutable revision. The returned object is therefore internally split between validated in-memory data and invalid active files.

#### Impact

A previously corrupted or partially damaged revision directory cannot be repaired by re-staging identical source content. Staging silently activates the corrupt directory again; later active loading fails closed. This is a self-healing failure in the content-addressed cache lifecycle.

#### Recommended fix

When `target_rev_dir` already exists, compute its tree hash and run `require_valid_tree(target_rev_dir)`. If it matches the expected `tree_sha`, reuse it. If not, quarantine/remove the corrupt directory and atomically replace it from the validated staging copy, or fail closed with a specific corruption error without updating `active.json`. Never switch the active pointer to an unverified existing directory. Add a test that corrupts a revision and verifies that a subsequent stage either repairs it or refuses activation while preserving the previous active pointer.

---

### S1-05 — Resolver reads SQLite WAL frames, but cache identity hashes only the main DB file

**Severity: Medium**  
**Status: Confirmed by direct SQLite reproduction. The supplied database had no observed active sidecars.**

#### Code path

`src/mimi/glossary/units.py:39–47` opens the derived DB with URI `mode=ro` and sets `query_only`, but does not use `immutable=1` or reject SQLite sidecars. In WAL mode SQLite can expose committed frames from `-wal` while the main database file remains unchanged.

By contrast, extraction's `src/mimi/extract/readonly.py:53–84, 87–125` explicitly detects sidecars and opens its source as `mode=ro&immutable=1` (or performs the documented constrained snapshot-copy logic). Staged activation hashes only the main DB file at `staged.py:123–127`; the unit cache is keyed by the same main-file hash at `units.py:479–499`.

#### Reproduction

1. Create a SQLite DB and enable `journal_mode=WAL`.
2. Disable automatic WAL checkpointing.
3. Create `unit_data`, commit, and checkpoint/truncate the WAL.
4. Hash the main `.db` file.
5. Insert a unit row and commit to WAL; do not checkpoint it.
6. Hash the main `.db` file again.
7. Read the DB with `mimi.glossary.units._open_readonly_db()`.

Observed:

```text
main_db_hash_unchanged = True
wal_exists = True
rows_visible_to_units_reader = [(100101, 'Test Unit')]
```

The resolver sees data that is not represented by the `db_sha256` cache identity.

#### Impact

Two SQLite states can share the same main-file SHA-256 while presenting different query results due to different WAL contents. This can produce cache aliasing: a cached resolved-unit snapshot may be reused for different effective DB contents, or the stored snapshot may depend on WAL data that the recorded DB identity does not cover. The extraction reader's stricter sidecar contract is not applied to unit resolution.

#### Recommended fix

Use the same validated immutable DB-open contract as extraction. Either reject all live/non-empty sidecars before resolver reads, or create a fully checkpointed immutable snapshot and hash that exact snapshot. If WAL-aware reads are intentionally supported, include WAL state in a well-defined SQLite backup/snapshot identity rather than hashing only the main file. Add a regression test that proves the resolver rejects a changed WAL state when the main file hash stays constant.

---

### S1-06 — Relation graph mixes source and reference revision ownership by numeric skill ID

**Severity: Medium**  
**Status: Confirmed in the optional `ref_master_conn` code path; applicability to the actual configured runtime is unverified.**

#### Code path

`src/mimi/extract/relations.py:343–373` ingests `unit_skill_data` from the live DB and optional `ref_master_conn` into the same `graph.skill_owners[sid]` set. It does not retain a source/revision namespace for a skill ID.

Lines **399–423** then ingest `skill_data` actions from both DBs and resolve owners using that merged `graph.skill_owners[sid]` set. `resolve_entry_owners("skill_action", ...)` at lines **147–152** returns the merged `action_owners` as unit links.

#### Reproduction

Two in-memory SQLite connections were created with two playable units (100101 and 100201):

- Live DB: unit 100101 owns skill 501; skill 501 has action 6001.
- Reference DB: unit 100201 owns the same numeric skill ID 501; skill 501 has action 6002.

The graph was built with `build_relation_graph(live_conn, resolved_units, ref_master_conn=ref_conn)`.

Observed:

```text
playable units:       [100101, 100201]
skill_owners[501]:    [100101, 100201]
action_owners[6001]:  [100101, 100201]
resolve source 6001:  [(100101, 'action_owner'), (100201, 'action_owner')]
```

Action 6001 exists only in the live DB and should resolve to the live owner 100101. It is incorrectly linked to reference-only owner 100201 because the shared skill ID was reused across revisions.

#### Applicability limitation

The checked-in `config/default_config.json` has an empty `ref_master_db_path`. The uploaded `local_config.json` points to a Windows path outside the archive, and the opaque source CDB did not provide an independently queryable reference DB. Therefore the code path is confirmed, but whether the operator's live configuration activates it and whether the specific revisions reuse skill IDs cannot be assessed here.

#### Impact

Entries for skill actions may be attributed to the wrong playable units, causing incorrect per-unit links, speaker/context attribution, or downstream workpack routing. The same union can contaminate ownership even if the source and reference DBs each have internally valid relationships.

#### Recommended fix

Do not merge owner sets across source revisions solely on the numeric skill ID. Keep live and reference ownership maps separate. Apply reference-only slots/actions only where the live DB lacks that slot by an explicit, documented rule, and ensure that a reference action is associated with the reference owner mapping rather than the union. Add a regression test with one reused skill ID assigned to a different unit in the reference DB.

---

### S1-07 — `force_overwrite_protected` is a no-op compatibility parameter

**Severity: Low (API / operator-expectation issue; not a data-protection failure)**  
**Status: Confirmed by source inspection.**

`import_global_masterdb()` declares `force_overwrite_protected: bool = False` at `global_masterdb.py:620`. The CLI parser still exposes `--force-overwrite-protected` at `cli.py:282` and forwards it at lines **999–1015**. However, the importer never reads that argument. It explicitly states at `global_masterdb.py:865–866` that the legacy force flag cannot bypass authoritative ownership, and every staged write passes `allow_overwrite_protected=False` to `store.upsert_translation()` at lines **984–997**.

The actual behavior is conservative and desirable for protected rows: `store.py:250–260` refuses non-human overwrites of APPROVED or human-origin translations unless the strict guard allows it. The concern is that a CLI option named “force” remains accepted but cannot force anything. The parser help calls it a legacy compatibility flag, which partially documents this; the importer signature alone remains misleading.

**Recommendation:** remove the parameter and CLI option in a breaking cleanup, or mark it deprecated and emit an explicit warning when supplied. Do not change the protected-row guard merely to make the flag effective.

---

## 5. Negative findings / paths that passed adversarial checks

### 5.1 Optional-table and optional-field preservation

The basic preservation behavior worked as intended in synthetic extraction reproductions and is also represented by existing tests.

**Code path:** `extractor.py:229–260` tracks missing optional fields; if a non-required table has no active configured fields, it is added to `preserved_optional_tables`. Missing individual fields are added to `preserved_optional_fields`. During delta application, lines **604–619** exclude preserved table/field entries from `REMOVED` transitions. Link refresh at lines **621–644** keeps links for active entries in preserved scopes while deleting/rebuilding other links.

**Reproduction A — one optional field missing:**

1. Create a minimal DB containing `unit_data`, `unit_profile`, and an optional `unit_background` with two configured text fields.
2. Extract once and record the optional-field entry and its `entry_unit_links`.
3. Drop one optional column while keeping the other and extract again.
4. The extractor reports `preserved_optional_fields={'unit_background': ['bg_name']}`; the missing field's prior entry remains `ACTIVE`, its original `last_snapshot_id` is unchanged, and its links remain intact.

**Reproduction B — entire optional table missing:**

1. Continue from the prior fixture and drop the whole optional table.
2. Extract again.
3. The extractor reports `preserved_optional_tables=['unit_background']`; prior optional entries stay `ACTIVE` and their links remain intact.

**Existing test coverage:** `tests/test_kyouka_v3_provenance_and_pks.py:94–120`, `178–193`, and `257–278` cover optional table preservation, optional field preservation, and removal/restoration behavior.

No false `REMOVED` or link deletion was found for these cases. This does not certify every combination of multiple missing fields, provenance sidecar permutations, or relation-owner changes; a full transition matrix is still recommended.

### 5.2 Baseline stale / removed transitions

The ordinary delta logic is coherent in the examined code:

- `extractor.py:549–561` compares current `source_sha256` with prior entries and schedules a translation for `STALE` when source text changed and the prior translation status is neither `UNTRANSLATED` nor already `STALE`.
- `extractor.py:598–601` performs the translation status update.
- `extractor.py:604–619` marks prior ACTIVE entries `REMOVED` only when they are absent from the current scan and not covered by optional preservation.
- A source row present in the current scan is upserted to `ACTIVE` at lines **563–594**.

The full real-data extraction had no preexisting workspace translations or prior entries, so the sample run could not exercise changed-source stale transitions or true removals. The targeted synthetic preservation tests did exercise adjacent delta behavior. No defect was reproduced in the baseline stale/removed predicates; a controlled old→new source-digest test with all translation statuses and optional-provenance states would improve coverage.

### 5.3 Deterministic materializer false matches and protected ownership

No false-positive rule match or overwrite of a protected owner was reproduced in the focused checks.

**Rule narrowing:** `src/mimi/workpack/deterministic_rules.py:276–303` dispatches by exact target field and applies `pattern.fullmatch(jp)`. The shadow effect parser at lines **254–273** also uses `re.fullmatch` for each Japanese sentence and limits list cardinality. Existing tests at `tests/test_pr5b_deterministic_materializer.py:53–64` verify field scoping; lines **66–92** verify unique trusted bases and rejection of ambiguous / seed-only bases.

**Protected owner predicate:** `materialize.py:249–258` protects preserved scopes, APPROVED rows, human-origin rows, current worker-origin rows, and current v4 authoritative deterministic origins. `_apply()` at lines **356–388** skips protected targets and records skipped worker ownership. `store.py:243–260` adds a DB-level guard against non-human overwrites of APPROVED / human-origin translations.

**Parameterized existing test:** `tests/test_pr5b_deterministic_materializer.py` tests human REVIEWED, worker DRAFT, v4 deterministic REVIEWED, v4 shadow deterministic REVIEWED, and reviewer APPROVED owners; all remain unchanged. The focused pytest selection passed all 49 tests with 1 expected skip.

This is a positive result for current protection behavior. It does not prove the absence of every false match in every Japanese source value; no exhaustive scan was performed against all rule patterns and all possible schema inputs.

---

## 6. Unverified hypotheses and missing external data

The following items are deliberately not promoted to confirmed real-data defects:

1. **Global MasterDB real impact.** The configured `redive_en_mask.db` and `redive_jp_mask10025900_CB36.db` files are absent. The shared-key exclusion bypass is reproducible in the importer using synthetic fixtures, but the number of affected rows and specific affected translations in the 20230330/20230220 datasets are unknown.
2. **Reference MasterDB relation drift.** S1-06 is reproduced when `ref_master_conn` is supplied and a reused skill ID has a different owner in the reference revision. The default config uses an empty reference path; the user's local reference file is not included, so its actual activation and ID reuse rate are unknown.
3. **String/composite PK collision frequency.** S1-02 is mathematically demonstrated by distinct tuples producing identical serialization. The supplied real DB scan found zero collisions, so no current data loss is claimed.
4. **Provenance / skipped optional-table history.** The archive lacks `cdb_master_provenance.json`. `readonly.py:179–209` intentionally warns and uses permissive fallback only when that sidecar is absent; if it exists but is corrupt or hash-mismatched, the code fails closed (`readonly.py:198–216`). I cannot authenticate the derived DB's Kyouka provenance or determine whether any absent optional table was deliberately skipped by the upstream extractor.
5. **WAL state in the supplied DB.** The WAL cache-identity defect is proven with a synthetic WAL-mode DB. No non-empty sidecars were observed next to the supplied `master_cdb_derived.db` during this audit.
6. **Full Python 3.12 behavior.** The code was exercised on Python 3.13.5; the package declares `>=3.12`. No Python 3.12-specific regression is asserted.

---

## 7. Recommended remediation order

| Priority | Finding | Minimal corrective action | Regression test required |
|---|---|---|---|
| P0 | S1-01 Global exclusion bypass | Keep row-level exclusions out of propagation targets | Drift + sibling; each quality exclusion + sibling; assert no write |
| P1 | S1-03 cache payload integrity | Recompute and compare `snapshot_sha256` before cache hit | Mutate each cache payload section without changing input hashes |
| P1 | S1-04 staged revision reuse | Hash and validate existing target revision before pointer switch | Corrupt existing revision, restage same source, verify repair or fail-closed |
| P1 | S1-05 SQLite WAL identity | Reuse strict immutable snapshot reader / reject sidecars | WAL commit with unchanged main DB hash must be rejected or snapshot-hashed |
| P1 | S1-02 PK identity encoding | Replace delimiter serializer with injective typed encoding | Adversarial composite string PK collision / round-trip properties |
| P2 | S1-06 cross-revision owner union | Keep live/ref ownership maps and action ownership revision-scoped | Same skill ID assigned to different units in source/ref DBs |
| P3 | S1-07 inert force flag | Remove/deprecate option or clarify no-op behavior | CLI test confirms deprecation warning / option removal |

### Suggested additional test matrix

- Extract twice: unchanged row, changed JP with `UNTRANSLATED`, `DRAFT`, `REVIEWED`, `APPROVED`, `FLAGGED`, and already-`STALE` translations.
- Remove and restore optional table/field while changing owner relations at the same time.
- Missing optional field and missing optional table across different combinations in one snapshot.
- Reused composite string PK values containing `, `, `=`, Unicode, and SQLite text/integer storage differences.
- Relation graph with live/reference DBs having reused IDs, absent slots, extra slots, RF chains, and different action IDs.
- Global JP drift / Global quality skips in a shared key group with `propagate_shared_keys=True` and `False`.
- Global import on entries that already hold human, worker, APPROVED, v4-authoritative, seeded, and other `REVIEWED` values.
- Tampered, truncated, semantically invalid, and stale `active.json` / revision directories.
- Cache payload mutation with unchanged cache filename and source hashes, plus stale WAL frames.

---

## 8. Final assessment

The supplied 345-table / 490-field schema is aligned with the supplied derived DB, and Glossary v4 passes both its validator and exact per-field context coverage checks. A real extraction produced 200,796 entries and 47,210 unit links without stale/removal anomalies. The tested deterministic materializer paths preserve human, worker, APPROVED, and authoritative v4 translations.

However, Segment 1 still has several meaningful integrity defects. The highest priority is the Global importer target-set bug because a documented safety skip can be bypassed by shared-key propagation and persist a `REVIEWED` translation. Cache integrity and staged revision reuse also need correction before treating Glossary v4 snapshots as tamper-evident. The WAL identity and composite-key encoding problems undermine deterministic snapshot identity under specific but realistic storage conditions. The optional reference-DB graph has a separate cross-revision attribution hazard.

The real Global dataset and reference MasterDB dataset were not present, so those paths were validated through code inspection and targeted synthetic SQLite reproductions rather than a production-scale import. This report does not audit later pipeline segments, UI/worker behavior, export synchronization, or .NET integration.
