# M-GCV3-02-PRE Verification and Publish (post-rename ledger `b4f1ef36…45d451`)

## Result

**PASS — all checks passed, source committed and pushed.**

Steps 1–4 passed completely on the exact post-rename 8-file ledger: branch/HEAD/status and all eight worktree SHA-256 digests matched, the combined targeted suite reported **89 passed**, the full suite reported **231 passed**, Ruff with `--no-cache` reported **All checks passed!**, and the native Windows read-only MasterDB smoke check returned `ok: true` with **378 / 61 / 26** resolved while the downstream v3 `split` hold returned exit **4** / `GLOSSARY_PROFILE_ERROR` with no workspace created and the native MasterDB byte-identical with zero sidecars. Only after those passed, the exact 8 files were staged, committed as **`719ddf2f224adc8d656e776ced7ed83a5a2733ee`** on `feat/m-gcv3-02-pre-safety-hardening` and pushed to `origin` (`ImaterialC/Leave-it-to-Mimi`). No source/test file was edited. `Leave-it-to-Mimi.zip` was never staged or committed and remains untouched.

- Pushed commit: `719ddf2f224adc8d656e776ced7ed83a5a2733ee`
- Tree (`HEAD^{tree}`): `79fa61598f8a8cf9db1d27fcedd8739067fcb20b`
- Parent: `69968bdb7fa267c446ae978964dd403991f38f73`
- Branch: `feat/m-gcv3-02-pre-safety-hardening` → `origin/feat/m-gcv3-02-pre-safety-hardening` (new branch; `origin/main` still `69968bdb7fa267c446ae978964dd403991f38f73`)
- Commit message: `M-GCV3-02-PRE: harden workspace alias, WAL snapshot, provenance, apply/undo, retirement, and portability`
- No PR was opened and nothing was merged to `main`.

## Environment

Native Windows (`platform win32`), PowerShell 7, session date 2026-12-19 (Asia/Bangkok, +07:00). Git `2.51.0.windows.1`. Python `3.12.10`, pytest `9.2.0` (pluggy `1.7.0`, plugins `anyio-4.16.0`, `hypothesis-6.170.36`, hypothesis profile `default`; rootdir `D:\Leave-it-to-Mimi`, configfile `pyproject.toml`), Ruff `0.17.6`.

Source repo `D:\Leave-it-to-Mimi` (origin `https://github.com/ImaterialC/Leave-it-to-Mimi.git`); upstream pinned blob source `C:\[Gacha]\PriconneRe-TL`; native MasterDB `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`; coordination repo `D:\A` (origin `https://github.com/ImaterialC/A.git`).

Environment handling for every Python invocation (each pwsh call is a fresh process):

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTEST_ADDOPTS='-p no:cacheprovider'; Remove-Item Env:RUFF_NO_CACHE -ErrorAction SilentlyContinue
```

At session start `PYTHONDONTWRITEBYTECODE`, `PYTEST_ADDOPTS`, `RUFF_NO_CACHE` were all unset; before Ruff `RUFF_NO_CACHE set? False` was re-confirmed. `RUFF_NO_CACHE` was never set; Ruff was run with the CLI flag `--no-cache`.

Context: an earlier attempt in this thread stopped at prechecks because the ledger then expected `f5c92548…b53b8e` for the untracked test file (recorded in `Mimi/Reports/2026-12-19_M-GCV3-02-PRE_Verification.md`); the owner then corrected the ledger to the on-disk post-rename digest `b4f1ef36…45d451`. This run is the first-handed verification of that content (`b4f1ef36…`, git blob `79a95226ff22cb54768863545ded08ac62b3e3f8`, 16,835 bytes).

## Step 1 — Prechecks (read-only) — PASS

Precheck opened 2026-12-19T18:07:09+07:00.

```text
git branch --show-current                       → feat/m-gcv3-02-pre-safety-hardening   [exit 0]
git rev-parse HEAD                              → 69968bdb7fa267c446ae978964dd403991f38f73 [exit 0]
git remote -v                                   → origin https://github.com/ImaterialC/Leave-it-to-Mimi.git (fetch/push)
git status --short --untracked-files=all        [exit 0]
 M config/default_config.json
 M src/mimi/cli.py
 M src/mimi/extract/glossary_sync.py
 M src/mimi/extract/readonly.py
 M src/mimi/xuat/archiver.py
 M src/mimi/xuat/codec.py
 M src/mimi/xuat/exporter.py
?? Leave-it-to-Mimi.zip
?? tests/test_safety_hardening_pre.py
```

### Exact 8-file SHA-256 ledger (worktree bytes; identical in Step 4 post-checks and after push)

| Git status | Path | Expected SHA-256 | Observed SHA-256 | Result |
|---|---|---|---|---|
| M | `config/default_config.json` | `00a9d9595bdf5db9e847f62c6c858583e85e03b17d6f33570282f146a36de12e` | `00a9d9595bdf5db9e847f62c6c858583e85e03b17d6f33570282f146a36de12e` | MATCH |
| M | `src/mimi/cli.py` | `fff518d13bd33dba3bcddfd1ceeaab7a31c40e0d81f83737ca2b91c18471b046` | `fff518d13bd33dba3bcddfd1ceeaab7a31c40e0d81f83737ca2b91c18471b046` | MATCH |
| M | `src/mimi/extract/readonly.py` | `1a5c6d22fde3cbf5b98f762388deb16965198e263ef4a04c75bb4773a946c871` | `1a5c6d22fde3cbf5b98f762388deb16965198e263ef4a04c75bb4773a946c871` | MATCH |
| M | `src/mimi/extract/glossary_sync.py` | `5ae40ebeb3fb1e043a694b2425a666b3cc120bfd29851530ec3bc3a5e9f262e1` | `5ae40ebeb3fb1e043a694b2425a666b3cc120bfd29851530ec3bc3a5e9f262e1` | MATCH |
| M | `src/mimi/xuat/exporter.py` | `f201a0bc4627db4443838b443b1c510b0afc54025118301a8da8b76e2e55dd26` | `f201a0bc4627db4443838b443b1c510b0afc54025118301a8da8b76e2e55dd26` | MATCH |
| M | `src/mimi/xuat/archiver.py` | `932fc57929afb09444cf84857c162e75e6e40890ee1ef0c2074eb9c55dc376b3` | `932fc57929afb09444cf84857c162e75e6e40890ee1ef0c2074eb9c55dc376b3` | MATCH |
| M | `src/mimi/xuat/codec.py` | `ad43f29e4a448d2a5b681d58ba1bbfe16a407bebbde6620d435cb272b6e8a594` | `ad43f29e4a448d2a5b681d58ba1bbfe16a407bebbde6620d435cb272b6e8a594` | MATCH |
| ?? (new) | `tests/test_safety_hardening_pre.py` | `b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451` | `b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451` | MATCH |

Hashes computed with `Get-FileHash -Algorithm SHA256 -LiteralPath <path>` lower-cased. No `MISMATCH` occurred in Step 1.

### Pre-existing untracked artifact (observed only)

`Leave-it-to-Mimi.zip`: 2,910,093 bytes, LastWriteTime `2026-12-19T12:01:31.0530282+07:00` (pre-session), SHA-256 `07af5dcea71c95565afdadef086bbdea165ef2654d490cbf2cf4dee4ba858d08`. Not opened, copied, staged, committed or deleted.

### Native MasterDB before (read-only hashing only)

| Property | Before |
|---|---|
| Path | `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` |
| SHA-256 | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` (== expected) |
| Size / LastWriteTime | 8,785,920 bytes / 2026-12-09 21:35:38.7503264 +07:00 |
| `master_cdb_derived.db-wal` | absent (`Test-Path` False) |
| `master_cdb_derived.db-shm` | absent |
| `master_cdb_derived.db-journal` | absent |

Directory files matching `master_cdb_derived.db*`: only `master_cdb_derived.db` and the pre-existing `master_cdb_derived.db.meta.json` (1,034 bytes, 12/9/2026 21:35:38).

### `D:\Leave-it-to-Mimi\reports\` snapshot before

| File | SHA-256 | Size | LastWriteTime (+07:00) |
|---|---|---|---|
| `reports/audit_report.json` | `1e6853535d44aed9f419144887113ecad7d8f3ee3fac59b5af1d16a8824b713c` | 6,585,876 | 2026-12-15T22:47:56.1407787 |
| `reports/audit_report.md` | `bf9c04564fac456148246ad2e51e209705af61680bfc56c9624ce4cfe8e8448e` | 13,124 | 2026-12-15T22:47:56.1447950 |
| `reports/quarantined_non_jp.json` | `b1ab46966dd1d934f7882303af9b83db15d248c82736ebf7210a09bc83749ce8` | 211,712 | 2026-12-16T19:18:43.8421877 |
| `reports/quarantined_non_jp.md` | `3515e4ece396ed9ae2c60a0d8fac81803fc0219e981e2d60539193468d997597` | 2,091 | 2026-12-16T19:18:43.8432393 |

No subdirectories or other files.

## Step 2 — Automated tests and Ruff lint — PASS (3/3)

All commands run from `D:\Leave-it-to-Mimi` with the environment above.

### 2a. Combined targeted suite

```text
py -3.12 -m pytest -q tests/test_safety_hardening_pre.py tests/test_extract_and_delta.py tests/test_glossary_profile_and_readonly.py tests/test_exporter_archive_and_undo.py tests/test_phase6_regressions.py tests/test_xuat_codec_and_forms.py tests/test_glossary_v3_extract_and_candidates.py
```

```text
........................................................................ [ 80%]
.................                                                        [100%]
89 passed in 16.39s
[exit code: 0]  elapsed=17.64s
```

**PASS** — exit `0`, 89 passed, 0 failed, 0 skipped (includes `tests/test_phase6_regressions.py::test_removed_paid_runner_references_are_absent`, the test that failed on the earlier mismatched content).

### 2b. Full suite

```text
py -3.12 -m pytest -q
```

```text
........................................................................ [ 31%]
........................................................................ [ 62%]
........................................................................ [ 93%]
...............                                                          [100%]
231 passed in 17.27s
[exit code: 0]  elapsed=18s
```

**PASS** — exit `0`, 231 passed, 0 failed, 0 skipped.

### 2c. Ruff lint

```text
py -3.12 -m ruff check --no-cache src tests
```

```text
RUFF_NO_CACHE set? False
All checks passed!
[exit code: 0]  elapsed=0.13s
```

**PASS** — exit `0`, no findings.

### Supplementary evidence — verbose per-test result for the new hardening suite

Run after 2a–2c had passed and before Step 3, same environment: `py -3.12 -m pytest -v tests/test_safety_hardening_pre.py` → exit `0`, `collected 26 items`, `26 passed in 4.39s`. All 26 passed on native win32; none skipped, none xfailed.

```text
tests/test_safety_hardening_pre.py::test_workspace_source_hardlink_alias_rejected PASSED
tests/test_safety_hardening_pre.py::test_workspace_alias_guard_covers_all_configured_inputs PASSED
tests/test_safety_hardening_pre.py::test_open_readonly_refuses_active_nonempty_wal PASSED
tests/test_safety_hardening_pre.py::test_open_readonly_refuses_journal_and_shm_but_allows_empty_wal PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[{] PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[] PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[[]] PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[null] PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[42] PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[{"glossary": "v2"}] PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[{"glossary": {"profile": 123}}] PASSED
tests/test_safety_hardening_pre.py::test_broken_or_malformed_provenance_fails_closed[{"glossary": {}}] PASSED
tests/test_safety_hardening_pre.py::test_valid_prior_provenance_without_glossary_treated_as_v2[{}] PASSED
tests/test_safety_hardening_pre.py::test_valid_prior_provenance_without_glossary_treated_as_v2[{"meta": {"version": "1.0"}}] PASSED
tests/test_safety_hardening_pre.py::test_apply_refuses_dirty_orphan_or_untracked_destination[True] PASSED
tests/test_safety_hardening_pre.py::test_apply_refuses_dirty_orphan_or_untracked_destination[False] PASSED
tests/test_safety_hardening_pre.py::test_apply_preflight_blocks_before_mutating_other_files PASSED
tests/test_safety_hardening_pre.py::test_undo_preserves_recreated_orphan_and_stays_active PASSED
tests/test_safety_hardening_pre.py::test_undo_blocks_missing_or_tampered_backup PASSED
tests/test_safety_hardening_pre.py::test_undo_blocks_wrong_text_root PASSED
tests/test_safety_hardening_pre.py::test_undo_blocks_non_committed_manifest PASSED
tests/test_safety_hardening_pre.py::test_non_utf8_retirement_skipped_with_warning_and_bytes_preserved PASSED
tests/test_safety_hardening_pre.py::test_find_duplicate_lines_strict_utf8_modes PASSED
tests/test_safety_hardening_pre.py::test_archive_duplicates_skips_non_utf8_without_rewriting PASSED
tests/test_safety_hardening_pre.py::test_default_config_uses_forward_slash_relative_paths PASSED
tests/test_safety_hardening_pre.py::test_verify_dotnet_regex_reports_missing_powershell PASSED
```

In particular the native Windows hard-link test `test_workspace_source_hardlink_alias_rejected` **ran and passed** (not skipped).

## Step 3 — Read-only native Windows MasterDB smoke check — PASS

Temporary directory created for this run only: `C:\Users\Cornelia\AppData\Local\Temp\mimi_gcv3_02_pre_verify_1d426031efaf` (under `%TEMP%`, unique GUID-suffixed name). Before extraction it contained no `ws` directory (`ws exists: False`).

### 3a. Pinned upstream glossary blob extraction (binary-safe)

```powershell
git -C 'C:\[Gacha]\PriconneRe-TL' rev-parse --verify '03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b^{commit}'   # 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b
git -C 'C:\[Gacha]\PriconneRe-TL' cat-file -t '03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json'   # blob
git -C 'C:\[Gacha]\PriconneRe-TL' cat-file -s '03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json'   # 150543
cmd /c "git -C `"C:\[Gacha]\PriconneRe-TL`" cat-file blob 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json > `<tmp_dir>\glossary.json`""   # exit 0
```

`git cat-file blob` writes the raw blob bytes to stdout and the shell redirection wrote them verbatim; no text decoding or newline translation was applied by the pipeline. Result: `<tmp_dir>\glossary.json`, 150,543 bytes, SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756` == expected (MATCH). `git hash-object --no-filters` of the extracted file: `a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b`. The upstream repo was only read. The tool reported no bytecode/cache need on the upstream side.

### 3b. `validate-glossary` under `v3-safe-external-1` (read-only)

Process environment for the command: `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`, `RUFF_NO_CACHE` unset, `MIMI_REPORTS_DIR=<tmp_dir>\reports` (did not exist), cwd `D:\Leave-it-to-Mimi`.

```text
py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_dir>\glossary.json --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_dir>\ws\mimi.db validate-glossary
```

The first invocation wrote its JSON to stdout (366,335 bytes, 0 bytes stderr); that shell's display was flooded by the large JSON document and its exit marker was lost in display truncation. The identical command was therefore re-run with stdout/stderr redirected to files in `<tmp_dir>` so the exit status could be captured explicitly (it is the same read-only command; both outputs were 366,335 bytes):

```text
[validate-glossary exit code: 0]
stderr bytes: 0  stdout bytes: 366335
ok=True status=ok scope=read_only_masterdb_coverage_only profile=v3-safe-external-1
playable_units_resolved=378 applicable_variants_resolved=61 guilds_resolved=26
source_db.db_sha256=5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c read_only_mode=ro_immutable_query_only
ws exists after validate: False
```

**PASS** — exit `0`, stderr empty, JSON parsed cleanly (`ConvertFrom-Json`). Key assertions:

| Assertion | Expected | Observed | Result |
|---|---|---|---|
| Exit code | 0 | 0 | PASS |
| `ok` | `true` | `true` | PASS |
| `playable_units_resolved` | 378 | `378` (`counts.playable_units_resolved`; `resolved_playable_units` array length 378; total 378, unresolved 0) | PASS |
| `applicable_variants_resolved` | 61 | `61` (`counts.applicable_variants_resolved`; `resolved_variants` array length 61; missing 0) | PASS |
| `guilds_resolved` | 26 | `26` (`counts.guilds_resolved`; `resolved_guilds` array length 26; missing 0, conflicting 0) | PASS |
| `<tmp_dir>\ws` | remains absent | `Test-Path` False | PASS |

Selected fields from the JSON (not the full 366 KB payload):

```json
{
  "ok": true,
  "status": "ok",
  "scope": "read_only_masterdb_coverage_only",
  "profile": "v3-safe-external-1",
  "schema_version": 3,
  "contract_revision": 1,
  "snapshot": {
    "profile": "v3-safe-external-1",
    "schema_version": 3,
    "contract_revision": 1,
    "sha256": "86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756",
    "glossary_path": "<tmp_dir>\\glossary.json",
    "updated_at": "2026-12-16",
    "entries_total": 348,
    "active_entries": 348,
    "deprecated_entries": 0,
    "character_display_keys": 161,
    "variant_display_keys": 62,
    "active_guilds": 26,
    "unit_overrides": 2,
    "non_playable_units": 12,
    "character_voices": 27
  },
  "source_db": {
    "derived_db_path": "D:\\Kyouka-Asset-Explorer-Beta\\master_cdb_derived.db",
    "db_sha256": "5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c",
    "game_version": "10071800",
    "read_only_mode": "ro_immutable_query_only"
  },
  "schema_evidence": {
    "present_tables": ["room_unit_comments", "unit_background", "unit_comments", "unit_data", "unit_profile", "unit_skill_data"],
    "missing_required_tables": [],
    "missing_optional_tables": [],
    "missing_columns": {}
  },
  "counts": {
    "unit_data_total": 465,
    "unit_data_resolved": 447,
    "unit_data_unresolved": 18,
    "playable_units_total": 378,
    "playable_units_resolved": 378,
    "playable_units_unresolved": 0,
    "playable_by_source": {"character": 129, "character_variant": 243, "non_playable_unit": 4, "unit_override": 2},
    "non_playable_units_total": 87,
    "non_playable_units_resolved": 69,
    "non_playable_units_unresolved": 18,
    "applicable_variants_total": 61,
    "applicable_variants_resolved": 61,
    "applicable_variants_missing": 0,
    "guilds_total": 26,
    "guilds_resolved": 26,
    "guilds_missing": 0,
    "guilds_conflicting": 0
  }
}
```

The report itself certifies the native DB read-only mode `ro_immutable_query_only` and the glossary snapshot digest `86e14702…48756`; the engine was given the native MasterDB only as `--derived-db`, never as `--workspace-db`. MasterDB re-hash immediately after validate: `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`, sidecars `-wal`, `-shm`, `-journal` all absent. `<tmp_dir>` after validate contained only `glossary.json` plus the captured stdout/stderr files; no `reports` directory and no `ws` directory were created.

### 3c. Downstream v3 hold — `split` refused

```text
py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_dir>\glossary.json --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_dir>\ws\mimi.db split
```

```text
[split exit code: 4]
stdout (383 bytes, stderr 0 bytes):
{
  "error": "GLOSSARY_PROFILE_ERROR",
  "message": "Glossary profile 'v3-safe-external-1' is not enabled for 'split'; only read-only 'validate-glossary' and 'extract' (plus profile-checked 'status' and glossary-independent 'undo') are currently supported for v3-safe-external-1 (downstream indexing/seeding/workpack/approval/export/audit paths remain held pending M-GCV3-02)"
}
```

**PASS** — exit `4`, JSON `error == "GLOSSARY_PROFILE_ERROR"` (True), stderr empty. After `split`: `<tmp_dir>\ws` absent (`Test-Path` False), `MIMI_REPORTS_DIR` absent, MasterDB still `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`, sidecars `-wal`/`-shm`/`-journal` all absent. No workspace database was ever created at `<tmp_dir>\ws\mimi.db`.

## Step 4 — Pre-commit postchecks and temp cleanup — PASS

- **MasterDB after:** `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` == expected == before. Size 8,785,920 bytes; LastWriteTime unchanged `2026-12-09T21:35:38.7503264+07:00`. Zero sidecars: `master_cdb_derived.db-wal`, `-shm`, `-journal` each `Test-Path` False. Only `master_cdb_derived.db` and `master_cdb_derived.db.meta.json` remain under the filter `master_cdb_derived.db*`.
- **`reports\` unchanged:** all four files have the same SHA-256, size and LastWriteTime as the Step 1 snapshot (`audit_report.json` `1e685353…b713c`, `audit_report.md` `bf9c0456…8448e`, `quarantined_non_jp.json` `b1ab4696…49ce8`, `quarantined_non_jp.md` `3515e4ec…97597`); no files added or removed.
- **8-file ledger unchanged:** all eight worktree digests re-hashed and equal to Step 1 (MATCH ×8, including test file `b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451`).
- **Zip:** SHA-256 `07af5dcea71c95565afdadef086bbdea165ef2654d490cbf2cf4dee4ba858d08`, LastWriteTime `2026-12-19T12:01:31.0530282+07:00`, untouched.
- **Branch/HEAD/staged state before commit:** still `feat/m-gcv3-02-pre-safety-hardening` at `69968bdb7fa267c446ae978964dd403991f38f73`; status as in Step 1; `git diff --cached --name-status` empty; `git ls-remote origin refs/heads/feat/m-gcv3-02-pre-safety-hardening` empty (no remote branch yet).
- **Temp cleanup:** `C:\Users\Cornelia\AppData\Local\Temp\mimi_gcv3_02_pre_verify_1d426031efaf` deleted recursively (`Remove-Item -Recurse -Force` after verifying the resolved path equalled the pointer and its leaf started with `mimi_gcv3_02_pre_verify_`); `Test-Path` False afterwards. The `%TEMP%` pointer file used to carry the path between shells was deleted too. No `D:\Leave-it-to-Mimi\ws` directory exists.

## Step 5 — Commit and push on `D:\Leave-it-to-Mimi` (executed only after Steps 1–4 all passed) — PASS

### 5a. Staging — only the exact 8 paths

```text
git add -- config/default_config.json src/mimi/cli.py src/mimi/extract/readonly.py src/mimi/extract/glossary_sync.py src/mimi/xuat/exporter.py src/mimi/xuat/archiver.py src/mimi/xuat/codec.py tests/test_safety_hardening_pre.py
[add exit 0]
git diff --cached --name-status
M	config/default_config.json
M	src/mimi/cli.py
M	src/mimi/extract/glossary_sync.py
M	src/mimi/extract/readonly.py
M	src/mimi/xuat/archiver.py
M	src/mimi/xuat/codec.py
M	src/mimi/xuat/exporter.py
A	tests/test_safety_hardening_pre.py
```

Exactly 8 entries: 7 `M` + 1 `A`. `Leave-it-to-Mimi.zip` is **not** staged (`zip staged? False`); `git diff --stat` for unstaged worktree changes was empty. Staged blob for the new test: `100644 79a95226ff22cb54768863545ded08ac62b3e3f8 0 tests/test_safety_hardening_pre.py`. Worktree digests re-verified immediately before committing: MATCH ×8. Git printed its advisory `LF will be replaced by CRLF` warnings for `src/mimi/extract/readonly.py` and `tests/test_safety_hardening_pre.py` during `git add`.

### 5b. Commit — exit 0

```text
git commit -m "M-GCV3-02-PRE: harden workspace alias, WAL snapshot, provenance, apply/undo, retirement, and portability"
[feat/m-gcv3-02-pre-safety-hardening 719ddf2] M-GCV3-02-PRE: harden workspace alias, WAL snapshot, provenance, apply/undo, retirement, and portability
 8 files changed, 667 insertions(+), 37 deletions(-)
 create mode 100644 tests/test_safety_hardening_pre.py
```

| Field | Value |
|---|---|
| `git rev-parse HEAD` | `719ddf2f224adc8d656e776ced7ed83a5a2733ee` |
| `git rev-parse HEAD^{tree}` | `79fa61598f8a8cf9db1d27fcedd8739067fcb20b` |
| Parent (`HEAD^`) | `69968bdb7fa267c446ae978964dd403991f38f73` |
| Author | `Cornelia <imaterial.android@gmail.com>` |
| Commit date | `2026-12-19 18:11:11 +0700` |
| Subject | `M-GCV3-02-PRE: harden workspace alias, WAL snapshot, provenance, apply/undo, retirement, and portability` |

`git diff --stat 69968bdb7fa267c446ae978964dd403991f38f73..HEAD`:

```text
 config/default_config.json         |  10 +-
 src/mimi/cli.py                    |   7 +-
 src/mimi/extract/glossary_sync.py  |  25 +-
 src/mimi/extract/readonly.py       |  38 ++-
 src/mimi/xuat/archiver.py          |  67 ++++-
 src/mimi/xuat/codec.py             |  12 +-
 src/mimi/xuat/exporter.py          |  56 +++--
 tests/test_safety_hardening_pre.py | 489 +++++++++++++++++++++++++++++++++++++
 8 files changed, 667 insertions(+), 37 deletions(-)
```

`git diff --name-status 69968bdb..HEAD` lists only those 8 paths (7 `M`, 1 `A`). `git status --short --untracked-files=all` after commit:

```text
?? Leave-it-to-Mimi.zip
```

### 5c. Push — exit 0

```text
git push -u origin feat/m-gcv3-02-pre-safety-hardening
...
To https://github.com/ImaterialC/Leave-it-to-Mimi.git
 * [new branch]      feat/m-gcv3-02-pre-safety-hardening -> feat/m-gcv3-02-pre-safety-hardening
branch 'feat/m-gcv3-02-pre-safety-hardening' set up to track 'origin/feat/m-gcv3-02-pre-safety-hardening'.
[push exit 0]
```

- `git ls-remote origin refs/heads/feat/m-gcv3-02-pre-safety-hardening` → `719ddf2f224adc8d656e776ced7ed83a5a2733ee` (matches local HEAD).
- `git ls-remote origin refs/heads/main` → `69968bdb7fa267c446ae978964dd403991f38f73` (unchanged; nothing committed to `main`).
- `git branch -vv`: `feat/m-gcv3-02-pre-safety-hardening 719ddf2 [origin/feat/m-gcv3-02-pre-safety-hardening] M-GCV3-02-PRE: harden …`.
- No PR was opened and nothing was merged. GitHub's push response mentioned the usual "Create a pull request … pull/new/feat/m-gcv3-02-pre-safety-hardening" hint, which was not acted on.
- Worktree hashes after push: all 8 still equal the ledger (MATCH ×8); `Leave-it-to-Mimi.zip` still `07af5dcea71c95565afdadef086bbdea165ef2654d490cbf2cf4dee4ba858d08`; `git status --short --untracked-files=all` still shows only `?? Leave-it-to-Mimi.zip`.

Pushed commit URL: https://github.com/ImaterialC/Leave-it-to-Mimi/commit/719ddf2f224adc8d656e776ced7ed83a5a2733ee · tree https://github.com/ImaterialC/Leave-it-to-Mimi/tree/719ddf2f224adc8d656e776ced7ed83a5a2733ee

### EOL and committed-blob note (transparency, not a failure)

The source repo has `core.autocrlf=true` and no `.gitattributes`. Per `git ls-files --eol` after staging:

| Path | Index | Worktree | Worktree bytes / line endings | Worktree SHA-256 (ledger) | LF-normalized SHA-256 = committed blob SHA-256 | Committed git blob (SHA-1) |
|---|---|---|---|---|---|---|
| `config/default_config.json` | i/lf | w/crlf | 847 bytes, 29 CRLF, 0 bare LF | `00a9d959…36de12e` MATCH | `c587cc35bfc087ab939ef335dc01ffecdc90ec0bc32cece191f7b5705e7d5a56` (equal) | `e0ef0be6dc4643038e3aded44856da96094e8f4b` |
| `src/mimi/cli.py` | i/lf | w/crlf | 32,397 bytes, 693 CRLF, 0 bare LF | `fff518d1…471b046` MATCH | `b0601232855efb0184e9dfa560695fa8bcf7e9acb2fcee99c11d54db14f7f6fb` (equal) | `33a101b572c2a803c965d4bb275506f3d5b96b83` |
| `src/mimi/extract/readonly.py` | i/lf | w/lf | 5,640 bytes, 0 CRLF, 154 LF | `1a5c6d22…946c871` MATCH | `1a5c6d22fde3cbf5b98f762388deb16965198e263ef4a04c75bb4773a946c871` (equal) | `ebbf7bb17457d18b4b02dc2b3c5f2094c26865cb` |
| `src/mimi/extract/glossary_sync.py` | i/lf | w/crlf | 25,907 bytes, 594 CRLF, 0 bare LF | `5ae40ebe…9f262e1` MATCH | `65d09e9b736f3be70862155210792217509238dd4e3e78651d287fa505df7562` (equal) | `82e0a1dc57e18fd3fc04b6c95ac1ccf9ad1211c3` |
| `src/mimi/xuat/exporter.py` | i/lf | w/crlf | 23,673 bytes, 607 CRLF, 0 bare LF | `f201a0bc…55dd26` MATCH | `939a869b0e983ec9a78f5b6f594b7208e5fada28f2d27d3c1fbbe17b426d7d86` (equal) | `cbf20b8e5afd329b7d953ad2cf2bd9d7a5db29b4` |
| `src/mimi/xuat/archiver.py` | i/lf | w/crlf | 29,558 bytes, 725 CRLF, 0 bare LF | `932fc579…dc376b3` MATCH | `4502f2318f34100b0d2cb27df683801a75617f96f39baac5f4229a220a210ef2` (equal) | `ded7771ccf865fcbadd7b793892cc359797ce505` |
| `src/mimi/xuat/codec.py` | i/lf | w/crlf | 20,421 bytes, 578 CRLF, 0 bare LF | `ad43f29e…b6e8a594` MATCH | `7128f45b75a2622aa4946953bf56b2ba56a9e4659905b9466460d5be60db4fb6` (equal) | `c3b715561ffb3b399d6befdc90a0fc4bb7bdbe1b` |
| `tests/test_safety_hardening_pre.py` | i/lf | w/lf | 16,835 bytes, 0 CRLF, 489 LF | `b4f1ef36…45d451` MATCH | `b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451` (equal) | `79a95226ff22cb54768863545ded08ac62b3e3f8` |

Observation: the ledger digests are SHA-256 of the worktree bytes, and those are what every test, lint and smoke command ran against. On check-in Git's normal `autocrlf=true` clean filter stored the six CRLF worktree files as LF in the repository, so for those six the committed blob's raw SHA-256 differs from the worktree digest; for each one the SHA-256 of the worktree content with CRLF→LF normalized is byte-for-byte identical to the SHA-256 of the committed LF blob (verified above with `git cat-file blob HEAD:<path>`), and the two LF worktree files (`readonly.py`, the new test) commit unchanged. No EOL conversion was performed on any worktree file. `src/mimi/extract/readonly.py` worktree-vs-HEAD(prior) EOL finding from the previous attempt still holds: worktree is LF-only (5,640 bytes, 154 LF, 0 CRLF); the pre-existing HEAD blob was LF-only (4,196 bytes, 120 LF, 0 CRLF).

## Step 6 — Report publication to `ImaterialC/A`

This report is `Mimi/Reports/2026-12-19_M-GCV3-02-PRE_Verification_And_Publish.md` in `D:\A`. When writing began, `D:\A` was on `main` at `0cc74e11ab16832fc89f6c18b731c179f6eda9ed` ("Misora: add MTL-UX-01 core implementation handoff report", 2026-12-19 18:05:27 +0700), equal to `origin/main`, with a clean `git status --short --untracked-files=all`; the path did not previously exist. (The coordination repo had advanced from `bc03d73…`/`c272635…` used earlier in this thread because another author pushed in between.) Only this report file is staged, committed and pushed on top of `0cc74e11ab16832fc89f6c18b731c179f6eda9ed`; its commit SHA is the child of `0cc74e11ab16832fc89f6c18b731c179f6eda9ed` on `ImaterialC/A` `main` and is returned in the task reply. No other path in `D:\A` is touched. The earlier stopped-at-precheck report at `Mimi/Reports/2026-12-19_M-GCV3-02-PRE_Verification.md` is left as it was (it was not part of this task's authorized write path).

## Summary matrix

| Step | Check | Status |
|---|---|---|
| 1 | Branch / HEAD / status / 8-file SHA-256 ledger | PASS (8/8 MATCH) |
| 1 | MasterDB before SHA-256 and absent sidecars | PASS |
| 1 | `reports\` snapshot | PASS (4 files recorded) |
| 2a | Combined targeted pytest (`-q`, 7 files) | PASS — exit 0, 89 passed in 16.39s |
| 2b | Full pytest (`-q`) | PASS — exit 0, 231 passed in 17.27s |
| 2c | `ruff check --no-cache src tests` | PASS — exit 0, All checks passed! |
| 2 (extra) | `pytest -v tests/test_safety_hardening_pre.py` | PASS — exit 0, 26 passed, 0 skipped (hard-link test ran and passed) |
| 3a | Pinned glossary blob extraction + SHA-256 | PASS — exit 0, 150,543 bytes, `86e14702…48756` |
| 3b | `validate-glossary` under `v3-safe-external-1` | PASS — exit 0, ok true, 378 / 61 / 26, `ws` absent |
| 3c | `split` hold under `v3-safe-external-1` | PASS — exit 4, `GLOSSARY_PROFILE_ERROR`, `ws` absent |
| 4 | MasterDB after, sidecars, `reports\`, 8 digests, temp cleanup | PASS |
| 5 | Stage only 8 files (7 M, 1 A), commit, push branch | PASS — `719ddf2f224adc8d656e776ced7ed83a5a2733ee`, tree `79fa61598f8a8cf9db1d27fcedd8739067fcb20b` |
| 6 | Publish this report to `ImaterialC/A` `main` | PASS — commit child of `0cc74e11ab16832fc89f6c18b731c179f6eda9ed` (see task reply for SHA and URL) |
