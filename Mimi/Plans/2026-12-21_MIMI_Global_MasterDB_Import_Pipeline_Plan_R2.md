# Global MasterDB Canonical Translation Import & Override Pipeline — Lean Implementation Plan (R2)

- **Date:** 2026-12-21
- **Baseline Repo:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `40fc226e903ffe34cbb5df84102f7d1e3ccb046c`)
- **Supersedes:** `ImaterialC/A@c4ea48c` (`2026-12-21_MIMI_Global_MasterDB_Import_Pipeline_Plan.md`)
- **Status:** Revised Lean Plan (Awaiting Owner Approval)

---

## Goal Description

Implement a lean, deterministic **Global MasterDB translation import & override pipeline** using `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` (final pre-EoS Global EN SQLite) paired with `D:\Leave-it-to-Mimi\GlobalMasterData\20230220\redive_jp_mask10025900_CB36.db` (same-era JP reference SQLite for exact JP-revamp drift detection).

Refinements from owner & Head Web AI review:
1. **Simple import-then-swap with Global fallback** (eliminates the 3-mode `--glossary-policy` matrix and `WarningAck` ceremony).
2. **Global-only standalone XUAT attribution comments** (`// (global_master.db_20230330)` only; zero `// (mimi)`, `// (human)`, or `// (glossary_v3)` comments anywhere in `0_MasterDB/`).

Core behavior:
1. **Canonical override**: Imports eligible Global EN rows as `status="REVIEWED"`, `origin="global_masterdb"`, `origin_ref="global_master.db_20230330:<table:rk:field>"`, overriding `UNTRANSLATED`, `SEEDED`, `DRAFT`, `FLAGGED`, `STALE`, and AI/bootstrap rows (`worker_*`, `web_ai`, `mimi_managed_bootstrap`, `priconnere_tl_seed`) while preserving prior values in `translation_history` and strictly protecting `APPROVED` / `origin="human"` translations.
2. **Strict scope exclusions**: Excludes character names (`unit_data.unit_name`, `unit_profile.unit_name`, `unit_background.unit_name`, `*_navi_comment.character_name`), `skill_data.description`, `skill_action.*` (`description`, `level_up_disp`), `data/skill_effects/state.json`, and `event_story_detail.title` (by default, opt-in via `--include-event-story-titles`).
3. **JP-revamp drift gate**: Skips `SEMANTIC` JP drift vs `20230220/redive_jp_mask10025900_CB36.db` (7 revamped `unit_data.comment` kits, 127 revamped boss comments, 27 renamed enemies, 3 revamped bond cakes), while allowing `EXACT` and `COSMETIC` (NFKC / whitespace / ellipsis) matches. Future Cygames revamps/6★/UE updates naturally mark affected rows `STALE` on `extract` for AI re-translation.
4. **Best-effort glossary swap with Global fallback**: Normalizes `M・A・O` → `M.A.O`, collapses newlines on `cfg.newline_strip.rhs_fields`, then runs a single best-effort word-boundary swap of `enforce="error"` glossary `avoid` terms → preferred EN (longest-first so `Karyl`→`Kyaru`, `Kyoka`→`Kyouka`, `Kuka`→`Kuuka`, `Pukichi`→`Puukichi`, `Novem`→`Noemu`, `Mr. Sadist`→`Do-S-san`, `Mr. Knight`→`Kishi-san` normalize automatically). If a swap does not apply, breaks a technical guard, or leaves Global honorific wording (`My Lord`, `Big Bro`, `Bro`), **fall back to the Global text and keep it** — never dropping Global rows back into the AI queue over glossary style differences.
5. **Genuine technical/export-integrity guards only**: Enforces non-blank, XUAT codec round-trip, placeholder/rich-tag parity & LIFO tag nesting, no `TL_NOTE_LEAK` / `XU003_TOKEN_LEAK` / `JP_LEAK` / dummy leak, atomic `key_collapsed_sha` conflict skipping (the 23 internal Global conflicts), protected `APPROVED`/`human` preservation, and `glossary_v3` reserved/manual-review name key constraints (so `emblem_data` etc. never trigger `ExportConflictError`). Propagates clean unique Global values across non-excluded `key_collapsed_sha` siblings (+3,365 bonus entries).
6. **Global-only XUAT comments**: Emits standalone full-line `// (global_master.db_20230330)` ONLY for Global blocks; never emits inline `//` comments or `// (mimi)` / `// (human)` / `// (glossary_v3)` comments. Unambiguous mixed-section boundaries are guaranteed by ordering non-Global entries **before** Global blocks within each section.
7. **Zero SQLite schema bump**: `SCHEMA_VERSION` stays `"2"`; Python 3.12 stdlib-only; `config/default_config.json` safety defaults remain untouched.

---

## Edge Cases & Downstream Behavior Analysis

1. **`mimi validate` (`src/mimi/cli.py:872-974`) on Global rows that kept Global wording**:
   - **Risk**: `mimi validate` runs full 7-gate `validate_translation()` on every `REVIEWED` row. On Global rows containing soft-warning honorifics (`My Lord`, `Big Bro`), it would demote `REVIEWED` → `DRAFT` and write `validation_json.warning_review = {required: true, acknowledged: false}`, subsequently blocking `mimi export` with `UNACKNOWLEDGED_WARNING_REVIEW`.
   - **Fix**: When `str(r["origin"]) == GLOBAL_MASTERDB_ORIGIN`, `cli.py`'s `validate` handler runs the shared technical-only validator `validate_global_translation(...)` (Gates 1–4 + RHS/tag-nesting guards, no Gate 5 glossary rejection or `warning_review`).
2. **`bootstrap_from_managed_tree()` (`src/mimi/skill/state.py:867-1164`) on cold reset**:
   - **Risk**: Calls `validate_translation(..., ack_warnings=False)` and skips `soft_flags`, which would silently drop the ~111 Global honorific rows on cold reset and lose `origin="global_masterdb"`.
   - **Fix**: Track `active_global_tag` (`^//\s*\((global_master\.db_[A-Za-z0-9._-]+)\)\s*$`, reset on `^//\s*---\s+.+\s+---\s*$`). For lines under an active Global tag, validate with `validate_global_translation(...)` and restore with `origin = GLOBAL_MASTERDB_ORIGIN` and `origin_ref = f"{active_global_tag}:bootstrap:{rel}"`.
3. **`sync-edits` (`src/mimi/xuat/indexer.py:579-581`) on files containing Global rows**:
   - Untouched Global lines hit `has_matching_existing and not has_divergent_existing: continue` because `collapse_rhs_newlines()` is applied at import time.
   - Editing a Global line on disk validates ONLY that edited line via normal 7-gate rules and promotes it to `APPROVED` + `origin="human"`; next export moves that line above the `// (global_master.db_20230330)` block cleanly.
4. **Read-only `mimi audit` & `in_progress_units` in `auto_start()`**:
   - `mimi audit` is read-only and may still surface Gate 5 glossary notices as non-blocking warnings.
   - `auto_start()`'s `in_progress_units` query counts `origin="global_masterdb"` as progress on those ~115 units, naturally prioritizing finishing their remaining `skill_data.description` and `skill_effects` first.

---

## Mixed-Section Global-Only Comment Layout

- **100% non-Global section** (zero change from existing output):
  ```text
  // --- unit_comments.description ---
  新しく追加された台詞=New JP-only line
  ```
- **100% Global section**:
  ```text
  // --- unit_data.comment ---
  // (global_master.db_20230330)
  【物理】前衛で...=[Physical] A cheerful girl...
  ```
- **Mixed section (non-Global + Global in same section)**:
  ```text
  // --- unit_comments.description ---
  新しく追加された台詞=New JP-only line

  // (global_master.db_20230330)
  お兄ちゃん、見てください！=Global EN line 1
  ```
- Zero `// (mimi)`, `// (human)`, or `// (glossary_v3)` comments anywhere; unambiguous section-scoped Global blocks for `bootstrap_from_managed_tree()`.

---

## Proposed Changes

### 1. Configuration & Protected Paths
- **`src/mimi/config.py`**: Add `DEFAULT_GLOBAL_EXCLUDE_FIELDS` and lean `GlobalMasterDbConfig` (`en_db_path`, `jp_ref_db_path`, `source_tag`, `exclude_fields`, `propagate_shared_keys`, `skip_semantic_drift`, `auto_import_on_sync`), env vars `MIMI_GLOBAL_EN_DB` / `MIMI_GLOBAL_JP_REF_DB` / `MIMI_GLOBAL_SOURCE_TAG`, and strict type validation in `load_config()`.
- **`config/default_config.json`**: Add `"global_masterdb"` defaults without altering `glossary_profile`, `ops.pilot_verified_modes`, or `ops.agent_jobs_dir`.
- **`src/mimi/ops/manifest.py`**: Add `cfg.global_masterdb.en_db_path` and `cfg.global_masterdb.jp_ref_db_path` to `_protected_paths(cfg)`.

### 2. Core Global MasterDB Importer (`src/mimi/extract/global_masterdb.py` [NEW])
- `GLOBAL_MASTERDB_ORIGIN = "global_masterdb"`, `GLOBAL_IMPORT_META_KEY = "global_masterdb_last_import"`, `GLOBAL_SOURCE_TAG_RE`.
- `derive_global_source_tag(en_db_path, explicit_tag="")`.
- `classify_jp_drift(archive_jp, live_jp)` → `"EXACT" | "COSMETIC" | "SEMANTIC"`.
- `validate_global_translation(entry, en_text, expected_source_sha=None)` — shared technical-only validator (Gates 1–4 + RHS/tag-nesting, zero Gate 5 rejection or `warning_review`).
- `apply_best_effort_glossary_swap(jp, en_text, ...)` — `M・A・O`→`M.A.O` + longest-first word-boundary swap of `enforce="error"` avoid terms, falling back to Global text if swap is inapplicable or fails technical validation.
- `import_global_masterdb(...)` — read-only SQLite open, snapshot profile check, atomic `key_collapsed_sha` resolution, internal conflict & protected-row & v3 name-constraint checks, sibling propagation, single-transaction commit via `store.upsert_translation` (history preserved) + stale `warning_ack` cleanup + `meta['global_masterdb_last_import']` fingerprint, plus `reports/global_masterdb_import.{json,md}`.
- `compute_global_import_fingerprint(...)` & `is_global_import_current(conn, fingerprint)`.

### 3. XUAT Ownership & Exporter
- **`src/mimi/xuat/ownership.py`**: Select `t.origin_ref AS tl_origin_ref`; add `global_source_tag: str = ""` to `RoutedItem` when all eligible rows share `origin == "global_masterdb"` and one valid tag prefix.
- **`src/mimi/xuat/exporter.py`**: Buffer literal items per contiguous section header and flush via `_flush_literal_section(...)` emitting non-Global entries first (zero comment), then `// (<tag>)` + Global entries. Upgrade `_extract_projected_key_map()` to decode lines via `parse_xuat_line()`.

### 4. Cold-Reset Bootstrap
- **`src/mimi/skill/state.py`**: Parse `^//\s*\((global_master\.db_[A-Za-z0-9._-]+)\)\s*$` (reset on `// --- ... ---`); validate Global lines with `validate_global_translation()` and restore with `origin = GLOBAL_MASTERDB_ORIGIN` and `origin_ref = f"{active_global_tag}:bootstrap:{rel}"`.

### 5. CLI & Auto-Flow
- **`src/mimi/cli.py`**: Add `"import-global"` to `_DUAL_PROFILE_SNAPSHOT_COMMANDS`; register `mimi import-global` (`--global-en-db`, `--global-jp-ref-db`, `--source-tag`, `--include-event-story-titles`, `--no-propagate-shared-keys`, `--allow-semantic-drift`, `--force-overwrite-protected`, `--dry-run`, `--copy-snapshot`); guard active dispatches, operation lock, and workspace aliasing; use `validate_global_translation()` in `mimi validate` for `origin == "global_masterdb"`.
- **`src/mimi/ops/auto_flow.py`**: In `auto_sync()`, invoke `import_global_masterdb()` idempotently (fingerprint-cached) when `cfg.global_masterdb.auto_import_on_sync` is True and `en_db_path` exists and no active dispatch is open; show concise banner line.

---

## Verification & Handoff Plan

### Smart Coding Pass
- Implement core changes across the 9 files above (`py -3.12 -m py_compile` on all changed Python files), then stop and hand off to Chores Agent.

### Remaining Verification Checklist (Chores Agent)
1. Live read-only dry-run: `mimi import-global --global-en-db "D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db" --global-jp-ref-db "D:\Leave-it-to-Mimi\GlobalMasterData\20230220\redive_jp_mask10025900_CB36.db" --dry-run` and inspect `reports/global_masterdb_import.md`.
2. Staged export + `mimi effective-map --staged` + `C:\[Gacha]\PriconneRe-TL\.agent\scripts\validate_xunity.py` on staged `0_MasterDB/` files.
3. Author & run `tests/test_global_masterdb_import.py` covering exclusions, overrides, protection, JP-revamp drift, glossary swap/fallback, shared-key safety, newline-strip + `sync-edits`, Global-only XUAT comments + mixed-section ordering, `bootstrap_from_managed_tree`, `mimi validate` non-demotion, `undo_run`, and `auto_sync` fingerprint caching, then run `pytest -q`.
