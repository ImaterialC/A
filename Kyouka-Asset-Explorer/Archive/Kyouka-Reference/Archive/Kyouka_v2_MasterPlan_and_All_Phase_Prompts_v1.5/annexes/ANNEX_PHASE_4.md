# Annex — Phase 4: Delta and Reports

## CDN delta

- Default baseline is latest acknowledged snapshot; explicit baseline/target pair allowed.
- First snapshot is silently acknowledged by Phase 1B.
- Key is (pool,logical_path). Rename is REMOVED + ADDED; no rename heuristics.
- MODIFIED change_kind: content if md5 differs; url_only if md5 and size match but url_hash differs; size_only if md5 matches but size differs.
- mass_change_warning counts content modifications only. Compare content_count to configured count and percent thresholds. url_only/size_only are separate counts and never affect warning.
- REMOVED is visible but never queueable.
- delta/jobs emits ADDED and MODIFIED:content by default; delegates final JobSpec construction to core/selection.

## DB delta

- Attach previous archive and current active DB as immutable read-only URIs to an in-memory SQLite connection using bound ATTACH file paths and quoted identifiers.
- Hold MasterDB.lease() for current active DB throughout attach/diff. Archived previous DB needs no lease.
- PK tables: anti-joins for ADDED/REMOVED; IS NOT for NULL-safe MODIFIED.
- No-PK tables: full-row EXCEPT for ADDED/REMOVED; do not invent keys.
- Intersect common columns across schema versions; discover added/removed tables.
- Cap returned rows per table (default 10,000) and report exact total_changed_count, returned_rows and truncated.
- Missing archive is explicit no-baseline, not an exception.
- Export CSV UTF-8 BOM, raw JSON and INSERT-only SQL. No translation columns, update patches or reinjection.

## Reports and acknowledgement

- Markdown uses First Seen / Last Content Change; never invent release dates.
- CSV/JSON include CDN and DB summaries as relevant.
- Acknowledge exact target IDs shown in report only. Bare --acknowledge maps to explicit all; omitted flag never acknowledges.
