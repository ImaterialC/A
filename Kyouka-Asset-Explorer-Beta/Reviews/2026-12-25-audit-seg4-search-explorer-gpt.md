# Kyouka Asset Explorer v1.0.142 — Segment 4 Adversarial Audit

**Audit date:** 2026-12-25  
**Audited repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`  
**Audited revision:** `ef2ff663acd3c96d011829aa39386f44b18f6d2c` (`v1.0.142`)  
**Scope:** Search Intelligence, Metadata Catalog, Glossary/Aliases, IntentResolver, Presets, and the headless CDN Explorer model.  
**Result:** **3 verified Medium findings; no Critical or High finding established.**

## Executive summary

The scoped implementation is generally well-bounded and has useful evidence-provenance protections. The focused regression suite passes, including the large synthetic CDN tree, tri-state selection, pagination/cache, metadata query escaping/probe-budget, and preset/alias persistence tests.

Three user-visible defects remain:

1. **G-07 is incomplete in the Explorer literal/glossary fallback:** alias and glossary searches can show `.cdb` / `.cdb.sig` leafs.
2. **Hatsune/Shiori event-collision matches can be presented as resolved without Candidate evidence:** filename-prefix-only matches produce no Candidate banner when the Event Registry has no matching row.
3. **Union Burst aliases are not applied to Unit-skill slot matching:** the configured long-form aliases return zero rows even though the live DB contains 2,044 `union_burst` mappings; the short `ub` form also returns non-UB slots through incidental substring matches.

No SQL injection was reproduced. Dynamic SQL values remain bound parameters, identifiers are quoted from schema metadata, `LIKE` metacharacters are escaped, and alias table probes are capped. The metadata-to-Unity link builder also retains explicit candidate/exact-text/object-token distinctions and does not claim semantic ownership from a numeric token alone.

## Evidence and test basis

### Repository and database inputs

- The uploaded source snapshot identifies itself as **1.0.142** and matches the requested source commit.
- The archive contains `master_cdb_derived.db` (approximately 19.8 MB), **not** a standalone `master.db`. SQLite `PRAGMA quick_check` returned `ok`.
- The derived DB contains the relevant `unit_data`, `unit_skill_data`, `skill_data`, `skill_action`, `story_detail`, `still`, `event_story_detail`, and `seven_story_data` tables.
- It does **not** contain `hatsune_schedule` or `shiori_event_list`. The active `config/event_aliases.json` has an empty `events` object. Therefore the audit could verify real derived-DB story and unit links, but could not validate schedule/teaser relationships requiring those missing tables or an upstream full `master.db`.
- No real active CDN manifest collection was included in the upload. CDN-tree edge cases below use the real resolver/catalog against the derived DB and synthetic `ExplorerTarget` records with valid `.cdb`/`.cdb.sig` path classification.

### Focused regression suite

Ran from the repository root with the repository interpreter:

```text
python -m pytest -q \
  tests/test_cdn_explorer_tree.py \
  tests/test_intent_resolver.py \
  tests/test_alias_catalog.py \
  tests/test_metadata_catalog.py \
  tests/test_metadata_asset_links.py \
  tests/test_metadata_unity_links.py \
  tests/test_preset_resolver.py \
  tests/test_preset_store.py \
  tests/test_preset_capabilities_and_ui.py \
  tests/test_glossary_aliases_panel.py \
  tests/test_glossary_tab.py
```

**Result: 213 passed, 13 skipped, 89 subtests passed** (24.93 seconds).

The existing CDN suite also exercises a 50,000-entry build/filter path with explicit timing budgets, bounded page sizes (maximum 250), a four-entry page-order LRU, and randomized/incremental tri-state selection checks. Those assertions passed in this run.

## Findings

### [MEDIUM] S4-01 — G-07 does not exclude CDB/signature leafs during alias or glossary fallback searches

**Affected code**

- `src/cdn_explorer_tree.py:CdnExplorerTree.filter_tree()` — [lines 2547–2550](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/cdn_explorer_tree.py#L2547-L2550), [lines 2717–2742](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/cdn_explorer_tree.py#L2717-L2742)
- `src/alias_catalog.py:AliasResolution.has_expansion` — [lines 318–324](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/alias_catalog.py#L318-L324)
- `src/cdn_explorer_tree.py:ExplorerTarget.create()` confirms extension-based CDB classification — [lines 480–490](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/cdn_explorer_tree.py#L480-L490)
- Contract: `docs/ledger/DELTA_AND_GUI.md:57` states that CDB/signature entries are excluded whenever a facet, variant, alias, or glossary expansion is active.

**Reproduction**

Use the real `AliasCatalog` and `IntentResolver` loaded against the bundled `master_cdb_derived.db` and packaged `config/aliases.json`. Build a one-target `CdnExplorerTree` with each of these paths, then call `filter_tree()` with the corresponding query:

| Query | Target path | Alias/glossary state | Observed result |
|---|---|---|---|
| `skill` | `a/icon_skill_1036.cdb` | `AliasCatalog.resolve("skill").has_expansion == True` | CDB leaf is visible (1 match) |
| `skill` | `a/icon_skill_1036.cdb.sig` | Same | CDB/signature leaf is visible (1 match) |
| `storydata` | `a/storydata_1001010.cdb` | Glossary code `storydata` matched | CDB leaf is visible (1 match) |
| `storydata` | `a/storydata_1001010.cdb.sig` | Glossary code `storydata` matched | CDB/signature leaf is visible (1 match) |
| `0003` | `a/masterdata_master_0003.cdb` | Plain literal lookup; no alias/glossary expansion | Visible (1 match), consistent with the existing literal-inspection behavior |

Each target was classified as `is_cdb_or_sig=True` by `ExplorerTarget.create()`. The leak is therefore in filtering, not in target classification.

**Root cause**

`exclude_cdb_unconditionally` is computed using only `active_facet != "all"` or a selected variant. The global fallback branch then performs the raw literal substring check (`kw in raw_lower`, etc.) before it considers the `not is_cdb` guards used for ID, CDN-prefix, and glossary-token expansion. It never folds `resolution.has_expansion` or the presence of `glossary_tokens` into the G-07 exclusion decision. Thus an alias/glossary query can match a CDB leaf by the literal portion of the same query.

This is a direct mismatch with the ledger's broader G-07 statement: the existing check covers facet and variant chips, but not alias or glossary expansion.

**Minimal fix**

Compute the G-07 exclusion after alias/glossary resolution is available, and include alias and glossary activation, e.g. `resolution is not None and resolution.has_expansion` plus `bool(glossary_tokens)` in addition to active facets and variant selection. Keep the intended plain-literal escape hatch (for example, `0003` with the All facet) by excluding CDB only when expansion/facet state is active, not for every non-empty search string. Add regression tests for both `.cdb` and `.cdb.sig` under `skill` and `storydata`.

---

### [MEDIUM] S4-02 — Hatsune/Shiori Event filename-prefix hits can be described as resolved without Candidate evidence

**Affected code**

- `src/intent_resolver.py:IntentResolver.resolve_intent()` — hard-coded collision prefixes and conditional Candidate label: [lines 1548–1596](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/intent_resolver.py#L1548-L1596)
- `src/intent_resolver.py:IntentResolver._build_event_patterns()` — evidence notes are created only from Event Registry sources: [lines 1343–1388](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/intent_resolver.py#L1343-L1388)
- `src/cdn_explorer_tree.py:_build_intent_banner()` — Candidate text is rendered only when the label is non-empty: [lines 1040–1043](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/cdn_explorer_tree.py#L1040-L1043)

**Reproduction against the supplied DB/config**

The derived DB lacks `hatsune_schedule` and `shiori_event_list`, and `config/event_aliases.json` contains no configured event entries. For these queries, the resolver returns no matching Event Registry entries:

| Query | `matched_events` | Filename prefixes | `candidate_evidence_label` |
|---|---:|---|---|
| `hatsune event` | empty | `a/event_hatsune`, `a/hatsune` | empty string |
| `shiori event` | empty | `a/event_shiori_teaser_`, `a/shiori` | empty string |

An end-to-end tree probe with these synthetic bundle paths:

- Hatsune: `a/event_hatsuneeffect.unity3d`, `a/hatsune_test.unity3d`
- Shiori: `a/event_shiori_teaser_20001.unity3d`, `a/shiori_test.unity3d`

returned both prefix-matching leafs for each query. The resulting banners said **“Resolved 'hatsune' as Event / Side Story codename”** / **“Resolved 'shiori' as Event / Side Story codename”**, but contained no `[Candidate ...]` marker. This is reproducible because `_build_event_patterns()` leaves `evidence_notes=()` when there are no Event Registry rows, while the collision branch only populates `candidate_evidence_label` from those notes. The filename prefixes themselves are passed through separately and are not represented in evidence notes.

**Why this matters**

These are filename-prefix heuristics, not DB-confirmed event ownership. The banner currently uses definitive “Resolved” wording despite empty registry results and no Candidate label. In addition, `a/hatsune` / `a/shiori` are broad prefix matches; the code does not require an Event Registry ID or a narrower complete filename token for these fallback paths. This is exactly the case where the UI must preserve Candidate provenance rather than imply semantic ownership.

**Minimal fix**

When `collision_codename_prefixes` is non-empty, add an explicit evidence note such as `filename prefix (Candidate; heuristic)` even if no Event Registry entry matched. Adjust the banner language to say the query matched filename candidates (rather than being resolved as a codename) when the Event Registry is empty. Consider tightening fallback prefixes to known complete filename conventions and cover an unrelated `a/hatsune*` / `a/shiori*` leaf in regression tests.

---

### [MEDIUM] S4-03 — Union Burst long-form aliases do not find Union Burst slots; `ub` admits incidental non-UB matches

**Affected code**

- `config/aliases.json:features.union_burst` — declares `ub`, `union burst`, `unionburst`, `cutin`, `cut-in`, and `cut in` as aliases for the **Unit skills** category: [lines 162–168](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/config/aliases.json#L162-L168)
- `src/metadata_catalog.py:MetadataCatalog.search()` Unit-skills branch applies free-text search then only unit-ID/text expansions: [lines 1432–1495](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/metadata_catalog.py#L1432-L1495)
- `src/metadata_catalog.py:MetadataCatalog._search_unit_skills()` only admits mappings when a unit or skill ID was found by raw-field search: [lines 1803–1845](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/metadata_catalog.py#L1803-L1845), [lines 1910–1931](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/metadata_catalog.py#L1910-L1931)
- The slot display labels are synthesized separately: [lines 1981–1985](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/ef2ff663acd3c96d011829aa39386f44b18f6d2c/src/metadata_catalog.py#L1981-L1985)

**Live derived-DB query evidence**

`AliasCatalog.resolve("union burst")` correctly recognizes the configured feature alias and returns `suggested_categories=("Unit skills",)` with the Unit-skill tables. However:

| `MetadataCatalog.search(query, category="Unit skills", limit=500)` | Rows | Result composition |
|---|---:|---|
| `union burst` | 0 | No rows |
| `unionburst` | 0 | No rows |
| `cutin` / `cut-in` | 0 | No rows |
| `ub` | 43 | 34 `union_burst` slots, 9 non-UB slots (`main_skill_1`, `main_skill_3`, `main_skill_5`) |

The same database contains **2,044** non-null positive `unit_skill_data.union_burst` mappings (plus 159 `union_burst_evolution` and 7 `sp_union_burst` mappings). The long-form aliases therefore fail despite both a configured Unit-skills alias and a populated source slot. The abbreviation produces a mixed result set because `_search_unit_skills()` searches raw unit and skill text for `ub`; it does not use the recognized `union_burst` feature to constrain results by slot name.

**Root cause**

The Unit-skills path stores the `AliasResolution`, but only consumes its `resolved_unit_ids` and `expanded_terms`. Feature aliases in `suggested_tables` / `suggested_categories` are not translated into a slot predicate. The actual `union_burst` slot name is available in the mapping rows and is turned into a friendly label later, but it is not part of the query matching stage.

**Minimal fix**

Recognize the `union_burst` feature alias in the Unit-skills search path and filter `unit_skill_data` mappings by the appropriate slots (`union_burst`, `union_burst_evolution`, `sp_union_burst`). Preserve the generic `skill` search behavior separately. Add tests asserting that `union burst`, `unionburst`, and `cut-in` return Union Burst slots only, and that `ub` does not leak unrelated main-skill slots.

---

## Areas checked with no additional verified defect

- **Romaji / aliases:** live derived-DB probes for `kyouka` and `kyoka` resolve to the same Kyouka unit family; `yuuki` is surfaced as an ambiguous Yuki/Yuuki alias rather than silently forced to one canonical spelling. Short-token/variant guards and composite-variant cases pass their tests.
- **Hatsune/Shiori character-vs-event handling:** bare character queries expose the dual-mode disambiguation and Candidate story/still links; explicit `ub` is resolved as the UB/Char facet in Explorer, while `skill` remains a separate metadata feature alias. The event-prefix evidence issue is isolated to the explicit Event branch described in S4-02.
- **Metadata SQL:** `_query_table_for_term()` binds user values as parameters and quotes schema-derived identifiers. `_escape_like_pattern()` escapes `!`, `%`, and `_`; the focused tests exercise literal special-character search including a quote/backslash payload. `MAX_ALIAS_TABLE_PROBES` is 64 and the probe-budget regression passed. No SQL injection was reproduced.
- **Metadata-to-Unity links:** DB-derived filename results remain `identifier_candidate`; exact Japanese text, Unity object identifier, combined evidence levels have distinct labels and explanatory caveats. `_candidate_matches_bundle()` requires matching manifest/path and equal non-empty pool tokens, and checks manifest MD5 when both are available. The code explicitly states that object-token and combined evidence do not prove semantic ownership.
- **Glossary decoding:** the supplied glossary module and glossary UI tests pass. The observed CDB leak is in Explorer filtering, not in the glossary lookup/decode functions.
- **Preset / user alias persistence:** the inspected save/delete paths use persistent sibling lock files, bounded cross-process locks, read-modify-write under lock, and atomic replacement. Corrupt presets/aliases are refused rather than silently overwritten. The focused preset and alias tests passed; no data-corruption reproduction was established.
- **CDN tree scale/state:** the 50k performance assertions, paging bounds, LRU cap, incremental tri-state propagation, and scope-cache invalidation tests passed. No additional cache, pagination, or tri-state defect was reproduced.

## Recommended fix order

1. **S4-01 (G-07):** close the CDB/signature leakage in the global alias/glossary branch. This is a guardrail regression and should be fixed before broad search behavior is extended.
2. **S4-02 (Candidate provenance):** label filename-prefix-only Event matches as Candidate and remove definitive “Resolved” wording when registry evidence is absent.
3. **S4-03 (Union Burst aliases):** make feature aliases affect slot selection, not only category suggestions and free-text search.

## Audit limitations

This audit used the uploaded repository snapshot and its `master_cdb_derived.db`, not a separate upstream `master.db`. The supplied derived DB omits `hatsune_schedule` and `shiori_event_list`, so exact event schedule and Shiori teaser link behavior could not be verified against those tables. No live CDN manifest dump was provided; CDN-specific path findings were reproduced using headless synthetic targets with valid target identity and CDB/signature classification. These limits are called out above rather than treated as evidence of additional defects.
