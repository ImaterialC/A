# Annex — Phase 5B-2: Context, Search, Delta and Settings

## Context drawer

Tabs: Context, Glossary Legend, Raw Metadata. Show verified DB records, related CDN assets, First Seen / Last Content Change, local stages, Unity metadata only when available and explicit provenance. Unknown stays UNKNOWN. Many-to-one reverse contexts remain navigable.

## Search scopes

- Catalog: indexed active-snapshot search by path, manifest, glossary codename and ID.
- DB → CDN: FTS search, TABLE_TO_RULES dispatch, resolver lookup and active-manifest Anti-404 check. If index is missing/building, show status and no partial hits. Include DB-only defaults false and controls DB_REFERENCE_ONLY visibility.
- Extracted: FTS over locally downloaded/decoded story, subtitle and text only; label local-only.
All search/index operations run in cancellable service workers.

## Delta View

Separate CDN and DB delta tabs; content-only mass-change warning; selective queueing via delta/jobs + core/selection. Movies/Sound remain opt-in. Acknowledge exact target IDs. Export report and read-only Raw DB data.

## Settings

Preserve nested keys and unknown values. user_labels.json remains optional mutable runtime state and is not edited/bundled by Settings. Absolute configured paths are honored; relative paths resolve against runtime root.
