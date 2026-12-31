# PR #165 Stage 1 Tempering Polish Report (`1.0.113`)

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`
- **Branch:** `feat/explorer-ux-stage1-1.0.113`
- **Base HEAD:** `7d51906a`
- **Polish Commit SHA:** `ddb3218e6888d8658196a82134905b9a22a513c9` (`ddb3218`)
- **Commit Message:** `fix(explorer): apply PR #165 Stage 1 tempering polish (1.0.113)`
- **Scope Guardrails:** Single commit on `feat/explorer-ux-stage1-1.0.113`; `main` and `.github/workflows/` untouched; PR not merged.

## Resolved Audit Findings

1. **Real JP DB Variant Enumeration (`src/alias_catalog.py`, `src/intent_resolver.py`):**
   - Updated `AliasCatalog.enumerate_character_variants()` to support Kana and Japanese base-name queries via NFKC-casefolded `self._base_name_to_units` (expanding peer variants via canonical Japanese base names without cross-character folding) and `kana_to_romaji()` fallback when `_is_pure_kana()` holds.
   - Updated `IntentResolver._resolve_character_intent()` to derive the ASCII base from `self._catalog._split_composite_query(who_part)` (with Japanese/Kana fallback) so `"s.kyouka"`, `"hw.kyouka"`, and `"6* hw.kyouka spine"` enumerate all playable costume variants with matching `canonical_who_key` and keep the Variant chip bar visible.

2. **Anti-Flood What-Only Gate, Event ID Wiring, `shiori` Group Join & Collision Scoping (`src/cdn_explorer_tree.py`, `src/intent_resolver.py`, `config/aliases.json`):**
   - Strictly gated What-only mode in `CdnExplorerTree.filter_tree()` on `not cleaned or (intent is not None and not intent.who_query)`. Characters resolving without playable `100100..199999` unit IDs (no DB loaded, or non-playable `100000` Yuuki) and empty-pattern Event entries return `0` matches with an explicit `db_notice` instead of flooding What-only mode.
   - Updated `_LazyMasterDbCache._populate()` to join `shiori_event_list` to `grouped_event_stories.get(5000 + (orig_id % 1000))` in addition to `grouped_seven_stories`, added `LIMIT 50000` (`MAX_DB_SCAN_ROWS`) to `story_detail`, `still`, `event_story_detail`, and `seven_story_data`, and appended a truncation notice to `table_notices` whenever `events_truncated` is `True`.
   - Wired `EventRegistryEntry.event_ids` into `DerivedCdnPatterns.event_movie_ids`, extended `_leaf_matches_event_patterns()` to match `m/event_<id>` (exact `event_id` or `event_id + 2d`) and `v/(t/)vo_adv_<event_story_id>`, and enabled Event Registry lookup under `cg_still` and `voice` when no character resolves (intersecting with `active_facet`).
   - Scoped `hatsune`/`shiori` collision Rule 2 strictly to `("a/event_hatsune", "a/hatsune")` / `("a/event_shiori_teaser_", "a/shiori")` plus matching Event Registry entries (never blanket `a/event_`, excluding `a/event_abd.unity3d`). Added `"a/storydata_still_5"` to `config/aliases.json` `features.event.cdn_prefixes`.
   - Updated `_lookup_events()` to require `len >= 3` (with whole-word boundary at `len == 3`) for ASCII title substring fallback so `"an"`/`"rin"` + `Event` chip hit Character+Event conflict rather than false-matching English titles. Extracted leading/trailing ASCII facet triggers before the `_contains_japanese()` short-circuit.

3. **Digit-Boundary Regex & Unconditional `bond_story` `1xxxxxx` Guard (`src/cdn_explorer_tree.py`, `src/intent_resolver.py`):**
   - Tightened `_STEM_UNIT_EXACT_RE` and `_STEM_VO_EXACT_RE` with `(?:[a-z0-9_]*_)?(\d{6})(?!\d)` so `v/vo_adv_5103601.acb` and `a/unit_foo_9103601.unity3d` never false-match `103601`.
   - Enforced `_STEM_STORYDATA_1_7D_RE` and `_STEM_VO_ADV_1_7D_RE` unconditionally in `_leaf_matches_what()` for `facet == "bond_story"` (blocking `"5001"` + `Bond Story` from matching `a/storydata_5001001.unity3d`).
   - Removed `"chibi"` from `FACET_SPECS["spine"].triggers` (restoring `guildhouse` parity), added `"sd"`, and suppressed `story_detail`/`still` `evidence_notes` when `rarity_hint == 6`.

4. **Explorer What & Variant Chip State Machines + Reflow (`src/ui/explorer_tab.py`, `src/intent_resolver.py`):**
   - Preserved locked non-`"all"` What chips in `apply_filter()` when typing queries without a facet trigger (e.g., `CG / Still` + `"kyouka"`), clearing `_explicit_facet` only when the new query specifies `detected_facet != "all"` or when `_explicit_facet == "all"`.
   - Implemented full Variant tri-state with `_variant_override_all: bool` (plumbed via `variant_override_all` to `filter_tree()`/`resolve_intent()`), seeded `toggle_variant()` from `_active_variant_ids` when `selected_variant_ids is None`, normalized against full `_total_variant_count` rather than `_displayed_variants`, and kept `selected_variant_ids` synchronized on same-character query edits (`kyouka` -> `kyouka ub`) and `origin="refresh"`.
   - Cleared `selected_variant_ids` when clicking `Event` chip on a `hatsune`/`shiori` collision so Rule 2 resolves cleanly without 0-match self-contradiction.
   - Replaced stale `winfo_reqwidth()` chip measurement with deterministic font-measured chip widths plus `after_idle` reflow (cancelled in `dispose()`), and styled `ExplorerChipActive.TButton` with bold font and accent highlight.

5. **Glossary Search Aliases 150% DPI Width, Notices, Dedup & Single Refresh (`src/ui/glossary_aliases_panel.py`, `src/gui.py`):**
   - Split Row 0 into two compact rows (Row 0a: Filter + Section; Row 0b: Edit / Open Folder / Reload) and reduced Treeview column sums (`width` sum `600 <= 600`, `minwidth` sum `485 <= 560`) so `container.winfo_reqwidth() <= 940` at `tk scaling 2.0`.
   - Joined and surfaced all notices (including `events_truncated`) in status text and `status_label` tooltip, deduplicated user events in `All Sections`, added 120ms debounced search, and wired `dispose()` on `<Destroy>` to clean up pending timers and StringVar traces.
   - Removed duplicate `_refresh_glossary_aliases_panel()` call from `src/gui.py:_reload_aliases()`.

6. **Test Repair & Focused Regressions (`tests/test_cdn_explorer_tree.py`, `tests/test_intent_resolver.py`, `tests/test_explorer_tab.py`, `tests/test_glossary_aliases_panel.py`):**
   - Removed the duplicated Stage 1 test methods spliced inside `test_filter_tree_evicts_scoped_lru_clears_scratch_and_compacts_large_counts` and restored its `filter_tree("")` assertions cleanly.
   - Added focused regression coverage across all 5 functional areas, including real-Tk `980x680` @ `tk scaling 2.0` checks with 15 variants (`+5 more`) in Explorer and 150% DPI layout/debounce/dispose/single-refresh checks in Glossary Search Aliases.

## Verification Results

### 1. Bytecode Compilation Check
```text
python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py
Exit code: 0
```

### 2. Focused Suite (9 Modules)
Command:
```text
python -m unittest tests.test_completion_popup_and_tray tests.test_alias_catalog tests.test_intent_resolver tests.test_cdn_explorer_tree tests.test_explorer_tab tests.test_glossary_aliases_panel tests.test_metadata_catalog tests.test_preset_capabilities_and_ui tests.test_gui_localization -q
```
- **Reconciled Raw Counts:** `165 total = 165 passed + 0 skipped + 0 failed` (`21.332s`, `OK`).

### 3. Full Test Suite
Command:
```text
python -m unittest discover -s tests -q
```
- **Reconciled Raw Counts:** `830 total = 824 passed + 5 skipped + 1 failed` (`137.707s`).
- **Failure Note (Unrelated Local Sample Fixture):** The single failure is `test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')`, where the external local sample file on disk (`28ca3161...`) differs in SHA-256 from the pinned fixture expectation (`4c6e682d...`). The 5 skips are absent optional local real-game sample fixtures. All 824 remaining unit, headless, and real-Tk tests pass.

## Repository Status (`git status --short` in Beta)

```text
?? .agents/
```
(Untracked local workspace metadata only; zero modified tracked files remain.)
