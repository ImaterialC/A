# Annex — Phase 4: CDN/DB Delta and Reports (v1.6)

## CDN delta

- Default baseline is latest acknowledged snapshot; explicit baseline/target pair allowed.
- First successful snapshot is acknowledged by Phase 1B.
- Key is (pool,logical_path). Rename is REMOVED + ADDED; do not invent rename heuristics.
- MODIFIED kind: content if MD5 differs; url_only if MD5 and size match but url_hash differs; size_only if MD5 matches but size differs.
- mass_change_warning counts content changes only. Compare content_count with configured count and percentage thresholds. url_only/size_only are separate counts.
- REMOVED is visible but never queueable.
- ADDED and MODIFIED:content are queueable by default. Delegate final JobSpec construction to core/selection and AppServices, preserving media opt-in and Convert stop-stage rules.

## MasterDB delta

- Attach previous archive and active current DB as read-only. Use bound ATTACH file paths and quoted/allowlisted identifiers.
- Hold MasterDB.lease() for the entire diff.
- PK tables: anti-joins for ADDED/REMOVED and NULL-safe comparison for MODIFIED.
- Composite PKs are compared across all columns in declared order.
- No-PK tables must preserve duplicate multiplicity. Do not use plain EXCEPT set semantics alone. Compare multiset row counts (or an equivalent deterministic grouped representation) to identify added/removed occurrences. Do not invent row identities.
- Intersect common columns across schema versions; report added/removed tables and columns.
- Per-table cap defaults to 10,000 returned rows. Report exact or clearly labelled total_changed_count, returned_rows and truncated. If exact total is too expensive, distinguish lower-bound/estimated counts rather than presenting an estimate as exact.
- Missing archive is explicit no-baseline, not an exception.

## Reports and acknowledgement

- Markdown uses First Seen / Last Content Change; never invent release dates.
- CSV/JSON contain CDN and DB summaries as relevant.
- Acknowledge exact target IDs shown in a report only. Omitted acknowledgement flag means no acknowledgement.
- Explicit --acknowledge all|cdn|db acknowledges only the set rendered in the current report, not all historical deltas.

## Tests

Three-snapshot accumulation, all CDN states/change kinds, content-only mass warning, REMOVED exclusion, media opt-in behavior, independent CDN/DB update order, NULL transitions, composite PK, no-PK duplicate multiplicity, schema changes, row-cap metadata, missing archive, lease duration, no sidecars, CSV BOM, JSON and INSERT-only export.
