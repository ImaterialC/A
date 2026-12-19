# M-GCV3-02A (RT-04) Targeted Repair Report

Date: 2026-12-19
Source Repo: `D:\Leave-it-to-Mimi` (branch `feat/m-gcv3-02a-rt04-matcher-batching`, base `e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`, uncommitted)
Approved Plan: [`2026-12-19_M-GCV3-02A_RT04_Implementation_Plan.md`](https://github.com/ImaterialC/A/blob/ce556c9c8204cfc3d9dde145efe8de618272785d/Mimi/Plans/2026-12-19_M-GCV3-02A_RT04_Implementation_Plan.md) (`ImaterialC/A@ce556c9c`)
Prior Verification Failure Report: [`2026-12-19_M-GCV3-02A_RT04_Verification.md`](https://github.com/ImaterialC/A/blob/ebdd2d76a58e3ca31988536f97d1079d8503156c/Mimi/Reports/2026-12-19_M-GCV3-02A_RT04_Verification.md) (`ImaterialC/A@ebdd2d76`)
Contract Pin: `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/CONTRACT.md` revision 1; reference engine `1fbdd87638b8bf0df043e9c5b7b8cc415a020b75:tools/glossary/glossary_placeholder.py`)

## Summary

Both targeted pytest failures reported in `ImaterialC/A@ebdd2d76` have been diagnosed against Contract Revision 1 and the approved RT-04 Revision 2 plan, and fixed with minimal surgical edits to two files only:

- **Failure 1 (`test_sentinel_bounds_and_strict_typing`)**: real source bug in `src/mimi/extract/glossary_v3_matcher.py`.
- **Failure 2 (`test_pre_dedup_context_union_and_no_cross_entry_shadow`)**: incorrect test assertion in `tests/test_workpack_v3_batching.py` (matcher and batching implementation honored Contract Revision 1).

No untouched RT-04 boundary files were modified (`glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_candidates.py`, `glossary_sync.py`, `schema.sql`, `store.py`, `splitter.py`, `env_builder.py`, `importer.py`, `validator.py`, `cli.py`, `pipeline.py`). All changes in `D:\Leave-it-to-Mimi` remain uncommitted.

## Root Cause Analysis & Fixes

### Failure 1 — `tests/test_glossary_v3_matcher.py:925` (`test_sentinel_bounds_and_strict_typing`)

- **Symptom**: `with pytest.raises(v3.GlossaryV3Error) as exc_work:` failed with `DID NOT RAISE GlossaryV3Error` after setting `m.MAX_MATCH_WORK = 1` and calling `matcher.match_occurrence("ミラ")`.
- **Root Cause**: `_WorkBudget` in `src/mimi/extract/glossary_v3_matcher.py:304` defined `limit: int = MAX_MATCH_WORK` as a dataclass default value, which bound the integer `250_000` at class-definition time. `match_occurrence()` called `_WorkBudget()` without arguments (line 678), so runtime overrides to module global `MAX_MATCH_WORK` were ignored. Other bounds (`MAX_INPUT_CHARS`, `MAX_OCCURRENCE_CANDIDATES`, `MAX_OCCURRENCE_MATCHES`) are already read dynamically at runtime.
- **Fix (`src/mimi/extract/glossary_v3_matcher.py:304`)**: Changed `limit: int = MAX_MATCH_WORK` to `limit: int = field(default_factory=lambda: MAX_MATCH_WORK)` so `_WorkBudget()` reads the live `MAX_MATCH_WORK` value on every call and fails closed with `GlossaryV3Error("limit", "matcher", ...)` when exceeded (for `"ミラ"`, `_build_shadow_view` charges `2` work units, exceeding limit `1`).

### Failure 2 — `tests/test_workpack_v3_batching.py:182` (`test_pre_dedup_context_union_and_no_cross_entry_shadow`)

- **Symptom**: `assert shared_item.term_ids == frozenset({2901, 4001})` failed with `assert frozenset({1901, 2901, 4001}) == frozenset({2901, 4001})`.
- **Root Cause**: Incorrect test expectation; `src/mimi/extract/glossary_v3_matcher.py` and `src/mimi/workpack/v3_batching.py` behaved accurately per Contract Revision 1 §3 steps 1–2 and pinned reference `glossary_placeholder.py` lines 343–344:
  - In `_make_v3_glossary_with_terms`:
    - `1901` (`ミラ`, `character`, `mode="auto"`, missing `contexts` -> defaults to `("all",)`)
    - `1902` (`リン`, `character`, `mode="context_gated"`, `contexts=["dialogue"]`)
    - `2901` (`ミラぴょん`, `nickname`, `mode="auto"`, `contexts=["dialogue"]`)
    - `4001` (`ギルド紋章`, `term`, `mode="prompt_only"`, `contexts=["ui"]`)
  - For `shared_jp = "ミラぴょんとギルド紋章とリン"`:
    - On `e_dlg` (`context="dialogue"`): `2901` (length 5) outranks `1901` (length 2), `1902` abstains (no authority), and `4001` is context-ineligible -> `{2901}` + 1 abstention on `e_dlg`.
    - On `e_ui` (`context="ui"`): `2901` and `1902` are filtered out **before** overlap resolution because `"ui"` is not in `["dialogue"]`. Consequently `2901` does not shadow `1901` in `ui` context. Because `1901` permits `"all"` contexts and the character following `"ミラ"` is hiragana `'ぴ'` (not matching `KATAKANA_CHAR_RE`), `1901` passes the `katakana_word` boundary check and matches uncontested alongside UI-only `4001` -> `{1901, 4001}`.
  - The correct pre-dedup union across `[e_dlg, e_ui]` is `frozenset({1901, 2901, 4001})`, with `1901` sourced solely from `("e_ui",)` / `("ui",)`, `2901` from `("e_dlg",)` / `("dialogue",)`, and `4001` from `("e_ui",)` / `("ui",)`.
- **Fix (`tests/test_workpack_v3_batching.py:180-198`)**: Updated expected `shared_item.term_ids` to `frozenset({1901, 2901, 4001})`, added explicit assertions checking `1901`'s `matched_contexts == ("ui",)` and `matched_occurrence_ids == ("e_ui",)`, and documented the context-eligibility reason inline.

## Modified Files & Refreshed 8-File SHA-256 Ledger (`D:\Leave-it-to-Mimi`)

Only 2 files were edited in this repair:
- `src/mimi/extract/glossary_v3_matcher.py`
- `tests/test_workpack_v3_batching.py`

| Status | Path | SHA-256 | Changed in Repair |
| --- | --- | --- | --- |
| M | `config/default_config.json` | `6a5edb591f0ea7d60982cb444ccc7d4a268e5747a1d2eed25b3389395c877774` | No |
| M | `src/mimi/config.py` | `f996ccb1ffa43486950b877a01b9d4ac69436143d030d0bcc16983cc357aa149` | No |
| ?? | `src/mimi/extract/glossary_v3_matcher.py` | `f32ca34708cbecd862ac715ed7c97e0f4467612f8a9e892f8b5cbd54edcee539` | Yes (was `be299b4125dea1e273334372aaeb0512e876f166e6443727498cfd9a44768aa8`) |
| M | `src/mimi/extract/__init__.py` | `1d07cdbe38e46901eb00dc2406d418eecb88f9ef5c09086671719968db802017` | No |
| ?? | `src/mimi/workpack/v3_batching.py` | `f67319a9d4f0420750517a955d48bd759538b19359ab54f7a759d606efb4f66c` | No |
| M | `src/mimi/workpack/__init__.py` | `a21ca8e400f95cf8a36fc0438ab638b09fda318f87a1ad46d0e6b1fdf0436343` | No |
| ?? | `tests/test_glossary_v3_matcher.py` | `110952a96802f40d00e5cff2469c04e745e6af543fbbf91f19ef6a9316592481` | No |
| ?? | `tests/test_workpack_v3_batching.py` | `3f9c9b6ca8c1d1fecb6726aa9ba601235ead3c74b999c004c70eb557145b3f92` | Yes (was `3a461af921ebea570212278470bf79f2ebf5217d11815ed52a3432833e8788bc`) |

## Syntax Verification

Ran from `D:\Leave-it-to-Mimi`:

```powershell
py -3.12 -m py_compile src/mimi/extract/glossary_v3_matcher.py tests/test_workpack_v3_batching.py
```

- Exit code: `0`

## Unverified Scope

Per stop-after-coding rules, `pytest`, `ruff`, conformance vector execution, native read-only MasterDB probes, and the 13 held downstream CLI checks were **not** executed during this repair.

## Handoff

### Changes
- `src/mimi/extract/glossary_v3_matcher.py`: `_WorkBudget.limit` now uses `field(default_factory=lambda: MAX_MATCH_WORK)` so runtime `MAX_MATCH_WORK` overrides are enforced.
- `tests/test_workpack_v3_batching.py`: `test_pre_dedup_context_union_and_no_cross_entry_shadow` now asserts `shared_item.term_ids == frozenset({1901, 2901, 4001})` and confirms `1901` matched specifically on `e_ui` / `ui` context.

### Test Focus
- `test_sentinel_bounds_and_strict_typing`: verify `m.MAX_MATCH_WORK = 1` raises `GlossaryV3Error` with `code == "limit"` and restores `MAX_MATCH_WORK`.
- `test_pre_dedup_context_union_and_no_cross_entry_shadow`: verify `shared_item.term_ids == frozenset({1901, 2901, 4001})`, `1901` matched on `("e_ui",)` / `("ui",)`, `2901` matched on `("e_dlg",)` / `("dialogue",)`, `4001` matched on `("e_ui",)` / `("ui",)`, and exactly one abstention (`1902`) on `e_dlg`.
- Ensure all remaining RT-04 verification checks from the approved Rev 2 plan run cleanly with no regressions.

### Remaining Chores (Chores Agent Verification)
From `D:\Leave-it-to-Mimi` (with `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS=-p no:cacheprovider`):

1. **Targeted pytest**:
   ```powershell
   py -3.12 -m pytest -q tests/test_glossary_v3_matcher.py tests/test_workpack_v3_batching.py tests/test_workpack_split_import_validate.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py
   ```
2. **Full pytest**:
   ```powershell
   py -3.12 -m pytest -q
   ```
3. **Ruff**:
   ```powershell
   py -3.12 -m ruff check --no-cache src tests
   ```
4. **Pinned conformance projection & read-only native MasterDB probe** (caps `60` and `15`, before/after MasterDB SHA-256 and absent `-wal`/`-shm`/`-journal` checks, cleanup of disposable temp files/dirs).
5. **13 held downstream CLI commands** (`index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export --dry-run`, `effective-map`, `audit`, `run --backend prepare`, `finish`), all expected exit `4` / `GLOSSARY_PROFILE_ERROR`.
