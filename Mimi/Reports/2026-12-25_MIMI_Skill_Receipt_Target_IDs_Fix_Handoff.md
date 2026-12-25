# Leave-it-to-Mimi — Skill Receipt `target_ids` Lockout Fix Handoff

- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Base commit:** `main @ e9dca395dce535cae34e07a9804be35444c14608`
- **Branch:** `fix/skill-receipt-target-ids-order` (`35fcb54`)
- **Verification run:** `py -3.12 -m py_compile` passed on all 6 touched files; `src/mimi/ops/protocol.py` confirmed zero `mimi.*` imports. Full test suite and disposable live-copy verification are unverified and handed off to Chores Agent below.

## Root-Cause Confirmation

1. **Unsorted `target_ids` in `skill_effects` manifests:** `build_skill_workpacks()` in `src/mimi/skill/workflow.py` stored `"target_ids": list(entry_ids)` (unit/skill presentation order) instead of `sorted(entry_ids)`, whereas ordinary workpacks in `src/mimi/ops/manifest.py` store `sorted(targets)`. Both `collector.inventory()` and `health._inspect_db_readonly()` checked `sorted(receipt["targets"]) != pack["target_ids"]`, causing any committed multi-entry `skill_effects` pack whose `sk_<hex>` IDs were not already lexicographically sorted to fail immediately on post-commit receipt refresh (`collector.py:614`) and on every subsequent `inventory()`, `inspect_dispatch_health()`, `auto_sync()`, Option 1, and Option 2 call—even with `candidates == {}`.
2. **Misleading error attribution in `collector.inventory()`:** Receipt JSON parsing, receipt-vs-manifest metadata checks, and delivered-response conflict checks were combined into a single `if` raising `"delivered response conflicts with its committed receipt"`, even when no response was delivered (`candidates == {}`).
3. **Sibling `skill_effects` digest mismatch (`clause_en`-only vs assembled `en`):** `protocol.check_response()` validated `clause_en`-only skill replies (`{"id", "clause_en"}`) by assembling `en_text` via `assemble_popup_v2()`, but did not populate `item["en"]` on the returned reply object. Because `agent_job.observe()`, `health._inspect_agent_unit()`, and `protocol.build_return()` (`check_bundle.py`) emit `{"id", "en", "clause_en"}`, a `clause_en`-only GitHub PR or raw ZIP reply with identical clauses would compute a different `response_digest(reply)` (`canonical_sha256`) and falsely trigger a cross-lane or committed-receipt conflict.
4. **Menu & close lockout:** `_active_dispatch_summary()`, `auto_status()`, `wizard._inspect_active()`, `wizard.snapshot()`, and `wizard.dispatch --close` called `collector.inventory(conn, run, sha, {})` without graceful degradation, trapping the operator out of Option 1 (`[X] Close/Discard job`), `auto_sync()`, and `--close` whenever a receipt mismatch or DB error occurred.

## Changes

- `src/mimi/skill/workflow.py` (`build_skill_workpacks`):
  - Emit `"target_ids": sorted(entry_ids)` for all new `skill_effects` workpacks while preserving presentation order in `"entry_ids"`.
- `src/mimi/ops/collector.py` (`inventory`, `verify_pending`):
  - Normalize target comparisons on both sides (`sorted(receipt["targets"]) != sorted(pack["target_ids"])` and `sorted(targets) != sorted(spec["target_ids"])`) for immediate backward-compatible recovery on already-frozen manifests (including `20261225T142542Z_d8b306477ad4`).
  - Separate corrupt receipt JSON (`committed receipt is corrupt`), manifest/metadata mismatch (`committed receipt disagrees with frozen manifest`), and delivered-response conflict (`delivered response conflicts with its committed receipt`) with explicit type checks on `receipt["targets"]` and `receipt["canonical_sha256"]`.
- `src/mimi/ops/health.py` (`_inspect_db_readonly`):
  - Normalize target comparisons on both sides (`sorted(rec["targets"]) != sorted(spec["target_ids"])` and `sorted(targets_seen) != sorted(spec["target_ids"])`) with explicit `(dict, list)` check on `rec.get("targets")`.
- `src/mimi/ops/protocol.py` (`check_response`, `build_return`):
  - Populate `item["en"] = assembled` in `check_response()` when a `skill_effects` item provides `clause_en` without `"en"`, ensuring identical `response_digest()` across Agent, `check_bundle.py` ZIP, raw ZIP, and GitHub PR lanes.
  - Update `build_return()` to detect `clause_en`-only inputs from `decode(raw)` so ZIP return re-encoding with assembled `"en"` remains intact.
- `src/mimi/ops/auto_flow.py` (`_active_dispatch_summary`, `auto_status`, `_print_banner`, `_handle_active_resume`):
  - Catch `(OSError, SQLiteError, ValueError, KeyError)` in `_active_dispatch_summary()` and `auto_status()` so startup/refresh banners and Option 1 never crash on receipt/manifest errors; surface the degraded status clearly.
  - Guard `manifest.load_run` / `save_state` inside Option 1 `[X] Close/Discard job` so `wizard.release(cfg)` always unlocks a broken active pointer.
- `src/mimi/ops/wizard.py` (`snapshot`, `_inspect_active`, `_choose_active`, `dispatch --close`):
  - Catch `(OSError, SQLiteError, ValueError, KeyError)` around `collector.inventory()` in `snapshot()`, `_inspect_active()`, and `dispatch --close` (falling back to manifest packs, `receipts = {}`, conservative `has_work = True`, and diagnostic reporting) so operators are never locked out of inspecting or closing a broken active dispatch.

## Flagged Related Edge Cases

- **Pre-fix `clause_en`-only GitHub/raw-ZIP committed receipts:** Any historical receipt committed *before* this fix from a `clause_en`-only GitHub PR or raw ZIP (without `check_bundle.py`) would have stored a `canonical_sha256` without `"en"`. Agent and `check_bundle.py` ZIP receipts already include `"en"`, so active Agent/Hybrid runs like `20261225T142542Z_d8b306477ad4` are unaffected.
- **Unverified `collector.py` receipt refresh failure path:** Because `collector.collect()` writes `skill_receipts_to_write` before refreshing `inventory()` and syncing `.collected_packs.json`, the live run `20261225T142542Z_d8b306477ad4` likely skipped syncing `.collected_packs.json` on the failed collection attempt; once the fix is active, the next `collect` will pass `inventory()` and sync `.collected_packs.json` automatically.

## Test Focus

- Multi-entry `skill_effects` pack with unsorted `sk_<hex>` `target_ids` in a frozen legacy manifest (already-committed receipt passes `collector.inventory()`, `health.inspect_dispatch_health()`, `auto_sync()`, Option 1, and `auto_collect_apply()`).
- New `build_skill_workpacks()` output emits `target_ids == sorted(entry_ids)` while preserving unit/skill order in `entry_ids`.
- `collector.inventory()` error distinction: corrupt JSON vs manifest metadata mismatch vs delivered-response digest conflict (both with `candidates == {}` and non-empty `candidates`).
- Cross-lane `skill_effects` canonical digest parity: `{"id", "clause_en"}` (GitHub/raw ZIP) vs `{"id", "en", "clause_en"}` (Agent/`check_bundle.py` ZIP) produce identical `response_digest()` and zero false conflicts in `collector.inventory()` and `health.inspect_dispatch_health()`.
- Menu/close lockout resilience: artificially corrupted `ops_receipt:v1:...` row in a test DB still allows `auto_sync()`, `_active_dispatch_summary()`, `auto_status()`, `wizard._inspect_active()`, `wizard.snapshot()`, and `wizard.dispatch --close` to succeed without crashing.

## Remaining Chores

- **Disposable read-only recovery check on live run `20261225T142542Z_d8b306477ad4`:** Copy `data/mimi.db`, `data/skill_effects/state.json`, and the dispatch metadata/workspace pointer into a temporary directory (NEVER mutating live files) and run read-only `collector.inventory(..., {})`, `health.inspect_dispatch_health()`, and `_active_dispatch_summary()` against the copy to confirm `skills_units_p01_g0002_ef493389714b` and the entire active Hybrid run recover cleanly.
- Author focused unit/regression tests covering all Test Focus items above.
- Run full `pytest` suite (`py -3.12 -m pytest`) and verify zero regressions.
- Push branch `fix/skill-receipt-target-ids-order`, open PR against `main`, and verify CI.
