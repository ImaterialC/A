# Quria PR #8 verification, chores, and merge report

[Quria PR #8](https://github.com/ImaterialC/Quria-Texture-Studio/pull/8) | `feat/jp-check` | tested head `322eba6f46092b948c613cb7c326079e47d3e865` (chores commit on `bd29b526cf8e1e05e5006c397ee82fa24427687f`) | merged `59dc92080c9d60484a91f9deb4e3a7da3ba72826` | patch bump `eaf5c82d3adafba34ceb5fc5607345adceabe09a` (0.1.8)

## Scope

PR 1 only: `quria jp check` read-only Kyouka boundary (`core/kyouka.py`, `core/jp_check.py`, CLI wiring, `kyouka_sync` config). Work performed in isolated worktree `D:/Quria-jp-check-01a2b341`; the user's dirty `codex/name-calibration-experiment` workspace was untouched. No live game, client, or out-of-scope game files accessed. Kyouka was invoked only for documented read-only `--update-master-db --check-only` and `--list-bundles` inventory calls.

## Commands and results

| Check | Command | Result |
|---|---|---|
| Compile | `python -m compileall -q src/quria .github/scripts tests` | pass |
| Full suite (pre-chores, head `bd29b526`) | `python -m pytest -v` | 83 passed, 50 subtests, 0 failed, 0 skipped (PySide6 GUI smoke included on Windows) |
| Full suite (post-chores, head `322eba6`) | `python -m pytest -q` | 101 passed, 55 subtests, 0 failed, 0 skipped |
| New tests | `pytest tests/test_jp_check.py -v` | 18 passed, 5 subtests |
| Lint | `ruff check` on the four changed modules + new test file | clean after fixes; repo has no lint config and ~304 pre-existing whole-tree findings remain untouched |

No test skips: the GUI smoke test ran for real (PySide6 6.12.1 installed, Windows).

## Functional verification highlights

- **Live Windows smoke vs real Kyouka** (`D:/Kyouka-Asset-Explorer-Beta`, v1.0.148, TruthVersion `10071920`): `Master DB: up_to_date`, installed = remote = `10071920`, coverage `unverified`, `missing` 0/0. One genuine upstream anomaly bundle `unit_chara_serif_108401png.unity3d` maps to a PNG name failing `SERIF_RE`, so it is correctly reported under `unresolved` rather than `missing`.
- **`--json`**: single `schema_version: 1` object; warnings embedded in JSON, stderr only in text mode.
- **Default config** (no `config.json`): exit 1, coverage `unknown`, warning `Set kyouka_sync.root ...`.
- **Timeout**: stub Kyouka sleeping past the 60 s subprocess timeout -> exit 1 after 60.2 s, warning `Kyouka --update-master-db timed out`, coverage `unknown`.
- **Offline / cache**: fresh offline instance reports `unknown`; within one `JPChecker`, a previously fetched complete inventory is reused only for the same Kyouka root + TruthVersion (verified for same-version reuse, different-version miss, different-root miss).
- **Pin**: `kyouka_config.json` `"version"` -> `db_status: pinned`, remote `null`, exit 1 even when coverage completes.
- **DB scenarios**: missing DB -> `db_status: missing`; mismatched `db_path` -> rejected; `update_available` with warnings treated as offline, without warnings uses remote version; Kyouka `< 1.0.148` blocks coverage.
- **Launcher failures**: exit 2, garbage/partial JSON, wrong `schema_version`, and error payloads all surface as warnings with coverage `unknown`.
- **Texture scenarios**: one missing serif variant reported as the only gap; complete set -> `complete`; undecodable PNG bytes still count as present (check is filename-presence only, now documented); duplicate/malformed/ambiguous bundles -> `unresolved` + `unverified`, never `missing`.
- **Read-only proof**: SHA-256/mtime snapshots of `master.db`, Kyouka config, stub responses, and all fixture PNGs unchanged after checks; real Kyouka `git status` clean and DB/config mtimes predate the smoke runs.

## Errors observed

| Error | Scenario | Impact | Final status |
|---|---|---|---|
| `Riri exited with status 2` / `Repository inventory exceeded the shared 30.0s deadline` | `publish / publish` check on `bd29b526`, `322eba6`, rerun of `322eba6`, and every historical run incl. `main` pushes | CI check red; unrelated mirror tooling | Expected infra failure, not a PR defect; `main` is not branch-protected and substantive checks (`unit-tests`, `gui-smoke`) are green. Documented, non-blocking. |
| Invalid `\escape` in hand-written fixture JSON | First manual smoke config | Config rejected, exit 1 | Fixed fixture, rerun passed |
| `FileNotFoundError: /tmp/kb.json` | Windows Python cannot read Git-Bash `/tmp` | Diagnostic only | Reran with `%TEMP%` path |

All negative-path errors above the fold are assertion-expected and count as passes. No unexpected errors remained after rerun.

## Chores committed to the PR branch

Commit `322eba6` on `feat/jp-check` (pushed before merge):

- `tests/test_jp_check.py` — 18 offline tests covering the full Kyouka boundary, coverage states, cache scoping, pin/offline/update paths, read-only guarantee, config parsing, and CLI text/JSON exit codes.
- `README.md` — new "JP sync check" section: `kyouka_sync` config, required matching `master_db` path, Kyouka >= 1.0.148, output fields, presence-only semantics, and exit-code table (0 = remote known; 1 = unknown coverage or no remote version).
- `src/quria/core/kyouka.py` — explicit `check=False` on `subprocess.run` (only new-code lint finding).

## CI and merge

- PR head `322eba6`: `unit-tests` SUCCESS, `gui-smoke` SUCCESS, `publish / publish` FAILURE (chronic infra, see above). Branch `main` has no protection rules; no required checks configured.
- Squash-merged as `59dc920` at 2026-12-27T00:57:08Z. Post-merge `Quria Offline CI` on `59dc920`: SUCCESS.
- Automated bump `eaf5c82` -> `VERSION = "0.1.8"`, `.github/version-bumps.log` row `8 0.1.7 0.1.8 59dc920...` appended by the workflow (bump commits trigger no CI, same as prior bumps).

## Cleanup

- Worktree `D:/Quria-jp-check-01a2b341` and merged branch `feat/jp-check` removed after evidence capture; remote branch deleted by merge.
- Fixtures `D:/Temp/quria-jp-check/` removed; clone `D:/Temp/quria-report-A` removed after push.
- No changes were made to Kyouka, `D:/CDN`, game files, or the user's dirty Quria workspace.
