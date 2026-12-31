# Annex — Phase 2B: FTS5, Strict Resolver and Context (v1.7)

## Inputs and ownership

Read docs/audit/resolver-rule-table.md as a mandatory read-only source. Read the accepted Phase 0 resolver evidence report. Use get_resource_path("docs/audit/resolver-rule-table.md") so frozen builds can load it.

Do not modify the evidence source table or StateStore DDL in this phase.

## FTS5 lifecycle

- Index sqlite_master entries with type=table and name not beginning sqlite_; exclude views.
- Index non-empty TEXT/CHAR/CLOB/STR columns only.
- Store table_name, column_name, primary-key JSON in PK order and content; no-PK tables use rowid marker.
- Only content is trigram indexed; metadata fields remain UNINDEXED.
- Rebuild marks status building and publishes ready/db_sha256 only after the full build succeeds.
- Failed/cancelled builds remain non-ready and return status without partial hits.
- Queries >=3 characters use quoted FTS phrases with doubled embedded quotes.
- Queries <3 characters use escaped LIKE against content only, bounded LIMIT and a dedicated short-lived read-only connection.
- Cancellable search never interrupts a connection shared with unrelated readers.

## Resolver evidence contract

Every rule is validated against the accepted Phase 0 table:
- source table and required columns exist in the active MasterDB;
- exact parameterized SQL returns the sample entity relationship;
- path template renders correctly from those real values;
- rendered path exists in the active manifest snapshot;
- sample evidence records repo/MasterDB/manifest provenance.

Status:
- VERIFIED: all checks pass; eligible to return a CDN candidate.
- POSSIBLE: heuristic only; display-only and never queueable.
- UNRESOLVED: DB entity exists, no valid current candidate.
- DISABLED: schema/evidence disproves the rule or a required column is missing.
- CONTEXT_ONLY: DB context is useful but no CDN path is claimed.

Substring search alone can never produce VERIFIED. NewDataMiner resource_cross_ref is candidate-discovery prior art, not the runtime truth source.

## Path grammar

Use only the exact grammar proven in Phase 0. Supported placeholders are:
- <column> decimal integer;
- <column//N> positive integer division;
- <column:07d> zero-padding only if the live path evidence proves that exact width/format.

Do not hardcode a story path template from old README examples. If live evidence shows storydata_<id>.unity3d, implement that. If it shows another form, implement that exact form. If contradictory forms are observed, represent them as separate evidence-backed rules and test both.

Validate columns through PRAGMA/table schema. Reject NULL/non-integer values, unknown placeholders, unsupported format specifiers and output outside [a-z0-9_/.]. Require the expected .unity3d extension for bundle rules.

## Dispatch and exact SQL

Use explicit TABLE_TO_RULES mapping with PK column/index from Phase 0:
- unit_data / unit_profile -> only validated UNIT rules;
- story_detail -> STORY rule only;
- event_story_detail / tower_story_detail -> corresponding validated Story rules;
- shiori_event_list -> validated event rule;
- still -> validated visual rule;
- item_data / equipment_data -> separate ITEM bindings;
- DATE/context tables -> context-only allowlist.

Never pass story_id into a parameter named unit_id. UNIT-to-story relationships are built from the correct unit_data scan or exact verified join, not by misusing a story_detail FTS PK.

ITEM-01 has distinct bindings for item_data and equipment_data. Instantiate only patterns whose placeholders exist for that binding. VISUAL-01 may produce multiple outputs from one binding; do not conflate these patterns.

For optional labels, inspect PRAGMA table_info and add only allowlisted text columns that exist. Quote identifiers through quote_ident. All values use ? parameters. Never build SQL from FTS row contents, search input or paths.

## Reverse index and manifest validation

Each binding has one-hit lookup_sql and a corresponding full-set scan_sql. Execute scans once per binding with fetchmany; avoid N+1 loops. Keep many-to-one matches. Every candidate must exist in active CDN catalog to be queueable. If absent, show DB Reference Only with POSSIBLE/UNRESOLVED context and no queue action.

Build reverse index off-thread and rebuild when MasterDB SHA or CDN snapshot changes.

## Tests

Evidence table dynamic parity, frozen resource loading, every verified exact path template, story padding from real evidence, exact FTS dispatch, story_detail never routed to UNIT lookup using story_id, ITEM binding isolation, VISUAL multi-output, PRAGMA label allowlist, malformed PK JSON, parameterized SQL, Japanese trigram, dedicated cancellation connection, many-to-one reverse index and active-manifest Anti-404. Heuristic results must fail queueability tests.
