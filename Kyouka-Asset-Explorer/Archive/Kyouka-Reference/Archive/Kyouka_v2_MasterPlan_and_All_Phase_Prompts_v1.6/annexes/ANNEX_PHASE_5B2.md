# Annex — Phase 5B-2: Context, Search, Delta, Settings and Export UI (v1.6)

## Context Drawer

Tabs: Context, Glossary Legend and Raw Metadata.

Show verified DB records, related CDN assets, First Seen / Last Content Change, local stages, Unity metadata only when available and explicit provenance. Unknown stays UNKNOWN. Many-to-one reverse contexts remain navigable. Never infer a story category or release date from numeric ID alone unless the decoder explicitly marks the result heuristic.

## Search priorities and behavior

P0:
- Catalog: active-snapshot path, manifest, ID, tree-group and glossary-aware navigation.
- DB → CDN: FTS hit, TABLE_TO_RULES dispatch, evidence-based resolver lookup and active-snapshot Anti-404 check. If DB index is missing/building, show its state and no partial hits. DB-only references default false and can be toggled.

P1:
- Extracted: FTS over locally downloaded and decoded story/subtitle/text only. Clearly label Local only. Never claim remote bundle contents are searchable before download/extraction/indexing.

All searches run in cancellable workers and use AppServices facade. Cancellable FTS uses the dedicated read-only connection defined in Phase 2B.

## Delta View

Separate CDN and DB delta tabs with independent baselines. Show content-only mass-change warning. Selective queueing delegates to delta/jobs and core/selection; obey Convert stage and Movie/Sound opt-in. Acknowledge exact currently rendered target IDs only.

## Settings

- Preserve nested keys and unknown values.
- Keep user_labels.json optional mutable runtime state; never bundle or overwrite it from Settings.
- Absolute paths honored; relative paths resolve under runtime root.
- Tool path settings for vgmstream, UsmToolkit and ffmpeg expose Verify action and status. Saving a new path does not silently run a converter.
- Allow UI page-size, download/worker and pipeline defaults only where settings schema exposes them.

## Export

Wire Export Raw DB to AppServices read-only export. Support CSV UTF-8 BOM, raw JSON and INSERT-only SQL. No arbitrary SQL/query DSL and no translation columns.

## Tests

Many-to-one context, provenance, UNKNOWN fallback, FTS missing/building/ready, Catalog and DB→CDN P0, local-only Extracted P1, DB-only toggle, Convert/opt-in preservation, separate CDN/DB Delta, exact acknowledgement, settings round-trip with unknown keys, tool paths and verification states, export UI and offscreen close.
