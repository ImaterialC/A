# Leave-it-to-Mimi — PR 5A Implementation Plan (Post-Worker Boss Description Formatter & `PriconneBossDescFixup` Rev 4 Alignment)

**Date:** 2026-12-25  
**Scope Split:** Extracted from PR 5 Plan Rev 3 (`ImaterialC/A@29cebfee`, Part B ONLY). Part A (zero-token materialization / regex consolidation) is explicitly split out into **PR 5B** — do NOT touch `config/pattern_rules.json`, `src/mimi/xuat/patterns.py` rule logic, or `src/mimi/workpack/materialize.py` in PR 5A.  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `8a661383a6b894019cf5029b34bf894d1371ab8c`  
**Target Branch:** `feat/bossdesc-rev4-formatter-p5a`  
**References:**
- `PriconneBossDescFixup` Rev 4 Contract & Mimi Reply: `ImaterialC/A@8c77a117a8fbede6754e836e1e19b60c9a012f02`, `ImaterialC/A@0aa2c10f0fc81a1d474c3ec0793ea8b69b3d637a`
- Original Rev 3 Combined Plan (Part B origin): `ImaterialC/A@29cebfee256359052f1c8180b8f2edcbff59bf1b`

---

## 1. Objective & Scope Boundary

Add a pure, strictly idempotent, fail-safe host-side Boss Description formatter (`src/mimi/xuat/boss_desc.py`) aligned with `PriconneBossDescFixup` Rev 4, keeping worker prompts (`protocol.py`, `worker.py`, `PROMPT.txt`, `BATCH_RULE`) **100% untouched** and JP LHS **100% verbatim**:

- **In Scope (`is_boss_description_entry()`):**
  1. `unit_enemy_data.comment`
  2. `enemy_comment_override.comment`
  3. Enemy-only `skill_data.description` (identified strictly via `context_json["is_enemy_only_skill"] is True`, matching `ownership._is_enemy_only_skill_row()` — NEVER playable/shared `skill_data.description`).
- **Explicitly Out of Scope (Honest Scope Note):**
  - Playable `skill_data.description` reused by Rev 4 Dynamic Shadows (`Units/*.txt`, `Skills_Shared.txt`) is intentionally untouched in PR 5A so normal playable skill UI descriptions do not regress globally.
  - Part A (`pattern_rules.json` / deterministic materializers / `splitter.py`) is deferred to **PR 5B**.

---

## 2. Hardened Formatter Specification (`src/mimi/xuat/boss_desc.py`)

Consolidate into three small, shared entrypoints (imported directly from `mimi.xuat.boss_desc`, optionally re-exported by `exporter.py`):
- `is_boss_description_entry(entry_or_item) -> bool`
- `format_boss_description_en(en_text: str) -> str`
- `format_boss_description_for_group(entries, en_text: str) -> str` *(group-atomic wrapper; formats ONLY when the group qualifies cleanly without mixing non-boss or RHS-strip siblings)*

### 2.1 Deterministic Pipeline Order & Guardrails (Incorporating 3-Auditor Convergence)
1. **Normalize line endings & empty check:** Return empty/whitespace-only strings unchanged; normalize `\r\n` / `\r` -> `\n`. Operate strictly on decoded EN text (never literal two-char `\n` codec text, never JP LHS).
2. **Protected-Span Whitelist Masking (NEVER protect all `[...]` brackets):**
   - Protect ONLY:
     - Numeric/named placeholders (`{\d+}`, `{playername}`, `%%`, printf `%[sdifuxX]` via `text_utils.PLACEHOLDER_RE`),
     - Unity tags (`UNITY_TAG_RE`),
     - Recognized NGUI tags using the **case-insensitive superset** from `rhs_scanner._COMBINED_TAG_RE` (covering 6/8-digit hex, `[RRGGBB,RRGGBB]` gradients, `[-]`, `[b]`/`[i]`/`[u]`/`[s]`/`[sub]`/`[sup]`/`[c]`, `[url=...]`, `[rub:...]`, `[size=...]`, and closers) — NOT the narrower case-sensitive `text_utils.NGUI_TAG_RE`,
     - Any `[[G_...]]` glossary tokens.
   - Leave structural `[Section Header]` brackets visible to the classifier.
3. **Explicit Non-CJK Punctuation Table (NO blanket `unicodedata.normalize("NFKC")`):**
   - Outside protected spans only, map proven NGUI CJK-wrap triggers using an explicit translation table: `【`->`[`, `】`->`]`, `《`->`<`, `》`->`>`, `（`->`(`, `）`->`)`, `：`->`:`, `／`->`/`, `％`->`%`, `＋`->`+`, `－`->`-`, fullwidth digits `０-９`->`0-9`, fullwidth ASCII letters if present, `\u3000`/`\u00a0`->`" "`.
4. **Line-Wise Bullet Unification (Use `[ \t]*`, NEVER `\s*` under `re.MULTILINE`):**
   - Process line-by-line so blank `\n\n` paragraph separators are NEVER swallowed.
   - Convert line-leading `[ \t]*(?:・|•|►)[ \t]*` -> `► ` (or `►` without space — note: owner's live Monster Details screenshots `Wild Gryphon` & `Venom Salamandra` already empirically verify `►` U+25BA renders crisply and wraps English cleanly on word boundaries inside the Monster Details `UILabel`! Standardize on `► ` to match Skill Effects or `►` consistently and document clearly).
   - **Safe `- ` bullet context guard:** Convert line-leading `[ \t]*- [ \t]*` -> `► ` ONLY when in bullet context (preceded by a `[Section Header]`, colon-intro line, or another bullet, OR when preceded by `\n\n` / start of a bullet list — NEVER turning a wrapped prose continuation like `Deals damage and\n- 50% TP reduction.` or negative number `-50%` into a bullet).
5. **Unwrap Prose BEFORE Final Header Classification (Guarantees Strict Idempotence on Soft-Wrapped Headers):**
   - Strip leading/trailing horizontal spaces (`[ \t]`) on ordinary prose lines (so `\u3000` indents don't leave leading spaces).
   - **Exact Unwrap Predicate:** Join consecutive non-header, non-bullet, non-tag-only, non-colon-intro prose lines separated by a **single `\n`** ONLY when the preceding line does **NOT** end with sentence-ending punctuation (`.`, `!`, `?`, `…`, `:`) — preserving intentional sentence breaks and all `\n\n` paragraph breaks.
   - **Role-Tag Line 1:** Keep known line-1 role tags (`[Physical]`, `[Magic]`, `[Support]`, `[Healer]`, `[Tank]`, `[Summon]`, `[Area]`, `[Range]`, `[Mid-range]`, `[Long-range]`, `[Obstruction]`, `[Physical Tank]`, `[Magic Tank]`) inline with the opening lore sentence (`[Physical] An evolved Petit Gryphon...`) — never adding a blank line after them or treating them as an interior section header.
   - **Structural Section Header Detection (Post-Unwrap):** Classify a standalone line as a `[Section Header]` on the **tag-masked residue** (`^\[[^\[\]]+\]$`, excluding tag-only NGUI lines and line-1 role tags). Enforce:
     - **Exactly `\n\n`** before any interior `[Section Header]` (precedence: header-before `\n\n` wins over header-after `\n`; collapses `3+` consecutive `\n` to `\n\n`).
     - **Exactly single `\n`** after a `[Section Header]` (`0` blank lines between header and first bullet/body line).
     - **Single `\n`** between consecutive bullet lines (collapsing stray blank lines between bullets in the same block).
   - Run bounded fixpoint (`<= 2` passes) or assert idempotence (`f(f(x)) == f(x)`).
6. **Fail-Safe Parity Self-Check (Do-No-Harm Guard):**
   - Restore protected spans and trim trailing spaces last.
   - Before returning, verify:
     - `Counter(extract_placeholders(formatted)) == Counter(extract_placeholders(raw))` (catches `SP％down` -> `SP%down` fabricating `%d` or `｛0｝` -> `{0}`!),
     - `Counter(extract_rich_tags(formatted)) == Counter(extract_rich_tags(raw))`,
     - `validate_rich_tag_nesting(formatted)` does not regress relative to `raw`,
     - No inline `//` comment hazard was introduced.
   - On ANY parity violation, **fail open and return `en_text` unchanged** (never blocking an import/sync/export run).

---

## 3. Clean Boundary Wiring (Closing Legacy Conflict & Sync Churn Gaps)

All 3 independent critiques flagged two critical cross-boundary traps:
- **Trap A (Shared-Key Uniformity):** Formatting per-entry inside a write boundary when a shared `key_collapsed_sha` mixes a boss-desc row with a non-boss/playable row (or an RHS-strip field) triggers `ExportConflictError` in `ownership.py`.
- **Trap B (Legacy Unformatted / Protected-Human Siblings):** `ownership.py` checks `distinct_ens` and `protected_human_conflict` on raw stored `en_text` BEFORE `exporter.py` runs.

### Minimal, Conflict-Free Wiring Strategy
1. **`src/mimi/xuat/exporter.py` (Primary Output Guard — Mandatory):**
   - Apply `format_boss_description_en()` on `base_en` for pure boss-desc `RoutedItem`s (`item_fields` eligible & `rel_path == ENEMIES_REL_PATH`) **AFTER** newline-strip check and **BEFORE** `expand_enemy_skill_slot_placeholders()`.
   - Never touch `base_jp`. Update Rev 3 -> Rev 4 docstring.
2. **`src/mimi/xuat/indexer.py` (`sync_manual_edits()` — Mandatory, ALL 3 Comparison Sites):**
   - For eligible boss-desc key groups, compute `canonical_disk_val = format_boss_description_en(cleaned_val)` and compare symmetrically (`format_boss_description_en(cand_en) == canonical_disk_val`) at **all 3 sites**: `has_matching_existing`, `has_divergent_existing`, and per-candidate `if ...: continue`.
   - Zero spurious `APPROVED/human` promotions on untouched formatted boss rows; on genuine manual edits, validate and store `canonical_disk_val` uniformly across the key group.
3. **`src/mimi/workpack/importer.py` (Group-Atomic Ingress):**
   - Evaluate eligibility **once per representative / linked-target group** (skip if mixed with non-boss or RHS-strip fields).
   - Apply after `Assignment.finish()` and `fix_name()` (outside `if local_assignment is not None` so unassigned imports are covered too), immediately before `validate_translation()`.
4. **`src/mimi/extract/global_masterdb.py` (`GLOBAL_QUALITY_FILTER_VERSION = 8`, Earlier Candidate Normalization + Group-Atomic):**
   - Only when ALL eligible/target rows in a `key_collapsed_sha` group are boss-desc entries (and none require RHS newline stripping):
     - Normalize each Global candidate BEFORE computing `distinct_raw_ens` (prevents false shared-key conflicts when two Global rows differ only by bullet/punctuation style).
     - Apply idempotently again to `chosen_en` after `apply_best_effort_glossary_swap()` and before `validate_global_translation()` / upsert.
     - Keep `APPROVED`/`human` protection strictly intact.
5. **`src/mimi/skill/state.py` (`bootstrap_from_managed_tree()` — Cheap Symmetry):**
   - For pure boss-desc `entries_by_ksha` groups, normalize `en_val` once before the `if active_global_tag:` branch (covers both Global-tagged and ordinary legacy files, rescuing legacy `・` seeds).
6. **Legacy Unformatted Sibling Safety (`ownership.py`):**
   - If a pure boss-desc `key_collapsed_sha` group contains a protected/legacy raw `- ` row alongside a newly formatted `► ` row, compare canonicalized values (`format_boss_description_en`) in the boss-desc conflict check (or perform a clean group-uniform normalization) so PR 5A **never** causes an unexpected `ExportConflictError` or `protected_human_conflict` on existing `data/mimi.db` workspaces!
7. **Rev 3 -> Rev 4 Docstring/Comment Updates:**
   - Update stale `PriconneBossDescFixup Rev 3 (allowRegex=false)` comments to Rev 4 (`ImaterialC/A@8c77a117`) in `src/mimi/config.py`, `src/mimi/xuat/patterns.py`, `src/mimi/xuat/exporter.py`, and `src/mimi/audit/boss_coverage.py`.

---

## 4. Verification Gates (Smart Agent Stop-After-Coding -> Chores Agent)

- **Smart Agent:** Implement PR 5A ONLY on `feat/bossdesc-rev4-formatter-p5a` (from `origin/main` @ `8a661383`), run `py -3.12 -m py_compile` + read-only corpus audit over all live Global boss comments (`redive_en_mask.db`) and modern multi-section boss comments (`master_cdb_derived.db`) verifying:
  - 100% idempotence (`format(format(x)) == format(x)`),
  - 0 placeholder/tag/nesting regressions,
  - Distinct standalone bracket-only lines inspected and logged,
  - Zero edits to `protocol.py`, `worker.py`, `PROMPT.txt`, `config/pattern_rules.json`, `config/default_config.json`, or `materialize.py`.
  - Publish `Mimi/Reports/2026-12-25_MIMI_PR5A_BossDesc_Formatter_Implementation.md` to `ImaterialC/A`.
- **Chores Agent:** Author lean `tests/test_pr5a_bossdesc_formatter.py` covering all edge cases (idempotence, soft-wrapped headers, `-50%` vs `- 50%` negative continuation vs legit bullets, `SP％down` placeholder-fabrication fail-open, NGUI superset `[Sub]`/`[url=...]`/gradients, `{0}` slot expansion before/after, mixed boss+non-boss key-group skip, protected-human sibling non-conflict, symmetric `sync_manual_edits()` zero false-promotion, Global v8 zero-churn second run, playable `skill_data.description` untouched), run disposable live sync/export/sync-edits in `tempfile.TemporaryDirectory()`, scoped `ruff`, full `pytest`, commit/push ONLY `feat/bossdesc-rev4-formatter-p5a`, and publish `Mimi/Reports/2026-12-25_MIMI_PR5A_BossDesc_Formatter_Verification.md`.
