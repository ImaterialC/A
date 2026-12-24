# Leave-it-to-Mimi — PR 5A Implementation Report (Post-Worker Boss Description Formatter & `PriconneBossDescFixup` Rev 4 Alignment)

**Date:** 2026-12-25  
**Branch:** `feat/bossdesc-rev4-formatter-p5a` (branched cleanly from `origin/main` @ `8a661383a6b894019cf5029b34bf894d1371ab8c`, uncommitted for Chores Agent verification & commit)  
**Plan:** `Mimi/Plans/2026-12-25_MIMI_PR5A_BossDesc_Formatter_Implementation_Plan_Rev2.md` (`ImaterialC/A@cfa6ec4c`)  
**Scope:** PR 5A ONLY (Part B). `protocol.py`, `worker.py`, `PROMPT.txt`, `config/pattern_rules.json`, `materialize.py`, `splitter.py`, `SCHEMA_VERSION = "2"`, and pre-existing local `config/default_config.json` were kept 100% untouched.

---

## 1. Summary of Changes

### New Module
- **`src/mimi/xuat/boss_desc.py`**:
  - `is_boss_description_entry()` — strictly matches `unit_enemy_data.comment`, `enemy_comment_override.comment`, and enemy-only `skill_data.description` (`context_json["is_enemy_only_skill"] is True`; never playable/shared `skill_data.description`).
  - `is_boss_description_group()` — group-atomic check requiring every active sibling in a `key_collapsed_sha` group to be boss-desc eligible and non-RHS-strip-configured.
  - `format_boss_description_en()` — pure, strictly idempotent, fail-open formatter:
    - Whitelist protected-span masking using native regex flags for `[[...]]` tokens, `rhs_scanner._COMBINED_TAG_RE` (case-insensitive Unity/NGUI superset), and `text_utils.PLACEHOLDER_RE` (`{0}`, `%s`, etc.) — never masking ordinary `[Section Header]` brackets.
    - Explicit non-CJK punctuation & fullwidth ASCII map (no blanket NFKC).
    - Line-wise `[ \t]*` bullet unification (`・`, `•`, `►` unconditional; `- ` / `-(?=[A-Z])` context-guarded against negative-number continuations and lone `'-'` placeholders) → `► ` (matching Mimi's existing `SKILL_GUIDE_CORE` / `protocol.py` bullet convention).
    - Mid-sentence prose unwrapping BEFORE final header classification + Step 2b post-unwrap hyphen-bullet re-check (guarantees 1-pass idempotence even on soft-wrapped headers like `[Triggers at 30s\nRemaining]\n- ...`).
    - Structural section-header spacing on tag-stripped residue (`header-before \n\n` wins over `header-after \n`; `0` blank lines after header or between consecutive bullets; intentional `\n\n` breaks preserved; line-1 role tags kept inline).
    - Fail-safe parity guard returning original `en_text` unchanged on any placeholder, rich-tag, tag-nesting, `//` comment-prefix, or `escape_xuat_field` regression.
  - `format_boss_description_for_group()` — convenience group-atomic wrapper.

### Conflict-Free Wiring & Rev 4 Comment Updates
- **`src/mimi/xuat/exporter.py`**: Re-exports `format_boss_description_en`; formats `base_en` for pure boss-desc `RoutedItem`s (`rel_path == ENEMIES_REL_PATH` and `item_fields <= BOSS_DESC_FIELD_SPECS`, non-RHS-strip) BEFORE `expand_enemy_skill_slot_placeholders()`. JP LHS 100% untouched. Updated Rev 3 → Rev 4 docstring.
- **`src/mimi/xuat/ownership.py`**: Added format-aware `distinct_ens` and `divergent_protected` comparison strictly for pure `is_boss_description_group(full_grp, newline_strip=nl_cfg)` groups so legacy unformatted `- ` / protected-human rows never trigger false `ExportConflictError` / `protected_human_conflict` (cleaner and safer than a DB backfill mutating protected rows). Updated Rev 3 → Rev 4 comment.
- **`src/mimi/xuat/indexer.py`**: Symmetric `format_boss_description_en()` comparison across all 3 `sync_manual_edits()` sites (`has_matching_existing`, `has_divergent_existing`, per-candidate skip) for pure boss groups; stores canonical `effective_val` on genuine edits.
- **`src/mimi/workpack/importer.py`**: Batched query of all `ACTIVE` siblings sharing each `pack.targets` `key_collapsed_sha` to compute group-atomic `boss_group_by_ksha`; formats after `Assignment.finish()` and `fix_name()` (outside `if local_assignment is not None`), before `validate_translation()`.
- **`src/mimi/extract/global_masterdb.py`**: Bumped `GLOBAL_QUALITY_FILTER_VERSION = 8`; for pure boss groups, normalizes PK candidates BEFORE `distinct_raw_ens`, re-applies after `apply_best_effort_glossary_swap()` before `validate_global_translation()`, and compares formatted values in `divergent_prot` while preserving protected rows untouched.
- **`src/mimi/skill/state.py`**: In `bootstrap_from_managed_tree()`, normalizes `en_val` once for pure boss `entries_by_ksha[ksha]` groups before `if active_global_tag:`.
- **`src/mimi/config.py`, `src/mimi/xuat/patterns.py`, `src/mimi/audit/boss_coverage.py`**: Comment/docstring-only Rev 3 → Rev 4 updates.

---

## 2. Read-Only Verification Results

- **`py -3.12 -m py_compile`:** `PASS` across all 10 new/modified Python files.
- **Live Global Boss Comments (`redive_en_mask.db`, 633 non-empty `unit_enemy_data.comment` rows):**
  - Changed by formatter: `415 / 633`
  - Idempotence failures (`format(format(x)) != format(x)`): **`0`**
  - Parity guard failures / regressions: **`0`**
  - Hyphen bullets converted: **`1,169 -> 1,169` `► ` bullets** (`1,167` `- ` + `2` `-Deals`/`-Blinds` on `unit_id=300500`; `0` remaining hyphen bullets; all `5` lone `'-'` placeholders preserved untouched)
  - Distinct standalone bracket-only lines in Global EN: `[Battlefield Event]` (`3`)
- **Live Derived DB (`master_cdb_derived.db`, `unit_enemy_data.comment` + `enemy_comment_override.comment`):**
  - Distinct standalone `【...】` header lines observed: `60` (top: `【スキル１】` 662, `【特殊効果】` 661, `【ユニオンバースト】` 604, `【スキル２】` 393, `【スキル３】` 152, `【通常攻撃】` 83, `【召喚体スキル１】` 27, `【残り時間30秒で発動】` 26, `【スキル４】` 25, `【ＨＰ40％以下時発動】` 21, `【ＨＰ50％以下時発動】` 16, `【全ターゲットブレイク時発動】` 15, etc.)
- **Live `data/mimi.db` Mixed Group Safety Check:**
  - Total boss-desc `key_collapsed_sha` groups: `1,874` → `1,867` pure boss (`True`), **`7` mixed boss+non-boss (`False`, safely skipped)** (1 mixed playable+enemy `skill_data.description`, 6 `unit_enemy_data.comment`+enemy-name groups).
- **Synthetic Adversarial Edge Cases (15 / 15 PASS):** negative continuation (`Deals damage to all enemies and\n- 50% TP reduction.`), `-50%` token, legit `- 50% DEF` bullet, `SP％down` placeholder-fabrication fail-open, soft-wrapped header (`[Triggers at 30s\nRemaining]\n- ...` 1-pass idempotent), nested bracket header, colorized header, standalone NGUI tag lines, line-1 role tag inline, consecutive headers, `[Skill {0}]` + `expand_enemy_skill_slot_placeholders()`, lone `'-'`, NGUI `[url=...]`, and `／／` comment-prefix fail-open.

### Unverified (Deferred to Chores Agent)
- Unit test suite authoring (`tests/test_pr5a_bossdesc_formatter.py`), full `pytest`, scoped `ruff`, disposable live sync/export/`sync-edits` integration run in `tempfile.TemporaryDirectory()`, and `git commit`/`git push`.

---

## [HANDOFF: READY FOR TESTING & CHORES]
- **Changes:** `src/mimi/xuat/boss_desc.py` (new: `is_boss_description_entry`, `is_boss_description_group`, `format_boss_description_en`, `format_boss_description_for_group`); wiring in `src/mimi/xuat/{exporter,ownership,indexer}.py`, `src/mimi/workpack/importer.py`, `src/mimi/extract/global_masterdb.py` (`GLOBAL_QUALITY_FILTER_VERSION = 8`), `src/mimi/skill/state.py`; Rev 4 comment-only updates in `src/mimi/config.py`, `src/mimi/xuat/patterns.py`, `src/mimi/audit/boss_coverage.py`.
- **Test Focus:** Idempotence, soft-wrapped headers (`[Triggers at 30s\nRemaining]\n- ...`), `-50%` vs wrapped `- 50%` continuation vs legit `- ` / `-Deals` bullets, `SP％down` fail-open parity, NGUI superset (`[FF0000,00FF00]`, `[url=...]`, `[-]`) & Unity `<color=...>`, `{0}` slot expansion after formatting, mixed boss+non-boss & RHS-strip group skip (including `importer.py` DB-wide sibling check), `ownership.py` legacy unformatted/protected-human sibling non-conflict, `sync_manual_edits()` zero false-promotion across all 3 sites, Global v8 zero-churn second run, `bootstrap_from_managed_tree()`, and playable `skill_data.description` untouched.
- **Remaining Chores:** Author `tests/test_pr5a_bossdesc_formatter.py`, run disposable live sync/export/`sync-edits` in `tempfile.TemporaryDirectory()`, run scoped `ruff` + full `pytest` (preserving pre-existing dirty `config/default_config.json`), `git diff --cached --check`, commit & push ONLY `feat/bossdesc-rev4-formatter-p5a`, and publish `Mimi/Reports/2026-12-25_MIMI_PR5A_BossDesc_Formatter_Verification.md` to `ImaterialC/A`.
