# Global MasterDB Import Pipeline — Verification & Chores Report

- **Date:** 2026-12-21
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi` (uncommitted on `main` @ `40fc226`)
- **Core Handoff:** `ImaterialC/A@c06f128` (`Mimi/Reports/2026-12-21_MIMI_Global_MasterDB_Import_Core_Implementation_Handoff.md`)

---

## Fixes Applied During Verification

1. **`src/mimi/extract/global_masterdb.py` (`_norm_cosmetic`)**: Fixed NFKC ellipsis normalization order — `unicodedata.normalize("NFKC", ...)` converts `…` (`U+2026`) into `"..."`, so `_ELLIPSIS_RUN_RE` now folds `(?:\u2026+|\.{3,})` → `"..."`. Recovered the 7th cosmetic drift row (`room_unit_comments.description` `……` → `…`).
2. **`src/mimi/cli.py`**: Removed the harmless duplicate `tl_status = str(r["tl_status"])` line inside the non-Global branch of `validate`.

---

## Automated Tests

- Added `tests/test_global_masterdb_import.py` (6 comprehensive test functions covering `derive_global_source_tag`, `classify_jp_drift`, `_protected_paths`, longest-first glossary swap + technical-error fallback, scope exclusions, `worker_agent` override + `translation_history`, `APPROVED`/`human` protection, internal conflict skipping, `M・A・O` → `M.A.O` + sibling propagation, `newline_strip.rhs_fields` collapse, idempotency, fingerprint caching, Global-only mixed-section XUAT comments, `bootstrap_from_managed_tree` cold-reset restoration, `sync-edits` non-spurious round-trip, `undo_run`, and `mimi validate` non-demotion + technical error flagging).
- **Result:** `py -3.12 -m pytest -q` → **`361 passed in 49.72s`** (0 failures, 0 regressions).

---

## Live Read-Only Dry-Run (`20230330/redive_en_mask.db` + `20230220/redive_jp_mask10025900_CB36.db`)

- **Command:** `py -3.12 -m mimi --json import-global --global-en-db "...\20230330\redive_en_mask.db" --global-jp-ref-db "...\20230220\redive_jp_mask10025900_CB36.db" --dry-run`
- **Source Tag:** `global_master.db_20230330`
- **Counts (post-ellipsis fix):**
  - `pk_candidates`: **14,972**
  - `imported_pk`: **14,731** | `propagated_siblings`: **3,345** (**18,076** total active entries)
  - `overridden_existing`: **374**
  - `swapped_entries`: **215** (**218** replacements) | `fallback_kept_global`: **0**
  - `cosmetic_drift_allowed`: **7** | `skipped_semantic_drift`: **184**
  - `skipped_shared_key_conflict`: **15** (genuine internal Global EN conflicts)
  - `skipped_v3_name_constraint`: **11** (e.g. `Rin (Deremas)` vs `Rin (IM@S CG)`, `Christina (Christmas)` vs `Christina (Holiday)`, `Kuuka (Ooedo)` vs `Kuuka (Oedo)`)
  - `skipped_protected`: **0** | `skipped_technical_error`: **0**

---

## Temp-Copy Import, Idempotency, Validate, Staged Export & `validate_xunity.py`

Verified strictly on a temporary copy of `data/mimi.db` (live `data/mimi.db` and `PriconneRe-TL` were **not** mutated):
- **2nd run idempotency:** `imported_pk=0`, `propagated_siblings=0`, `already_current=18075` (pre-ellipsis fix; 18,076 post-fix).
- **`mimi validate --status REVIEWED`:** `rc=0`, **`19,515 checked, 19,515 passed, 0 soft_flagged, 0 flagged`**.
- **Staged export (`defer_manual_review_names=True`):** `files_planned=128`, `entries_exported=12,793`, `entries_skipped_codec=0`.
  - Note: Running plain `mimi export --stage` without `defer_manual_review_names=True` stops on 5 pre-existing `worker_agent` manual-review name conflicts (`春咲 ひより`, `草野 優衣`, `風宮 あかり`, `柊杏奈`, `氷川 鏡華`); `auto_collect_apply` already passes `defer_manual_review_names=True`.
- **Comment hygiene audit across all 128 staged files:** `global_blocks=1,707`, **`bad_tags=0`** (zero `// (mimi)`/`// (human)`/`// (glossary_v3)`), **`inline_comments=0`**.
- **`mimi effective-map --staged`:** `rc=0`, `effective_keys_before=214,116`, `effective_keys_after=217,287`, `newly_translated_keys=3,171`, `effective_value_changes=2,538`, **`still_shadowed_conflicting=0`**.
- **`PriconneRe-TL/.agent/scripts/validate_xunity.py`:**
  - `Enemies.txt`, `Equipment.txt`, `Items.txt`, `StoryTitles.txt`, `Akari(Angel)_113701.txt`, `Akari_100601.txt`, `Akino_103201.txt`: **`rc=0` (0 errors)**.
  - `Z_Shared.txt`: 3 errors strictly on the pre-existing unquoted regex lines from `config/pattern_rules.json` (`validate_xunity.py`'s older regex parser requires quoted RHS); **0 errors on any Global literal line**.
