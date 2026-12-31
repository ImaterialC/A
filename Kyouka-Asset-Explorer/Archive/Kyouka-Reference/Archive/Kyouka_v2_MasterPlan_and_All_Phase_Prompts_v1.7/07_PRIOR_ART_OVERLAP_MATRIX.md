# Prior-Art Overlap Matrix — v1.7

This matrix distinguishes source existence from implementation quality. "PORT" means reuse a focused algorithm after tests; it never means copy a whole module without review.

| Capability | Kyouka v1 | PAE fork | NewDataMiner | v2 decision |
|---|---|---|---|---|
| ADV binary codec | Strong existing source | Legacy story deserializer | Not primary | KEEP / PORT pure codec with byte characterization |
| Manifest index parsing | Legacy cdn_bridge uses stale field positions | Reads path, old_hash, new_hash, group, size | Reads parts[2] hash, parts[4] size | HARDEN with Phase 0-proven 2-hash parser |
| Full manifest catalog | Partial / local files | Manifest index and submanifest flow | Cached 49-submanifest sample | PORT discovery concept; discover live index dynamically |
| CDN URL construction | Legacy bridge assumes MD5 URL | Uses new_hash from third field | Uses third field | PORT URL-key rule after live verification |
| Integrity validation | Legacy bridge has MD5 code but stale parser mapping | Downloader skips same-size file; no checksum | Downloader skips same-size file; no checksum | HARDEN: validate verified checksum and size per pool |
| HTTP Range resume | Not canonical | Not present in inspected source | Not present in inspected NewDataMiner main | BUILD robust .part/Range implementation |
| Raw cache identity | Legacy flat input/output | Logical path output; no version-safe checksum cache | Logical path output; size skip | BUILD content-addressed immutable RAW cache |
| MasterDB HEAD update | Limited legacy behavior | Not core focus | HEAD/Content-Disposition and staged validation | PORT protocol discovery, HARDEN swap/WAL/history/lifecycle |
| DB read-only access | Existing db explorer | Basic or external | mode=ro, persistent connection | HARDEN with MasterDB leases and WAL-aware read-only |
| DB → CDN resolution | Glossary and ID helpers | Limited | Candidate cross-reference queries/status labels | PORT candidates; HARDEN exact SQL/path proof and provenance |
| Resolver confidence | Mixed heuristic/path assumptions | Pattern examples | Some substring matches marked Confirmed | BUILD strict VERIFIED/POSSIBLE/UNRESOLVED semantics |
| Unity extraction | Story-focused | UnityPy bundle extraction | Texture/TextAsset plus media examples | PORT proven object handling; HARDEN process isolation/output staging |
| Movie conversion | Not complete | UsmToolkit example | UsmToolkit subprocess example | PORT command shape after probe; harden process/error/output checks |
| Audio conversion | Not complete | vgmstream examples | vgmstream example | PORT command shape after probe; preserve RAW |
| CYSP → Spine | Not part of current core | Experimental cysp2skel.py | Not confirmed as complete builder | PARK in optional Phase 7 |
| Misora handoff | Not formalized | PAE naming strategies | General extracted files | BUILD explicit RAW mirror-path handoff, no hidden auto-import |

## Critical source details

- KAE legacy cdn_bridge.py reads row[1] as the MD5 URL key and row[3] as size, which conflicts with the five-column manifest shape in the existing KAE parser fixture and the PAE/NewDataMiner row unpacking.
- PAE src/manifests/manifest.py passes the third field (new_hash) to AssetBundle and uses that value for CDN URL construction.
- NewDataMiner manifest_manager.py passes parts[2] into ManifestEntry.hash and parts[4] into size. Its model comment incorrectly gives a 32-hex example for a value populated from the 16-hex third field.
- Neither inspected PAE nor NewDataMiner downloader proves the 32-hex field is used as a checksum. Phase 0 must verify actual bytes.
- NewDataMiner's downloader writes directly to its final path and does not implement resume or checksum verification in the inspected main revision.
- NewDataMiner resource_cross_ref.py includes useful SQL search but also substring heuristics. Treat it as discovery evidence, not proof.

## Evidence policy

All file-specific findings must be rechecked if the source commit changes. The Phase 0 report records repo commit SHA, path and relevant function for every adopted algorithm. Live CDN/MasterDB observations record timestamp, pool/version, exact sample and result. No game assets or database files are added to Git.
