# Annex — Phase 5B-2: Context, Search, Delta and Settings (v1.7)

## Context Drawer and provenance

Tabs: Context, Glossary Legend and Raw Metadata.

Every label/relationship must expose one provenance source: DATABASE, GLOSSARY, CDN_MANIFEST, UNITY_METADATA, USER_OVERRIDE or UNKNOWN. Do not invent story categories, release dates or object types. First Observed is the default time wording unless a verified DB schedule field supports more.

## Search priorities

P0:
- Catalog: active snapshot path, manifest, ID, group and glossary-aware navigation.
- DB → CDN: FTS result, exact evidence-backed resolver lookup and active-catalog validation. VERIFIED results may be queued; POSSIBLE/DB-only results are display-only by default. DB-only visibility defaults off.

P1:
- Extracted: local downloaded and decoded story/subtitle/text only.
- Build Local Story/Subtitle Text Index: explicit preset only after Phase 0 size measurement and owner approval. Show download bytes, file count and disk preflight. Never search content inside undownloaded bundles.

All search operations use AppServices and cancellable workers. Non-ready FTS returns status and no partial hits.

## Tree behavior

Catalog Tree is derived from live manifest identity and path rules. DB Smart Views remain separate. A lagging/missing MasterDB cannot break or re-parent Catalog Tree. Unknown manifest groups remain visible.

## Delta View

Separate CDN and DB baselines. Mass-change warning counts content modifications only. Selective queueing obeys VERIFIED resolver, Convert and media-opt-in constraints. Acknowledge exact rendered target IDs only.

## Settings and Export

Preserve unknown nested settings. Support tool paths and explicit Verify action for vgmstream, UsmToolkit and ffmpeg. Raw DB export is read-only CSV UTF-8 BOM, JSON or INSERT-only SQL; no translation columns and no arbitrary SQL.

## Tests

Provenance tags, UNKNOWN fallback, separate Tree/Smart Views, resolver confidence queueability, FTS status, P0/P1 search boundaries, Text Index approval gate, Convert/media opt-in, Delta acknowledgement, settings round-trip, tool status and safe export.
