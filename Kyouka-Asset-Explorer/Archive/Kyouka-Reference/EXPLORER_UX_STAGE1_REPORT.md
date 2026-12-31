# Explorer UX Overhaul — Stage 1 Delivery Report (`v1.0.113`)

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)
- **Branch:** `feat/explorer-ux-stage1-1.0.113` (pushed to `origin`, not merged)
- **Base (`origin/main`):** `8caaf9b7048661a4add0dcc241d6c02402c3cf4f`
- **Branch HEAD SHA:** `7d51906a4a1a64dfb2a60cdd528f23f16dafa25e`
  - Commit 1: `ace9062` — `chore(ci): temporarily restore Done1.gif from Done2.gif for UX Stages 1-3`
  - Commit 2: `7d51906` — `feat(explorer): Explorer UX Overhaul Stage 1 (IntentResolver, census groups, chips, Glossary Search Aliases) (1.0.113)`
- **Target Version:** `1.0.113`
- **Plan Reference:** `EXPLORER_UX_STAGE1_PLAN.md` (`1af5d43f`) + all 7 mandatory tempering locks applied.
- **`git status --short`:** clean (empty output).

## Changed Files (21 files: +5,145 / -136 vs `origin/main`)

- **CI Hygiene:** `assets/Done1.gif` (deleted lowercase/oversized file on NTFS, copied exact `429,614`-byte `240x130` bytes from `assets/Done2.gif`; verified `os.listdir('assets')` contains exact `'Done1.gif'`)
- **Headless Models & Aliases:**
  - `src/intent_resolver.py` (new — pure headless Who x What resolver wrapping `AliasCatalog` for Explorer & Glossary, lazy one-time read-only Master DB cache, full playable `unit_data` variant enumeration without inflating `resolved_unit_ids`, `6*` pre-extraction & `cutin_<base4>01` preservation, `hatsune`/`shiori` collision rules, Candidate Bond Story/CG & Event Registry lookups)
  - `src/alias_catalog.py` (`union_burst` vs `skill` fallback separation, optional `"events"` validation preserving `"events"` on character save/delete, rejecting trailing `_`/`-` in `cdn_slugs`, `resolve_character_only`, `enumerate_character_variants`)
  - `src/cdn_explorer_tree.py` (`still` before `storydata`; top-level `Event Assets (event_)` with deterministic subgroups + honest `a/event_* (misc)` raw label; 8-group `Movie (m/)` split gated on `raw_lower.startswith("m/")`; O(1) `(root_key, group_key)` dispatch + anchored stem-ID extraction + `frozenset[str]` AND-intersected `filter_tree()`; `Literal x What` Mode 1b; strict `G-07` CDB isolation)
  - `config/aliases.json` (separated `union_burst` from `skill`, updated stale `a/hatsune`/`a/shiori`/`a/still` prefixes)
  - `config/event_aliases.json` (new schema v1 event alias catalog)
- **Decoupled UI & Wiring:**
  - `src/ui/explorer_tab.py` (per-row `ttk.Frame` wrap-aware What chip toolbar + `MAX_VARIANT_CHIPS = 10` + `+{n} more` Variant chips, `_explicit_facet` + trigger origin + composite variant-reset signature state machine, `has_active_filter()`, `set_busy` chip disable, upgraded out-of-tree `G-06` banner with `Alias Inspector` / `Edit Aliases...` links, explicit tooltips on all chips & banner links, `980x680` @ 150% DPI safety)
  - `src/ui/glossary_aliases_panel.py` (new — pure `grid()` Glossary `Search Aliases` sub-tab lazily populating Official Codenames, Built-in Aliases & Intents, User Aliases, and Event Registry / DB with provenance)
  - `src/ui/__init__.py` (exports)
  - `src/gui.py` (wired `IntentResolver`, Explorer `Alias Inspector` / `Edit Aliases...`, Glossary `Search Aliases` sub-tab with lazy load, and unified `_reload_aliases()` across Glossary, Explorer, and Metadata)
- **Version & Owning Docs:** `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md`, `docs/ledger/ARCHITECTURE.md`
- **Regression Tests:** `tests/test_intent_resolver.py` (new), `tests/test_glossary_aliases_panel.py` (new), `tests/test_alias_catalog.py`, `tests/test_cdn_explorer_tree.py`, `tests/test_explorer_tab.py`

## Verification Results

1. **Compile & Import Check:**
   - `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> PASS (exit 0).
   - `python -c "import src, src.gui; assert src.__version__ == '1.0.113'"` -> PASS (`VERSION OK: 1.0.113`).
2. **Completion Popup / GIF Check (post-Commit 1):**
   - `python -m unittest tests/test_completion_popup_and_tray.py -q` -> **12 / 12 OK** (0 skipped).
3. **Focused Stage 1 Suite (9 modules):**
   - `test_completion_popup_and_tray`, `test_alias_catalog`, `test_intent_resolver`, `test_cdn_explorer_tree`, `test_explorer_tab`, `test_glossary_aliases_panel`, `test_metadata_catalog`, `test_preset_capabilities_and_ui`, `test_gui_localization` -> **159 / 159 OK** (0 failures, 0 errors, 0 skipped; includes real-Tk `980x680` @ `tk scaling 2.0` checking both `container.winfo_reqwidth() <= 940` and `widgets.paned.winfo_height() >= 120`, plus 50k composite filter benchmark).
4. **Full Discovery Suite (`python -m unittest discover -s tests -q`):**
   - **824 tests discovered:** **823 passed / 5 skipped** (environment/optional-tool skips), **1 pre-existing external-fixture failure** in `tests/test_story_sample_acceptance.py` (`test_nine_additional_story_prefix_samples_parse_without_modification`, `sample='0000011.unity3d'`): local sibling fixture `D:\Kyouka-Reference\sample\0000011.unity3d` SHA-256 (`28ca3161...`) differs from the pinned SHA-256 (`4c6e682d...`) on unmodified `origin/main`. Under CI-equivalent `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`, `test_story_sample_acceptance.py` passes cleanly (`OK (skipped=15)`).
