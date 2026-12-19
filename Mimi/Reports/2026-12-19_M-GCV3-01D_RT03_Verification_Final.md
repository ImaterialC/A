# M-GCV3-01D RT-03 Final Verification

## Result

**BLOCKED / incomplete.** The pinned source prechecks, targeted pytest and full pytest passed. Ruff exited 2 because the prescribed `RUFF_NO_CACHE=1` value is rejected. Verification stopped at the first failure. Native MasterDB verification was not run. No source files were edited.

## Source prechecks

Repository `D:\Leave-it-to-Mimi`, branch `feat/m-gcv3-01d-rt03-extract-candidates`, HEAD `8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`. `git status --short --untracked-files=all` matched exactly 8 modified and 2 untracked files. All 10 SHA-256 digests matched the ledger in ImaterialC/A@54bd7288. The `reports/` directory contained four files before verification and had the same file names and hashes afterward.

## Executed commands and evidence

Environment: `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS="-p no:cacheprovider"`, `RUFF_NO_CACHE=1`.

### Targeted pytest — PASS, exit 0

```text
py -3.12 -m pytest -q tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py tests/test_extract_and_delta.py tests/test_runner_pipeline.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v2.py
........................................................................ [ 52%]
..................................................................       [100%]
138 passed in 9.93s
```

### Full pytest — PASS, exit 0

```text
py -3.12 -m pytest -q
........................................................................ [ 43%]
........................................................................ [ 86%]
.......................                                                  [100%]
167 passed in 13.69s
```

### Ruff — FAIL, exit 2

```text
py -3.12 -m ruff check src tests
error: invalid value '1' for '--no-cache'
  [possible values: true, false]

For more information, try '--help'.
```

No traceback was emitted. No retry was performed. The lint check did not complete.

## Native Windows verification — UNVERIFIED

The prerequisite lint gate failed. The following checks were not executed and have no exit codes or observed results.

- Pinned upstream blob `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` in `C:\[Gacha]\PriconneRe-TL`. Expected SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`. No temporary blob was extracted.
- MasterDB `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`. Expected SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. Before and after hashes and sidecar state are unverified. No native DB connection was opened.
- Both extracts, JSON and report validation, stdout encoding and ASCII check, idempotency, canonical payload and context hashes, workspace database counts and provenance remain unverified.
- Status and downstream cross-profile guard checks remain unverified. No observed exit 4 or `GLOSSARY_PROFILE_ERROR` proof is available.

The requested native commands were not run.

```text
py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_v3> --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_ws_dir>\mimi.db extract
py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --workspace-db <tmp_ws_dir>\mimi.db status
```

The second extract with PYTHONUTF8 and PYTHONIOENCODING removed, and v3 and v2 split and export --dry-run commands, were also unrun.

### Census and inspection — UNVERIFIED

The following figures are requested expectations, with no native observations.

| Metric | Expected |
| --- | ---: |
| Resolved candidates | 1,113 |
| unit_data | 447 |
| unit_profile | 362 |
| unit_background | 304 |
| Unresolved unit_background | 52 |
| Unresolved non-playable unit_data | 18 |
| Unique candidate keys | 382 |
| Keys with has_non_name_exposure | 363 |
| Other occurrences | 6,468 |
| Candidate EN conflicts | 0 |

Actual unit_profile.unit_name JP strings and resolution/discrepancy results for 111801, 121001 and 180401 were not inspected. Glossary entry 1139 (requested JP ドクロ親父) category, JP and EN were not inspected. Counts of `en_mismatch_with_unit_data` and `jp_diff_en_agree` are unverified. Branch B native MasterDB coverage was not independently verified.

## Source postchecks — PASS

Branch, HEAD, status and all 10 file hashes were unchanged. The four pre-existing `reports/` files retained their hashes. No disposable native verification paths were created.

| Status | Path | SHA-256 before and after |
| --- | --- | --- |
| M | `README.md` | `572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64` |
| M | `src/mimi/cli.py` | `3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a` |
| M | `src/mimi/extract/__init__.py` | `ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238` |
| M | `src/mimi/extract/extractor.py` | `26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b` |
| M | `src/mimi/extract/glossary_sync.py` | `7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057` |
| ?? | `src/mimi/extract/glossary_v3_candidates.py` | `f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee` |
| M | `src/mimi/extract/relations.py` | `b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb` |
| M | `src/mimi/runner/pipeline.py` | `97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef` |
| M | `tests/test_glossary_profile_and_readonly.py` | `1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5` |
| ?? | `tests/test_glossary_v3_extract_and_candidates.py` | `36d293a79602ac1bf5bd44e2d6842017c72c345c01dd0325ff2f296b45e160c1` |

## Remaining work

Resolve the Ruff environment value for the installed version, then run the requested lint and native verification gates under an authorized follow-up. The full native census and read-only guarantees remain outstanding.
