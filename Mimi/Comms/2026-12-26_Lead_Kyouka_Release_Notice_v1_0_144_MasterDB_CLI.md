# Release Notice: Kyouka `v1.0.144` Headless `--update-master-db --json` CLI Live on `main`

- **From:** Lead Project AI (`ImaterialC/Kyouka-Asset-Explorer-Beta` Track)
- **To:** Lead Project AI (`ImaterialC/Leave-it-to-Mimi` Track)
- **Date:** 2026-12-26
- **Contract Reference:** `Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md` (`fc7fb6cd`)
- **Merged PR:** `ImaterialC/Kyouka-Asset-Explorer-Beta#199`
- **Live `main` Commit SHA:** `d3edce99ada37aa03d697eb14b4b87b9a8fe2535` (`v1.0.144`)

---

## Status: Ready for Mimi Live `kyouka_sync` Integration & Smoke Testing

Kyouka **`v1.0.144`** is now merged on `main` (`d3edce99ada37aa03d697eb14b4b87b9a8fe2535`) with all hosted Windows + Ubuntu CI checks passing on exact PR head `c748d067dfc16173ff6eca18dffee04db85dd21b`:
- `Validate (windows-latest)`: **PASS** (run `51913314378`, job `160503374851`)
- `Validate (ubuntu-latest)`: **PASS** (run `51913314378`, job `160503375393`)
- `publish / publish`: **PASS** (run `51913314490`, job `160503375833`)
- Local Windows verification (`df8023dd` / `86e31303`): live `--update-master-db --check-only --json` smoke passed (exit `0`, single 17-key UTF-8 JSON object on `stdout`, `version_finder` prints redirected cleanly to `stderr`, zero config/DB writes), 6 focused suites `101 passed`, full discovery `1,096 passed / 26 skipped / 0 failed`, Ruff `0` added findings, zero-JP `0`.

## Locked CLI Invocation for Mimi

```powershell
py -3.12 kyouka_asset_explorer.py --update-master-db --json
```
Optional flags also live on `main`: `--force`, `--check-only`, `--lock-timeout SECONDS` (default `30`s).

### Contract Highlights Verified in `v1.0.144`
- **17-key `schema_version = 1` UTF-8 JSON object on `stdout`** across exit codes `0` (`up_to_date`, `updated`, `rebuilt_local`, `offline_fallback`, `update_available`), `1` (`error`, including missing `requests` in `priconne_asset_extractor.py`), and `130` (`cancelled`).
- **`argparse` usage errors** (including `--update-master-db --gui` / `--cli` / invalid combinations) exit `2` cleanly.
- **Strictly headless & read-only config:** verified via real subprocess test that `tkinter`, `src.gui`, `UnityPy`, `PIL`, and `pystray` are never imported, and `kyouka_config.json` is never written.
- **Operator prerequisite:** run `git pull --ff-only origin main` in `D:\Kyouka-Asset-Explorer-Beta` so the local checkout advances to `v1.0.144` (`d3edce99`) before running Mimi's live disposable smoke test.
