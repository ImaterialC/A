# Sprint 5 Stage 1 Tempering Fix Report (2026-12-05)

- **Branch:** `feat/alias-synonym-catalog-1.0.100`
- **Previous HEAD:** `69cf0a985ff5a0439610cfde75456f7f1611f5cb`
- **New HEAD:** `8c143b7e2909cd4b8619dcd2ca114f781b437cdc`
- **Pushed to:** `origin/feat/alias-synonym-catalog-1.0.100`
- **Version:** `1.0.100` (unchanged; Stage 1 only, Stage 2 GUI untouched, not merged)

## `git diff --stat` (`69cf0a9..8c143b7`)

```text
 config/aliases.json            |   4 +-
 src/alias_catalog.py           | 125 ++++++++++++----
 src/metadata_catalog.py        | 327 +++++++++++++++++++++++++++--------------
 tests/test_alias_catalog.py    | 154 +++++++++++++++++++
 tests/test_metadata_catalog.py | 122 ++++++++++++++-
 5 files changed, 590 insertions(+), 142 deletions(-)
```

## Applied Fixes

1. **`S-06` — Safe Numeric Guard (`src/alias_catalog.py`, `src/metadata_catalog.py`)**
   - Added `_parse_ascii_int()` in `src/metadata_catalog.py` requiring `value.isascii() and value.isdigit()` with `try/except (ValueError, OverflowError)` and SQLite 64-bit signed integer range check before binding integer parameters.
   - Applied strict ASCII digit guards in `MetadataCatalog._resolve_tables()`, `MetadataCatalog._query_table_for_term()`, `MetadataCatalog.search()` (`Specific Unit (ID)`), `MetadataCatalog._search_unit_skills()`, `MetadataCatalog.story_id_type()`, `MetadataCatalog._story_annotations()`, and `AliasCatalog.resolve()`.
   - Unicode superscripts/circled/non-ASCII digits (`"²"`, `"①"`, `"٢"`, `"௨"`) no longer raise `ValueError`.

2. **`T-03` — Preserve `/` as Non-Variant Delimiter (`src/alias_catalog.py`)**
   - Removed `/` from `_TOKEN_SPLIT_RE` so CDN paths such as `"s/se_test"` and `"v/vo_cmn_103601"` are never split and misinterpreted as `s.` (Summer) or `v.` (Valentine) variant prefixes.

3. **`N-01` — Never Synthesize Nonexistent JP Variant Strings When Units Are Loaded (`src/alias_catalog.py`)**
   - In `AliasCatalog.resolve()`'s composite-variant branch, when `self._units` is non-empty and `filtered_records` is empty (and not a `★6` rarity hint), the resolver no longer fabricates `f"{base_jp}（{variant_jp}）"` and instead returns an unexpanded `AliasResolution` with `blocked_reason="no_matching_variant_in_db"`.
   - Synthetic fallback `f"{base_jp}（{variant_jp}）"` is preserved only when `not self._units` (no unit DB loaded). When DB rows match, exact DB cell strings are emitted verbatim.

4. **`N-04` / `N-05` / `N-06` & `config/aliases.json` — Macron, Kunrei, `ン`, `"ameth"`, & Exact 2-Char `"an"`**
   - Added `_MACRON_TRANSLATION` (`ā->a, ī->i, ū->u, ē->e, ō->o`) before stripping non-ASCII characters in `_fold_romaji_variants()` and `_compact_ascii_key()`.
   - Added Kunrei/digraph and syllabic `ン` folding in `_fold_romaji_variants()`: `zya/zyu/zyo/jya/jyu/jyo -> ja/ju/jo`, `sya/syu/syo -> sha/shu/sho`, `tya/tyu/tyo -> cha/chu/cho`, `di -> ji`, `du -> zu`, `ei -> e`, `mb -> nb`, `mp -> np`, `mm -> nm`, and apostrophe stripping (`jun'ichi` == `junichi`).
   - Added `"ameth"` to `"アメス"` and `"an"` to `"アン"` in `config/aliases.json` and `_BUILTIN_FALLBACK_CATALOG`.
   - Enabled exact full-key Layer 1/2 lookup for valid 2-char unit names (`"an"` -> `アン`, `"io"` -> `いお`) without allowing folded 3->2 collisions (`"re"`), substring matches, or weakening guards for `"s"`, `"ny"`, `"ky"`, `"s.ky"`, `"a.n"`.

5. **`S-04` / `S-08` — `Unit skills` Alias Support & `user_aliases.json` Hardening (`src/metadata_catalog.py`, `src/alias_catalog.py`)**
   - Wired `AliasCatalog` into `MetadataCatalog.search()` when `category == "Unit skills"`: executes literal/ID `_search_unit_skills()` first, then appends deduplicated alias-resolved unit skills (via bounded `unit_ids` lookup in `_search_unit_skills` and `expanded_terms[:MAX_ALIAS_EXPANSIONS]`) with `"Matched via alias"` metadata and returns `MetadataSearchResults(..., alias_resolution=alias_resolution)` without any Python-side literal recheck dropping alias hits.
   - Tightened `MAX_USER_ALIAS_FILE_BYTES` from `1024 * 1024` (1 MiB) to `256 * 1024` (256 KiB).

## Validation Results

- **Compile check:** `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` — exited `0`.
- **Focused suite (`tests/test_alias_catalog.py` + `tests/test_metadata_catalog.py`):** `Ran 50 tests in 7.471s` — `OK`.
- **Full suite (`python -m unittest discover -s tests -v`):** `Ran 595 tests in 132.525s` — `OK (skipped=5)` (platform-gated FIFO, symlink, and POSIX-stub tests skipped on Windows).
