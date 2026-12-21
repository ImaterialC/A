# Global MasterDB Canonical Translation Import & Override Pipeline — Implementation Plan

- **Date:** 2026-12-21
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi` (baseline: `main` @ `40fc226`)
- **Status:** Proposed Plan (Awaiting Owner Review)

---

## Goal Description

Design and implement a canonical, deterministic **Global MasterDB translation import/override pipeline** for `ImaterialC/Leave-it-to-Mimi` using the pre-EoS Crunchyroll Global Priconne SQLite database (`D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db`), paired with the same-era Japanese MasterDB snapshot (`D:\Leave-it-to-Mimi\GlobalMasterData\20230220\redive_jp_mask10025900_CB36.db`) for exact JP-revamp drift detection.

When run, the pipeline:
1. **Overrides** untranslated, seeded, draft, flagged, stale, and AI-generated (`worker_*`, `web_ai`, `mimi_managed_bootstrap`, `priconnere_tl_seed`) MasterDB entries as canonical (`status="REVIEWED"`, `origin="global_masterdb"`) while preserving `APPROVED` / `origin="human"` protection and logging all prior values to `translation_history`.
2. **Strictly excludes** character names (governed by `glossary_v3` agreement), `skill_data.description`, and Skill Effects (`skill_action.description`, `skill_action.level_up_disp`, and `data/skill_effects/state.json`), plus any shared key whose `key_collapsed_sha` conflicts with a reserved/manual-review `glossary_v3` name.
3. **Detects JP-revamp drift** deterministically via `20230220/redive_jp_mask10025900_CB36.db` so obsolete pre-revamp Global English is never imported onto modified Live JP text.
4. **Propagates safely across exact `key_collapsed_sha` siblings** to prevent `ExportConflictError` and immediately cover thousands of post-2023 alt/event/enemy/profile rows that reuse identical JP text.
5. **Emits clean, full-line XUAT source-attribution comments** (`// (global_master.db_20230330)`) in exported `0_MasterDB/` files that are **100% compatible** with Kevga XUAT 5.2, `PriconneRe-TL`'s `validate_xunity.py`, `mimi sync-edits`, `bootstrap_from_managed_tree`, `effective-map`, `audit`, and `undo`.
6. **Requires zero SQLite schema bumps** (`mimi.db` schema remains v2).

---

## Empirical Baseline Findings (Read-Only Inspection)

### 1. Local `D:\Leave-it-to-Mimi\GlobalMasterData` Inventory
| Subdir | Filename | Size | Format | Role in Pipeline |
|---|---|---:|---|---|
| `20220510/` | `masterdata_master_0003.cdb` | 3.38 MB | Raw binary `.cdb` (`\xdaz\x00\x03...`, non-SQLite) | Legacy archive — **ignored** by SQLite importer. |
| `20230220/` | `redive_jp_mask10025900_CB36.db` | 13.92 MB | SQLite 3 (345 tables, 182 `unit_data` rows) | **Same-era JP reference snapshot** covering **19,167 / 19,177 (99.95%)** of Global EN matches — enables exact deterministic JP-revamp drift detection. |
| `20230330/` | `redive_en_mask.db` | 12.02 MB | SQLite 3 (421 tables, 150 `unit_data` rows) | **Final Global EN MasterDB (pre-EoS, 2023-03-30)** — primary canonical EN source. |

### 2. Live Overlap vs `master_cdb_derived.db` (74,649 Active Entries in `mimi.db`)
- **Total PK-matched rows in `redive_en_mask.db` across `extraction_schema.json`**: **19,177**
- **Excluded by explicit scope**:
  - Character names (`unit_data.unit_name` 148, `unit_profile.unit_name` 115, `unit_background.unit_name` 112, `event_navi_comment.character_name` 94): **469**
  - `skill_data.description`: **673** *(empirically **599 / 664 = 90.2%** drifted between 2020 JP and Live JP — validating exclusion!)*
  - `skill_action` (`description` 1,887 + `level_up_disp` 964): **2,851**
- **Eligible PK-matched Global EN rows**: **15,184**
  - Currently `UNTRANSLATED` in `mimi.db`: **14,819**
  - Currently `REVIEWED` (`origin="worker_agent"`) to override: **365** (`room_unit_comments.description` 218, `unit_comments.description` 70, `skill_data.name` 32, `unit_data`/`unit_profile`/`unit_background`/`unique_equipment_data` 45)
- **Exact `key_collapsed_sha` sibling propagation bonus** (post-2023 alts/events/items/enemies sharing identical JP text with a unique, non-conflicting Global EN entry): **+3,365 active entries** (`event_navi_comment.description` 876, `unit_enemy_data.unit_name` 413, `item_data.description` 329, `item_data.item_name` 250, `unit_profile.race` 206, `voice` 155, `favorite` 153, `guild` 152, `catch_copy` 152, `unit_enemy_data.comment` 107, `daily_mission_data.description` 100, `room_item_detail.item_detail` 92, `unit_profile.self_text` 89, `unit_background.bg_name` 62, etc.).
- **Codec / format / tag parity**: **0** codec hazards (`//`, `=`, `%3D`, `\t`, `\r`, `\\`), **0** placeholder mismatches, **0** rich-text tag mismatches across all 15,184 eligible rows.

### 3. Empirical 7-Gate `v3-safe-external-1` Validation (`glossary.json`: 348 entries)
Running Mimi's live `validate_translation` over all 15,184 eligible PK-matched Global EN rows:
- **Clean pass (0 errors, 0 soft flags)**: **14,842 (97.7%)**
- **Hard-failed (Gate 1–5 errors)**: **231 (1.5%)**
  - **228 rows** — `GLOSSARY_FORBIDDEN_SPELLING` (`enforce="error"`):
    - `ぷうきち`: `Pukichi` -> `Puukichi` (63x)
    - `キャル`: `Karyl` -> `Kyaru` (62x)
    - `キョウカ`: `Kyoka` -> `Kyouka` (49x)
    - `クウカ`/`空花`: `Kuka` -> `Kuuka` (48x)
    - `ドSさん`: `Mr. Sadist` -> `Do-S-san` (3x)
    - `騎士さん`: `Mr. Knight` -> `Kishi-san` (3x)
    - `ノウェム`: `Novem` -> `Noemu` (3x)
    - `へんたいふしんしゃさん`: `Suspicious Creep` -> `Hentai Fushinsha-san` (2x)
  - **3 rows** — `JP_LEAK`: `unit_profile.voice` = `'M・A・O'` (Pecorine's VA uses Japanese katakana middle dot `U+30FB`).
- **Soft-flagged only (`enforce="warning"`)**: **111 (0.7%)**
  - `主さま`: `My Lord` -> `Aruji-sama` (80x)
  - `お兄ちゃん`: `Bro` / `Big Bro` -> `Onii-chan` (67 hits across rows)
  - `にいちゃん`: `Big Brother` -> `Nii-chan` (1x)
- **Non-conflicting Crunchyroll terms already accepted by `glossary.json`**: `Gourmet Guild`, `Memory Shard`, `Landosol`, `Divine Amulets`, `Jewels`, `Mana`, `Union Burst` are already canonical in `glossary.json` (`enforce=None`).

### 4. Empirical JP-Revamp Drift (`20230220` Archive JP vs Live JP, Non-Excluded Fields)
- **Cosmetic-only drift** (NFKC / whitespace / ellipsis): **6 rows** (`BB団` -> `ＢＢ団`, `……` -> `…`) — Global EN remains 100% accurate.
- **Non-cosmetic / semantic drift**: **201 rows**:
  - `unit_enemy_data.comment`: **127** (rewritten Clan Battle / boss mechanics, `【特殊効果】`)
  - `unit_enemy_data.unit_name`: **27** (renamed enemies, e.g., `子フォギー前衛` `"Mini-Foggy (Vanguard)"` -> `分身体（紫）` `"Clone (Purple)"`)
  - `event_story_detail.title`: **16** (newline inserted — plus structural issue below!)
  - `unit_background.bg_name`: **8** (`_昼` / `_夜` suffix added)
  - `unit_data.comment`: **7** — **all 7 are real character kit revamps** (`100301` Rei lost counter, `101601` Suzuna crit mechanic changed, `102701` Eriko UB wording, `103601` Kyouka generic UB, `104201` Chika spirit buff added, `108101` Halloween Shinobu completely rewritten UB, `110001` Summer Suzuna removed once-per-battle limit)
  - `unit_comments.description`: **7** (6 `キミ`->`君`, 1 `出来たら`->`できたら`)
  - `item_data.description`: **4** (3 bond cakes added Character Enhancement screen; 1 `ぺコリーヌ`->`ペコリーヌ` typo fix)
  - `skill_data.name`: **3** (`オメメチャン`->`オメメちゃん`)
  - `room_unit_comments.description`: **1** (`……`->`…`), `item_data.item_name`: **1** (`ぺコリーヌ`->`ペコリーヌ`)

### 5. Empirical Shared-Key & Structural Landmines Discovered
1. **`event_story_detail.title` (212 rows)**: Live JP stores `<Event Name> オープニング` / `<Event Name> 第1話` (e.g. `ハツネのプレゼント大作戦 第1話`), whereas Global EN **strips the event name completely** and stores bare `'Opening'`, `'Episode 1'`, `'Episode 2'`! Importing these directly removes event names from JP UI story lists.
2. **113 keys shared with excluded character-name fields**: `emblem_data.emblem_name` (112 bond emblems literally named `キャル`, `クウカ`, `キョウカ`, etc.) + `unit_enemy_data.unit_name` (7) + `story_detail.title` (1) + `dear_story_detail.sub_title` (1). Importing Global `"Karyl"` on `emblem_data.emblem_name` while `unit_data.unit_name` has v3 `"Kyaru"` triggers `ExportConflictError(v3_reserved_name_conflict)`.
3. **23 internal Global EN conflicts** (same `key_collapsed_sha` with >1 EN string inside `redive_en_mask.db`): e.g. `困った時はお互いさまさま` (`"Friends Help Friends Out"` in `emblem_data` vs `"I Scratch Your Back, You Scratch Mine"` in `story_detail.sub_title`), `としでんせつ` (`"Urban Legends"` vs Crunchyroll typo `"Turban Legends"`), `ミニロボリマ` (`"Mini Robo-Lima A/B/C"`), `？？？` (`"???"` vs `"？？？"`). Writing divergent EN values for one `ksha` hard-fails export via `ExportConflictError(literal)`.
4. **Newline-stripping sync trap (`room_unit_comments.description` 464 rows, `unit_data.comment` 3 rows)**: `exporter.py` collapses `\n` -> space on `cfg.newline_strip.rhs_fields`. If raw `\n` is stored in `mimi.db` for those fields, the exported file differs from `mimi.db`, causing `sync-edits` to misclassify all 464 lines as human edits on the next touch! AI workers already strip newlines before writing to `mimi.db` (`manifest.py:234`); Global import MUST apply `collapse_rhs_newlines()` for `cfg.newline_strip.rhs_fields` at import time.

---

## Opinions, Suggestions, Alternative Approaches & Criticisms

> [!IMPORTANT]
> Below are concrete engineering criticisms and design recommendations based on our empirical inspection. Please review these before approving execution.

### 1. Criticism: **NEVER Use Inline `// (global_master.db_20230330)` Comments on `Key=Value` Lines**
Putting source attribution inline (`JP=EN // (global_master.db_20230330)`) breaks **three** systems simultaneously:
- **Kevga XUAT 5.2 (`TextHelper.ReadTranslationLineAndDecode`)**: stops scanning at `//` *without* trimming preceding whitespace — so `JP=EN // (global_master.db_20230330)` injects a **trailing space** (`"EN "`) into the in-game string (already pinned in `tests/test_phase6_regressions.py:91`).
- **`PriconneRe-TL/.agent/scripts/xunity_parser.py`**: splits on `=` and does **not** strip inline `//` comments, so `validate_xunity.py` treats `// (global_master.db_20230330)` as literal translation text (failing line-length/tag checks).
- **`src/mimi/xuat/exporter.py:_extract_projected_key_map()`**: splits on `=` without stripping inline `//`, breaking duplicate-retirement comparison.

**Recommended Format — Full-Line Transition Block Comments:**
Emit standalone full-line comments `// (global_master.db_20230330)` right under `// --- <section> ---` ONLY at source boundaries (and `// (mimi)` / `// (human)` / `// (glossary_v3)` ONLY when transitioning out of a Global block within the same section):
```text
// --- unit_comments.description ---
// (global_master.db_20230330)
お兄ちゃん、見てください！\n...=Global EN line 1
...
// (mimi)
新しく追加された台詞=Newer JP-only Mimi AI line
```
- **Zero extra comments** in sections with no Global entries (100% backward-compatible with all existing tests).
- **100% compatible** with Kevga XUAT, `validate_xunity.py`, `sync-edits`, `audit`, `simulator`, and `undo`.
- **Machine-parseable by `bootstrap_from_managed_tree`**: cold-reset bootstrap restores Global lines with `origin="global_masterdb"` instead of losing provenance!

*Alternative considered*: Section-header suffix (`// --- unit_data.comment (global_master.db_20230330) ---`). Rejected as primary mechanism because mixed sections (e.g., `Equipment.txt` with 521 Global + 964 JP-only items, or `unit_comments.description` with new post-2023 JP lines) cannot be attributed cleanly at the section header alone.

### 2. Criticism: **Exclude `event_story_detail.title` (212 rows) by Default**
Global EN drops the event name from `event_story_detail.title` (`ハツネのプレゼント大作戦 第1話` -> `'Episode 1'`). Because JP Priconne renders that field directly in story archive/unlock UI, importing bare `'Episode 1'` degrades JP UX.
- **Recommendation**: Exclude `event_story_detail.title` by default (still importing `event_story_detail.sub_title`, which has full localized titles), with an explicit opt-in `--include-event-story-titles` override.

### 3. Suggestion: **Pair `20230330/redive_en_mask.db` with `20230220/redive_jp_mask10025900_CB36.db` for Drift Detection**
Because `20230220/redive_jp_mask10025900_CB36.db` is already sitting in `GlobalMasterData/` and covers 99.95% of Global EN rows, we get **zero-heuristic, exact JP-revamp drift detection** for free — catching all 7 revamped `unit_data.comment` kits, 127 revamped `unit_enemy_data.comment` bosses, 27 renamed enemies, and 3 revamped bond cakes!
- **Enhancement**: Distinguish **cosmetic drift** (NFKC + whitespace + ellipsis) vs **semantic drift** (skipped by default and dumped to `reports/global_masterdb_import.md` for optional manual review).

### 4. Suggestion: **Glossary Conflict Policy — Auto-Normalize Mechanical `enforce="error"` Name Spellings + `M・A・O`, Skip Honorific Soft-Warnings**
- **228 hard errors** are 97% pure mechanical character-name romanization differences (`Karyl`->`Kyaru`, `Kyoka`->`Kyouka`, `Kuka`->`Kuuka`, `Pukichi`->`Puukichi`, `Novem`->`Noemu`). Replacing exact word-boundary `avoid` tokens for `category == "character"` and unambiguous proper-noun `enforce="error"` rules (plus `M・A・O` -> `M.A.O`) and re-running full 7-gate validation recovers **~223 of 231** hard-failed rows cleanly while keeping Global's prose intact and 100% glossary-compliant.
- **111 soft warnings** (`My Lord` -> `Aruji-sama` [80], `Big Bro`/`Bro` -> `Onii-chan` [67]): I recommend **skipping** them by default (letting Mimi AI translate those 111 lines in authentic Fan-TL voice with `Aruji-sama` / `Onii-chan`, avoiding clumsy regex-swapped English AND avoiding the cold-bootstrap `WarningAck` loss trap where `bootstrap_from_managed_tree` runs with `ack_warnings=False`). However, we will expose `--glossary-policy {strict,autofix_names,accept_warnings}` so you can switch policies cleanly without code changes.
- **Minor nuance**: Notice `unit_profile.race` in Global EN is lowercase (`'beastfolk'`, `'humanfolk'`, `'elvenfolk'`) and `unit_profile.favorite` is lowercase (`'helping others, cheering'`). This matches official Global UI styling cleanly; keep verbatim.

### 5. Suggestion: **Key-Group Atomic Resolution & `key_collapsed_sha` Propagation**
Because `resolve_corpus_ownership()` hard-fails on ANY two eligible entries sharing a `key_collapsed_sha` with divergent `en_text`:
- Resolving and committing Global imports **per `key_collapsed_sha` group** (propagating a unique, clean Global EN value to all non-excluded active siblings in that `ksha` group) is **both safer** (eliminates `ExportConflictError` on shared keys with existing AI rows or future AI workpacks) **and saves ~3,365 AI translations** across post-2023 alts/events/items/enemies!
- Any `ksha` group with: (a) >1 distinct Global EN value (the 23 internal Global conflicts), (b) a conflicting protected `APPROVED`/`human` sibling, or (c) a conflicting `glossary_v3` reserved/manual-review name constraint is **skipped atomically** and reported in `reports/global_masterdb_import.md`.

### 6. Suggestion: **Use `status="REVIEWED"` + `origin="global_masterdb"` (Not `APPROVED`)**
- `status="REVIEWED"` + `origin="global_masterdb"` already satisfies `min_status="REVIEWED"` export, counts as done in `compute_ordinary_mimi_delta()`, is excluded from `split_workpacks()` / `auto-start`, and prioritizes finishing the 115 Global units' remaining `skill_data.description` + `skill_effects` via `in_progress_units`.
- Unlike `APPROVED`, it keeps `APPROVED` strictly reserved for human-verified edits (`sync-edits` / `approve`) and allows idempotent re-imports if you later tweak `--glossary-policy` or drop in an updated DB!

---

## User Review Required & Open Questions

> [!WARNING]
> Please confirm your preferences on these 4 design decisions before we begin implementation. Our proposed defaults are marked **(Recommended)**.

1. **Glossary / Crunchyroll Conflict Policy (`--glossary-policy`)**:
   - **(Recommended) `autofix_names`**: Deterministically normalize mechanical `enforce="error"` proper-noun spellings (`Karyl`->`Kyaru`, `Kyoka`->`Kyouka`, `Kuka`->`Kuuka`, `Pukichi`->`Puukichi`, `Novem`->`Noemu`, plus `M・A・O`->`M.A.O`), re-validate all 7 gates, and **skip** the 111 honorific `enforce="warning"` rows (`My Lord` / `Big Bro` / `Bro`) so Mimi AI translates them with `Aruji-sama` / `Onii-chan`.
   - *Alt A (`strict`)*: Skip all 231 hard-failed + 111 soft-flagged rows untouched (14,842 clean rows imported verbatim).
   - *Alt B (`accept_warnings`)*: Like `autofix_names`, PLUS auto-acknowledge the 111 `My Lord`/`Big Bro`/`Bro` rows with a valid `WarningAck` (importing Global verbatim for Kokkoro/Akari/Shizuru; note: cold-reset bootstrap from `0_MasterDB/` would need an explicit Global-tag warning-ack bypass or re-running `import-global`).

2. **`event_story_detail.title` (212 rows where Global omits event name: `'Episode 1'` vs JP `'ハツネのプレゼント大作戦 第1話'`)**:
   - **(Recommended)** Exclude `event_story_detail.title` by default (keep `event_story_detail.sub_title` included; opt-in flag `--include-event-story-titles`).
   - *Alt*: Include `event_story_detail.title` from Global anyway.

3. **`auto-sync` Integration (`global_masterdb.auto_import_on_sync`)**:
   - **(Recommended)** Support both an explicit `mimi import-global` CLI command AND optional `auto_import_on_sync: true` in `local_config.json` so `auto-sync` / `mimi.bat` automatically re-applies Global overrides idempotently whenever `master_cdb_derived.db` or `glossary.json` updates (skipping immediately via SHA-256 fingerprint in `meta['global_masterdb_last_import']` when unchanged).
   - *Alt*: Strictly manual CLI (`mimi import-global`) only, never invoked by `auto-sync`.

4. **XUAT Source-Attribution Comment Format**:
   - **(Recommended)** Standalone full-line transition comment `// (global_master.db_20230330)` below `// --- <section> ---` (transitioning to `// (mimi)` / `// (human)` / `// (glossary_v3)` only if a section mixes Global and non-Global lines; zero extra comments in non-Global sections).
   - *Alt*: Also add `sources=global_master.db_20230330` metadata token to line 1 `// [mimi:managed] ...` header.

---

## Architecture Overview

```mermaid
flowchart TD
    A["Global EN SQLite<br/>20230330/redive_en_mask.db<br/>(read-only)"] --> C["global_masterdb.py<br/>import_global_masterdb()"]
    B["Archive JP SQLite (optional)<br/>20230220/redive_jp_mask10025900_CB36.db<br/>(read-only)"] --> C
    D["mimi.db ACTIVE entries<br/>+ glossary_v3 / v2"] --> C

    C --> C1["1. Scope Filter<br/>Exclude char names, skill_data.description,<br/>skill_action.*, event_story_detail.title"]
    C1 --> C2["2. JP-Revamp Drift Gate<br/>EXACT / COSMETIC -> keep<br/>SEMANTIC_DRIFT -> skip + report"]
    C2 --> C3["3. Normalizer & 7-Gate Validator<br/>collapse_rhs_newlines on rhs_fields<br/>Optional autofix_names + M.A.O<br/>validate_translation (Gates 1-7)"]
    C3 --> C4["4. Atomic key_collapsed_sha Grouping<br/>Skip internal conflicts (23 keys)<br/>Skip protected human/APPROVED conflicts<br/>Respect v3 reserved/manual-review names<br/>Propagate clean EN to siblings (+3,365)"]
    C4 --> E["Commit to mimi.db<br/>status='REVIEWED'<br/>origin='global_masterdb'<br/>origin_ref='global_master.db_20230330:...'<br/>(prior values -> translation_history)"]
    C4 --> R["reports/global_masterdb_import.{json,md}"]

    E --> F["ownership.py + exporter.py<br/>RoutedItem.source_attribution<br/>Full-line '// (global_master.db_20230330)'"]
    F --> G["0_MasterDB/*.txt<br/>100% Kevga XUAT + validate_xunity<br/>+ sync-edits + undo compatible"]
    G --> H["state.py bootstrap_from_managed_tree()<br/>Parses '// (global_master.db_...)'<br/>Restores origin='global_masterdb'"]
```

---

## Proposed Changes

### 1. Configuration & Safety Guards

#### [MODIFY] `src/mimi/config.py`
Add `GlobalMasterDbConfig` dataclass and merge it in `load_config()`:
- `DEFAULT_GLOBAL_EXCLUDE_FIELDS`:
  ```python
  DEFAULT_GLOBAL_EXCLUDE_FIELDS: tuple[str, ...] = (
      "unit_data.unit_name",
      "unit_profile.unit_name",
      "unit_background.unit_name",
      "event_navi_comment.character_name",
      "seven_navi_comment.character_name",
      "caravan_navi_comment.character_name",
      "skill_data.description",
      "skill_action.description",
      "skill_action.level_up_disp",
      "event_story_detail.title",  # pending user confirmation on Open Question #2
  )
  ```
- `GlobalMasterDbConfig`:
  ```python
  @dataclass(slots=True)
  class GlobalMasterDbConfig:
      en_db_path: Path | None = None
      jp_ref_db_path: Path | None = None
      source_tag: str = ""
      glossary_policy: str = "autofix_names"  # strict | autofix_names | accept_warnings
      exclude_fields: tuple[str, ...] = DEFAULT_GLOBAL_EXCLUDE_FIELDS
      propagate_shared_keys: bool = True
      skip_semantic_drift: bool = True
      auto_import_on_sync: bool = False
  ```
- Support env vars `MIMI_GLOBAL_EN_DB`, `MIMI_GLOBAL_JP_REF_DB`, `MIMI_GLOBAL_SOURCE_TAG`.
- Validate `glossary_policy in ("strict", "autofix_names", "accept_warnings")` and `exclude_fields` format (`"table.field"`).

#### [MODIFY] `config/default_config.json`
Add a clean default `"global_masterdb"` block with `en_db_path: ""`, `jp_ref_db_path: ""`, `source_tag: ""`, `glossary_policy: "autofix_names"`, `propagate_shared_keys: true`, `skip_semantic_drift: true`, `auto_import_on_sync: false`.

#### [MODIFY] `src/mimi/ops/manifest.py`
Include `cfg.global_masterdb.en_db_path` and `cfg.global_masterdb.jp_ref_db_path` in `_protected_paths(cfg)` so workspace/dispatch paths can never overlap Global MasterDB inputs.

---

### 2. Core Global MasterDB Importer Engine

#### [NEW] `src/mimi/extract/global_masterdb.py`
Self-contained, read-only-source import engine with clear constants and typed dataclasses:
- **Constants**:
  - `GLOBAL_MASTERDB_ORIGIN = "global_masterdb"`
  - `GLOBAL_IMPORT_META_KEY = "global_masterdb_last_import"`
  - `GLOBAL_SOURCE_TAG_RE = re.compile(r"^global_master\.db_[A-Za-z0-9._-]+$")`
- **Source Tag Derivation**: `derive_global_source_tag(en_db_path: Path, explicit_tag: str = "") -> str`
  - If `explicit_tag` is provided, validate safe characters (no whitespace, no `//`, no `)` or `=`).
  - Otherwise, if `en_db_path.parent.name` matches `^\d{8}$` (e.g. `20230330`), return `f"global_master.db_{en_db_path.parent.name}"` -> `"global_master.db_20230330"`.
  - Fallback: `f"global_master.db_{sanitize_filename(en_db_path.stem, 'snapshot')}"`.
- **Cosmetic Drift Classifier**: `classify_jp_drift(archive_jp: str, live_jp: str) -> Literal["EXACT", "COSMETIC", "SEMANTIC"]`
  - `EXACT` if `archive_jp == live_jp`.
  - `COSMETIC` if `norm_cosmetic(archive_jp) == norm_cosmetic(live_jp)` where `norm_cosmetic` applies `unicodedata.normalize("NFKC", s)`, strips whitespace, and folds `…+` -> `…`.
  - Otherwise `SEMANTIC`.
- **Safe Proper-Noun Normalizer** (used ONLY when `glossary_policy in ("autofix_names", "accept_warnings")`):
  - For `unit_profile.voice` when `en_text == "M・A・O"`, normalize `・` -> `.` (`"M.A.O"`).
  - After running `validate_translation`, if `errors` consists ONLY of `GLOSSARY_FORBIDDEN_SPELLING` findings whose glossary entry is an unambiguous proper noun (`category == "character"` or non-honorific proper-noun nickname like `ぷうきち`, `ノウェム`):
    - Apply exact word-boundary replacement (`_compile_v3_avoid_pattern`) substituting `recommended_en`.
    - **Re-run full 7-gate `validate_translation` from scratch** on the normalized string; accept ONLY if re-validation passes cleanly (zero remaining hard errors).
    - Record `{"global_normalized_terms": [...]}` in `validation_json` for full auditability.
- **Atomic `key_collapsed_sha` Group Resolution** (`import_global_masterdb(...) -> GlobalImportResult`):
  1. Enforce read-only safety: `open_readonly_sqlite(en_db_path, copy_snapshot=copy_snapshot)` and optional `open_readonly_sqlite(jp_ref_db_path, copy_snapshot=copy_snapshot)`.
  2. Enforce snapshot profile agreement (`require_workspace_snapshot_profile` for v3/v2).
  3. Load all `ACTIVE` entries + current `translations` from `mimi.db`, grouped by `key_collapsed_sha` (`full_ksha_groups`).
  4. For v3 workspaces, parse `V3NameEntryMeta` and compute `summarize_v3_key_name_constraints(grp, meta_by_eid)` per `ksha` group (identical to `seeder.py` and `ownership.py`).
  5. Load Global EN rows (and optional Archive JP rows) for every schema table present in `en_db_path` whose PK columns exist, using `format_record_key` + `decode_db_text(..., decode_literal_newline=...)`.
  6. For each `ksha` group:
     - Collect PK-matched Global candidates from non-excluded entries in the group.
     - Apply `collapse_rhs_newlines()` if `newline_strip.should_strip_rhs(source_table, field_path)`.
     - Check JP-revamp drift (if `jp_ref_db_path` provided): skip candidates with `SEMANTIC` drift (when `skip_semantic_drift=True`), recording them in `skipped_semantic_drift` report list.
     - If remaining PK-matched Global candidates in this `ksha` have **>1 distinct normalized EN value**: skip the entire `ksha` group (`skipped_shared_key_conflict`), recording all conflicting values & record keys in the report.
     - Validate the single candidate EN value against **every target entry** in the `ksha` group (PK-matched entries, plus non-excluded siblings if `propagate_shared_keys=True`):
       - Check v3 name constraints (`manual_review_entry_ids` -> skip; `reserved_candidates` disagreeing with candidate -> skip).
       - Check protected rows (`is_protected_translation(...)` with a different `en_text` anywhere in the `ksha` group -> skip entire group unless `force_overwrite_protected=True`).
       - Run `validate_translation` (with optional `autofix_names` pass and optional `ack_warnings` for `accept_warnings`). If ANY target in the group fails hard gates (or unacknowledged soft warnings when `glossary_policy != "accept_warnings"`), skip the group cleanly and record in report.
     - Stage writes for all target entries in the group whose `(status, origin, origin_ref, source_sha256, en_text)` is not already identical (skipping `already_current` for true idempotency).
  7. Unless `dry_run=True`, execute a **single atomic SQLite transaction**:
     - For each staged entry: call `store.upsert_translation(..., status="REVIEWED", origin=GLOBAL_MASTERDB_ORIGIN, origin_ref=ref, validation=val_dict, allow_overwrite_protected=force_overwrite_protected)` — automatically preserving every overridden AI/seeded translation in `translation_history`!
     - If `glossary_policy == "accept_warnings"` produced `WarningAck`s, persist them via `save_warning_ack(conn, ack)`; otherwise clear any stale `warning_ack` via `delete_warning_ack(conn, eid)`.
     - Record import provenance fingerprint JSON in `meta['global_masterdb_last_import']`.
  8. Write `reports/global_masterdb_import.json` and `reports/global_masterdb_import.md` (when `reports_dir` is provided).

---

### 3. XUAT Ownership, Exporter & Source-Attribution Comments

#### [MODIFY] `src/mimi/xuat/ownership.py`
- Extend the `all_rows` SELECT query to also select `t.origin_ref AS tl_origin_ref`.
- Add `source_attribution: str = ""` to `RoutedItem`.
- Add helper `_resolve_source_attribution(eligible_rows: list[dict[str, Any]]) -> str`:
  - If all eligible rows have `origin == "global_masterdb"` and share one valid tag prefix in `origin_ref`, return that tag (e.g. `"global_master.db_20230330"`).
  - If `"human"` in origins: return `"human"`.
  - If all eligible rows have `origin == V3_DETERMINISTIC_ORIGIN`: return `"glossary_v3"`.
  - Otherwise return `"mimi"`.

#### [MODIFY] `src/mimi/xuat/exporter.py`
- Inside `build_export_plans()`, track `section_has_global: bool` and `current_source_attr: str` per section (resetting on each new `// --- <section> ---`):
  - Emit `// (global_master.db_20230330)` when entering a Global block.
  - Emit `// (mimi)` / `// (human)` / `// (glossary_v3)` ONLY when transitioning *out* of a Global block within the same section.
  - Sections with zero Global entries emit zero extra comments (100% backward-compatible).
- Upgrade `_extract_projected_key_map()` to decode lines via `parse_xuat_line()` instead of naive `split("=", 1)`.

---

### 4. Cold-Reset Bootstrap Compatibility

#### [MODIFY] `src/mimi/skill/state.py`
In `bootstrap_from_managed_tree()`:
- Parse `SOURCE_ATTR_RE = re.compile(r"^//\s*\((global_master\.db_[A-Za-z0-9._-]+|mimi|human|glossary_v3)\)\s*$")` and reset on `// --- ... ---` section headers.
- When restoring ordinary entries under an active `global_master.db_*` comment, restore `origin = GLOBAL_MASTERDB_ORIGIN` and `origin_ref = f"{active_source_tag}:bootstrap:{rel}"`.

---

### 5. CLI & Auto-Flow Integration

#### [MODIFY] `src/mimi/cli.py`
- Add `"import-global"` to `_DUAL_PROFILE_SNAPSHOT_COMMANDS`.
- Register `mimi import-global` with `--global-en-db`, `--global-jp-ref-db`, `--source-tag`, `--glossary-policy`, `--include-event-story-titles`, `--no-propagate-shared-keys`, `--allow-semantic-drift`, `--force-overwrite-protected`, `--dry-run`, `--copy-snapshot`.
- Guard active dispatches (`guard_active_dispatch`), acquire `operation_lock`, and include Global DB paths in `assert_workspace_not_aliasing_sources(...)`.

#### [MODIFY] `src/mimi/ops/auto_flow.py`
- In `auto_sync()`: when `cfg.global_masterdb.auto_import_on_sync` is True and `en_db_path` exists (and no active dispatch is open), check `meta['global_masterdb_last_import']` fingerprint and re-apply idempotently when DB/glossary/policy changes. Surface concise Global import summary in `_print_banner()`.

---

## Verification Plan

### Automated Tests (`pytest`)
Add `tests/test_global_masterdb_import.py` covering:
1. Scope exclusions (character names, `skill_data.description`, `skill_action.*`, `event_story_detail.title`, untouched `skill_effects/state.json`).
2. Canonical override of `UNTRANSLATED`/`SEEDED`/`DRAFT`/`FLAGGED`/`STALE`/`REVIEWED` (`worker_agent`) + `translation_history` logging + strict protection of `APPROVED`/`human` + active-dispatch guard + aliasing guard.
3. JP-revamp drift detection (`EXACT`, `COSMETIC`, `SEMANTIC` skip vs `--allow-semantic-drift`).
4. Glossary conflict policies (`strict`, `autofix_names` with `Karyl`/`Kyoka`/`Kuka`/`Pukichi`/`M・A・O`, `accept_warnings` with `WarningAck`).
5. Shared-key safety (internal Global conflicts skipped, v3 reserved-name collisions skipped/aligned, partial-coverage `ksha` sibling propagation preventing `ExportConflictError`).
6. `newline_strip.rhs_fields` collapse at import time + `sync-edits` non-spurious round-trip.
7. XUAT source-attribution comments across pure Global, pure non-Global, and mixed sections + full compatibility with `parse_xuat_line`, `simulate_xuat_load`, `sync_manual_edits`, `audit_priconnere_tl`, `undo_run`, and `bootstrap_from_managed_tree` provenance restoration.
8. Idempotency & `--dry-run` zero-mutation guarantee.

Commands:
```powershell
pytest tests/test_global_masterdb_import.py -q
pytest -q
```

### Manual Verification
1. Dry-run against live `D:\Leave-it-to-Mimi\data\mimi.db` using `20230330/redive_en_mask.db` + `20230220/redive_jp_mask10025900_CB36.db`, inspecting `reports/global_masterdb_import.md`.
2. Apply import -> `mimi export --stage` -> `mimi effective-map --staged` -> validate staged `0_MasterDB/` samples with `C:\[Gacha]\PriconneRe-TL\.agent\scripts\validate_xunity.py`.
