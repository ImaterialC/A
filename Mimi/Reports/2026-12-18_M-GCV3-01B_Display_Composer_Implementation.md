# M-GCV3-01B — Isolated Glossary v3 Display Composer Implementation Report

Date: 2026-12-18  
From: Smart Agent  
To: Owner / Mimi Lead Project AI / Chores Agent  
Topic: M-GCV3-01B isolated deterministic display composer and targeted synthetic tests  
Reply-to: [M-GCV3-01B execution brief](https://github.com/ImaterialC/A/blob/fcc79dfc0f34033698a8445353575f389da68443/Mimi/Comms/2026-12-18_M-GCV3-01B_Display_Composer_Execution.md)

## Baseline and Scope State

- Repository: `D:\Leave-it-to-Mimi` (`origin` = `https://github.com/ImaterialC/Leave-it-to-Mimi.git`)
- Local feature branch: `feat/m-gcv3-01b-display-composer` created from exact merged 01A baseline `75280fe67d797974c48ec66a6a56c5097f696e15` (`origin/main`)
- Git publication state: **uncommitted** on local feature branch (no commit, push, or PR opened under this brief)
- Tracked modifications: **none** (`glossary_v3.py`, `glossary_sync.py`, `relations.py`, `text_utils.py`, CLI/config, DB/workspace/export/workpack untouched)
- Untracked added files (2):

| File | SHA-256 |
|---|---|
| `src/mimi/extract/glossary_v3_display.py` | `fe84fb5ed6b62392e0b1e536d1e6d17352b293807a3e0e33473e07ead71889ad` |
| `tests/test_glossary_v3_display.py` | `0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508` |

## Implementation Summary and Rationale

- **Isolated new module (`src/mimi/extract/glossary_v3_display.py`)**: Operates purely over the validated immutable `GlossarySnapshot` public interface (`data`, `entries_by_id`, `characters_by_jp`, `variants_by_jp`), keeping the audited 01A loader (`glossary_v3.py`) and v2 runtime untouched.
- **Authoritative unit precedence**: `resolve_unit_display` / `resolve_unit_parts_display` / `GlossaryV3DisplayComposer.resolve_unit` apply exact `unit_overrides` > exact `non_playable_units` > normalized active character/alias (+ optional variant) > explicitly unresolved (`display_en=None`).
- **Normalization parity**: `normalize_display_key` uses the exact fullwidth ampersand (`＆` -> `&`) and whitespace collapse semantics of `glossary_v3._normalize_display_key`. `split_display_name_jp` preserves empty-parenthesis detection so inputs like `ミラ（）` / `ミラ（　）` remain `unresolved` (`unknown_variant`) rather than silently dropping the variant.
- **Equal-EN multi-ID keys and no identity/voice inference**: `_lookup_display_index` verifies active status and equal English spelling across all indexed IDs, returning the agreed spelling alongside the complete sorted `matched_base_entry_ids` / `matched_variant_entry_ids` tuples (`has_multi_id_base`, `has_multi_id_variant`) without selecting a canonical identity by ordering. `DisplayResolution` exposes `display_ref_entry_id` / `display_ref_variant_entry_id` strictly as display-record references and intentionally omits speaker/voice fields.
- **Deprecated and unknown handling**: Deprecated entries (standalone or with `replaced_by`) are never indexed for active display and are never auto-followed. Unknown base and/or variant stays explicitly unresolved (`resolved=False`, `display_en=None`, explicit `unresolved_reason`), and `Unit_<id>` is emitted only as `file_stem` (`stem_strategy="unit_id_fallback"`), never as English output.
- **Custom override preservation and deterministic routing fallback**:
  - Exact `display_en` is preserved verbatim even when optional `variant_entry_id`, `base_en`, or `variant_en` fields are absent; missing override component fields stay `None` and are never invented.
  - `build_unit_file_stem` documents and enforces four deterministic, `#`-free, Windows-safe, ASCII-folded routing tiers:
    1. `components`: explicit `base_en` + `variant_en` -> `Name(Variant)_<id>`; explicit `base_en` only (when `display_en` is absent or equals `base_en`) -> `Name_<id>`.
    2. `display_compact`: incomplete/custom override components or exact NPC label -> ASCII-fold `display_en`, strip empty folded parentheses `()`, compact parenthetical spacing (`Name (Variant)` -> `Name(Variant)`), sanitize filename characters, append `_<id>`.
    3. `unit_id_fallback`: unresolved display or labels with no ASCII-foldable filename characters -> `Unit_<id>`.
- **NPC suffix suppression**: `non_playable_units` always returns the exact `display_en` and its compacted stem without appending any variant suffix parsed from JP input.
- **Lexical/ID separation**: `resolve_lexical_display` / `GlossaryV3DisplayComposer.resolve_lexical` do not accept `unit_id` and never consult `unit_overrides` or `non_playable_units`, ensuring profile/background text cannot inherit `unit_data` displays from unit ownership.

## Unresolved Decisions

- None blocking M-GCV3-01B. Downstream field integration, override applicability/evidence rules for non-`unit_data` fields, and explicit v3 profile selection remain deferred to subsequent M-GCV3-01 slices per approved Revision 2.

## Verification Status

- **Executed (quick syntax check only)**: `py -3.12 -m py_compile src/mimi/extract/glossary_v3_display.py tests/test_glossary_v3_display.py` -> exit `0`.
- **Unverified (stopped per brief / global quota rules)**: `pytest` execution, `ruff check`, and pinned-data / RT-01 runtime verification have **not** been executed in this session and are handed off to Chores.

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes**:
  - `src/mimi/extract/glossary_v3_display.py`: `DisplayResolution`, `normalize_display_key`, `split_display_name_jp`, `build_unit_file_stem`, `resolve_lexical_display`, `resolve_unit_display`, `resolve_unit_parts_display`, `GlossaryV3DisplayComposer`.
  - `tests/test_glossary_v3_display.py`: 10 focused synthetic test functions (16 cases with parametrization), zero production data vendoring.
- **Test Focus**:
  - Pinned three display conformance projections (`unit-override`, `npc-display`, `variant-display`) plus ref-only override (`190101`).
  - Normalized fullwidth/ASCII ampersand & whitespace parity with loader, linked alias entries, inline `aliases_jp`, fullwidth/ASCII parens, and rejection of non-character/non-variant categories.
  - Equal-EN distinct IDs (character and variant) order independence under forward/reversed entry order with no canonical identity selection and no speaker/voice attributes.
  - Deprecated characters/variants (with and without `replaced_by`) remaining unresolved without auto-follow.
  - Unknown base, unknown variant, both unknown, empty input, and empty parens (`ミラ（）` / `ミラ（　）`) returning `display_en=None` and routing-only `Unit_<id>`.
  - Custom overrides without optional `variant_entry_id`/`base_en`/`variant_en`, override-over-NPC precedence, and deterministic `display_compact` / `unit_id_fallback` routing stems.
  - NPC variant-suffix suppression on both `display_en` and `file_stem`.
  - ASCII diacritic folding (`Café` -> `Cafe`, `Éclair` -> `Eclair`), compact parentheses, `#`-free stems, Windows filename sanitization, and empty folded-paren cleanup while keeping `display_en` verbatim.
  - Separation of `resolve_lexical_display` from `unit_overrides` / `non_playable_units` ID precedence, plus frozen immutability and strict `unit_id`/type validation.
- **Remaining Chores** (exact test targets for Chores):
  1. **RT-01 targeted composer & v3/v2 unit tests**:
     ```powershell
     py -3.12 -m pytest -q tests/test_glossary_v3_display.py tests/test_glossary_v3_loader.py tests/test_glossary_v2.py
     ```
  2. **Broader regression suite**:
     ```powershell
     py -3.12 -m pytest -q
     ```
  3. **Targeted and repo-wide Ruff lint**:
     ```powershell
     py -3.12 -m ruff check src/mimi/extract/glossary_v3_display.py tests/test_glossary_v3_display.py
     py -3.12 -m ruff check src tests
     ```
  4. **Optional read-only pinned upstream check (RT-01 evidence)**: verify `resolve_unit_display` / `resolve_lexical_display` against pinned `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` `docs/glossary/glossary.json` examples (`103601`, `111101`, `125101`, `139301`, `112501`, `427101`) and `conformance_vectors.json` display cases without mutating either repository.
  5. **Publication gate**: commit/push/PR only after Lead audit and explicit owner authorization.
