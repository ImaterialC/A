# Kyouka `v1.0.148` Verification Report — CLI Bundle JSON Implementation

- **Date:** 2026-12-27
- **Verifier:** Chores Agent (Devin)
- **Worktree / Branch:** `D:\Kyouka-v148` on `feat/cli-texture-inventory-sync-json`
- **Base:** `ba71a54bb896e793b845dd28651afdc1a57c1c1d` (v1.0.147, live `origin/main` head at verification time)
- **Implementation report:** `Reports/2026-12-27-cli-bundle-json-implementation-report.md`
- **Approved plan:** `Plans/2026-12-27-cli-texture-inventory-and-sync-json-plan-rev2.md` (`fcc01e0`)

## Verification results

| # | Check | Result | Evidence |
|---|-------|--------|----------|
| 1 | Focused unittest suite (7 files, `-v`) | **PASS** | `Ran 109 tests in 8.658s — OK` (re-run after lint fixes) |
| 2 | `compileall -q src tests priconne_asset_extractor.py kyouka_asset_explorer.py` | **PASS** | exit 0 |
| 3 | Ruff on 18 touched/new `.py` files | **PASS — 0 added findings** | Baseline-diff method: ruff finding counts per file identical to `ba71a54b` baseline; 2 new files clean. 8 initial added findings (SIM102, I001×2, F401, PIE810, SIM211×2) were fixed mechanically before commit |
| 4 | Full discovery, `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__` | **PASS** | `Ran 1137 tests in 117.302s — OK (skipped=29)` |
| 5 | `kyouka_asset_explorer.py --help` | **PASS** | `--list-bundles`, `--bundle-list`, `--manifest`, `--json` all present. Note: default cp932 console hits a pre-existing `UnicodeEncodeError` on the em-dash in the argparse description (present at base `ba71a54b`, unrelated to this change); `PYTHONUTF8=1` renders help cleanly |
| 6 | Live read-only `--list-bundles --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_name_1001\\.unity3d$" --json` | **PASS** | Exit 0; single-line UTF-8 JSON on stdout (`schema_version:1, command:"list_bundles", status:"ok", truth_version:"10071920", count:1`); INFO logs on stderr; **0 files written** in fresh temp cwd (verified twice, including a clean `PYTHONPATH` run) |

## Fixes applied during verification (all trivial, no logic/contract changes)

1. **Ruff `0 added findings` gate:** mechanical fixes only — import ordering (`src/dataminer_workers.py`, `tests/test_cli_bundle_json.py`), removed unused `DownloadMode` import, `startswith(("..", "/"))` tuple, `not isinstance(...)` / `not any(...)` SIM211 rewrites, and a combined `if` for SIM102 in `src/cli.py` argument validation (semantics identical).
2. **`test_startup_probe` regression (real defect found & fixed):** `src/version_finder.py::_discover_version` began calling `get_cached_version(host, read_only=...)`, which broke the test's `lambda host: None` stub (TypeError swallowed by the probe thread → `started.wait(2)` assertion). Fixed by calling `get_cached_version(host)` on the default path and `get_cached_version(host, read_only=True)` only when `read_only_cache` is set — preserves the historical call signature for monkeypatched/test callers while keeping the new read-only seam. `tests.test_startup_probe`: 15/15 OK after fix; full discovery green.

## Version & doc sync (v1.0.148)

- `src/__init__.py` → `1.0.148` (next patch recalculated from live `origin/main` = `ba71a54b` / v1.0.147)
- `README.md` version header → 1.0.148
- `LEDGER.md` revision preamble → 1.0.148 + new "Current revision" entry
- `docs/ledger/ARCHITECTURE.md` — added `src/cli_json_reports.py` source-map row; extended CLI row
- `docs/ledger/DOWNLOAD_PIPELINE.md` — new "Headless CLI JSON contracts (1.0.148)" section (inventory + sync schemas, `--bundle-list` bounds, read-only seams, error redaction)
- Post-bump re-run: `test_cli_bundle_json.py` + `test_cli_update_master_db.py` → `Ran 29 tests — OK`

## Git status

- **Commit:** `981dd8e82eb31e04f7f5c3ffd718874bd5a845b2` on `feat/cli-texture-inventory-sync-json`
- **Push:** `origin/feat/cli-texture-inventory-sync-json` — pushed successfully
- **PR / CI / merge:** **BLOCKED — `gh` CLI is not authenticated in this environment** (`gh auth status`: "You are not logged into any GitHub hosts"; no `GITHUB_TOKEN`/`GH_TOKEN` env, no `~/.config/gh`). Per task instructions, stopped after push.
- **Worktree `D:\Kyouka-v148` and branch preserved as-is** (merge/cleanup steps not executed).

## Remaining manual steps

1. `gh auth login` (or provide a token), then: `gh pr create` targeting `main`, wait for Windows + Ubuntu `quality.yml` checks on head `981dd8e8`, squash-merge.
2. After merge: fast-forward `D:\Kyouka-Asset-Explorer-Beta` local `main` to `origin/main`, remove worktree `D:\Kyouka-v148`, delete local + remote `feat/cli-texture-inventory-sync-json`.
