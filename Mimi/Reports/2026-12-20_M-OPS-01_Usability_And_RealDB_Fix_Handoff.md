# M-OPS-01 Real-MasterDB Usability Fix Handoff

- **Status:** `[HANDOFF: READY FOR TESTING & CHORES]`
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Base HEAD:** `9891aceb9b76b8633885bae9ffa4452e659d40e8` (uncommitted local edits only; includes prior identifier fix from `7b59482`; no commit/push/PR/merge on source repo)
- **Plan:** `Mimi/Plans/2026-12-20_M-OPS-01_Usability_And_RealDB_Fix_Plan.md` (`6e609e7`)

## Changes

*(Implemented alongside the previously staged-in-worktree identifier fix in `protocol.py`, `manifest.py`, `github.py`, `zip_bundle.py`, and `tests/test_m_ops_01_dispatch_collect.py`.)*

- `src/mimi/ops/capacity.py`
  - Added `required_ceiling(packs)` returning `(max_entries, max_jp_chars)`.
  - Preserved all existing `PRESETS` (`precision`, `standard`, `bulk-zip`).
- `src/mimi/ops/manifest.py`
  - Added `abandoned_for_generation(cfg, generation)` and `list_open_categories(conn, cfg)` (single batched SQL query against `workpacks`).
  - Extended `verify_generation(..., categories=None, unit_ids=None, limit=None, abandoned_packs=None)` to check manifest header, full `workpack_ids` membership, case-insensitive path uniqueness, and DB row presence while filtering by `OPEN` status, pack-scoped `abandoned_pack_ids`, `categories`, `unit_ids`, and `limit` **before** reading/hashing pack JSONs and binding rows.
  - Updated `freeze()` to preserve `abandoned_pack_ids` (and any legacy `abandoned_generation` marker) and keep `synthetic_workspace: true` strictly tied to explicit `--synthetic` runs.
- `src/mimi/ops/wizard.py`
  - Added `--allow-unverified` CLI flag for non-poisoning draft-only trials of unverified modes (`promote_clean=False`, does not set `synthetic_workspace: true`). Kept `config/default_config.json` `ops.pilot_verified_modes` empty (`[]`).
  - Enabled `--category`, `--unit`, and `--limit` with `--reuse` (in addition to `--prepare` / `--repair`).
  - Added `_parse_csv()`, `_parse_units()`, and `_format_preview()`.
  - Upgraded `choose()` interactive menu to include `P` (Progress), `V` (Review local), `R` (Resume), `H` (Reopen hold), `X` (Close active), `B` (Set up board), and `Q` (Cancel). Prompts now default to `reuse`, print open categories/counts, accept optional Category and Max packs (defaults: `agent=2`, `github=5`, `zip=12`; `all` for full run), and ask for a non-poisoning draft-only confirmation for unverified modes.
  - Updated `start()` to print `"Verifying selected workpacks..."`, offer switching from `precision` to `standard` interactively when reused packs require up to 100 entries / 9,000 JP chars, display the human-readable preview summary, and re-verify only the selected scope on confirm.
  - Updated `--close` in `dispatch()` to record pack-scoped `abandoned_pack_ids` per generation instead of setting `abandoned_generation`.

## Verification Performed

- `PYTHONDONTWRITEBYTECODE=1 py -3.12 -m py_compile src/mimi/ops/capacity.py src/mimi/ops/manifest.py src/mimi/ops/wizard.py` → passed (`exit 0`).
- **Unverified (hard stop before testing & chores):** Ruff, pytest (new & existing tests), `docs/USAGE_GUIDE.md` update, and disposable real-MasterDB smoke test were not run in this pass.

## Test Focus

1. **Scoped `--reuse` & incremental progression:** Verify `--category`, `--unit`, and `--limit` select only matching `OPEN` packs without scanning unrelated packs, and repeated dispatches advance to subsequent open packs without re-splitting.
2. **Pack-scoped `--close`:** Close an active 2-pack pilot with pending work and verify only those 2 pending IDs are skipped (`ABANDONED`), while the remaining open packs in the same generation stay reusable. Verify legacy `abandoned_generation` pointers remain honored.
3. **Non-poisoning `--allow-unverified` vs `--synthetic`:** Confirm `--allow-unverified` runs draft-only without setting `synthetic_workspace: true`, while `--synthetic` still sets it and blocks `export --stage` / `--apply`.
4. **Interactive `D` flow & capacity upgrade:** Confirm `D -> 3` shows open categories, defaults max packs to `2`, prints `"Verifying selected workpacks..."`, offers switching `precision` → `standard` when hitting an 80-entry pack (`emblems_Emblems_p01_g0003_8d61ff64baff`), displays human-readable preview, and exposes `V`/`H`/`X`.
5. **Mandatory disposable real-MasterDB smoke test** (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` → temp dir): `extract` → `split` → `dispatch --mode agent --reuse --allow-unverified --category Emblems --limit 1` → `--category Character --limit 2` (variant `()` / `&` IDs) → `worker.py next`/`save` → `collect` → `dispatch --review` → `dispatch --mode zip --reuse --allow-unverified --category Character --limit 2` → `check_bundle.py` → `collect`.

## Remaining Chores

- Add focused Phase 5 tests in `tests/test_m_ops_01_dispatch_collect.py` for scoped `--reuse`, pack-scoped `--close`, capacity mismatch handling, and `--allow-unverified` vs `--synthetic`.
- Update `docs/USAGE_GUIDE.md` Section 5 with the new `D` menu options (`V`/`H`/`X`), `--allow-unverified`, and scoped `--reuse` examples.
- Run `py -3.12 -m ruff check --no-cache src tests`, full `py -3.12 -m pytest -q -ra` (isolating `local_config.json` and `MIMI_REPORTS_DIR`), and the disposable real-MasterDB smoke test.
- Commit/push only after all checks pass.
