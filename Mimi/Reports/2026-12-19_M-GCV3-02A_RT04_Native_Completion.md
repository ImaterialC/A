# M-GCV3-02A (RT-04) Native Completion

## Result

**PARTIAL / STOPPED**. The reversed-order alias vector and disposable native extraction passed. A subsequent read-only SQLite inspection failed during command parsing. The stop condition prevented the batching probe and 13 downstream checks from running. No source repair or retry was performed.

## Inputs and prechecks

- Source D:\Leave-it-to-Mimi, branch `feat/m-gcv3-02a-rt04-matcher-batching`, HEAD `e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`. Status contained exactly four modified and four untracked files.
- All eight SHA-256 values matched the ledger in [the prior verification](https://github.com/ImaterialC/A/blob/9365bf5f/Mimi/Reports/2026-12-19_M-GCV3-02A_RT04_Verification_Continuation.md).
- MasterDB D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. WAL, SHM and journal sidecars absent.
- Binary-safe `git cat-file blob` at upstream `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` produced glossary SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756` and vectors SHA-256 `589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec`.
- `PYTHONDONTWRITEBYTECODE=1` was set throughout.

## Reused automated gates

The following results are from ImaterialC/A@9365bf5f on the same eight-file ledger. They were not rerun.

| Gate | Prior result |
| --- | --- |
| Targeted pytest | 168 passed |
| Full pytest | 205 passed |
| Ruff | PASS |
| Vector projections | 42 substitution projections and 1 occurrence-abstain policy projection passed, with limitations documented in the prior report |

## Reversed alias vector

PASS. Loaded the synthetic base fixture from the pinned vectors, reversed its entries as directed by `reverse_entries`, loaded both using `load_glossary_v3`, and compared `GlossaryV3Matcher.match_occurrence` results. Full results and the requested projection were identical and matched the expected ledger.

| resolved_term_id | source_entry_id | entity_id | matched_jp | en | slot | slot_en |
| --- | --- | --- | --- | --- | --- | --- |
| 1901 | 1906 | 1901 | 美羅 | Mira | null | null |
| 1907 | 1907 | 1901 | ミー | Mi | null | null |

## Native extraction and stop evidence

Disposable workspace and reports paths were used with `MIMI_REPORTS_DIR` pointing to the disposable reports directory. The command was

~~~powershell
py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_v3_glossary> --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_ws_dir>\mimi.db extract
~~~

Exit 0. Reported glossary SHA-256 matched the pin. Naming summary reported 1,113 resolved candidates, 1,112 reserved from LLM workpacks and one `missing_unit_data` discrepancy.

The following read-only SQLite inspection attempt exited 1 before executing its query. PowerShell quoting broke the Python `-c` argument. Python reported `SyntaxError: '(' was never closed`. This was an inspection command failure and supplies no database census result.

## Unverified checks

The full active-row preparation and grouping probe was not executed. The expected 74,649 active rows and 10,931 skipped `skill_action_regex` rows remain unverified in this run. Reservation parity, shared-key non-name linkage, context-gated abstentions, unsafe-term exclusion and work-limit checks remain unverified.

| Metric | Cap 60 | Cap 15 |
| --- | --- | --- |
| Total batches and items packed | Unverified | Unverified |
| Maximum terms, entries and JP characters | Unverified | Unverified |
| Warning counts and kinds | Unverified | Unverified |
| Term union, contiguous indices and exactly-once packing | Unverified | Unverified |
| Context sanitization and fenced JSON rendering | Unverified | Unverified |

All 13 held commands were skipped after the failure. Exit 4 and `GLOSSARY_PROFILE_ERROR` remain unverified for each of `index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export --dry-run`, `effective-map`, `audit`, `run --backend prepare` and `finish`.

## Postchecks and cleanup

- MasterDB SHA-256 after the probe matched the before value above. No MasterDB WAL, SHM or journal sidecars were present.
- All four source reports retained identical paths and SHA-256 values.
- Source branch, HEAD, status and all eight artifact hashes were unchanged.
- The disposable directory and its contents were removed. No source files were edited. The remaining native checks require a fresh authorized run.