# Kyouka Asset Explorer v1.1.6 — Independent Adversarial Audit S06

**Scope:** Search Intelligence, CDN Explorer Tree, Aliases, Glossary, Metadata Asset Links, and Presets  
**Audit date:** 2027-01-01  
**Application repository:** https://github.com/ImaterialC/Kyouka-Asset-Explorer  
**Pinned source:** main @ 81fcce33c4fa2f508e6f746d76a61c97ddfa2016  
**Review destination:** ImaterialC/A/Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s06-search-explorer-presets-gpt.md

---

## Executive assessment

**Overall assessment: functional architecture with one material metadata-search correctness defect, two lower-severity data/presentation defects, and avoidable search complexity.**

I found no confirmed Critical or High-severity security defect in the audited Explorer/Metadata CDB handoff paths. The Explorer's CDB classification and selection partitioning are fail-closed. Metadata queue validation and the exact-target filter builder also reject .cdb and .sig entries. The deliberate exception is a plain All-facet literal search: it may surface raw CDB filenames, while alias/facet/variant/glossary expansions exclude them.

The most important confirmed issue is in numeric metadata search: an exact ID match shares one unordered OR query and one LIMIT with substring matches. A reproducible SQLite case loses the exact row behind earlier text hits. Metadata CDN cross-reference also repeats a full manifest filename scan for each typed DB identifier; the "one pass" wording describes loading/parsing manifests once, not searching their entries once.

The rest is a mixed result:

- Alias handling has useful precision guards: exact two-character aliases are handled as exact keys, short ASCII event fallbacks are restricted, and three-character event fallbacks require word boundaries.
- Candidate/evidence wording is unusually cautious and generally honest. The weakest point is that the metadata CDN projection classifies every entry in an AssetBundle Manifest as asset_bundle, including CdbFile .cdb and .sig records.
- User preset normalization preserves the old Unit CG / consttext filter values, and the POSIX sidecar-lock implementation passed a concurrent read-modify-write test. It does, however, truncate files over 100 entries during a delete, and the synchronous GUI save path can wait on the lock for up to five seconds.
- The 50k-row Explorer excerpt benchmark showed no single-pass filter cliff. The core search implementation is nevertheless large and has repeated resolver/scan work that is harder to maintain than necessary.

**Recommended disposition:** fix exact-ID ranking first; prevent CDB rows from being projected as AssetBundle candidates; make preset overflow handling explicit; and consolidate metadata filename scanning and duplicated resolver work.

## Scope and audit method

The pinned source was inspected directly at commit 81fcce33c4fa2f508e6f746d76a61c97ddfa2016, not inferred from older summaries. Primary files:

- src/cdn_explorer_tree.py
- src/intent_resolver.py
- src/alias_catalog.py
- src/metadata_catalog.py
- src/metadata_asset_links.py
- src/metadata_unity_links.py
- src/glossary.py
- src/preset_capabilities.py
- src/preset_resolver.py
- src/preset_store.py
- config/aliases.json
- config/event_aliases.json

I also inspected adjacent call paths where the scope modules hand off to the GUI or downloader: src/gui.py, src/dataminer.py, src/download_handoff.py, src/files/file_container.py, src/manifests/manifest.py, src/cli.py, and src/ui/explorer_tab.py. These were used only to verify end-to-end boundaries and caller behavior.

### Evidence labels

- **[SANDBOX-PROVEN]** — executed in the Python sandbox using isolated harnesses copied from the relevant pinned-source logic. This proves the exercised algorithmic behavior, not full application integration.
- **[STATIC-VERIFIED]** — directly confirmed in the pinned source and call graph.
- **[UNVERIFIED-RUNTIME]** — requires a full application run, real game manifests/DB, Windows, or a native dependency unavailable in this sandbox.

### Runtime limitations

The sandbox is Python 3.13.5 on Linux; UnityPy is not installed. The audited search, SQLite, preset, and paging paths do not require UnityPy, so the focused probes were still executable. A full repository clone was attempted but outbound DNS resolution for GitHub failed. Consequently, I fetched the pinned source directly through GitHub's repository API and ran isolated source-excerpt harnesses locally; I did not run the complete application test suite, native Tk UI, Windows lock branch, or live Unity bundle inspection. Do not interpret the harness timings as an end-to-end application benchmark.

The pinned tree's tests/ directory contains 16 test modules, but none dedicated to AliasCatalog, IntentResolver, CdnExplorerTree, MetadataCatalog search ranking, Metadata Asset Links, or preset migration/locking. The focused regression coverage gap is material.

---

## 1. Real bugs and correctness risks

### S06-01 — Exact numeric metadata hits can be starved by substring hits

**Severity: Medium**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Location:** src/metadata_catalog.py:1223–1295, _query_table_for_term(); especially lines 1249–1274.

For an ASCII numeric query, _query_table_for_term() appends equality predicates for available identifier columns, then appends CAST(column AS TEXT) LIKE predicates for every searchable non-BLOB column. It combines all predicates into one OR query and appends LIMIT. There is no ORDER BY or separate exact-ID priority.

This does not implement the documented ranking guarantee that exact/literal/ID results are first. SQLite is free to return any qualifying rows before the limit; on an unindexed table, the observed plan is a table scan.

**Sandbox reproduction:** a synthetic SQLite table contained 40 early rows whose descriptions included 123, followed by a row with unit_id=123. With a table limit of 40, the query returned the first 40 substring rows and omitted the exact ID row. EXPLAIN QUERY PLAN reported SCAN unit_skills.

**Impact:** exact unit/skill/story IDs can disappear from a bounded result set while weaker substring matches remain visible. A user may select an unrelated record and assume it is the exact ID result.

**Fix:**

1. Run exact identifier equality probes first, in deterministic identifier-column order.
2. Deduplicate those rows by (table_name, record_key).
3. Use the remaining result budget for text/substring probes.
4. Make the sort/rank explicit rather than relying on SQLite's incidental row order.
5. Add a regression test with more than table_limit substring hits preceding the exact ID row.

The query remains parameterized and safely quotes column/table names; this is a ranking/recall defect, not SQL injection.

### S06-02 — Metadata CDN search returns CDB/signature files as AssetBundle candidates

**Severity: Low**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Location:** src/metadata_asset_links.py:758–824, iter_manifest_asset_matches(); src/download_handoff.py:27–42, validate_queue_match(); src/preset_resolver.py:170–229, build_exact_target_filters().

iter_manifest_asset_matches() classifies an entire object whose class name is Manifest as asset_bundle (lines 777–783), then accepts every item returned by manifest.get_files(needle, literal=True) (line 788). It does not inspect whether an individual item is an AssetBundle or a CdbFile, nor does it exclude .cdb / .sig suffixes before constructing a MetadataAssetMatch.

**Sandbox reproduction:** a synthetic Manifest containing masterdata_master_0003.cdb and masterdata_master_0003.cdb.sig returned both as kind="asset_bundle" candidates.

The downstream safety controls did work:

- validate_queue_match() checks the raw path, asset name, and local path suffix and rejects both CDB and signature files (download_handoff.py:27–42).
- build_exact_target_filters() only accepts .unity3d, .awb, .acb, and .usm; .cdb and .sig are rejected (preset_resolver.py:210–229).
- The GUI's Metadata "Use Download Target" path calls that exact-target builder, while queue and selected-download actions pass through queue validation (gui.py:4690–4720, 4872–4885; dataminer.py:1084–1087).

**Impact:** this is a search-result and type-label leak, not a demonstrated queue/download bypass. A user sees an entry presented as an AssetBundle candidate and then gets a refusal when trying to use or queue it. It also contaminates downstream evidence views that accept the same candidate list.

**Fix:** exclude CdbFile instances and .cdb / .sig suffixes in iter_manifest_asset_matches() before creating a MetadataAssetMatch. If surfacing them is desirable, create an explicit kind="cdb" candidate and a dedicated "Open Master Data panel" action rather than labelling them AssetBundles.

### S06-03 — Preset deletion can permanently discard entries beyond the 100-row cap

**Severity: Low**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Location:** src/preset_store.py:258–272, _normalize_preset_list(); src/preset_store.py:340–359, delete_user_preset().

_normalize_preset_list() processes only raw[:MAX_USER_PRESETS] (100 items). delete_user_preset() normalizes the complete JSON list and writes the normalized result back after deleting one ID.

**Sandbox reproduction:** with 105 valid unique preset records, normalization retained 100. Deleting one of those first 100 caused 99 records to be written. The five valid overflow records (indexes 100–104) were silently lost.

This is not reachable through the normal save API, which enforces the 100-preset cap, but it is reachable with a manually edited, imported, or legacy oversized JSON file. The loss is permanent after the delete write.

**Fix:** detect overflow before mutation and refuse with a clear PresetStoreError, or preserve overflow records in a separate archival list. Do not silently normalize-and-rewrite a file while discarding valid entries. Add a regression case with 101+ valid records.

### S06-04 — Metadata CDN cross-reference repeats full filename scans per typed identifier

**Severity: Low (scales with query-plan breadth)**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Location:** src/dataminer.py:671–767, find_cdn_asset_queries(); src/metadata_asset_links.py:758–824, iter_manifest_asset_matches(); src/metadata_asset_links.py:484–543, Unit Skill query construction.

The function docstring says "in one pass" and manifests are indeed loaded/parsed once (lines 700–714). The actual search nesting is query-first, manifest-second (lines 723–767). For every typed query, every allowed manifest is revisited and iter_manifest_asset_matches() calls manifest.get_files(needle, literal=True). The latter iterates the manifest's filenames again.

The result limit is divided per query (per_query_limit, line 722), but that only caps matches. A query with zero matches still scans every file in every allowed manifest. A Unit Skill plan can create separate queries for the unit ID, prefab IDs, skill IDs, action IDs, and skill icon IDs; build_metadata_search_plan() has no global cap on the resulting typed query count.

**Sandbox reproduction:** the same loop over 50,000 synthetic names and 20 no-hit identifiers performed 1,000,000 substring checks (20 full dataset passes) in about 100.86 ms in the bare-string harness. This excludes Manifest.get_files() object overhead, staging callbacks, and result/provenance construction.

**Impact:** a metadata result with many linked IDs can turn a nominal single metadata cross-reference into repeated O(query_count × manifest_entries) work. This is avoidable even if a particular 50k test still feels fast on a desktop.

**Fix:** either build one per-manifest filename index and query it for all identifiers, or use a multi-pattern search over normalized names. Preserve query provenance on each match, but impose an explicit query/probe budget and report when it truncates. Update the docstring to distinguish "manifests loaded once" from "file names scanned once."

### S06-05 — Preset lock waits synchronously on the Tk thread

**Severity: Low**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** src/preset_store.py:24, :72–130, :301–337; src/gui.py:6213–6318.

The OS-backed sidecar lock is the right fix for cross-process read/modify/write races, and the five-second bounded timeout avoids an indefinite wait. However, _save_current_preset() calls save_user_preset() synchronously at gui.py:6314; the lock can therefore block the GUI event handler for up to DEFAULT_LOCK_TIMEOUT_SECONDS=5.0 when another process owns the lock.

This is not a data-integrity defect. It is a visible UI stall under cross-instance contention.

**Fix:** move preset save/delete operations to the existing background job dispatcher, or make lock acquisition non-blocking with a short retry/visible "preset file busy" state. Keep the cross-process lock and atomic replacement.

### G-07 CDB boundary — no confirmed Explorer/Metadata queue bypass

**Assessment: PASS with one Metadata presentation defect (S06-02).**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Location:** src/cdn_explorer_tree.py:473–522, :876–950, :2441–2478, :2562–2569, :2720–2745; src/download_handoff.py:27–42; src/preset_resolver.py:210–229; src/dataminer.py:1084–1087, :1224–1236.

The pinned code correctly classifies CDB targets:

- ExplorerTarget.create() makes CDB/signature detection monotonic: an explicit False cannot override suffix detection (cdn_explorer_tree.py:480–488).
- filter_tree() excludes CDB rows whenever a non-All facet, variant, alias expansion, or glossary expansion is active (:2562–2568 and :2720–2745).
- The plain All-facet literal path is deliberately allowed to show raw CDB filenames. The earlier 1.0.147 hardening explicitly preserves that narrow discovery behavior.
- build_explorer_handoff_plan() sends CDB-only selections to the dedicated CDB panel and drops CDB rows from mixed standard handoffs (:876–932).
- explorer_target_to_metadata_match() refuses CDB/signature targets (:935–950).
- Metadata queue validation rejects CDB/signature paths, and exact-target filter construction rejects unsupported CDB extensions (download_handoff.py:27–42, preset_resolver.py:210–229).

The sandbox reproduced the intended distinction: a plain All-facet 0003 literal could match a CDB row, while alias-expansion and What-chip filtering excluded it. The Metadata candidate leak is separately tracked as S06-02; both attempted Metadata action paths were rejected in the harness.

**Residual policy ambiguity:** the generic All CDN Targets reset clears every filter, and Dataminer.preview_targets() carries CdbFile entries separately in preview.cdb_files (dataminer.py:1812–1830). The download pipeline also has a distinct kind="cdb" raw transfer branch and CDB reporting (dataminer.py:2978–2983, :3185–3225, :4219–4230). This is not a UnityPy conversion leak: CDB is a distinct type and is not put on the normal bundle-conversion path. Product owners should nevertheless decide whether "CDB isolation" means "never treat as Unity/audio/video" (the code enforces this) or "never raw-download from the generic All CDN route" (the global fallback currently permits a deliberately broad selection).

---

## 2. Query resolution, alias matching, and evidence honesty

### What is working

**[SANDBOX-PROVEN] Short-token precision probes passed.**

- AliasCatalog._resolve_base_unit() treats two-character aliases as exact-key lookups and does not perform folded-Romaji expansion for them (alias_catalog.py:1509–1556). The sandbox exact-key probe resolved the packaged two-character alias an to its explicit canonical mapping; it did not also pick up an unrelated longer alias through substring matching. A non-cataloged ann query did not expand to an.
- IntentResolver._lookup_events() does not substring-search ASCII queries shorter than three characters, and applies whole-token boundaries for three-character ASCII matches (intent_resolver.py:1197–1227). The sandbox probe returned no event for an and matched rin as a word, not as a substring inside unrelated titles.
- Standalone variant and short-token guards return explicit blocked reasons rather than broad expansions (alias_catalog.py:1689–1695, :1873–1893).
- Alias resolution caps expansions and resolved unit IDs (MAX_ALIAS_EXPANSIONS=4, MAX_RESOLVED_UNIT_IDS=12) and exposes candidates/ambiguity rather than silently pretending a collision is unique (alias_catalog.py:47–55, :1754–1797, :1832–1846).

**[STATIC-VERIFIED] Candidate evidence is mostly honest.**

- Event matches are labelled Candidate, including when the source is an Event Registry (intent_resolver.py:1348–1395, :1480–1484).
- Filename-prefix-only event matches are explicitly labelled filename prefix heuristic, not presented as a registry relationship (intent_resolver.py:1379–1385).
- Generic metadata IDs are described as filename candidates, not direct ownership (metadata_asset_links.py:748–755).
- Unity cross-reference levels distinguish exact serialized Japanese text, internal object-ID tokens, and identifier-only filename candidates; their evidence notes repeatedly say that an identifier is not proof of semantic ownership (metadata_unity_links.py:440–493).

That is the correct model for this product: filename/ID coincidence is discovery evidence, not an ownership proof.

### Precision limitations to keep visible

1. Event ASCII fallback for terms of four or more characters remains substring-based once exact aliases fail (intent_resolver.py:1197–1217). This is a deliberate recall tradeoff, but it can return several event candidates for a partial title token. Keep the Candidate label and show the matched title/source beside the result.
2. Japanese event fallback searches substrings for strings of length at least two (intent_resolver.py:1219–1226). This is useful for Japanese titles but may be broad for common two-character fragments. Consider exact alias/ID hits first, then a separate explicitly labelled partial-title section.
3. The generic two-character alias path is intentionally narrow. It avoids broad false positives but can miss a user-expected partial spelling not explicitly present in config/aliases.json. Keep this as a documented recall boundary rather than weakening the exact-match guard.
4. config/event_aliases.json is currently an empty events registry. Event discovery therefore depends on the built-in/DB-backed data that is available in the active environment. An empty user registry is not itself a defect, but users should be shown whether a result came from built-in registry data, the active DB, or a filename heuristic.

---

## 3. CDN Explorer Tree: scale, filtering, and paging

### Verified behavior

**[SANDBOX-PROVEN] The excerpt-level 50k filter/paging probes passed.**

- A 50,000-leaf filter pass over the pre-normalized search tuples took about 10.81 ms in this sandbox run. This is a synthetic single-loop measurement, not a full Tk/model benchmark.
- A 99,999,999 offset with a requested limit of 9,999 was clamped to the last valid 250-row page: offset 49,750, 250 rows, final leaf 49,999.
- The page-size cap is explicit (MAX_ITEM_PAGE_SIZE, cdn_explorer_tree.py:2335–2394).
- Default path ordering reuses the tree's precomputed order; alternate sort/scoped pages use a bounded four-entry LRU and only build ordered IDs when needed (:2228–2333).
- The search index precomputes normalized path/name/manifest/ancestor labels and the CDB leaf set (:1480–1515). This is sensible for the expected 50k scale.

### Performance cautions

1. filter_tree() intentionally scans the leaf search index for each changed query. That is reasonable at 50k based on the isolated probe, but an actual model run still needs to include folder-count aggregation, alias/intent resolution, and Tk rendering.
2. Changing query while a variant chip is active can resolve intent once as a "reset probe" in ExplorerTab.apply_filter() and then resolve it again inside filter_tree() (ui/explorer_tab.py:1611–1642, cdn_explorer_tree.py:2523–2532). Reuse one immutable IntentResolution per query/change where practical.
3. filter_tree() invalidates all scoped page-order cache entries on every filter application (cdn_explorer_tree.py:2452–2455). The cache is small (four entries), so this is not currently severe, but it makes filtered sorting less reusable while the user edits a query.
4. Sort-by-name/size/type/manifest/folder is O(N log N) on a cache miss (cdn_explorer_tree.py:2267–2327). The four-entry LRU is a reasonable memory bound, but frequent filter changes discard scoped order data and can force repeated sorts.
5. The leaf search index retains several per-leaf normalized strings plus a leaf-order dictionary and CDB set (:1480–1515). This is an intentional memory-for-speed trade; track resident memory at 50k/100k on real manifests before expanding the number of retained per-leaf strings.

**Conclusion:** no sandbox evidence of a 50k single-pass Explorer filter cliff. The more concerning scaling multiplier is metadata cross-reference's per-query manifest scan (S06-04), not basic Explorer filtering.

---

## 4. Preset migration, capability rules, and locking

### Unit CG / consttext migration

**[SANDBOX-PROVEN] Legacy filter preservation passed.**  
**[STATIC-VERIFIED]** src/preset_store.py:168–241, _normalize_preset(); :258–272, _normalize_preset_list(); gui.py:6143–6153, _apply_saved_preset(); cli.py:102–111, current Unit CG preset.

The 1.1.5 built-in change replaced the previous Story & Bond CG filter with the narrower Unit CG definition (bg2_assetmanifest plus bg_still_unit_...). The standalone consttext quick preset was removed. Neither change is a reason to rewrite a user-owned recipe:

- The normalizer preserves a saved recipe's manifest_filter, assetbundle_filter, and file_filter values.
- A pre-CDN-path recipe defaults to cdn_path_filter="*"; the source explicitly documents this as preserving historical all-root behavior rather than silently narrowing old recipes (preset_store.py:198–205).
- A stored CDB preset_kind forces target_family="cdb" (:175–180), and the capability resolver uses typed preset metadata, not display labels or regex heuristics (preset_capabilities.py:156–187).
- Applying a saved non-CDB recipe restores its original CDN root and filter values (gui.py:6143–6153).

**No confirmed migration bug** was found for Unit CG or consttext. An old saved Story/Bond CG recipe remains a custom copy of its former filters; it is not silently rewritten to Unit CG. A saved consttext recipe retains its manual filters even though consttext is no longer a built-in quick preset. This is safer than silently changing its meaning.

**Suggestion:** add schema_version and optional source_builtin_id / source_builtin_revision metadata to new saved recipes. When a built-in is retired or materially changed, keep the saved filters and show a non-destructive "based on a retired built-in" notice. Do not silently migrate a user-edited recipe.

### Preset store locking

**[SANDBOX-PROVEN] POSIX cross-process probe passed.** Six processes each executed 40 read-modify-write operations under the source-equivalent lock; the final count was 240/240 and the sibling lock file remained present.

**[STATIC-VERIFIED]** preset_store.py:72–130 uses an in-process RLock plus a persistent OS-backed sibling lock; POSIX uses fcntl.flock, Windows uses msvcrt.locking. save_user_preset() and delete_user_preset() hold that transaction lock across read, duplicate/capacity checks, and atomic replacement (:301–359). The persistent lock-file design is correct: unlinking it would allow processes to lock different inodes.

**[UNVERIFIED-RUNTIME]** The Windows msvcrt.locking branch was not executed in this Linux sandbox. A native Windows multi-instance contention test remains required.

The main weakness is UX, not serialization: the lock may wait five seconds while called synchronously from the GUI (S06-05). Also note the more-than-100-entry truncation defect (S06-03).

---

## 5. Overengineered / impractical areas

### Search surface area

The four largest search files total **376,116 bytes (about 376.1 decimal KB / 367.3 KiB) and 9,319 lines**:

| File | Bytes | Lines |
|---|---:|---:|
| src/cdn_explorer_tree.py | 112,333 | 2,842 |
| src/intent_resolver.py | 84,043 | 2,010 |
| src/alias_catalog.py | 78,889 | 1,924 |
| src/metadata_catalog.py | 100,851 | 2,543 |
| **Total** | **376,116** | **9,319** |

src/glossary.py adds another 11,529 bytes / 336 lines, and the metadata asset/Unity link modules add another 56,497 bytes / 1,392 lines.

This is not a criticism of size by itself. It is a criticism of duplicated policy and multiple overlapping resolvers:

- AliasCatalog has three conceptual layers, variant parsing, exact/folded Romaji maps, Japanese transliteration, collision state, feature aliases, glossary hints, and user override precedence (alias_catalog.py).
- IntentResolver separately parses What triggers, rarity, event/character conflicts, Event Registry hits, DB-derived patterns, and alias-derived Who matches (intent_resolver.py).
- CdnExplorerTree.filter_tree() then dispatches among several modes, applies CDB exclusion, raw literal OR fallback, CDN prefix matches, glossary fallback, and variant filtering (cdn_explorer_tree.py:2516–2745).
- MetadataCatalog.search() contains its own feature-alias path and special Unit Skills / Union Burst handling (metadata_catalog.py:1441–1541, :1600–1675).

The layers have good individual boundaries, but they are hard to reason about as one search system. A bug fix to short names, Event/Character disambiguation, or What chips can require synchronized edits in multiple files.

### Rules that can be simplified

1. **One canonical query plan.** Normalize the query once and produce an immutable SearchPlan containing literal text, typed IDs, resolved entity candidates, selected facet, variants, CDN prefixes, and confidence/evidence. Explorer and Metadata should consume the same plan rather than independently deriving pieces.
2. **Separate matches from suggestions.** Exact filename hits, DB-linked candidates, and broad feature/table suggestions should not all be rendered in one undifferentiated result collection. Use explicit result classes and rank buckets.
3. **Typed capability scopes instead of inferred display behavior.** Keep PresetCapabilityKind, but remove duplicated ad-hoc inference in UI labels, filter descriptions, and fallback heuristics. The same typed scope should drive visible controls, validation, preview, and dispatch.
4. **Budget the work, not just the output.** A 500-result cap does not limit 20 repeated scans that find no matches. Add explicit scan/query budgets and a visible truncation notice.
5. **Do not parse arbitrary regex strings to explain their meaning.** gui.py:283–350 derives filter-scope help text by stripping anchors and splitting |. This is only explanatory, but nested alternations/escaped separators can make the description inaccurate. Generate the explanation from the selected typed filter mode or show a neutral "custom regex" label.
6. **Keep the compatibility path narrow.** filter_tree() still accepts both alias_catalog and intent_resolver, including a duck-typed alias fallback (cdn_explorer_tree.py:2495–2536). Preserve compatibility if an external caller needs it, but make the GUI's production path use one typed resolver interface.

### Fragile regex and chip interactions

- Download filters are regular expressions by default; compile_filter() compiles user text as regex unless literal=True (src/files/file_container.py:82–91). Explorer's global search is a different, literal, case-folded search model. This distinction is powerful but not intuitive to non-technical users.
- Literal Search, Except comma-separated terms, CDN-root chips, What chips, variant chips, query-edge triggers, and regex filters each have different parsing semantics.
- ExplorerTab.apply_filter() changes explicit chip state when the query changes and may probe variant reset logic before the actual filter pass (ui/explorer_tab.py:1572–1642). This is powerful but surprising if the user assumes chips are always independent constraints.
- The visible variant chip pool is capped at ten with additional variants represented indirectly (ui/explorer_tab.py:43–55). This is a reasonable UI bound, but the "active variant not currently visible" state needs a clear status indicator.

Simplify by making the default text search literal everywhere, keeping an explicit Regex toggle for advanced filters, and showing a concise, persistent query explanation such as Who: Kyouka · What: CG/Still · Variant: Summer. Avoid silently clearing chips; give the user an explicit reset action or show precisely which input changed the scope.

---

## 6. Opinions, criticisms, and simplification recommendations

### Search precision

The strongest design decision is the separation between exact DB identifiers and weaker supporting evidence. Keep it. The exact-ID/substring SQL defect should be fixed without weakening the cautious Candidate model.

The Explorer's short-token protections are sensible. Do not "fix" false negatives by reverting to general substring matching for two- or three-character names. Maintain exact aliases and explicitly curated event aliases. When partial matching is used, show the exact matched title/token and label it as a candidate.

### Discoverability for non-technical users

The product exposes useful power but asks users to learn several vocabularies before they can find anything:

- Who × What, UB / Char, CG / Still, Bond Story, Unit / Icon, Spine, Voice, and Event are meaningful to an experienced game-data user, but not self-explanatory.
- Regex filters and literal Explorer search are different concepts that look like the same search experience.
- A broad alias such as "skill" or "guildhouse" can resolve to a DB/table/CDN family, but the result view should say "showing suggestions from Skill tables" rather than imply an exact record hit.
- The Glossary's Search Aliases tab is useful as an inspection tool, but editing a JSON file is still a technical workflow.

A simpler front door would be: one search box, literal matching by default, optional "Search by character / event / asset type" chips, and a small "Why these results?" line that shows exact ID, alias, registry, or filename evidence. Put regex and custom pattern controls under Advanced Filters.

### Recommended refactor order

**P0 — correctness:** separate exact numeric-ID probes from substring probes; add the SQLite regression case.

**P1 — candidate/type correctness:** exclude or separately type CDB/signature entries in Metadata Asset Links; add regression tests for .cdb, .cdb.sig, and .sig.

**P1 — bounded work:** index manifest filenames once per metadata cross-reference request, cap typed-ID query count, and surface truncated search coverage.

**P2 — data preservation:** detect oversized user_presets.json before delete; never rewrite while dropping overflow recipes. Add 101+ entry test.

**P2 — UI responsiveness:** move lock acquisition/save/delete to a background worker or use a short non-blocking lock attempt.

**P3 — simplification:** unify search planning and candidate evidence types; remove duplicated parsing/description heuristics; keep typed capabilities as the single control contract.

---

## 7. Final severity register

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| S06-01 | Medium | Exact numeric metadata IDs can be starved by substring matches before LIMIT | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S06-02 | Low | CDB/signature rows are returned as asset_bundle Metadata candidates, although queue and exact-target actions reject them | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S06-03 | Low | Deleting a preset from a JSON file containing more than 100 valid entries silently drops overflow recipes | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S06-04 | Low | Metadata CDN cross-reference scans manifests once per typed identifier, yielding O(Q × N) filename work | [SANDBOX-PROVEN] [STATIC-VERIFIED] |
| S06-05 | Low | Preset save can block the Tk event thread for the five-second lock timeout | [STATIC-VERIFIED] |
| G-07 | No confirmed bypass in Explorer/Metadata queue handoff | Tree selection partitioning and queue/exact-target guards reject CDB/signature handoffs; Metadata result projection still has the S06-02 presentation leak | [SANDBOX-PROVEN] [STATIC-VERIFIED] |

**Critical:** none confirmed.  
**High:** none confirmed.  
**Medium:** one confirmed correctness defect.  
**Low:** four confirmed defects/risks.

## 8. Regression tests to add

1. MetadataCatalog: exact numeric ID row must appear before substring-only rows even when more than the table cap match text.
2. MetadataAssetLinks: an AssetBundle Manifest containing CdbFile .cdb, .cdb.sig, and .sig entries must not return them as asset_bundle candidates.
3. PresetStore: delete_user_preset() on a 101+ valid-entry file must refuse without mutation or preserve all records except the requested ID.
4. Dataminer.find_cdn_asset_queries: assert a documented upper bound on total filename probes for multi-ID Unit Skill plans; verify that truncation is reported.
5. CdnExplorerTree: retain tests for plain All-facet CDB literal visibility, alias/facet/variant CDB exclusion, CDB-only handoff, and mixed-selection CDB omission.
6. PresetStore Windows: spawn two native Windows processes and verify serialized read-modify-write, timeout behavior, and persistent lock-file semantics.
7. ExplorerTab: test query edits with an active variant chip and assert one intended query plan is reused or that duplicate resolver calls remain within the explicit budget.

---

## Verdict

**Accept with fixes.** The main Explorer architecture is coherent and the CDB handoff protections are stronger than the Metadata result projection suggests. Do not loosen the alias short-token guards or the Candidate evidence language. Fix numeric-ID starvation, stop misclassifying CDB rows in metadata results, preserve oversized preset files on mutation, and eliminate repeated CDN filename scans. After those changes, the remaining work is primarily reducing duplicated resolver policy and improving discoverability rather than redesigning the search model.
