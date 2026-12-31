# Explorer UX Overhaul — Stage 1 Implementation Plan (`v1.0.113`)

- **Target repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)
- **Verified baseline:** `origin/main` @ `8caaf9b7048661a4add0dcc241d6c02402c3cf4f` (`v1.0.112` + `Done1.gif` update)
- **Target version:** `1.0.113` (recalculate against live `main` before PR promotion per `AGENTS.md`)
- **Reference census:** `ImaterialC/Kyouka-Reference` `EXPLORER_UX_CENSUS_2026-12-09.md` (`d340e9769d85172a55c1b66f43609e64cbf70630`)
- **Content boundary:** Strictly English; zero raw Japanese dialogue or text extracts.
- **Execution guardrails:** Preserve raw CDN bytes, zero implicit blanket downloads, strict `G-07` `.cdb`/`.sig` isolation, zero `tkinter`/`UnityPy`/`PIL` imports in headless models, zero `src.gui` imports in `src/ui/*`, honest **Candidate** labeling for all DB-derived CDN relationships.

---

## Overview of Deliverables

| Workstream | Primary Files | Core Outcome |
|---|---|---|
| 1. Temporary CI Hygiene | `assets/Done1.gif` | Restore `240x130` (`429,614` bytes) from `assets/Done2.gif` with exact git-tracked casing `assets/Done1.gif` so Windows + Ubuntu CI stay green across UX Stages 1–3. |
| 2. Census-Verified Tree Classification | `src/cdn_explorer_tree.py` | Move `storydata_still_` / `storydata_spine_still_` before `storydata`; add top-level `Event Assets (event_)` with deterministic auto-subgroups; split `Movie (m/)` into 8 census-verified groups. |
| 3. Headless `IntentResolver` & AND Search | `src/intent_resolver.py`, `src/alias_catalog.py`, `config/aliases.json`, `config/event_aliases.json`, `src/cdn_explorer_tree.py` | Pure headless Who x What resolver shared by Explorer, Metadata, and Glossary; separate `ub` from `skill`; resolve `hatsune`/`shiori` collisions; enumerate all `unit_data` variants without inflating `resolved_unit_ids`; DB-backed Candidate Bond Story/CG & Event Registry lookups; AND-intersected `filter_tree()`. |
| 4. Explorer Chip Toolbar & `G-06` Banner | `src/ui/explorer_tab.py`, `src/ui/__init__.py` | Wrap-aware 8-chip **What** toolbar + dynamic multi-variant **Variant** chip row with bidirectional query sync; upgraded out-of-tree `G-06` banner with identity, Candidate/evidence status, and `Alias Inspector` / `Edit Aliases...` links; 50k O(1) & `980x680` / 150% DPI safety. |
| 5. Glossary `Search Aliases` Sub-Tab | `src/ui/glossary_aliases_panel.py`, `src/ui/__init__.py`, `src/gui.py` | Add `Search Aliases` sub-tab inside `Glossary` separating Official Codenames, Built-in Aliases & Intent Vocabulary, User Aliases, and Event Registry / DB entries; unify `Reload Aliases` across Glossary, Explorer, and Metadata. |
| 6. Version, Docs & Regression Tests | `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/ARCHITECTURE.md`, `tests/*` | Bump `1.0.112` -> `1.0.113`, update owning docs, and pass full headless + real-Tk regression suite on Windows and Ubuntu. |

---

## 1. Temporary CI Hygiene (`assets/Done1.gif`)

### Problem Verified on Live `8caaf9b7`
Commit `8caaf9b7` replaced `assets/Done1.gif` (`429,614` bytes, `240x130`) with a `3,649,488`-byte (`498x270`) GIF and copied the prior `429,614`-byte GIF to `assets/Done2.gif`. On the Windows worktree the file also appeared lowercase (`done1.gif`), while git tracks `assets/Done1.gif`. Two existing checks in `tests/test_completion_popup_and_tray.py` fail on `8caaf9b7`:
- `test_done1_gif_exists_and_under_500kb_budget` (`<= 512,000` bytes).
- `test_download_complete_dialog_lifecycle_cdb_section_and_actions` (native `240x130` non-upscale assertion).

### Implementation Steps
1. Copy exact bytes of `assets/Done2.gif` (`429,614` bytes, `240x130`) onto `assets/Done1.gif`.
2. Ensure the exact git index path and filesystem filename match `assets/Done1.gif` (no lowercase `done1.gif` mismatch on case-insensitive Windows vs case-sensitive Ubuntu):
   - Verify with `git ls-tree HEAD assets/` and `git status -sb`.
3. Leave `assets/Done2.gif` untouched on disk/git for the deferred Stage 4 random/optimized GIF overhaul.
4. Run `python -m unittest tests/test_completion_popup_and_tray.py` to confirm green before starting Workstream 2.

---

## 2. Census-Verified Explorer Classification (`src/cdn_explorer_tree.py`)

All classification stays strictly deterministic, filename/path-driven, and independent of Master DB state.

### 2.1 `storydata_still_` and `storydata_spine_still_` Before `storydata`
In `_ASSET_PREFIX_GROUPS`:
1. Keep `storydata_movie_` first (`("storydata_movie_", "movie_")`).
2. Move `still` **immediately before** `storydata`:
   - `group_key`: `"still"`
   - `prefixes`: `("storydata_still_", "storydata_spine_still_", "still")`
   - `friendly`: `"Story & Bond CG Illustrations (still)"`
   - `raw`: `"a/storydata_still_* / a/still_*"`
   - `description`: `"Full-screen story and character bond CG illustrations (including Spine stills)."`
3. Keep `storydata` (`("storydata",)`) immediately after `still`.

**Census result:** All 2,904+ `a/storydata_still_<9d>.unity3d` and `a/storydata_spine_still_<9d>.unity3d` bundles land in `grp:asset_bundles:still`; `a/storydata_movie_*` remains in `grp:asset_bundles:storydata_movie_`; `a/storydata_<7d>.unity3d` (9,541 rows) and legacy `a/storydata_storydata_*` remain in `grp:asset_bundles:storydata`; legacy/synthetic `a/still_*` remains compatible in `grp:asset_bundles:still`.

### 2.2 Top-Level `Event Assets (event_)` Group with Deterministic Auto-Subgroups
Census showed `event2_assetmanifest` holds **2,155** `a/event_*` paths across 90 leading tokens/slugs (`event_shiori_teaser_20001.unity3d` [83 rows], `event_hatsuneeffect.unity3d` / `event_hatsunetoplabelcolordata.unity3d` [2 rows], `event_abd.unity3d`, `event_acn_banner_logo.unity3d`, `event_adv_*`, etc.), whereas zero live manifest paths start directly with `a/hatsune` or `a/shiori`.

1. In `classify_explorer_group(target)`, after `is_cdb_or_sig` and `_ASSET_PREFIX_GROUPS` (or explicitly checked when `base_lower.startswith("event_")` before `_ASSET_PREFIX_GROUPS` fallthrough, positioned cleanly in `asset_group_order` right before `hatsune` and `shiori`):
   - Assign `group_key = "event"`, `group_friendly = "Event Assets (event_)"`, `group_raw = "a/event_*"`, `group_description = "Story Event, Side Story teaser, and event UI/asset bundles under a/event_*."`.
   - Always assign a non-empty `subgroup_key` via `_extract_event_subgroup(base_lower)` so `from_targets()` never mixes direct leaves and subgroups under `grp:asset_bundles:event`:
     - Strip `.unity3d` / extension via `PurePosixPath(base_lower).stem`, then strip leading `"event_"`.
     - If remainder is `"shiori_teaser"` or starts with `"shiori_teaser_"`:
       - `subgroup_key = "shiori_teaser"`, `friendly = "Side Story Teasers (shiori_teaser)"`, `raw = "a/event_shiori_teaser_*"`, `desc = "Permanent Side Story (shiori) teaser preview bundles."`
     - Else if remainder starts with `"hatsune"`:
       - `subgroup_key = "hatsune"`, `friendly = "Story Event Shared (hatsune)"`, `raw = "a/event_hatsune*"`, `desc = "Shared monthly Story Event UI/effect bundles."`
     - Else split remainder on `_TOKEN_SPLIT_RE`; take first non-empty token `lead`:
       - If empty or `lead.isdigit()`, set `lead = "misc"`.
       - `subgroup_key = lead`, `friendly = f"Event: {lead}"`, `raw = f"a/event_{lead}*"`, `desc = f"Event AssetBundles with leading prefix '{lead}' (manifest token, not DB-verified event identity)."`
2. Keep `hatsune` and `shiori` entries in `_ASSET_PREFIX_GROUPS` right after `event` in `asset_group_order` so any legacy or synthetic `a/hatsune_*` / `a/shiori_*` targets stay backward-compatible.
3. Update `asset_group_order` in `CdnExplorerTree.from_targets()` to include `"event"` explicitly (e.g., after `"room"` and before `"hatsune"`, `"shiori"`).
4. Defensive safeguard in `from_targets()`: ensure if a group ever contained both `smap` and direct `gentry["targets"]`, direct targets are never silently dropped (route any unexpected direct leaf to a `"misc"` subgroup when `smap` is non-empty).

### 2.3 Split `Movie (m/)` (3,899 Rows) into 8 Census-Verified Groups
Strictly keep `a/storydata_movie_*` under `AssetBundles` (`grp:asset_bundles:storydata_movie_`). Only `target.root_key == "movie"` enters movie classification.

Define `_MOVIE_PREFIX_GROUPS` (checked in deterministic order against `base_lower` when `raw_lower.startswith("m/")` or `target.root_key == "movie"`):

| Order | `group_key` | Prefix Match (`base_lower.startswith`) | Friendly Label | Raw Label | Census Rows |
|---:|---|---|---|---|---:|
| 1 | `cutin` | `("cutin_",)` | `Union Burst Cut-ins (cutin_)` | `m/cutin_*` | 375 |
| 2 | `character` | `("character_",)` | `Character Animations (character_)` | `m/character_*` | 684 |
| 3 | `new_character` | `("new_character_",)` | `New Character Intros (new_character_)` | `m/new_character_*` | 869 |
| 4 | `story` | `("story_", "story_extra_")` | `Story Cutscenes (story_ / story_extra_)` | `m/story_*` | 1,057 |
| 5 | `event` | `("event_",)` | `Event Videos (event_)` | `m/event_*` | 174 |
| 6 | `p_skill` | `("p_skill_",)` (matches `p_skill_normal_` + `p_skill_shadow_`) | `Princess Skills (p_skill_)` | `m/p_skill_*` | 86 |
| 7 | `view` | `("view_",)` (matches all 15 `view_gacha*`, `view_quest*`, `view_story*` stems) | `Gacha & UI Videos (view_*)` | `m/view_*` | 630 |
| 8 | `other_movie` | Catch-all (`arcade_`, `title_customize_`, `vote_`, `vote_result_`, `wac_`, synthetic `movie_*`, non-`m/`) | `Other Videos (m/)` | `m/* (other)` | 24 |

Total census coverage: `375 + 684 + 869 + 1,057 + 174 + 86 + 630 + 24 = 3,899` rows (100% of `movie2manifest`).

Update `movie_group_order` in `from_targets()` to:
`["cutin", "character", "new_character", "story", "event", "p_skill", "view", "other_movie"]`.

### 2.4 Search Index Precomputation in `CdnExplorerTree.__init__`
Extend `_leaf_search_index` entries (currently 5-tuple `(leaf_id, raw_lower, name_lower, manifest_lower, anc_labels)`) with `root_key` and `group_key` (7-tuple, computed once at build time from `node.parent_id` / `target.root_key`) so facet/AND checks during `filter_tree()` remain O(1) tuple lookups per leaf with zero path re-parsing on 50k trees.

---

## 3. Headless `IntentResolver` & AND-Intersected Composite Search

### 3.1 New Pure Headless Module: `src/intent_resolver.py`
- **Strict module hygiene:** stdlib + `src.alias_catalog` + `src.glossary` + `src.config` + `src.mdb` only. Zero `tkinter`, zero `UnityPy`, zero `PIL`, zero `src.gui`.
- **Single source of truth** shared by `CdnExplorerTree.filter_tree()`, `MetadataCatalog`, and the Glossary `Search Aliases` sub-tab.

#### Core Types & Constants
```python
FacetKey = Literal[
    "all",
    "ub_video",
    "bond_story",
    "cg_still",
    "unit_icon",
    "spine",
    "voice",
    "event",
]

MAX_INTENT_VARIANTS = 24
MAX_DB_STORY_IDS = 500
MAX_DB_STILL_IDS = 500
MAX_DB_EVENT_ROWS = 500
```

Data structures (all `@dataclass(frozen=True)`):
1. `FacetSpec`: `key: FacetKey`, `label: str`, `triggers: tuple[str, ...]`, `cdn_groups: tuple[str, ...]`, `cdn_prefixes: tuple[str, ...]`, `character_scoped: bool`, `description: str`.
2. `CharacterVariantInfo`: `unit_id: int`, `base4: str`, `display_label: str` (ASCII-safe or DB name), `variant_tag: str` (e.g., `"Default"`, `"Summer"`, `"Halloween"`, `"Spring"`), `unit_name: str`, `unit_name_jp: str`.
3. `EventRegistryEntry`: `key: str`, `title: str`, `aliases: tuple[str, ...]`, `event_ids: tuple[int, ...]`, `story_group_ids: tuple[int, ...]`, `story_ids: tuple[int, ...]`, `still_ids: tuple[int, ...]`, `cdn_slugs: tuple[str, ...]`, `source: str` (`"master.db"` | `"master_cdb_derived.db"` | `"packaged_event_aliases"` | `"user_aliases"`), `evidence: str` (`"Candidate"`), `notes: str = ""`.
4. `DerivedCdnPatterns`:
   - `exact_unit_ids: tuple[int, ...]` (true DB `unit_data.unit_id` values — never inflated with synthetic `11/12/31/61` IDs)
   - `active_base4s: tuple[str, ...]` (4-digit playable bases for currently active variants)
   - `rarity_suffixes: tuple[str, ...]` (`("01", "11", "12", "31", "61")`, narrowed to `("61",)` when `rarity_hint == 6`)
   - `include_base4_vo_cmn: bool` (`True` unless `rarity_hint == 6`)
   - `bond_story_ids: tuple[int, ...]` (DB-derived 7-digit `1xxxxxx` IDs only; empty when DB absent)
   - `bond_cg_still_ids: tuple[int, ...]` (DB-derived 9-digit `still_id`s only; empty when DB absent)
   - `event_story_group_ids: tuple[int, ...]` (4-digit `5xxx` groups)
   - `event_story_ids: tuple[int, ...]` (`5xxxxxx` IDs)
   - `event_still_ids: tuple[int, ...]` (`5xxxxxxxx` IDs)
   - `event_shiori_ids: tuple[int, ...]` (5-digit `20xxx` IDs for `event_shiori_teaser_<id>`)
   - `event_movie_ids: tuple[int, ...]` (for `m/event_<id>`)
   - `event_cdn_slugs: tuple[str, ...]` (delimiter-bounded `a/event_<slug>(?:_|\.)`)
   - `evidence_notes: tuple[str, ...]` (explicit `"Candidate"` provenance labels)
5. `IntentResolution`:
   - `original_query: str`, `normalized_query: str`
   - `who_query: str`, `detected_facet: FacetKey`, `effective_facet: FacetKey`
   - `alias_resolution: AliasResolution | None`
   - `all_variants: tuple[CharacterVariantInfo, ...]` (bounded to `MAX_INTENT_VARIANTS`)
   - `total_variant_count: int`, `variants_truncated: bool`
   - `total_unit_count: int`, `unit_ids_truncated: bool` (surfaces when `AliasResolution.resolved_unit_ids` hit `MAX_RESOLVED_UNIT_IDS = 12`)
   - `active_variant_ids: tuple[int, ...]` (filtered by typed variant or UI Variant chips; empty if no character resolved)
   - `rarity_hint: int | None` (`6` when `6*`/`star6`/`6star` present)
   - `matched_events: tuple[EventRegistryEntry, ...]`
   - `patterns: DerivedCdnPatterns`
   - `is_composite_and: bool` (True whenever BOTH Who/Event AND a non-`all` What facet are active -> forces AND intersection)
   - `collision_kind: Literal["none", "char_vs_event"]`
   - `disambiguation_note: str`
   - `candidate_evidence_label: str` (non-empty `"Candidate (...)"` string whenever DB-derived `story_detail`, `still`, or Event Registry links contribute patterns)
   - `db_available: bool`, `db_notice: str`
   - `blocked_reason: str`, `warnings: tuple[str, ...]`, `summary_note: str`

### 3.2 Separating `"ub"` / `"union burst"` / `"unionburst"` from `"skill"`
**Files:** `config/aliases.json`, `src/alias_catalog.py`, `src/intent_resolver.py`

1. In `config/aliases.json` and `_BUILTIN_FALLBACK_CATALOG` (`src/alias_catalog.py`):
   - Keep `"skill"`:
     - `aliases`: `["skill", "skills", "ex skill"]`
     - `terms`: `["skill_data", "skill_action", "unit_skill_data", "unit_skill_data_rf"]`
     - `tables`: `["skill_data", "skill_action", "unit_skill_data", "unit_skill_data_rf"]`
     - `categories`: `["Unit skills"]`
     - `cdn_prefixes`: `["icon_skill_"]`
     - `glossary_codes`: `[]`
   - Add `"union_burst"`:
     - `aliases`: `["ub", "union burst", "unionburst", "cutin", "cut-in", "cut in"]`
     - `terms`: `["skill_data", "skill_action", "unit_skill_data", "cutin_"]`
     - `tables`: `["skill_data", "skill_action", "unit_skill_data", "unit_skill_data_rf"]`
     - `categories`: `["Unit skills"]`
     - `cdn_prefixes`: `["m/cutin_", "m/character_"]`
     - `glossary_codes`: `["m/"]`
2. **Compatibility guarantee for Metadata tab:** Because `"union_burst"` retains `tables` (`skill_data`, `skill_action`, `unit_skill_data`, `unit_skill_data_rf`) and `categories` (`["Unit skills"]`), `MetadataCatalog` searches for `"ub"` or `"union burst"` continue returning unit skill rows without regression, while Explorer & `IntentResolver` route `"ub"` / `"union burst"` / `"unionburst"` strictly to `ub_video` (`m/cutin_` & `m/character_`) instead of `icon_skill_`.

### 3.3 Deterministic `hatsune` / `shiori` Character-vs-Event Collision Resolution
Census confirmed `hatsune` collides between character Hatsune and `event` feature, and `shiori` collides between character Shiori and `side_story` feature.

1. Add a collision-aware character lookup helper on `AliasCatalog` (e.g., `resolve_character_only(query: str) -> AliasResolution` or `resolve(query, *, prefer_character: bool = False)`) so `IntentResolver` can resolve a character even when the token also exists in `_feature_phrase_map`.
2. Deterministic resolution matrix in `IntentResolver.resolve_intent()`:
   - **Rule 1 (Character wins):** When `"hatsune"` or `"shiori"` is paired with any character-scoped What facet (`ub_video`, `bond_story`, `cg_still`, `unit_icon`, `spine`, `voice` — typed like `hatsune ub`, `shiori cg`, `hatsune voice` or selected via What chip) OR paired with a costume variant / rarity modifier (`s.hatsune`, `6* shiori`, `summer hatsune`):
     - Resolve strictly as **Character** (AND-intersected with the What facet / variant / rarity).
     - Set `collision_kind = "char_vs_event"` and `disambiguation_note = "Resolved 'hatsune' as character (matched with UB & Char Video); click Event chip for Story Event assets."` (tailored to token & facet).
     - Zero event-codename leakage.
   - **Rule 2 (Event wins):** When paired with the `event` facet (typed like `hatsune event`, `shiori event`, `shiori teaser`, or active `Event` chip):
     - Resolve strictly as **Event / Side Story** (`a/event_hatsune*` / `a/hatsune*` / `a/storydata_5*` or `a/event_shiori_teaser_*` / `a/shiori*` / `a/storydata_5*`, `m/event_*`).
     - Set `collision_kind = "char_vs_event"` and `disambiguation_note = "Resolved 'shiori' as Side Story event archive; pick a character chip (e.g. Unit / Icon, UB & Char Video) for character Shiori."`.
   - **Rule 3 (Standalone bare `"hatsune"` or `"shiori"` with `All` chip):**
     - Resolve character identity (populating `all_variants` so Variant chips appear) **and** retain the narrow codename prefixes (`a/event_hatsune*`/`a/hatsune*` or `a/event_shiori_teaser_*`/`a/shiori*`) under `collision_kind = "char_vs_event"`, `ambiguous = True`, with explicit `disambiguation_note = "Ambiguous codename 'hatsune': matches both Character Hatsune and Story Event assets. Click a What chip (e.g. Unit / Icon, UB & Char Video, or Event) to narrow."`.

### 3.4 Full Costume Variant Enumeration & Prefix-Anchored CDN Patterns
1. **Enumerate all `unit_data` variants transparently:**
   - Add `AliasCatalog.enumerate_character_variants(base_query: str) -> tuple[list[UnitAliasRecord], int]` returning all matching `unit_data` rows sorted by `unit_id ASC` (not capped at `MAX_RESOLVED_UNIT_IDS = 12`).
   - Keep `AliasResolution.resolved_unit_ids` capped at `MAX_RESOLVED_UNIT_IDS = 12` and containing **only true DB `unit_data.unit_id` values** — NEVER append synthetic `<base4>11`, `<base4>12`, `<base4>31`, `<base4>61`, or 4-digit `<base4>` IDs into `resolved_unit_ids`.
   - Surface `total_variant_count`, `variants_truncated` (when `> MAX_INTENT_VARIANTS`), and `unit_ids_truncated` (when `total_variant_count > MAX_RESOLVED_UNIT_IDS`) in `IntentResolution` and the `G-06` banner.
2. **Prefix-anchored CDN pattern derivation (`DerivedCdnPatterns`):**
   - Extract 4-digit `base4 = str(uid)[:4]` from each active 6-digit playable variant (`100000 <= uid <= 199999`).
   - Determine rarity suffixes:
     - Default (`rarity_hint != 6`): `("01", "11", "12", "31", "61")`, `include_base4_vo_cmn = True`.
     - Six-star (`rarity_hint == 6`): `("61",)` ONLY, `include_base4_vo_cmn = False`.
   - Build compiled prefix-anchored regexes (with `(?!\d)` trailing digit boundary):
     - **4-digit common voice:** `^v/vo_cmn_(?:<base4_alts>)\.(?:acb|awb)$` (when `include_base4_vo_cmn` is True).
     - **6-digit rarity/art variants (`<id> = <base4>{01,11,12,31,61}` or `<base4>61`):** anchored strictly to the 9 census-verified prefixes:
       - `^a/unit_icon_unit_(?:<id_alts>)(?!\d)` (facet: `unit_icon`)
       - `^a/icon_unit_plate_(?:<id_alts>)(?!\d)` (facet: `unit_icon`)
       - `^a/spine_full_(?:<id_alts>)(?!\d)` (facet: `spine`)
       - `^a/spine_sdnormal_(?:<id_alts>)(?!\d)` (facet: `spine`)
       - `^a/spine_sdshadow_(?:<id_alts>)(?!\d)` (facet: `spine`)
       - `^v/vo_cmn_(?:<id_alts>)(?!\d)` (facet: `voice`)
       - `^v/vo_btl_(?:<id_alts>)(?!\d)` (facet: `voice`)
       - `^m/cutin_(?:<id_alts>)(?!\d)` (facet: `ub_video`)
       - `^m/character_(?:<id_alts>)(?!\d)` (facet: `ub_video`)
     - **Exact DB `unit_id` fallback (backward compatibility):** When `rarity_hint != 6`, exact `resolved_unit_ids` (`(?<!\d)<uid>(?!\d)`) also match non-CDB, non-storydata `unit` / `icon` / `spine` / `voice` / `movie` targets (e.g. synthetic `a/unit_unit_103601.unity3d`), while strictly preserving digit boundaries so `103601` NEVER matches 7-digit `a/storydata_1036012.unity3d`.
3. **DB-Backed 7-Digit Bond Stories (labeled `Candidate`):**
   - Strictly read-only SQLite inspection (`?mode=ro&immutable=1`, `PRAGMA query_only = ON`, `MAX_SQLITE_PROGRESS_TICKS`) against active DB (`master.db` or `master_cdb_derived.db`, or injected `MDB`).
   - Introspect `sqlite_master` + `PRAGMA table_info("story_detail")`; require both `story_id` and `requirement_id`.
   - Query:
     ```sql
     SELECT DISTINCT "story_id"
     FROM "story_detail"
     WHERE "requirement_id" IN (?, ...)
       AND "story_id" >= 1000000 AND "story_id" <= 1999999
     ORDER BY "story_id" ASC
     LIMIT 500
     ```
   - Emit prefix-anchored patterns:
     - `^a/storydata_(?:storydata_)?(?:<story_id_alts>)(?!\d)` (facet: `bond_story`)
     - `^v/(?:t/)?vo_adv_(?:<story_id_alts>)(?!\d)` (facets: `bond_story`, `voice`)
   - Tag provenance: `"Candidate (story_detail.requirement_id -> 1xxxxxx)"`.
   - When DB is absent or lacks `story_detail`: emit `bond_story_ids = ()` (never fabricate `<base4>001..012`) and set `db_notice` when `bond_story` or `cg_still` is requested.
4. **DB-Backed 9-Digit Bond CGs (labeled `Candidate`):**
   - Introspect `PRAGMA table_info("still")`; collect existing `unit_id_1`..`unit_id_10` columns (gracefully handling `master_cdb_derived.db`, which materializes `unit_id_1`, as well as full `master.db` with `unit_id_1`..`unit_id_10`) plus `story_id` and `still_id`.
   - Query `still_id` where `story_id IN (<bond_story_ids>)` OR any present `unit_id_k IN (<active_variant_ids>)`, ordered by `still_id ASC`, `LIMIT 500`.
   - Emit prefix-anchored patterns (facet: `cg_still`):
     - `^a/storydata_still_(?:<still_id_alts>)(?!\d)`
     - `^a/storydata_spine_still_(?:<still_id_alts>)(?!\d)`
   - Tag provenance: `"Candidate (still.story_id / unit_id_*)"`.

### 3.5 Order-Insensitive `Who x What` Composite Parsing & AND Intersection
1. **Tokenization & Guardrails:**
   - Reject raw CDN paths or filenames with extensions (`/` in query, or ending in `.unity3d`, `.usm`, `.acb`, `.awb`, `.cdb`, `.sig`, `.json`, `.png`, `.skel`, `.cysp`) from composite splitting -> route straight to literal-first matching.
   - Preserve dot-prefixed variant tokens (`s.kyouka`, `ny.karyl`, `hw.kyouka`, `p.pecorine`, `xmas.chika`, `v.shizuru`, `o.kuuka`, `w.rino`) cleanly during tokenization.
   - Preserve pure numeric queries (`isdigit()`), Japanese queries, and overlong queries (`> MAX_QUERY_LENGTH`) on existing safe paths.
2. **Order-insensitive extraction:**
   - Scan tokens (longest multi-word phrase first, then single tokens) anywhere in the query to extract any matching **What** facet trigger (`ub` / `union burst` / `unionburst`, `cg` / `still` / `bond cg`, `story` / `bond story`, `spine` / `sd`, `voice` / `vo`, `unit` / `icon` / `portrait`, `event` / `side story` / `teaser`).
   - Examples that parse identically regardless of token order:
     - `kyouka ub` == `ub kyouka` -> `who="kyouka"`, `detected_facet="ub_video"`
     - `s.kyouka cg` == `cg s.kyouka` -> `who="s.kyouka"`, `detected_facet="cg_still"`
     - `6* kyouka spine` == `spine 6* kyouka` == `kyouka 6* spine` -> `who="6* kyouka"`, `rarity_hint=6`, `detected_facet="spine"`
     - `kyouka story` == `story kyouka` -> `who="kyouka"`, `detected_facet="bond_story"`
   - If the query contains a rarity token (`6*`, `star6`, `6star`) alongside a What facet and character, keep the rarity token attached to the Who half so `AliasCatalog` extracts `rarity_hint = 6`.
3. **AND Intersection in `CdnExplorerTree.filter_tree()`:**
   - Extend signature (backward compatible):
     ```python
     def filter_tree(
         self,
         query: str,
         *,
         alias_catalog: AliasCatalog | None = None,
         intent_resolver: IntentResolver | None = None,
         facet_filter: FacetKey | None = None,
         selected_variant_ids: frozenset[int] | None = None,
     ) -> ExplorerFilterResult:
     ```
   - Update `ExplorerFilterResult`:
     - Add defaulted fields: `intent_resolution: IntentResolution | None = None`, `active_facet: FacetKey = "all"`, `selected_variant_ids: frozenset[int] | None = None`.
     - Update `is_filtered` property: `return bool(self.query.strip()) or self.active_facet != "all" or self.selected_variant_ids is not None`.
   - **Matching semantics:**
     - **G-07 CDB Isolation (non-negotiable):** Leaves in `self._cdb_leaf_ids` (`target.is_cdb_or_sig`) are NEVER matched by `IntentResolver`, `AliasCatalog`, glossary expansion, or non-`all` facet chips. They appear ONLY when unfiltered (`query == ""` and `active_facet == "all"`) OR when the raw literal query substring matches their path/filename/manifest/group label (e.g. `"cdb"`, `"0003"`, `"masterdata"`, `"sig"`).
     - **Composite `Who x What` AND mode** (`intent.is_composite_and` is True — e.g. `kyouka ub`, `s.kyouka cg`, `6* kyouka spine`, `kyouka story`, or `"kyouka"` + clicking a What chip):
       - A non-CDB leaf matches iff `who_matches(leaf) AND what_matches(leaf)` (with exact literal full-query fallback only if the entire composite query string appears verbatim in `raw_lower`/`name_lower`).
       - `what_matches(leaf)` checks the leaf's `(root_key, group_key, raw_lower)` against the facet's exact census-verified groups/prefixes (e.g. `ub_video` requires `root_key == "movie"` and `raw_lower.startswith(("m/cutin_", "m/character_"))` for `ub`, plus `m/new_character_` when browsing the `UB & Char Video` chip without a `ub` keyword; `cg_still` requires `group_key == "still"` or `raw_lower.startswith(("a/storydata_still_", "a/storydata_spine_still_", "a/still_"))`; `bond_story` requires `group_key == "storydata"` or `raw_lower.startswith(("a/storydata_", "v/vo_adv_", "v/t/vo_adv_"))`; `spine` requires `group_key == "spine"` or `raw_lower.startswith("a/spine_")`; `unit_icon` requires `group_key in ("unit", "icon")`; `voice` requires `group_key == "voice"`).
       - `who_matches(leaf)` checks the precompiled prefix-anchored `DerivedCdnPatterns` regex(es) for the active variants / DB-derived story & still IDs / event IDs.
     - **Who-only mode** (`who` resolved, `effective_facet == "all"`):
       - Matches any non-CDB leaf hitting `who_matches(leaf)` (all 9 prefix-anchored stems + DB-derived Candidate Bond Stories & Bond CGs when DB loaded + exact `resolved_unit_ids` boundary-safe fallback) OR literal substring match.
     - **What-only / chip-only mode** (`who` empty, `effective_facet != "all"`):
       - Matches any non-CDB leaf hitting `what_matches(leaf)`.
     - **Literal-only fallback** (no Who, no Event, no What, or raw path / numeric ID):
       - Identical to Wave 5C literal + conservative glossary matching, preserving all existing digit-boundary and slash-prefix anchoring tests.

### 3.6 Event Registry & Master DB Lookup
1. **Read-only Master DB loader (`load_event_registry_from_sqlite` / `load_event_registry_from_mdb`):**
   - Introspect `sqlite_master` + `PRAGMA table_info` strictly read-only (`?mode=ro&immutable=1`, `PRAGMA query_only = ON`, bounded `MAX_SQLITE_PROGRESS_TICKS`, row caps `<= MAX_DB_EVENT_ROWS`).
   - Query whichever tables exist (supporting both full `master.db` and `master_cdb_derived.db` without failing if `hatsune_schedule`/`shiori_event_list` are absent):
     - `hatsune_schedule`: `event_id`, `original_event_id`, `series_event_id`, `banner_unit_id`, `start_time`, `end_time` (177 rows in census).
     - `shiori_event_list`: `event_id`, `original_event_id`, `series_event_id`, `condition_story_id`, `start_time`, `end_time` (83 rows in census -> Candidate `a/event_shiori_teaser_<event_id>.unity3d`).
     - `event_story_detail`: `story_group_id`, `story_id`, `title`, `sub_title` (712 rows in census -> Candidate `a/storydata_<story_id>` / `a/storydata_<story_group_id>*` and joined `still.story_id` -> `a/storydata_still_5*`).
     - `seven_story_data`: `event_id`, `story_id`, `title`, `sub_title` (355 rows in census -> Candidate `a/storydata_<story_id>` and `m/event_<event_id>`).
   - Index entries by `event_id`, `story_group_id` (`5001..5222`), normalized Romaji of `title`/`sub_title` (via `normalize_romaji`), and literal title substring.
   - **Provenance rule:** Every DB-derived event entry carries `source="master.db"` (or `"master_cdb_derived.db"`) and `evidence="Candidate"`. Never fabricate 3-letter `a/event_<slug>` tokens from DB rows (Census Section 3 proved zero DB columns contain those 3-letter tokens).
2. **Optional `config/event_aliases.json` + `user_aliases.json` override:**
   - Add packaged `config/event_aliases.json` (`schema_version: 1`, strictly English, zero unverified slug guesses; documents schema with clean bounded structure):
     ```json
     {
       "schema_version": 1,
       "events": {}
     }
     ```
     Each event object validates fields: `aliases: list[str]`, `event_ids: list[int]`, `story_group_ids: list[int]`, `cdn_slugs: list[str]`, `source: str` (default `"packaged_event_aliases"` / `"user_aliases"`), `evidence: str` (default `"Candidate"`), `notes: str`.
   - Extend `_validate_catalog_payload()` and `ensure_user_aliases_template()` in `src/alias_catalog.py` to support optional `"events": {}` inside `user_aliases.json` (`schema_version: 1` preserved for full backward compatibility with existing user files).
   - Any `cdn_slug` (e.g., `"abd"`, `"acn"`, `"shiori_teaser"`) is validated against `^[a-z0-9][a-z0-9_-]{0,40}$` and compiled strictly with delimiter boundaries: `^a/event_<slug>(?:_|\.)` so short 3-letter slugs never false-match unrelated filenames.
   - User `events` entries override packaged `config/event_aliases.json` entries on key/alias conflict and expose `source="user_aliases"`, `evidence="Candidate"`.

---

## 4. Explorer Chip Toolbar & Upgraded `G-06` Banner (`src/ui/explorer_tab.py`)

### 4.1 Layout & Geometry (`980x680` & 150% DPI Safe, Pure `grid()` + `PanedWindow`)
Maintain zero `src.gui` and zero `PIL` imports in `src/ui/explorer_tab.py`. Update `container` rows:
- **Row 0:** Toolbar (`Load Manifests`, `Refresh`, `TruthVersion`, `Raw CDN Path`, `Expand Groups`, `Collapse All`, `Filter / Alias` entry, `Clear Filter`, `Clear Selection`).
- **Row 1:** **Chip Toolbar** (`chip_toolbar_frame`, compact `Card.TFrame`, padding `(6, 4)`):
  - Sub-row 0: **What Facet Chips** (fixed 8-button pool):
    1. `All` (`"all"`)
    2. `UB & Char Video` (`"ub_video"`)
    3. `Bond Story` (`"bond_story"`)
    4. `CG / Still` (`"cg_still"`)
    5. `Unit / Icon` (`"unit_icon"`)
    6. `Spine` (`"spine"`)
    7. `Voice` (`"voice"`)
    8. `Event` (`"event"`)
  - Sub-row 1: **Dynamic Variant Chips** (`variant_chip_frame`, hidden via `grid_remove()` unless a multi-variant character with `>= 2` variants is resolved):
    - Fixed reusable pool of `All Variants` button + up to `MAX_VARIANT_CHIPS = 12` variant toggle buttons + overflow muted label (`+{n} more` when `total_variant_count > MAX_VARIANT_CHIPS`).
- **Row 2:** **Upgraded Out-of-Tree `G-06` Banner** (`alias_banner_frame`, hidden via `grid_remove()` when empty, strictly outside both `Treeview`s):
  - Col 0 (`weight=1`): `alias_banner_label` (`textvariable=alias_banner_var`, dynamic `wraplength`).
  - Col 1 (`sticky="e"`): compact action links (`btn_alias_inspector` `"Alias Inspector"` and `btn_edit_aliases` `"Edit Aliases..."`), wired via optional injected callbacks `on_open_alias_inspector` and `on_edit_user_aliases` (hidden if callbacks are `None`).
- **Row 3:** Clickable 4-slot Breadcrumb Address Bar (`< Back`, `^ Up`, 4 slots + `Search Results`).
- **Row 4 (`weight=1`):** 2-Pane horizontal `tk.PanedWindow` (`folder_tree_frame` + `right_pane`).
- **Row 5:** Bottom selection summary bar (`Selected: ...`, `Toggle Check (Space)`, `Send Selection to Download`).

### 4.2 Wrap-Aware Reflow & Initial Width Guard
1. Pure headless layout helper in `src/ui/explorer_tab.py`:
   ```python
   def compute_chip_grid_layout(
       chip_widths: Sequence[int],
       max_width: int,
       *,
       gap_px: int = 4,
   ) -> tuple[tuple[int, int], ...]:
   ```
   Places chips left-to-right into `(row, col)` cells, wrapping to a new row whenever `cursor_x + width > max_width` (with at least 1 chip per row).
2. Configure compact chip styles (`ExplorerChip.TButton`, `ExplorerChipActive.TButton`, `padding=(6, 2)`).
3. Seed initial placement conservatively (e.g., `max_width = 760` or 4 chips/row before first `<Configure>`) so `container.winfo_reqwidth()` stays strictly `<= 940` at both 100% and 150% DPI (`tk scaling 2.0`), even before `<Map>`/`<Configure>`.
4. On `handle_container_configure(width)`:
   - Recompute `alias_banner_label` wraplength subtracting action button width (`compute_banner_wraplength(width - action_width)`).
   - Reflow What chips and visible Variant chips only when `abs(width - self._last_chip_reflow_width) >= 12` (eliminates `<Configure>` feedback loops).

### 4.3 Chip Interaction & Bidirectional Sync State Machine
Track controller fields on `ExplorerTabWidgets`:
- `active_facet: FacetKey = "all"` (effective facet displayed on chips)
- `_explicit_facet: FacetKey | None = None` (user-clicked chip override)
- `selected_variant_ids: frozenset[int] | None = None` (`None` = all resolved variants active)
- `_last_variant_signature: tuple[int, ...] = ()`

Exact state transitions:
1. **Typing a query (debounced 150ms -> `apply_filter()`):**
   - If the typed query resolves a `detected_facet != "all"` (e.g., `"kyouka ub"`), clear `_explicit_facet` and visibly highlight the matching What chip (`UB & Char Video`) without editing `search_var`.
   - If the typed query has no facet (e.g., `"kyouka"`), honor `_explicit_facet` if user already locked a chip (so user can lock `CG / Still` and type different characters!).
   - If the resolved character's variant list changes (`signature != _last_variant_signature`), reset `selected_variant_ids` to match any typed variant (e.g. `s.kyouka` highlights Summer variant) or `None` (all active for bare `kyouka`), and show/hide `variant_chip_frame`.
2. **Clicking a What chip (`select_facet(facet_key)`):**
   - Set `_explicit_facet = None if facet_key == "all" else facet_key`.
   - Re-run `apply_filter()` immediately (zero mutation of `search_var`, zero double-filter).
3. **Clicking a Variant chip (`toggle_variant(unit_id)` / `select_all_variants()`):**
   - Default is `None` (all variants active).
   - Clicking one variant chip while `selected_variant_ids is None` narrows to `frozenset({unit_id})`.
   - Clicking another variant chip toggles it into/out of the active set; if the set becomes empty or contains all variants, normalize back to `None` (all active).
   - Clicking `All Variants` resets `selected_variant_ids = None`.
   - Re-run `apply_filter()` immediately.
4. **Clicking `Clear Filter` (`clear_search()`):**
   - Resets `search_var` to `""`, `_explicit_facet = None`, `active_facet = "all"`, `selected_variant_ids = None`, hides `variant_chip_frame`, and restores pre-filter folder navigation.
5. **Tooltips:** Register explicit English tooltips on all 8 What chips, Variant chips, `Alias Inspector`, and `Edit Aliases...` via `bind_tooltip`.

### 4.4 Upgraded `G-06` Banner Composition
In `_build_intent_banner(result)` (`src/cdn_explorer_tree.py`):
- Surface concise, English-only status outside both Treeviews:
  - Identity: e.g. `Character: Kyouka (4 variants)` or `Character: Kyouka (Summer) [122701]` or `Event: #10001`.
  - Facet & count: e.g. `Facet: UB & Char Video` + `(11 matching file(s))`.
  - Candidate / evidence badge whenever DB-derived links apply: `[Candidate: story_detail / still — verify bundle contents]` or `[Candidate: Event Registry]`.
  - Disambiguation note for `hatsune` / `shiori` collisions.
  - Truncation notice if `variants_truncated` or `unit_ids_truncated`.
  - DB-unavailable notice if `Bond Story` / `CG / Still` was requested for a character while no Master DB is loaded.

---

## 5. Glossary `Search Aliases` Sub-Tab (`src/ui/glossary_aliases_panel.py`, `src/gui.py`)

### 5.1 Decoupled Panel Module (`src/ui/glossary_aliases_panel.py`)
- Pure `src/ui/` module (zero `src.gui`, zero `UnityPy`, zero `PIL`, pure `grid()`).
- Exports `GlossaryAliasesPanelWidgets`, `GlossaryAliasRow`, `build_glossary_alias_rows()`, `filter_glossary_alias_rows()`, `build_glossary_aliases_panel()`, and re-exports via `src/ui/__init__.py`.

#### Four Distinct Sections in `build_glossary_alias_rows(intent_resolver)`
Each row (`GlossaryAliasRow`) carries `(section, key, aliases_or_patterns, source, evidence, notes)`:
1. **`Official Codenames` (read-only):**
   - Sourced directly from `ASSET_GLOSSARY`.
   - `source = "official_glossary"`, `evidence = "Verified (Read-only)"`.
2. **`Built-in Aliases & Intents`:**
   - Packaged `config/aliases.json` characters, variants, features (`source = "packaged_aliases"`, `evidence = "Built-in"`), plus `IntentResolver` What-facet vocabulary (`source = "intent_vocabulary"`, `evidence = "Built-in"`).
   - Displays English/Romaji aliases and canonical target keys/prefixes cleanly.
3. **`User Aliases` (`user_aliases.json`):**
   - Loaded via `load_user_aliases()` covering `characters`, `variants`, `features`, and optional `events`.
   - `source = "user_aliases"`, `evidence = "User Override"`.
   - If `user_aliases.json` has a validation warning, display a visible warning banner inside the panel without crashing or overwriting the file.
4. **`Event Registry / DB`:**
   - Combines `config/event_aliases.json` (`source = "packaged_event_aliases"`, `evidence = "Candidate"`), user event overrides (`source = "user_aliases"`, `evidence = "Candidate"`), and DB-derived entries from active Master DB (`hatsune_schedule`, `shiori_event_list`, `event_story_detail`, `seven_story_data`; `source = "master.db"` or `"master_cdb_derived.db"`, `evidence = "Candidate"`).
   - If no Master DB is active, include an honest status line (`"Master DB not loaded — showing packaged/user event entries only"`).

#### Panel Controls
- Row 0: `Filter:` entry (`filter_var`), `Section:` readonly `ttk.Combobox` (`All Sections`, `Official Codenames`, `Built-in Aliases & Intents`, `User Aliases`, `Event Registry / DB`), plus buttons reusing Options commands:
  - `Edit User Aliases...` -> injected `on_edit_user_aliases`
  - `Open Alias Folder...` -> injected `on_open_alias_folder`
  - `Reload Aliases` -> injected `on_reload_aliases`
- Row 1: Muted status/warning label (`status_var`, showing section counts & any `user_aliases.json` warnings).
- Row 2 (`weight=1`): Bordered `ttk.Treeview` (`columns=("section", "key", "aliases", "source", "evidence", "notes")`, vertical + horizontal scrollbars).

### 5.2 Integration in `src/gui.py`
1. In `_build_tab_glossary()`:
   - Keep top **Instant Decoder** card unchanged (`self.decode_input_var`, `self.decode_output`, `self._run_decoder`).
   - Replace direct `gloss` LabelFrame at row 1 with an inner `ttk.Notebook` (`self.glossary_subnotebook`):
     - Sub-tab 0 (`"Developer Codenames"`): hosts existing `self.gloss_search_var` and `self.gloss_tree` (zero regression to `_populate_glossary_table`).
     - Sub-tab 1 (`"Search Aliases"`): hosts `self._glossary_aliases_widgets = build_glossary_aliases_panel(...)` wired to `self._edit_user_aliases`, `self._open_alias_folder`, `self._reload_aliases`, and `self._bind_tooltip_provider`.
2. Add `self._get_intent_resolver() -> IntentResolver` (cached alongside `self._explorer_alias_catalog_cache`, constructed from active `_get_explorer_alias_catalog()` + active Master DB path if present + `config/event_aliases.json`).
3. Pass `resolve_intent_resolver=self._get_intent_resolver`, `on_open_alias_inspector=self._open_glossary_search_aliases`, and `on_edit_user_aliases=self._edit_user_aliases` into `build_explorer_tab()`.
4. Add `self._open_glossary_search_aliases()`: selects `Glossary` tab in `self.notebook`, selects `Search Aliases` sub-tab in `self.glossary_subnotebook`, and ensures rows are fresh.
5. **Unified `Reload Aliases` (`_reload_aliases()` in `src/gui.py`):**
   - Calls `MetadataCatalog.clear_japanese_text_cache()`.
   - Calls `self._invalidate_explorer_alias_cache()` (clears both `_explorer_alias_catalog_cache` and `_intent_resolver_cache`, and re-applies Explorer filter if `model` is loaded and either search text, facet chip, or variant chip is active).
   - Calls `self._refresh_glossary_aliases_panel()` so Glossary `Search Aliases` updates immediately without restart.
   - Also trigger `self._refresh_glossary_aliases_panel()` wherever `self._invalidate_explorer_alias_cache()` runs on Master DB switch/update (`L4356`, `L6536`, `L6578`).

---

## 6. Version Bump, Documentation Updates & Regression Test Plan

### 6.1 Version & Owning Docs (`1.0.112` -> `1.0.113`)
Update only the owning documents per `AGENTS.md` (recalculate patch number from live `main` before PR promotion):
1. `src/__init__.py`: `__version__ = "1.0.113"`
2. `README.md`: `**Version 1.0.113**` header
3. `LEDGER.md`: `**Ledger revision:** 1.0.113`
4. `IMPLEMENTATION_STATUS.md`: refresh verified baseline & update the Explorer / Alias / Glossary capability rows with honest tested scope (`IntentResolver`, census-verified classification, chip toolbar, Glossary `Search Aliases`, Candidate DB links)
5. `docs/ledger/DELTA_AND_GUI.md`: update Explorer grouping, `IntentResolver`, AND-intersected search, chip toolbar, `G-06` banner, and Glossary `Search Aliases` / unified `Reload Aliases` contracts
6. `docs/ledger/ARCHITECTURE.md`: register `src/intent_resolver.py`, `src/ui/glossary_aliases_panel.py`, and `config/event_aliases.json` in the source map table

### 6.2 Existing Tests Requiring Intentional Alignment
1. `tests/test_alias_catalog.py`:
   - `test_feature_synonyms_bridge_glossary_tables_and_cdn_prefixes`: update `("ub", "skill_data", "icon_skill_")` -> `("ub", "skill_data", "m/cutin_")` while keeping `("skill", "skill_data", "icon_skill_")` intact.
2. `tests/test_cdn_explorer_tree.py`:
   - `test_builds_deterministic_three_root_tree_with_prefix_grouping_and_separate_hashes`: update `grp:movie:movie` lookup for `m/movie_210800901.usm` -> `grp:movie:other_movie` (and add assertions for the 8 census-verified movie groups, `grp:asset_bundles:still` for `storydata_still_*`, and `grp:asset_bundles:event` for `a/event_*`).

### 6.3 New & Extended Regression Tests

| Test Module | Coverage Matrix |
|---|---|
| `tests/test_intent_resolver.py` (new, headless) | (1) AST hygiene: zero `tkinter`/`UnityPy`/`PIL`/`src.gui`, zero raw JP dialogue. (2) `"ub"` / `"union burst"` / `"unionburst"` vs `"skill"` separation + `MetadataCatalog` `"ub"` skill search still returns `skill_data`. (3) `hatsune` / `shiori` collision matrix: bare, paired with character facets (`hatsune ub`, `shiori cg`, `s.hatsune`, `6* shiori`), paired with event facets (`hatsune event`, `shiori event`, `Event` chip). (4) Order-insensitive `Who x What`: `kyouka ub` == `ub kyouka`, `s.kyouka cg` == `cg s.kyouka`, `6* kyouka spine` == `spine 6* kyouka`, `kyouka story` == `story kyouka`. (5) Costume variant enumeration from `unit_data` (all variants surfaced, truncation flag tested, `resolved_unit_ids` NOT inflated with `11/12/31/61`). (6) Prefix-anchored CDN patterns (`vo_cmn_<base4>.acb/.awb`, `<base4>{01,11,12,31,61}` narrowed to `<base4>61` on `rarity_hint == 6`, all 9 stems). (7) DB-backed 7-digit Bond Stories (`story_detail.requirement_id`, strictly `1xxxxxx` only) & 9-digit Bond CGs (`still` on both full `unit_id_1..10` and `master_cdb_derived.db` single-`unit_id_1` schemas) labeled `Candidate`, plus no-DB graceful degradation. (8) Event Registry DB lookup (`hatsune_schedule`, `shiori_event_list`, `event_story_detail`, `seven_story_data`) + `config/event_aliases.json` + `user_aliases.json` `"events"` override with delimiter-bounded `a/event_<slug>` and `source`/`Candidate` fields. (9) Negative cases: raw CDN paths not split, digit-boundary guards, non-`1xxxxxx` stories excluded from Bond Stories, malformed `user_aliases.json` degrades safely without overwrite. |
| `tests/test_cdn_explorer_tree.py` (extended, headless) | (1) `storydata_still_` & `storydata_spine_still_` -> `grp:asset_bundles:still` before `storydata`; `storydata_movie_` stays in `grp:asset_bundles:storydata_movie_`; `storydata_<7d>` stays in `grp:asset_bundles:storydata`. (2) `a/event_*` -> `grp:asset_bundles:event` with `shiori_teaser`, `hatsune`, `abd`, `acn`, `misc` subgroups + `a/hatsune_*`/`a/shiori_*` fallback compatibility. (3) All 28 census `m/` prefixes map cleanly into exact 8 `Movie (m/)` groups while `a/storydata_movie_` stays in `AssetBundles`. (4) AND-intersected `filter_tree()` for `kyouka ub`, `s.kyouka cg`, `6* kyouka spine`, `kyouka story`, facet-chip-only filtering (`is_filtered == True`), and variant subset filtering. (5) Explicit **G-07 negative tests**: `.cdb` / `.cdb.sig` / `.sig` NEVER matched by `kyouka`, `ub`, `event`, `hatsune`, `shiori`, `story`, or any What chip, and still isolated in `build_explorer_handoff_plan()`. (6) **50,000-entry benchmark**: build + composite AND filter + chip toggle + folder check toggle within time budget, preserving O(1) incremental counters and `<=250` page cap. |
| `tests/test_explorer_tab.py` (extended, headless + real-Tk) | (1) Pure `compute_chip_grid_layout()` wrap-reflow unit tests. (2) Bidirectional chip sync: typing `kyouka ub` activates `UB & Char Video` chip without mutating `search_var`; clicking `CG / Still` narrows `"kyouka"`; multi-variant character shows Variant chips (default all active) and toggling one variant narrows results; `Clear Filter` resets all chips. (3) Upgraded `G-06` banner stays strictly outside both Treeviews, displays identity + `Candidate` evidence + disambiguation note, and fires `on_open_alias_inspector` / `on_edit_user_aliases`. (4) Real-Tk `980x680` & `150%` DPI (`tk scaling 2.0`) geometry test with What chips + Variant chips + G-06 banner visible (`container.winfo_reqwidth() <= 940`, pure `grid()` + `PanedWindow`, zero `src.gui` import). |
| `tests/test_glossary_aliases_panel.py` (new, headless + real-Tk) | (1) AST hygiene: zero `src.gui`/`UnityPy`/`PIL`. (2) All 4 sections populated and filterable (`Official Codenames`, `Built-in Aliases & Intents`, `User Aliases`, `Event Registry / DB` with `source` & `Candidate` provenance). (3) `KyoukaAssetExplorerApp._reload_aliases()` refreshes Glossary `Search Aliases`, Explorer cached `AliasCatalog`/`IntentResolver` (and active filter), and `MetadataCatalog` caches together. (4) `Edit User Aliases...` reuses `_edit_user_aliases`; Explorer `Alias Inspector` link opens `Glossary` -> `Search Aliases`. |
| `tests/test_completion_popup_and_tray.py` (existing) | Verified green after restoring `assets/Done1.gif` from `assets/Done2.gif`. |

---

## 7. Execution & Verification Sequence

1. Create feature branch from live `main` (`git checkout -b feat/explorer-ux-stage1-1.0.113`).
2. Restore `assets/Done1.gif` from `assets/Done2.gif` and verify `test_completion_popup_and_tray.py`.
3. Implement Workstream 2 (`src/cdn_explorer_tree.py` classification) + focused tests.
4. Implement Workstream 3 (`config/aliases.json`, `config/event_aliases.json`, `src/alias_catalog.py`, `src/intent_resolver.py`, `src/cdn_explorer_tree.py` AND filtering) + `tests/test_intent_resolver.py` & `tests/test_alias_catalog.py` & `tests/test_cdn_explorer_tree.py`.
5. Implement Workstream 4 (`src/ui/explorer_tab.py`, `src/ui/__init__.py`) + `tests/test_explorer_tab.py`.
6. Implement Workstream 5 (`src/ui/glossary_aliases_panel.py`, `src/ui/__init__.py`, `src/gui.py`) + `tests/test_glossary_aliases_panel.py`.
7. Bump version `1.0.112` -> `1.0.113` and update owning docs (`src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/ARCHITECTURE.md`).
8. Run full validation suite before opening PR:
   - `python -m py_compile src/__init__.py src/alias_catalog.py src/intent_resolver.py src/cdn_explorer_tree.py src/ui/explorer_tab.py src/ui/glossary_aliases_panel.py src/gui.py`
   - Focused tests: `python -m unittest tests/test_completion_popup_and_tray.py tests/test_alias_catalog.py tests/test_intent_resolver.py tests/test_cdn_explorer_tree.py tests/test_explorer_tab.py tests/test_glossary_aliases_panel.py tests/test_metadata_catalog.py tests/test_preset_capabilities_and_ui.py`
   - Full test suite: `python -m unittest discover -s tests -p "test_*.py"`
9. Open focused PR and verify both `Validate (windows-latest)` and `Validate (ubuntu-latest)` pass on the exact PR head before merge.
