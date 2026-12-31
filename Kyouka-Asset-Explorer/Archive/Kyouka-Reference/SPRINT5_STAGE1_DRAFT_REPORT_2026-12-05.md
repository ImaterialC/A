# Sprint 5 Stage 1 Draft Implementation Report (`1.0.100`)

- **Date:** 2026-12-05
- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`
- **RFC Reference:** Issue #146 (Stage 1 ONLY)
- **Base `main` Head:** `69b899d` (`1.0.99`, PR #144 merged; Windows & Ubuntu CI green)
- **Feature Branch:** `feat/alias-synonym-catalog-1.0.100`
- **Pushed Commit SHA:** `69cf0a985ff5a0439610cfde75456f7f1611f5cb`
- **PR Status:** Ready for ChatGPT to open as a **Draft PR** for cross-AI tempering (not merged; `main` untouched)

---

## 1. Scope & Tempering Requirements Satisfied

1. **Stage 1 Only (Zero Stage 2/3 UI Overhaul):**
   - `src/gui.py` layout is untouched; only a 3-line status-text hook in `_start_metadata_search._done` appends `alias_res.summary_note` to `metadata_count_var` when present.
   - Zero new third-party dependencies (stdlib Python only), strictly English UI/code/comments, and zero copyrighted Japanese dialogue strings in source or config.
2. **Core Module (`src/alias_catalog.py`) + Default Data (`config/aliases.json`):**
   - Pure-Python Katakana/Hiragana → Romaji normalizer (`kana_to_romaji`, `normalize_romaji`) covering NFKC width normalization, digraphs (including loanword combinations), geminate `ッ`, long vowel `ー`, `ン`, and Hepburn/Kunrei folding (`ou`/`oo`/`o`, `uu`/`u`, `shi`/`si`, `chi`/`ti`, `tsu`/`tu`, `fu`/`hu`, `ji`/`zi`).
   - **Layer 1:** Dynamic Romaji index built from `unit_data` `(unit_id, unit_name, unit_name_jp, kana)` via read-only loaders (`load_units_from_mdb`, `load_units_from_sqlite`), supporting `master.db`, synthetic unit lists, and obfuscated `v1_<hash>` decoded `0003.cdb` SQLite databases (resolving `unit_data` via `resolve_cdb_anchor_map` plus SHA-256 `kana` anchors). Preserves all surviving `unit_id`s on Romaji collisions and flags `ambiguous=True`.
   - **Layer 2:** Versioned (`schema_version: 1`) packaged aliases (`config/aliases.json`) merged with optional `runtime_state_path("user_aliases.json")`. Enforces user-over-packaged precedence, bounded schema validation, persistent cross-process file lock, atomic temp-file replacement, read-only fallback with warnings on malformed JSON, and non-destructive `.corrupt.*.bak` backup + `AliasStoreError` refusal on mutation attempts against corrupt files. Supports delimiter-bounded composite queries (`s.kyouka`, `ny peco`, `summer karyl`, `p.kokkoro`, `little lyrical kyouka`, `6* kokkoro`) with longest-phrase-first parsing.
   - **Layer 3:** Feature/category/codename synonyms (`homescreen`, `lobby`, `mypage`, `guildhouse`, `dorm`, `monster`, `boss`, `enemy`, `skill`, `ub`, `event`, `side story`, `subtitle`, etc.) mapped to canonical DB tables and CDN prefixes, bridging `src/glossary.py` without fuzzy prose-substring matching.
   - **Noise & Safety Guards:** Standalone variant/short tokens (`s`, `s.`, `ny`, `p.`, `v.`, `o.`, `w.`, `6*`, `summer`, `ky`, `s.ky`) are blocked from expanding; numeric IDs, Japanese text, and overlong queries (>256 chars) do not trigger spurious expansion.
3. **`MetadataCatalog` Integration (`src/metadata_catalog.py`):**
   - Hooked on the ordinary-category path immediately before `_resolve_tables(category, needle)`.
   - Always executes literal/numeric-ID search first, then appends bounded alias-expanded hits ranked strictly below exact literal/ID hits and deduplicated by `(table_name, record_key)`.
   - Enforces shared budgets (`MAX_ALIAS_EXPANSIONS = 4`, `MAX_ALIAS_TABLE_PROBES = 64`, shared `active_limit` cap up to `250`) with bound `?` parameters, `LIKE ? ESCAPE '!'` escaping, and schema-validated `_quote_identifier`.
   - Returns `MetadataSearchResults(list)` carrying `.alias_resolution` (and updates `catalog.last_alias_resolution`), preserving structured `AliasResolution` metadata even on zero hits.
4. **CLI Helper (`src/cli.py`):**
   - Added read-only `--resolve-alias QUERY` (and optional `--alias-db PATH`), independent of `RuntimeSettings` and never importing `UnityPy`.

---

## 2. `git diff --stat origin/main`

```text
 IMPLEMENTATION_STATUS.md       |    2 +-
 LEDGER.md                      |    2 +-
 README.md                      |    4 +-
 config/aliases.json            |  227 ++++++
 docs/ledger/MASTER_DB.md       |   17 +-
 src/__init__.py                |    2 +-
 src/alias_catalog.py           | 1595 ++++++++++++++++++++++++++++++++++++++++
 src/cli.py                     |   71 +-
 src/gui.py                     |    3 +
 src/metadata_catalog.py        |  466 +++++++++---
 tests/test_alias_catalog.py    |  393 ++++++++++
 tests/test_metadata_catalog.py |  115 +++
 12 files changed, 2803 insertions(+), 94 deletions(-)
```

---

## 3. Validation Results

Executed on branch `feat/alias-synonym-catalog-1.0.100` (`69cf0a985ff5a0439610cfde75456f7f1611f5cb` content prior to commit; working tree clean after commit):

- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exit 0**
- `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"` -> **`GUI_IMPORT_OK` (exit 0)**
- `python -m unittest discover -s tests -v` -> **`Ran 588 tests in 136.996s` — `OK (skipped=5)`**
  - Baseline on `1.0.99` was `571` tests (`skipped=5`).
  - Added `15` tests in `tests/test_alias_catalog.py` (including optional local `master.db` acceptance test, which passed locally and skips cleanly when `master.db` is absent) and `2` integration tests in `tests/test_metadata_catalog.py` (`+17` new tests total).

---

## 4. Sample `--resolve-alias` CLI Outputs (against local `master.db`)

### `python kyouka_asset_explorer.py --resolve-alias "karyl"`
```json
{
  "original_query": "karyl",
  "normalized_query": "karyl",
  "matched_aliases": [
    "karyl"
  ],
  "expanded_terms": [
    "キャル",
    "Kyaru"
  ],
  "resolved_unit_ids": [
    106001,
    107801,
    112001,
    119601,
    121101,
    127201,
    139101,
    180601,
    907801,
    927201
  ],
  "suggested_tables": [],
  "suggested_categories": [],
  "cdn_prefixes": [],
  "glossary_hints": [],
  "variant_terms": [],
  "rarity_hint": null,
  "ambiguous": true,
  "blocked_reason": "",
  "warnings": [],
  "summary_note": "Alias resolved: \"karyl\" -> キャル, Kyaru (10 unit_ids: 106001, 107801, 112001...)",
  "has_expansion": true
}
```

### `python kyouka_asset_explorer.py --resolve-alias "s.kyouka"`
```json
{
  "original_query": "s.kyouka",
  "normalized_query": "s.kyouka",
  "matched_aliases": [
    "s.kyouka",
    "s",
    "kyouka"
  ],
  "expanded_terms": [
    "キョウカ（サマー）",
    "Kyouka (Summer)"
  ],
  "resolved_unit_ids": [
    122701
  ],
  "candidates": [
    {
      "unit_id": 122701,
      "unit_name": "Kyouka (Summer)",
      "unit_name_jp": "キョウカ（サマー）",
      "kana": "きょうか",
      "match_source": "composite_variant"
    }
  ],
  "variant_terms": [
    "サマー"
  ],
  "ambiguous": false,
  "blocked_reason": "",
  "summary_note": "Alias resolved: \"s.kyouka\" -> キョウカ（サマー） (unit_id 122701)",
  "has_expansion": true
}
```

### `python kyouka_asset_explorer.py --resolve-alias "ny peco"`
```json
{
  "original_query": "ny peco",
  "normalized_query": "ny peco",
  "matched_aliases": [
    "ny peco",
    "ny",
    "peco"
  ],
  "expanded_terms": [
    "ペコリーヌ（ニューイヤー）",
    "Pecorine (New Year)"
  ],
  "resolved_unit_ids": [
    111801
  ],
  "variant_terms": [
    "ニューイヤー"
  ],
  "ambiguous": false,
  "blocked_reason": "",
  "summary_note": "Alias resolved: \"ny peco\" -> ペコリーヌ（ニューイヤー） (unit_id 111801)",
  "has_expansion": true
}
```

### `python kyouka_asset_explorer.py --resolve-alias "guildhouse"`
```json
{
  "original_query": "guildhouse",
  "normalized_query": "guildhouse",
  "matched_aliases": [
    "guildhouse"
  ],
  "expanded_terms": [
    "room_unit_comments",
    "room_unit_comment",
    "room"
  ],
  "suggested_tables": [
    "room_unit_comments",
    "room_unit_comment"
  ],
  "suggested_categories": [
    "Guildhouse chibi chirps"
  ],
  "cdn_prefixes": [
    "vo_room_",
    "a/room"
  ],
  "glossary_hints": [
    "room: Guildhouse (Furniture & Chirping)"
  ],
  "ambiguous": false,
  "blocked_reason": "",
  "summary_note": "Alias resolved: \"guildhouse\" -> room_unit_comments, room_unit_comment (CDN: vo_room_, a/room)",
  "has_expansion": true
}
```

### `python kyouka_asset_explorer.py --resolve-alias "s"` (Short-Token / Standalone Variant Guard)
```json
{
  "original_query": "s",
  "normalized_query": "s",
  "matched_aliases": [],
  "expanded_terms": [],
  "resolved_unit_ids": [],
  "ambiguous": false,
  "blocked_reason": "standalone_variant_requires_base_unit",
  "summary_note": "",
  "has_expansion": false
}
```
