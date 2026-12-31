# Annex — Phase 2B: FTS5, Resolver and Context (v1.6)

## Inputs and ownership

Read docs/audit/resolver-rule-table.md as a mandatory read-only input. Do not edit it in this phase. The first seven-column rules table is the evidence source. Its SQL examples are never executed.

Resolver must access the bundled evidence with get_resource_path("docs/audit/resolver-rule-table.md") so frozen builds work.

Allowed files include db/fts_index.py, db/resolver.py, context/annotator.py and tests/test_phase2b_*.py. Do not edit StateStore DDL; its schema is fixed by Phase 1B.

## FTS5 lifecycle

- Index sqlite_master entries with type=table and name not beginning sqlite_; exclude views.
- Index non-empty TEXT/CHAR/CLOB/STR columns. Exclude known non-search timestamps/configuration fields.
- Store table_name, column_name, primary-key JSON in PK order and content. No-PK tables use a rowid marker.
- Only content is indexed. Metadata columns in fts_db_text are UNINDEXED as defined by Phase 1B.
- Rebuild clears old content, marks status building and publishes db_sha256 + ready only after a fully successful build.
- Failed or cancelled builds remain non-ready and return status without partial hits.
- Queries >=3 characters use a quoted FTS5 phrase with embedded quotes doubled.
- Queries <3 characters use escaped LIKE against content only, with bounded LIMIT.
- Cancellable operations open their own short-lived read-only connection. Do not call conn.interrupt() on a connection shared with unrelated readers.

## Dynamic resolver evidence

Derive enabled/kind at runtime from source Status and CDN Pattern:
- DISABLED: disabled and no binding.
- VERIFIED + N/A: context_only and no CDN candidate.
- VERIFIED + concrete pattern: eligible only if restricted grammar and explicit Python binding validate.
- Any mismatch, unknown pattern or missing binding disables that rule for the current run with a structured warning.

Never hardcode the source table status summary as the runtime registry. Dynamic parity tests compare all source rows to runtime classifications.

## Pattern grammar

Support only:
- <column> — integer value rendered as decimal
- <column//N> — positive integer divisor; integer division
- <column:07d> — integer zero-padding to a width of seven digits

Reject unsupported format specifiers, non-integer values, NULLs, unknown columns, separators outside the source grammar and output characters outside [a-z0-9_/.]. Require output to end with .unity3d.

Add exact test: story_id=11 resolves to a/storydata_0000011.unity3d. Do not change resolver source evidence during implementation to make the test pass.

## Dispatch and binding contract

Use a single compact binding registry table with columns:
Rule ID | Source tables | PK column/index | parameterized lookup shape | bulk scan shape | label candidates | output patterns

Dispatch:
- unit_data → UNIT-01 and UNIT-02 (PK unit_id)
- unit_profile → UNIT-01 (PK unit_id)
- story_detail → STORY-01 only (PK story_id)
- event_story_detail → STORY-02 (PK story_id)
- tower_story_detail → STORY-03 (PK story_id)
- shiori_event_list → EVENT-02 (PK event_id)
- still → VISUAL-01 (PK still_id)
- item_data → ITEM-01 item binding (PK item_id)
- equipment_data → ITEM-01 equipment binding (PK equipment_id)
- DATE-01 source tables → context-only enrichment, never CDN candidate

UNIT-02 still builds its unit-to-story reverse relationship from unit_data scan. Never pass story_detail.story_id into a parameter named unit_id.

ITEM-01 is two distinct bindings from two source tables. Instantiate only the pattern whose placeholders are present in that binding. Startup validation must prove every source pattern in an enabled VERIFIED rule is owned by at least one valid binding. VISUAL-01 is one binding with two outputs; do not confuse this with ITEM-01 multi-table binding.

For labels, inspect PRAGMA table_info. Add only allowlisted text columns that actually exist to the SELECT shape, using quote_ident. The fixed minimum query columns are not required to include every optional label column. If no allowed label exists, show Rule ID + entity ID.

All SQL templates are fixed by rule ID and table allowlists. All values use ? parameters. Never compose SQL from FTS row values, path names or search text.

## Reverse index and Anti-404

Each binding has:
- lookup_sql for one entity hit.
- scan_sql for one full-set reverse-index build.

Execute each scan once per binding using fetchmany batches; do not run N+1 queries. Keep many-to-one matches. Build off-thread and key by (pool,logical_path). A candidate must exist in the active CDN snapshot before it is emitted. Rebuild when MasterDB SHA or CDN snapshot changes.

## Tests

Dynamic parity, evidence source loaded in frozen/resource mode, story zero-padding, each FTS dispatch, story_detail never calls UNIT-02, ITEM binding isolation, VISUAL multi-output, label candidate selection/fallback, parameterized SQL, malformed PK JSON, Japanese trigram, FTS cancellation on dedicated connection, build failure/cancel, many-to-one reverse index and active-snapshot Anti-404.
