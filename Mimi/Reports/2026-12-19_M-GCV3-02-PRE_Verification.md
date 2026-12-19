# M-GCV3-02-PRE Verification — Remaining Tests, Ruff, EOL and Native MasterDB Smoke

## Result

**FAIL — stopped at the read-only prechecks (Step 1).** Seven of eight ledger SHA-256 digests matched, but the untracked `tests/test_safety_hardening_pre.py` digest does **not** match the supplied ledger. Under the mismatch rule, no test, lint, EOL-modification or MasterDB smoke command was run; nothing in `D:\Leave-it-to-Mimi` was edited, deleted, repaired, staged, committed, pushed or merged.

| Ledger file | Expected SHA-256 | Observed SHA-256 | Result |
|---|---|---|---|
| `config/default_config.json` | `00a9d9595bdf5db9e847f62c6c858583e85e03b17d6f33570282f146a36de12e` | `00a9d9595bdf5db9e847f62c6c858583e85e03b17d6f33570282f146a36de12e` | MATCH |
| `src/mimi/cli.py` | `fff518d13bd33dba3bcddfd1ceeaab7a31c40e0d81f83737ca2b91c18471b046` | `fff518d13bd33dba3bcddfd1ceeaab7a31c40e0d81f83737ca2b91c18471b046` | MATCH |
| `src/mimi/extract/readonly.py` | `1a5c6d22fde3cbf5b98f762388deb16965198e263ef4a04c75bb4773a946c871` | `1a5c6d22fde3cbf5b98f762388deb16965198e263ef4a04c75bb4773a946c871` | MATCH |
| `src/mimi/extract/glossary_sync.py` | `5ae40ebeb3fb1e043a694b2425a666b3cc120bfd29851530ec3bc3a5e9f262e1` | `5ae40ebeb3fb1e043a694b2425a666b3cc120bfd29851530ec3bc3a5e9f262e1` | MATCH |
| `src/mimi/xuat/exporter.py` | `f201a0bc4627db4443838b443b1c510b0afc54025118301a8da8b76e2e55dd26` | `f201a0bc4627db4443838b443b1c510b0afc54025118301a8da8b76e2e55dd26` | MATCH |
| `src/mimi/xuat/archiver.py` | `932fc57929afb09444cf84857c162e75e6e40890ee1ef0c2074eb9c55dc376b3` | `932fc57929afb09444cf84857c162e75e6e40890ee1ef0c2074eb9c55dc376b3` | MATCH |
| `src/mimi/xuat/codec.py` | `ad43f29e4a448d2a5b681d58ba1bbfe16a407bebbde6620d435cb272b6e8a594` | `ad43f29e4a448d2a5b681d58ba1bbfe16a407bebbde6620d435cb272b6e8a594` | MATCH |
| `tests/test_safety_hardening_pre.py` | `f5c925483d793f324f8ccdae59dc92ba9d62deb2c2cf0a1aff894ab720b53b8e` | `b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451` | **MISMATCH** |

## Environment

Windows (native win32), PowerShell 7, session date 2026-12-19 (Asia/Bangkok). Source repo `D:\Leave-it-to-Mimi`, upstream `C:\[Gacha]\PriconneRe-TL`, native MasterDB `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, coordination repo `D:\A` (origin `https://github.com/ImaterialC/A.git`). Environment at session start: `PYTHONDONTWRITEBYTECODE`, `PYTEST_ADDOPTS`, `RUFF_NO_CACHE` all unset. No Python, pytest, Ruff or `mimi` process was ever invoked in this session.

## Step 1 — Prechecks

### PASS — branch, HEAD and working tree

```text
git branch --show-current        (exit 0)  feat/m-gcv3-02-pre-safety-hardening
git rev-parse HEAD               (exit 0)  69968bdb7fa267c446ae978964dd403991f38f73
git status --short --untracked-files=all    (exit 0)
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

`git diff --stat` reported only the seven tracked files: `7 files changed, 178 insertions(+), 37 deletions(-)`. The branch, HEAD and file set are exactly as expected: seven modified files, one untracked test file, and pre-existing untracked `Leave-it-to-Mimi.zip`.

### FAIL — ledger digest for `tests/test_safety_hardening_pre.py`

```text
Get-FileHash -Algorithm SHA256 -LiteralPath <file>   (first pass, all 8 files)
  ... first seven match the ledger ...
  b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451  tests/test_safety_hardening_pre.py
expected: f5c925483d793f324f8ccdae59dc92ba9d62deb2c2cf0a1aff894ab720b53b8e
actual:   b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451
MATCH: False
```

Evidence gathered read-only to rule out a flaky or transient read:

- `Get-FileHash -Algorithm SHA256` repeated four times across the session (three consecutive calls 300 ms apart, plus the final reconciliation): `b4f1ef36…45d451` every time.
- `certutil -hashfile tests\test_safety_hardening_pre.py SHA256`: `b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451`, command completed successfully.
- `git hash-object tests/test_safety_hardening_pre.py`: `79a95226ff22cb54768863545ded08ac62b3e3f8` (the required SHA-256 does not correspond to any object recorded locally under that name).
- `git cat-file -t f5c925483d793f324f8ccdae59dc92ba9d62deb2c2cf0a1aff894ab720b53b8e` → exit 128: `fatal: Not a valid object name f5c92548…b53b8e`. The expected content is not present in the local object database.
- `git log --all --oneline -- tests/test_safety_hardening_pre.py`: no output (the file has never been committed on any local ref).
- `git ls-files -- tests/test_safety_hardening_pre.py`: no output; `git status --porcelain=v1 --untracked-files=all -- tests`: only `?? tests/test_safety_hardening_pre.py`.

File metadata of the mismatching file (observed, not modified): path `D:\Leave-it-to-Mimi\tests\test_safety_hardening_pre.py`, length 16,835 bytes, CreationTime 2026-12-19 12:36:28, LastWriteTime 2026-12-19 16:33:16 (both local +07:00 and both before this session's first command at about 17:59:48), attributes `Archive` (not read-only, not a reparse point). The last write on disk predates this session by about 1.5 hours; the ledger digest `f5c92548…b53b8e` therefore describes content that is not what currently sits at the path. This report does not guess which version is "correct": both the content and the ledger cannot simultaneously hold, and the on-disk bytes are the ones any test run would have executed. The mismatch was not repaired, regenerated, re-extracted or overwritten.

Last write times of the other ledger files were not compared against the ledger because the ledger is digest-based only; the seven tracked digests all match.

### PASS (observation) — EOL of `src/mimi/extract/readonly.py` versus HEAD

Purely read-only byte inspection; no file was rewritten, normalised or staged. `git config --get core.autocrlf` → `true`; `core.eol` unset; no root `.gitattributes`.

```text
git rev-parse --abbrev-ref HEAD                                          (read-only)
working tree   src/mimi/extract/readonly.py     bytes=5640  CRLF=0  LF-only=154  lone CR=0  endsWithCRLF=False
git show HEAD:src/mimi/extract/readonly.py      bytes=4196  CRLF=0  LF-only=120  lone CR=0  endsWithCRLF=False
git ls-files --eol -- src/mimi/extract/readonly.py
  i/lf    w/lf    attr/                  src/mimi/extract/readonly.py
```

Finding: both the uncommitted working-tree file and the HEAD blob use pure LF line endings (zero CRLF, zero standalone CR; neither has a trailing CRLF). They differ only in size and line count (5,640 bytes / 154 LF versus 4,196 bytes / 120 LF), which reflects the uncommitted functional edits and includes the appended final newline. Git printed one advisory warning to stderr while reading the working tree: `warning: in the working copy of 'src/mimi/extract/readonly.py', LF will be replaced by CRLF the next time Git touches it`. That is `core.autocrlf=true` behaviour on checkout/next touch only; it was not acted upon, the file stayed LF, and its SHA-256 is unchanged (`1a5c6d22…46c871`). No EOL defect in the working tree was observed relative to HEAD: both sides are LF-only. (The index copy is LF, `i/lf`, as expected.)

## Step 2 — Automated tests and Ruff lint

**NOT EXECUTED — UNVERIFIED.** Stopped at Step 1 before running any command below; no traceback or pass/skip counts exist for this attempt because no pytest process was started. In particular, whether the hard-link test would pass or skip on native Windows is not re-established by this report.

| Command | Status | Exit code |
|---|---|---|
| `py -3.12 -m pytest -v tests/test_safety_hardening_pre.py` | UNVERIFIED (not run) | not run |
| `py -3.12 -m pytest -q tests/test_safety_hardening_pre.py tests/test_extract_and_delta.py tests/test_glossary_profile_and_readonly.py tests/test_exporter_archive_and_undo.py tests/test_phase6_regressions.py tests/test_xuat_codec_and_forms.py tests/test_glossary_v3_extract_and_candidates.py` | UNVERIFIED (not run) | not run |
| `py -3.12 -m pytest -q` | UNVERIFIED (not run) | not run |
| `py -3.12 -m ruff check --no-cache src tests` | UNVERIFIED (not run) | not run |

Per-test results for `test_safety_hardening_pre.py` (passed vs skipped): **none recorded in this attempt**, because the suite was not started. The on-disk test file also has a different digest from the ledger, so any result would not have pertained to the audited content.

## Step 3 — Native Windows read-only MasterDB smoke check

**NOT EXECUTED — UNVERIFIED.** Blocked by the same stop rule (Step 3 is permitted only if Step 2 passes completely, and Step 2 never ran). Not performed: interface-glossary blob extraction from `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`, the upstream blob SHA-256 confirmation, `MIMI_REPORTS_DIR` / temp workspace creation, `validate-glossary` under `v3-safe-external-1`, and the downstream `split` hold check. No temporary directory was created, so none was left behind or needed deletion.

Read-only static observation only (no command of any kind was pointed at the database executable-side; only `Get-FileHash`, `Get-Item` and `Test-Path` were used):

| Property | Before any work (18:00, +07:00) | Final reconciliation | Expected |
|---|---|---|---|
| SHA-256 of `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` — MATCH |
| Size / LastWriteTime | 8,785,920 bytes / 2026-12-09 21:35:38.7503264 +07:00 | identical mtime | — |
| `master_cdb_derived.db-wal` | absent (`Test-Path` False) | absent | absent |
| `master_cdb_derived.db-shm` | absent | absent | absent |
| `master_cdb_derived.db-journal` | absent | absent | absent |

The before and after readings are identical and match the expected digest and the zero-sidecar condition, but they only show the file was undisturbed; they are **not** a smoke verification. Playable units 378 / applicable variants 61 / guilds 26 remain UNVERIFIED.

## Step 4 — Postchecks and cleanup of the source tree

Reconciled read-only after the stop decision; nothing was created, deleted or cleaned in the source repo or temp space by this session.

- Branch still `feat/m-gcv3-02-pre-safety-hardening`; HEAD still `69968bdb7fa267c446ae978964dd403991f38f73`; status still the seven modified files plus `?? Leave-it-to-Mimi.zip` and `?? tests/test_safety_hardening_pre.py`.
- The seven matching tracked digests are unchanged after the stop. `tests/test_safety_hardening_pre.py` is unchanged at its observed (mismatching) digest `b4f1ef363758282107ae15de19762d19fc5740c2545a266220ecc6f00d45d451`; it was not altered to force a match.
- `Leave-it-to-Mimi.zip`: untouched. Observed only: 2,910,093 bytes, LastWriteTime 2026-12-19 12:01:31 (pre-session), SHA-256 `07af5dcea71c95565afdadef086bbdea165ef2654d490cbf2cf4dee4ba858d08`. Not opened, moved, copied or deleted.
- Pre-existing VCS-ignored caches (`.pytest_cache`, `.ruff_cache`, `src/mimi/**/__pycache__`, `tests/__pycache__`) were seen with older timestamps (for example `.pytest_cache` 2026-12-15 22:46:05, `.ruff_cache` 2026-12-15 22:44:22) and were not written by this session because no Python process was launched.

### `D:\Leave-it-to-Mimi\reports\` snapshot — unchanged

| File | SHA-256 | Before | After |
|---|---|---|---|
| `reports/audit_report.json` | `1e6853535d44aed9f419144887113ecad7d8f3ee3fac59b5af1d16a8824b713c` | 6,585,876 bytes | same hash |
| `reports/audit_report.md` | `bf9c04564fac456148246ad2e51e209705af61680bfc56c9624ce4cfe8e8448e` | 13,124 bytes | same hash |
| `reports/quarantined_non_jp.json` | `b1ab46966dd1d934f7882303af9b83db15d248c82736ebf7210a09bc83749ce8` | 211,712 bytes | same hash |
| `reports/quarantined_non_jp.md` | `3515e4ece396ed9ae2c60a0d8fac81803fc0219e981e2d60539193468d997597` | 2,091 bytes | same hash |

No extra file appeared in `reports\`. File mtimes were all 2026-12-15/16, before the session.

## Step 5 — Report publication to `ImaterialC/A`

Target `Mimi/Reports/2026-12-19_M-GCV3-02-PRE_Verification.md` in `D:\A` was **not** overwritten or altered before this update. At the time of inspection `D:\A` was on `main` at `bc03d7326945a1189312e9839903f993bc2ae7ee` with a clean status and `origin/main` at the same commit; that path was already tracked from commit `bc03d7326945a1189312e9839903f993bc2ae7ee` ("Report M-GCV3-02-PRE verification failure", 2026-12-19 16:08:58 +07:00; 6,588 bytes; SHA-256 `546284a0ddc495dea6c015e613a7d21e6ff7a85f54ac5885d13b9125469dd6ef`), recording an earlier attempt that stopped at the combined targeted pytest run inside `test_phase6_regressions.py` on a `_legacy` substring hit. That prior content is preserved in git history. This run records the earlier stop: the current precheck failure prevents even that suite from being reached. Only the target file is staged, committed and pushed; no other path in `D:\A` is touched.

## What would be needed to proceed

1. Establish which artifact `f5c925483d793f324f8ccdae59dc92ba9d62deb2c2cf0a1aff894ab720b53b8e` refers to and make the on-disk `tests/test_safety_hardening_pre.py` at `D:\Leave-it-to-Mimi` match it (that is the repository owner's action; this audit did not edit it).
2. Re-run the full procedure from Step 1: targeted pytest `-v` (record passed versus skipped for the hard-link test), combined targeted pytest, full `pytest -q`, `ruff check --no-cache src tests`, then the read-only MasterDB smoke and postchecks.

## Exact commands used in this attempt

```powershell
Set-Location 'D:\Leave-it-to-Mimi'
git rev-parse --abbrev-ref HEAD
git rev-parse HEAD
git status --short --untracked-files=all
git diff --stat
Get-FileHash -Algorithm SHA256 -LiteralPath <each of the 8 ledger files>
Get-FileHash -Algorithm SHA256 -LiteralPath 'tests/test_safety_hardening_pre.py'   # repeated
certutil -hashfile 'tests/test_safety_hardening_pre.py' SHA256
git hash-object 'tests/test_safety_hardening_pre.py'
git ls-files -- 'tests/test_safety_hardening_pre.py'
git cat-file -t f5c925483d793f324f8ccdae59dc92ba9d62deb2c2cf0a1aff894ab720b53b8e
git log --all --oneline -- tests/test_safety_hardening_pre.py
git config --get core.autocrlf ; git config --get core.eol
[System.IO.File]::ReadAllBytes('D:\Leave-it-to-Mimi\src\mimi\extract\readonly.py')          # EOL byte counts only
git show HEAD:src/mimi/extract/readonly.py > <temp file> ; [System.IO.File]::ReadAllBytes(<temp file>) ; Remove-Item <temp file>
git ls-files --eol -- src/mimi/extract/readonly.py tests/test_safety_hardening_pre.py
Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db'
Test-Path -LiteralPath 'D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db-wal'   # and -shm, -journal
Get-ChildItem -LiteralPath 'D:\Leave-it-to-Mimi\reports' -Recurse -Force -File   # hashed each
git -C 'D:\A' status --short --untracked-files=all ; git -C 'D:\A' log --oneline -8 ; git -C 'D:\A' ls-remote origin refs/heads/main
```

Outcome summary: Prechecks **FAIL** (1 of 8 digests mismatched) · EOL observation **PASS** (both LF-only) · Targeted pytest **UNVERIFIED** · Combined targeted pytest **UNVERIFIED** · Full pytest **UNVERIFIED** · Ruff **UNVERIFIED** · Native MasterDB smoke **UNVERIFIED** (MasterDB statically unchanged at `5cbca361…c2536c`, zero sidecars) · Source repo untouched · `Leave-it-to-Mimi.zip` untouched · `reports\` unchanged.
