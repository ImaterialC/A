# Annex — Phase 2B: FTS5, Resolver and Context

## FTS5 index

- Index only sqlite_master entries with type=table and name not beginning sqlite_; exclude views.
- Index non-empty TEXT/CHAR/CLOB/STR columns. Exclude start_time, end_time, shop_start and shop_end.
- Quote table/column identifiers with quote_ident. Store table_name, column_name, primary-key JSON array in PK order and content. No-PK rows use a rowid marker.
- Rebuild clears fts_db_text and sets db_status=building/db_sha256 empty. Populate bounded chunks. Publish db_sha256 then ready only after full completion. Non-ready state returns status without hits.
- Query >=3 chars as a quoted FTS5 phrase with embedded quotes doubled. Query <3 chars with escaped LIKE against fts_db_text.content only, LIMIT 500, worker thread and conn.interrupt cancellation.

## Resolver source and bindings

- Parse only the first seven-column table in docs/audit/resolver-rule-table.md. The Exact Join SQL column is evidence only.
- Derive enabled/kind dynamically from Status and CDN Pattern. DISABLED has no binding. VERIFIED + N/A is context_only. VERIFIED + concrete pattern is eligible only if pattern and Python binding validate; otherwise disable for this run with a structured warning.
- Current KAE source table: UNIT-01, UNIT-02, STORY-01/02/03, EVENT-02, VISUAL-01 and ITEM-01 VERIFIED; STORY-04, EVENT-01, SKILL-01 and DIALOGUE-01 DISABLED; DATE-01 context_only. This list is evidence context, not runtime hardcoding.
- Pattern grammar: strip backticks; split alternatives by semicolon and literal separator " and "; support only <column> and <column//N> with positive integer N. Substitute integer DB values only. Result must contain only [a-z0-9_/.] and end .unity3d. NULL/non-integer values emit no candidate.

## FTS hit dispatch

fts_db_text.pk_value is JSON array in PK order. Parse safely; malformed/non-array is ignored with diagnostic. TABLE_TO_RULES maps source table to explicit (rule_id, pk_index, source_pk_column) entries. It must cover source tables such as unit_data, unit_profile, story_detail, event_story_detail, tower_story_detail, shiori_event_list, still, item_data and equipment_data where the active rule table permits. DATE-01 tables use static context-only enrichment and emit no CDN candidate.

Each rule binding has:
- lookup_sql: one-hit query, every runtime value bound through ?.
- scan_sql: full-set cursor query for reverse-index construction, with no per-ID query loop.
- source-table/PK index mapping, output columns and path-builder reference.

Use explicit query shapes:
- UNIT-01 lookup: unit_data LEFT JOIN unit_profile on unit_id, WHERE unit_data.unit_id=?; path uses unit_id//100.
- UNIT-02 lookup: unit_data JOIN story_detail on story_group_id=(unit_id/100), WHERE unit_id=?; emits storydata_<story_id>.
- STORY-01/02/03: story_id lookup against story_detail, event_story_detail and tower_story_detail respectively.
- EVENT-02: shiori_event_list WHERE event_id=?.
- VISUAL-01: still WHERE still_id=?; emits both storydata_still and storydata_spine_still paths.
- ITEM-01: two separate lookups, item_data.item_id and equipment_data.equipment_id.
- DATE-01: fixed allowlist of tables, date columns and PK columns; context only.

Use query results and explicitly allowed label candidates (e.g. unit_name, title, sub_title, item_name, equipment_name) after PRAGMA table_info validation. If no approved label exists, fallback to Rule ID + entity ID. Do not guess arbitrary columns.

Bulk reverse index

scan_sql is executed once per binding with fetchmany batches, not once per row. build_reverse_index() returns dict[(pool,logical_path), list[ResolvedContext]], retains many-to-one matches, verifies each path against active CDN snapshot, builds off-thread and rebuilds on DB/snapshot change.

## Tests

Rebuild twice no duplicates; failed/cancelled state not searchable; Japanese trigram; short-query escaping/limit/cancel; dynamic table parity; lookup dispatch from each FTS source table; malformed PK JSON; lookup SQL parameterized; bulk scan call count not N+1; optional labels/fallback; many-to-one contexts; disabled rules emit no candidate; DATE-01 emits no CDN candidate.


## Explicit parameterized query shapes

Use aliases and parameterized values; do not execute Markdown sample SQL. Query shapes (column availability must be validated against the current source DB):

```sql
-- UNIT-01 lookup_sql; scan_sql omits WHERE
SELECT u.unit_id,u.prefab_id,u.prefab_id_battle,p.unit_name,p.voice_id
FROM unit_data AS u LEFT JOIN unit_profile AS p ON p.unit_id=u.unit_id
WHERE u.unit_id=?;

-- UNIT-02 lookup_sql; scan_sql omits WHERE
SELECT u.unit_id,s.story_id,s.story_group_id
FROM unit_data AS u JOIN story_detail AS s ON s.story_group_id=(u.unit_id / 100)
WHERE u.unit_id=?;

-- STORY-01 / STORY-02 / STORY-03; source table is explicitly allowlisted per rule
SELECT story_id,story_group_id FROM story_detail WHERE story_id=?;
SELECT story_id,story_group_id FROM event_story_detail WHERE story_id=?;
SELECT story_id,story_group_id FROM tower_story_detail WHERE story_id=?;

-- EVENT-02
SELECT event_id,start_time,end_time FROM shiori_event_list WHERE event_id=?;

-- VISUAL-01
SELECT still_id,story_id,story_group_id FROM still WHERE still_id=?;

-- ITEM-01 (two separate bindings)
SELECT item_id FROM item_data WHERE item_id=?;
SELECT equipment_id FROM equipment_data WHERE equipment_id=?;
```

Each scan_sql is the corresponding full-set query without WHERE and is iterated with fetchmany. Each source table has an explicit TABLE_TO_RULES entry that identifies the PK position within fts_db_text.pk_value. No runtime SQL is generated from table/column values found in the FTS row.

Expected dispatch map coverage:
- unit_data → UNIT-01 and UNIT-02 (PK unit_id)
- unit_profile → UNIT-01 (PK unit_id)
- story_detail → STORY-01 and UNIT-02 (PK story_id for STORY-01; unit_id relation comes from unit_data scan)
- event_story_detail → STORY-02 (PK story_id)
- tower_story_detail → STORY-03 (PK story_id)
- shiori_event_list → EVENT-02 (PK event_id)
- still → VISUAL-01 (PK still_id)
- item_data → ITEM-01 item binding (PK item_id)
- equipment_data → ITEM-01 equipment binding (PK equipment_id)
- DATE-01 tables → context-only allowlist, never CDN candidate

For label display, inspect table_info and select only from an explicit candidate allowlist. If no approved text field exists, display Rule ID + entity ID. FTS PK JSON malformed or wrong-length yields a diagnostic and no lookup.


## Bulk scan query forms

Every lookup_sql has a matching scan_sql, with the same selected output columns and no WHERE predicate:
- UNIT-01 scan: `SELECT u.unit_id,u.prefab_id,u.prefab_id_battle,p.unit_name,p.voice_id FROM unit_data AS u LEFT JOIN unit_profile AS p ON p.unit_id=u.unit_id`.
- UNIT-02 scan: `SELECT u.unit_id,s.story_id,s.story_group_id FROM unit_data AS u JOIN story_detail AS s ON s.story_group_id=(u.unit_id / 100)`.
- STORY-01 scan: `SELECT story_id,story_group_id FROM story_detail`.
- STORY-02 scan: `SELECT story_id,story_group_id FROM event_story_detail`.
- STORY-03 scan: `SELECT story_id,story_group_id FROM tower_story_detail`.
- EVENT-02 scan: `SELECT event_id,start_time,end_time FROM shiori_event_list`.
- VISUAL-01 scan: `SELECT still_id,story_id,story_group_id FROM still`.
- ITEM-01 scans: `SELECT item_id FROM item_data` and `SELECT equipment_id FROM equipment_data`.
These are static statements selected by rule ID, never assembled from user input. Runtime lookup values use ?; table/column identifiers in other dynamic introspection are quoted and allowlisted. Stream results with fetchmany; do not build a full list of DB rows in memory.
