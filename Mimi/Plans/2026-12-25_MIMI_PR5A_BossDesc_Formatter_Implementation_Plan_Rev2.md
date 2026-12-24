# Leave-it-to-Mimi — PR 5A Implementation Plan (Rev 2: Live-DB Hardened BossDesc Rev 4 Formatter)

**Date:** 2026-12-25  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `8a661383a6b894019cf5029b34bf894d1371ab8c`  
**Target Branch:** `feat/bossdesc-rev4-formatter-p5a`  
**Scope Split:** **PR 5A ONLY (Part B)**. Part A (finite-family deterministic materialization vs. narrow runtime regex allowlist — incorporating GPT's `ImaterialC/A@17a1c19` critique) is deferred strictly to **PR 5B**. Zero edits to `config/pattern_rules.json`, `src/mimi/workpack/materialize.py`, `src/mimi/workpack/splitter.py`, `src/mimi/ops/protocol.py`, `worker.py`, `PROMPT.txt`, or `config/default_config.json`.

**References & Audits Synthesized:**
- Lead AI PR 5A Plan (Rev 1): `ImaterialC/A@f3465e7a65f51aa5fdd30e3230deec294e917214`
- `PriconneBossDescFixup` Rev 4 Contract: `ImaterialC/A@8c77a117a8fbede6754e836e1e19b60c9a012f02`
- Independent Part B Critique (Qwen) + Live Local DB Audit (`master_cdb_derived.db`, `redive_en_mask.db`, `data/mimi.db`)

---

## 1. Live Local DB Audit Refinements on Top of PR 5A Rev 1 (`f3465e7`)

1. **7 Real Mixed Boss + Non-Boss `key_collapsed_sha` Groups Verified in Live `data/mimi.db`:**
   - 1 mixed playable + enemy `skill_data.description` group (`最も近くの味方１キャラのＴＰを小回復する。`, having BOTH `is_enemy_only_skill=False` and `True`).
   - 6 mixed `unit_enemy_data.comment` + enemy-name groups (`カオリのシャドウ`, `マコトのシャドウ`, `カスミのシャドウ`, `マホのシャドウ`, `きゅうこんちゃん`, `子フォギールナの塔`).
   - **Fix:** Group-atomic evaluation (`is_boss_description_group`) MUST inspect **all `ACTIVE` entries sharing `key_collapsed_sha`** (including siblings outside `pack.targets` in `importer.py`!) and skip formatting whenever any sibling is non-boss or RHS-strip-configured. In `exporter.py`, require BOTH `rel_path == ENEMIES_REL_PATH` AND `item_fields <= BOSS_DESC_FIELD_SPECS`.
2. **75 Real Global `- ` Bullets Follow Sentence-Ending `.` Without Blank Line or Colon (+ 2 Missing-Space Typos `unit_id=300500`):**
   - Across all `633` live Global `unit_enemy_data.comment` rows: `719` follow another bullet, `373` follow a blank line, `75` follow sentence-ending `.` (`...covers the battlefield.\n- Deals...`), `2` lack space before uppercase (`-Deals...`, `-Blinds...`), `5` are literal lone `'-'` placeholders (`206800..206804`), and **`0` follow a mid-sentence word** (e.g., `and`).
   - **Fix:** Allow `^[ \t]*-(?:[ \t]+|(?=[A-Z]))(?=\S)` as a bullet **iff** line 0, preceded by blank/bullet/header/tag-only/**sentence-ending punctuation (`.`, `!`, `?`, `…`, `:`)**, OR followed by another hyphen bullet. Catches **100% (`1,169 / 1,169`)** of real Global bullets while keeping `'-'`, `'-50%'`, and wrapped continuations (`"Deals damage and\n- 50% TP reduction."`) 100% safe.
3. **Explicit Pushback / Convergence Notes:**
   - **`ownership.py` format-aware conflict guard vs. DB backfill:** Format-aware boss-group comparison in `ownership.py` (~15 lines, purely read-only) is cleaner and safer than mutating `APPROVED`/`human` rows via a DB backfill, while `GLOBAL_QUALITY_FILTER_VERSION = 8` cleanly updates all 599+ Global rows in one sync pass.
   - **Bullet spacing (`► ` vs `►`):** Standardize on **`► `** (U+25BA + 1 ASCII space), matching Mimi's `SKILL_GUIDE_CORE` / `protocol._mechanical_normalize` and owner's live Monster Details screenshots confirming clean `►` rendering and word-boundary wrapping.
   - **`bootstrap_from_managed_tree()`:** Keep the 4-line symmetry guard so cold resets from legacy `Enemies.txt` bootstrap canonically.

---

## 2. Module & Wiring Summary

### 2.1 New Module: `src/mimi/xuat/boss_desc.py`
Exports `BOSS_DESC_COMMENT_TABLES`, `BOSS_DESC_FIELD_SPECS`, `is_boss_description_entry()`, `is_boss_description_group()`, `format_boss_description_en()`, `format_boss_description_for_group()`.
- **Pipeline order:**
  1. Empty/whitespace guard & `\r\n`/`\r` → `\n`.
  2. Protected-span whitelist masking (`[[...]]`, case-insensitive `rhs_scanner._COMBINED_TAG_RE`, `text_utils.PLACEHOLDER_RE`). Never masks ordinary `[Section Header]` brackets.
  3. Explicit non-CJK punctuation table outside protected spans (no blanket NFKC; guards `％` → `%` against fabricating `%[sdifuxX]`).
  4. Line-wise `[ \t]*` stripping + bullet unification (`・`/`•`/`►` unconditional; `- ` / `-(?=[A-Z])` context-guarded) → `► `.
  5. Mid-sentence prose unwrapping **BEFORE** final header classification (joins inline line-1 standalone role tag with prose; unwraps consecutive non-header/non-tag-only lines when previous line does not end in `.!?…:`, ensuring soft-wrapped headers like `[Triggers at 30s\nRemaining]` converge idempotently in 1 pass).
  6. Structural section-header & block spacing on tag-masked residue (`^\[[^\[\]]+(?:\[[^\[\]]+\][^\[\]]*)*\]$`, excluding tag-only NGUI lines and line-1 role tags): header-before `\n\n` wins over header-after `\n`; `0` blank lines after header or between consecutive bullets; intentional `\n\n` paragraph breaks preserved.
  7. Restore sentinels + **fail-safe parity self-check** (placeholder multiset, rich-tag multiset, tag-nesting non-regression, no new `//` line prefix, `escape_xuat_field` codec safety); on any failure, return original `en_text` unchanged.

### 2.2 Conflict-Free Wiring (6 Focused Touchpoints)
1. `src/mimi/xuat/exporter.py`: re-export `format_boss_description_en`; format `base_en` when `rel_path == ENEMIES_REL_PATH` and `item_fields <= BOSS_DESC_FIELD_SPECS` (not RHS-strip), BEFORE `expand_enemy_skill_slot_placeholders()`. Update Rev 3 → Rev 4 docstring.
2. `src/mimi/xuat/ownership.py`: format-aware `distinct_ens` and `divergent_protected` comparison strictly for pure `is_boss_description_group(full_grp, newline_strip=nl_cfg)` groups; update Rev 3 → Rev 4 comment.
3. `src/mimi/xuat/indexer.py`: symmetric `format_boss_description_en()` comparison at all 3 `sync_manual_edits()` sites (`has_matching_existing`, `has_divergent_existing`, per-candidate skip) for pure boss groups; store canonical `effective_val` on genuine edits.
4. `src/mimi/workpack/importer.py`: batched query of all `ACTIVE` siblings sharing each `pack.targets` `key_collapsed_sha` to compute group-atomic `is_boss_description_group`; apply after `Assignment.finish()` and `fix_name()` (outside `if local_assignment is not None`), before `validate_translation()`.
5. `src/mimi/extract/global_masterdb.py`: bump `GLOBAL_QUALITY_FILTER_VERSION = 8`; for pure boss groups (`is_boss_description_group(full_grp, newline_strip=nl_cfg)`), normalize PK candidates BEFORE `distinct_raw_ens`, re-apply after `apply_best_effort_glossary_swap()` before `validate_global_translation()`, and compare formatted values in `divergent_prot` while keeping protected rows untouched.
6. `src/mimi/skill/state.py`: in `bootstrap_from_managed_tree()`, normalize `en_val` once for pure boss `entries_by_ksha[ksha]` groups before `if active_global_tag:`.
7. Doc/comment-only Rev 3 → Rev 4 updates in `src/mimi/config.py`, `src/mimi/xuat/patterns.py`, `src/mimi/audit/boss_coverage.py`.

---

## 3. Verification Gates
- **Smart Agent (stop-after-coding):** `py -3.12 -m py_compile` + read-only corpus audit over all 633 live Global boss comments (`redive_en_mask.db`), modern boss comments (`master_cdb_derived.db`), 7 mixed `mimi.db` groups, and synthetic adversarial cases (100% idempotence, 0 parity regressions, distinct standalone bracket-only lines logged) + publish `Mimi/Reports/2026-12-25_MIMI_PR5A_BossDesc_Formatter_Implementation.md` to `ImaterialC/A`.
- **Chores Agent:** Author `tests/test_pr5a_bossdesc_formatter.py`, disposable live sync/export/sync-edits in `tempfile.TemporaryDirectory()`, scoped `ruff`, full `pytest`, commit/push `feat/bossdesc-rev4-formatter-p5a`, publish verification report.
