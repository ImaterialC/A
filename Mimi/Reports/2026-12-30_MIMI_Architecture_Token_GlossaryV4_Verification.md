# Leave-it-to-Mimi — Verification, Chores & Main Sync Report

- **Date:** 2026-12-30
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Commit / Sync:** `9926403f0f07f99de6954e1ed92df943e6b83afc` (`c90595dd..9926403f` pushed directly to `origin/main`; `0 0` ahead/behind; clean working tree)
- **Prior Core Report:** [2026-12-30_MIMI_Architecture_Token_GlossaryV4_Core_Implementation.md](2026-12-30_MIMI_Architecture_Token_GlossaryV4_Core_Implementation.md)

## Fixes Completed During Testing & Chores
1. **`src/mimi/ops/auto_flow.py`**:
   - Replaced hardcoded `?, ?, ?` with dynamic `det_ph` for `ALL_DETERMINISTIC_ORIGINS` (now 4 origins with `V4_ALIGNED_ORIGIN`), clearing 32 setup errors and 15 failures.
   - Removed unused `as conn` in `reconcile_drafts()` (`ruff F841`).
2. **`src/mimi/ops/collector.py`**: Restored same-lane committed-receipt conflict check while keeping cross-lane deduplication (`agent > zip > github`).
3. **`src/mimi/workpack/materialize.py`**: Excluded `subtype == "catchphrase"` and `" / "` multi-option English strings (caught live `#2070 やばいですね☆`) in `align_glossary_v4_exact()`.
4. **`src/mimi/db/store.py`**: Stopped historical `OPEN` packs from pinning old generations (`g0001`–`g0003`) forever in `prune_old_workpack_generations()` (protects `keep_generations` latest + `latest_gen`).
5. **Tests & Docs**:
   - Updated `tests/test_worker_protocol_v2.py` (coalesced `["sec", ...]` expectation) and `tests/test_kyouka_sync.py` (startup `auto_sync` + lightweight `_refresh_launcher_summary` redraw).
   - Added `tests/test_glossary_v4_20261229_and_hardening.py` (6 regression tests covering `Lexicon.scoped`, `auto_swap` `"Pack"` blocklist & typo swaps, wire noise filtering, `story_opening`/`story_ending`, `DRAFT` exclusion + dashboard `TimeoutError` recovery + `_JP_QUIZ_ALLOW_TABLES`, and `align_glossary_v4_exact` slash/catchphrase exclusion).
   - Updated `docs/USAGE_GUIDE.md` (`32 Top-Level Subcommands`) and refreshed `reports/glossary_v4/units_resolve_report.{json,md}` (`0cabd8f1...`).
   - Committed `.gitignore` + untracking of `workspace/` (27,373 files) and `reports/glossary_v4/review_queue_latest.json` (local files preserved on disk).

## Verification Results (All Green)
- `ruff check --no-cache tests src/mimi`: **`All checks passed!`**
- `pytest -q --tb=short`: **`518 passed in 110.38s (0:01:50)`**
- `mimi --json validate-glossary`: `ok: true`, `issue_count: 0`, `467` units, `472` comment sources, `10` member groups, `0` unresolved
- `mimi --json reconcile-drafts --dry-run`: `5206` scanned, `5187` would promote, `19` kept draft, `0` hard failed
- `mimi --json align-glossary-v4 --dry-run`: `996` would align, `1770` already aligned, `0` skipped protected
- `mimi --json prune-db --dry-run`: keeps `["g0004", "g0005"]`, prunes `["g0001", "g0002", "g0003"]` (`6113` workpacks, `119509` items, `6113` bindings)

## Notes
- All live DB commands were run in `--dry-run` only; no live mutation was performed on `data/mimi.db` or `0_MasterDB/`. Operator can apply with `reconcile-drafts`, `align-glossary-v4`, `auto-collect-apply`, and `prune-db --vacuum` when ready.
