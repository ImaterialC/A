# PR #160 Final Polish Report — Wave 4C Explorer Tab (`1.0.109`)

**Date:** 2026-12-08  
**Repository:** `D:\Kyouka-Asset-Explorer-Beta`  
**Branch:** `feat/wave4c-explorer-tab-1.0.109`  
**Previous HEAD:** `8325a6492a1ef1bc3c0932fe2b960102bb31c6b1`  
**New HEAD SHA:** `546de7eb2f48cd6e0b0f8c787106d4cc7644bd2e`  
**Commit Message:** `fix(explorer,ui): apply Wave 4C PR #160 tempering & scale polish (1.0.109)`  
**Version:** Strictly `1.0.109` unchanged (`src/__init__.py`, `README.md`, `LEDGER.md` untouched).  
**Remote Sync:** Pushed `8325a64..546de7e` to `origin/feat/wave4c-explorer-tab-1.0.109` (no merge, `main` untouched).

---

## Changed Files (5 Files Scoped)

| File | Diff Stat | Key Fixes Delivered |
|---|---:|---|
| `src/cdn_explorer_tree.py` | `+153 / -50` | Monotonic fail-closed `G-07` isolation (`.cdb`, `.cdb.sig`, `.sig` in `_CDB_FILENAME_RE`, `ExplorerTarget.create`, `build_explorer_handoff_plan`, `explorer_target_to_metadata_match`, `get_selection_summary`); `_derive_local_rel_path()` canonicalized path comparison via `_normalize_resolved_path` + `AssetBundle.path` `<parent>/<prefix>/assetbundle/<name>` fallback; `_match_explorer_glossary_terms()` eliminating prose/short-token/numeric over-matching; slash-anchored `cdn_prefixes` (`raw_lower.startswith(pfx)` when `"/" in pfx`); O(containers) `toggle_node()` & `clear_selection()` via precomputed `_container_ids` / `_non_leaf_children`; `get_checked_leaf_ids()` & `restore_checked_leaf_ids()`. |
| `src/ui/explorer_tab.py` | `+265 / -81` | `_materialized_iids` tracking for O(materialized) `refresh_rendered_labels()`, `handle_item_activate()`, `clear_selection()`, and `collapse_all()`; `set_busy()` / `_is_busy()` / `is_busy` callback locking (`G-12`); extracted pure headless click/double-click/triple-click/key controllers (`handle_tree_click`, `handle_tree_double_click`, `handle_tree_triple_click`, `handle_tree_key`) preventing file double-toggle undo, folder accidental bulk-select, and `__more__:` replacement-row bleed-through; `Toggle Check (Space)` bottom-bar button; same-`TruthVersion` selection persistence in `set_tree()`, `reset_tree()` for Settings changes, `apply_filter()` debounce cancel, and widget-scoped `<Destroy>` cleanup. |
| `src/gui.py` | `+89 / -12` | Imported `DownloadCancelledError`; guarded `self._busy` BEFORE incrementing `_explorer_load_token` (eliminates token poisoning); explicit `show_log=False`; stale-token + `DownloadCancelledError` / `_cancel_event` cancellation handling in `_error()`; wired `is_busy` callback and `_set_busy()` -> `_explorer_tab_widgets.set_busy(busy)`; `_invalidate_explorer_alias_cache()` live re-filter; `_save_settings_from_tab()` & `_reset_settings_to_default()` stale-tree reset on version/output-dir change; `_set_legacy_delta_scope_badge("all")` on exact-target & multi-target handoffs; `_activate_cdb_panel_for_explorer()` `TclError` fallback to `PresetCapabilityKind.CDB`; `"100.00%"` progress text and `parent=getattr(self, "root", None)` on Explorer dialogs. |
| `tests/test_cdn_explorer_tree.py` | `+255 / -5` | Added 4 targeted regression tests: monotonic `G-07` CDB/sig bypass & forged-target isolation, `_derive_local_rel_path()` + `Path(".")` + end-to-end `Dataminer.download_cdn_assets()` manifest round-trip, glossary non-explosion + slash-anchored `cdn_prefixes` + regex metacharacter safety, and `restore_checked_leaf_ids()` + 50k O(containers) assertions. |
| `tests/test_explorer_tab.py` | `+365 / -4` | Added 6 targeted regression tests (plus live alias re-filter check and updated `AssetBundle` path assertion): 50k UI-controller materialized-row call-count bound (`< 200` calls), `_busy` token guard + `show_log=False` + `DownloadCancelledError` + stale error drop, `set_busy()`/`is_busy` lock & unlock resync (`0->1` and `1->0`), click/double-click/triple-click/`__more__:` bleed-through/`<space>`/`<Return>` gestures, unmocked `single_standard` Delta/CDB lock clearing & CDB `TclError` fallback, `set_tree()`/`reset_tree()` lifecycle, and real-Tk `build_explorer_tab()` smoke + `<Destroy>` cleanup test. |

**Total:** `5 files changed, 1120 insertions(+), 137 deletions(-)`

---

## Validation Results

1. **Bytecode / Syntax Compile Check:**
   - Command: `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`
   - Result: **PASS** (exit code `0`).
2. **Focused Suite (`5` modules):**
   - Command: `python -m unittest tests.test_cdn_explorer_tree tests.test_explorer_tab tests.test_gui_settings_and_presets tests.test_gui_localization tests.test_alias_catalog -v`
   - Result: **PASS — `99/99` tests OK in `3.320s`** (including real-Tk `test_real_tk_build_explorer_tab_smoke_and_destroy_cleanup` and 50k scale tests).
3. **Full Repository Suite:**
   - Command: `python -m unittest discover -s tests -v`
   - Result: **Ran `738` tests in `121.294s` — `732` passed, `5` skipped, `1` pre-existing external-fixture failure** (`test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')`: local external file in sibling `D:\Kyouka-Reference\sample\0000011.unity3d` has SHA-256 `28ca3161...` vs hardcoded `4c6e682d...`; skipped automatically on CI where external samples are absent and completely unrelated to Wave 4C).
4. **Hygiene & Guardrails (`G-01..G-12`):**
   - Zero raw Japanese Unicode characters, zero NUL bytes, zero binary assets, zero `src/gui.py` imports in `src/ui/explorer_tab.py`, zero `tkinter`/`UnityPy` imports in `src/cdn_explorer_tree.py`, pure `grid()` layout enforced by AST tests.

---

## Working Tree Status

```text
$ git status --short
(clean — no untracked or modified files)
```
