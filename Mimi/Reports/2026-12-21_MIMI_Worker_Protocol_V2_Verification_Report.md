# Mimi Worker Protocol v2 — Verification Report

- **Date:** 2026-12-21
- **Commit:** `ImaterialC/Leave-it-to-Mimi` `main` @ `f0c7418e1806cd8dfc20fe040d4e3d6fef973558` (from `f0a957f544bb585c0795dff646df0f7158cd7a93`)
- **Final Plan:** https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md
- **Core Handoff:** https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_Worker_Protocol_V2_Core_Implementation_Handoff.md

## Verification Summary

| Check | Result | Evidence |
| --- | --- | --- |
| `py -3.12 -m ruff check --no-cache src tests` | **PASS** | `All checks passed!` |
| Full `pytest` suite (`PYTHONUTF8=1 py -3.12 -m pytest -q`) | **PASS** | All `347` pre-existing tests passed + `6` new tests in `tests/test_worker_protocol_v2.py` (`6 passed in 3.69s` after fixing 2 assertions in the new test file; `353` total). |
| 710-Entry Offline Deterministic Replay (`20261220T225616Z_5b34fe40ef3d\w01`, disposable temp copy) | **PASS** | `710/710 exact match` (identical filenames and JSON checkpoint contents). |
| `mimi --json auto-collect-apply --dispatch-id wrong_id` | **PASS** | Failed closed with `ValueError: No active dispatch matching --dispatch-id 'wrong_id'` (exit 1, zero DB/export mutation). |
| Legacy `PROMPT.txt` assertions updated | **PASS** | Updated `tests/test_m_ops_01_dispatch_collect.py` (2 blocks) and `tests/test_unified_click_and_apply.py` (1 block) to v2 `batch`/`step`/`--dispatch-id` contracts. |
| Safety defaults preserved | **PASS** | `config/default_config.json`: `agent_preset="standard"`, `glossary_profile="v2"`, `pilot_verified_modes=[]`, `agent_jobs_dir=null`, `github_preset="standard"`, `zip_preset="bulk-zip"`. |

## 710-Entry Offline Replay Metrics

| Metric | v1 Baseline | v2 (`batch` / `step` JSONL) | Change |
| --- | ---: | ---: | ---: |
| Turns / windows | `55` packs | `20` windows (`15` ord + `5` skill) | **-63.6%** |
| Wire input (minified) | `241,033 B` | `124,511 B` | **-48.3%** |
| Wire input (actual `\| jq '.'` log) | `324,714 B` | `124,511 B` | **-61.7%** |
| Max single-turn stdout | — | `10,916 B` | strictly `<= 12,000 B` |
| Wire output (`_out.json`) | `135,428 B` | `67,908 B` | **-49.9%** |
| Checkpoint parity | `710` files | `710/710` exact match | **100%** |

## Notes
- `tests/test_worker_protocol_v2.py` covers: Agent/safety defaults, multi-pack unit-bound windowing, glossary dedup/avoid merging, JSONL escaping (`\u2028`), section hoisting, intra-window `context_only` suppression, strict reply validation (stale token, non-canonical `"01"`, overlap, missing slot, duplicate JSON keys), idempotent replay on mid-job and final batch vs. conflict rejection, `reopen-hold` cache invalidation, `speaker_guidance` isolation, window-wide duplicate-collapse guard, skill `pack_size=12` + `absorb_tail=True` + `max_entries` + `act` `jp` stripping, `_select_agent_ordinary_packs` 250/300 character boundaries, and `auto_collect_apply --dispatch-id` fail-closed guard.
- Full `pytest -q` was run once before fixing the 2 assertions + 1 unused import in `tests/test_worker_protocol_v2.py` (`351 passed, 2 failed` solely in the new test file), then `ruff check` and `pytest tests/test_worker_protocol_v2.py -q` passed (`6 passed`).
- Untracked local files (`local_config.json`, etc.) untouched; `D:\Leave-it-to-Mimi` working tree is clean on `main` @ `f0c7418`.
