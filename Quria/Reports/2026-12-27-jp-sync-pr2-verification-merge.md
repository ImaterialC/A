# Quria JP Sync PR 2 — Verification & Delivery Report

Date: 2026-12-27
Branch: `feat/jp-sync` (worktree `D:\Quria-jp-sync-pr2`, baseline `eaf5c82d` = v0.1.8)
PR: https://github.com/ImaterialC/Quria-Texture-Studio/pull/9
Merge commit: `7a0d1f057c4ffd3c12adb7a508bec7e57ad66046` (squash)
Final version: **0.1.9** (`d796dd9` auto bump; `version.py` and `version-bumps.log` untouched manually — row `9 0.1.8 0.1.9 7a0d1f0…` appended by workflow)

## Errors found and disposition

### 1. REAL BUG — `--repair` always failed on this machine (fixed before delivery)

- **Location:** `src/quria/core/jp_sync.py` — `_repair_targets()` stored a raw `os.stat_result`; `_extract()` compared `dest.stat() != repairs[name]`.
- **Cause:** `os.stat_result` equality includes `st_atime`. `_valid_png()` reads the file for validation, which bumps atime on filesystems with last-access-time updates enabled (this Windows host). Result: deterministic false positive `"Repair target changed during extraction"`, `status: partial`, exit 1, PNG left corrupt. Latent on systems with atime disabled.
- **Evidence:** `stat → read_bytes → stat` reproduced `equal: False` with only index 7 (`st_atime`) differing (`1798335455 → 1798335469`). Failed run: `{"status":"partial","failed":{"unit_chara_serif_100101_01.unity3d":"Repair target changed during extraction"}}`.
- **Fix applied (with user awareness mid-task):** `_stat_signature()` compares `(st_mode, st_ino, st_dev, st_size, st_mtime_ns, st_ctime_ns)` — atime excluded; repair re-validates signature after `_valid_png(dest)` and aborts if the destination became valid or changed during the read. After the fix, corrupt-PNG repair succeeded repeatedly (`repaired: [...]`, valid PNG, exit 0).
- **Impact if unfixed:** the headline `--repair` feature could never succeed on affected machines.

### 2. CI `publish / publish` failure — unrelated, pre-existing

- **What:** `Riri-the-splitter` reusable workflow (`riri-ai-slices.yml`) fails with `Riri exited with status 2` → log: `Repository inventory exceeded the shared 30.0s deadline`.
- **Evidence it is not caused by this PR:** identical failure on PR #8 head `59dc920` (which merged) and on main push `7a0d1f0`; no branch protection / required checks configured (protection API 404); rerun attempt returned 404 (token lacks actions write).
- **Disposition:** non-blocking infrastructure flake; substantive CI (`unit-tests`, `gui-smoke`) is green. Reported, not "fixed" — out of scope.

### 3. Transient/environmental notes (not defects)

- Real-inventory oddball `unit_chara_serif_108401png.unity3d` → `chara_serif_108401png.png` fails `SERIF_RE`; correctly reported under `unresolved` → coverage `unverified`, never `missing`. Expected behavior.
- Offline probe via dead `HTTP(S)_PROXY=127.0.0.1:9`: DB check still succeeded (Kyouka used local manifest cache) but `--list-bundles` failed; Quria returned sanitized error, `status: error`, exit 1, no partial writes. Recovery without proxy: immediate `ok`.

## Real Windows smoke test (disposable env `D:\Temp\quria-pr2-verify`, since deleted)

Disposable copies only: Kyouka v1.0.148 (`939f8ca4`, robocopy minus `.git`), `kyouka_config.json` repointed to disposable `jptex` output, `master_cdb_derived.db` + meta + provenance + `cdb_cache` + `manifests`, JP root = copy of `D:\CDN\a\unit\{name,serif}` (356 + 1289 PNGs). Live game, deployed translations, and shared databases were never touched.

| Scenario | Result |
|---|---|
| `jp check` baseline | exit 0; `up_to_date` 10071920/10071920; coverage `unverified` (1 unresolved bundle); missing 0 |
| `jp sync` no-op | exit 0, `status ok`, zero added/repaired/failed — idempotent |
| Selective download (deleted `chara_serif_100101_01.png`) | exit 0; exactly 1 bundle extracted; valid PNG 1024×32; raw `.unity3d` cached under `a/unit/assetbundle/` |
| Corrupt PNG, no `--repair` | untouched, still counted present, exit 0 (presence-scan limitation documented) |
| Corrupt PNG + `--repair` | **failed before fix (bug #1)** → after fix: `repaired`, valid PNG, exit 0 |
| Healthy PNG + `--repair` | no-op, SHA-256 identical, exit 0 |
| `--repair` bad paths (missing file, outside JP root, `master.db`, non-inventory name) | all rejected, exit 1, clear error |
| Locked PNG (share-read-only lock held) | `status partial`, `failed` = WinError 5, exit 1, dest untouched; after unlock repair succeeded |
| Older DB (`meta.version` → 10071910 ⇒ `update_available`) | Kyouka update ran for real; DB rebuilt (meta `updated_at` refreshed, sha256 identical — deterministic re-derivation of same CDB); re-probe `up_to_date`; sync completed exit 0. Note: remote TruthVersion was still 10071920, so no genuinely new units existed to inventory — fresh inventory ran regardless |
| Shared readers (2 processes) vs exclusive replacement | `Cannot lock …master_cdb_derived.db [WinError 32]`, exit 1, fail-fast; after release update proceeded — lock release verified |
| Concurrent sync (kyouka-root lock held) | second sync rejected `Cannot lock …kyouka`, exit 1; first completed `ok` |
| Offline (dead proxy) → recovery | error exit 1 sanitized; recovery `ok` exit 0 |
| Hash snapshot (1655 files: all JP PNGs, kyouka_config, DB meta, provenance, Quria config) | **zero unexpected diffs**; temp `quria-jp-*` dirs auto-cleaned; sibling/draft/QC/EN untouched |

Not exercised live (covered by offline tests instead): mid-extraction cancellation keystroke, "destination changed during extraction" race (simulated via stub tamper), >10k selection bound (stub).

## Automated verification

- `python -m compileall -q src/quria .github/scripts tests` — clean.
- `pytest -v` full suite — **139 passed, 63 subtests** (incl. new `tests/test_jp_sync.py`: 38 tests covering config round-trip, pin/incompatible-settings/provider/path rejections, ambiguous+offline versions, empty/mismatched inventory, duplicate/missing/invalid sync reports, retryable-conversion retry, transport-error partial, cancellation+resume, selection limits, malformed JSON, lock rejection, CLI text/JSON/exit codes 0/1/130).
- Offscreen GUI smoke (`QT_QPA_PLATFORM=offscreen … -k pyside6_gui_offscreen_smoke`) — **1 passed**.
- Scoped lint: repo has no lint gate (304 pre-existing ruff findings baseline); new `jp_sync.py` has 2 style notes (import wrap, nested-if) consistent with repo state — no action.
- CLI docs: README `jp sync` section + examples added.

## CI

- PR head `cd9d58e`: `unit-tests` ✅, `gui-smoke` ✅, `publish / publish` ❌ (unrelated Riri inventory timeout, see error #2).
- Merge `7a0d1f0` on main: `Quria Offline CI` ✅ (`unit-tests`, `gui-smoke`); `publish` ❌ same cause.
- Bump `d796dd9`: no CI runs (GITHUB_TOKEN pushes don't retrigger workflows — same as prior bumps); version-only commit.

## Cleanup

- Worktree `D:\Quria-jp-sync-pr2` removed; local `feat/jp-sync` deleted; remote branch auto-deleted on merge (verified via ls-remote).
- Disposable env `D:\Temp\quria-pr2-verify` (~330 MB: Kyouka copy, DB, JP PNG copy, scripts, snapshots) deleted.
- User's dirty checkout `D:\Quria-Texture-Studio` (branch `codex/name-calibration-experiment`) untouched; `version.py`/`version-bumps.log` never hand-edited.

## Files changed (PR #9)

`src/quria/core/jp_sync.py` (new), `src/quria/cli/main.py`, `src/quria/core/database.py`, `src/quria/core/jp_check.py`, `src/quria/core/kyouka.py`, `tests/test_jp_sync.py` (new), `README.md`.
