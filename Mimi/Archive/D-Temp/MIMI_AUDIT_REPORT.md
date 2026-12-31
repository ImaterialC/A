# Leave-it-to-Mimi — Repository Audit Report

**Audit date:** 2026-12-25  
**Audit scope:** Uploaded `Mimi.zip` repository and supporting files  
**Review focus:** Database extraction, JP/EN data handling, glossary resolution, token-efficient worker protocol, XUnityAutoTranslator (`XUAT`) export, test coverage, and operator documentation.

> **Overall assessment:** The repository is a substantial, modular Python application with meaningful safeguards around glossary validation, immutable workpacks, response validation, file operations, and export/undo workflows. The audit found one reproducible data-integrity defect in extraction: a missing optional column can silently cause its previously extracted entries to be marked `REMOVED`, even when the optional table still exists and other fields in that table are extracted normally. This is not a physical SQL deletion, but it removes those entries from the active dataset. The current regression test covers an absent optional table, not a partially missing optional table column.

## 1. Executive summary

| ID | Severity | Area | Finding | Confidence |
|---|---|---|---|---|
| MIMI-EXTRACT-001 | **High** | Database extraction / schema drift | Missing optional field in an otherwise active optional table causes prior entries for that field to be marked `REMOVED`. | Reproduced |
| MIMI-DOC-001 | Low | Operator documentation | The CLI reference omits the implemented `auto-status` and `dashboard` commands. | Source-confirmed |

The audit also identified verification limitations, but they are not classified as product defects:

- Skill verification tests require PowerShell/.NET. The uploaded environment is Linux and has neither `pwsh` nor `powershell`; the affected tests stop with `NO_DOTNET_HOST`. The requirement is documented in `docs/USAGE_GUIDE.md`.
- The complete active test suite was not completed within the available run window. A focused set of 60 tests passed; the first full-suite attempt stopped on the environment-dependent verification test.
- The uploaded package does not include the Global MasterDB English database, the archived JP reference database, the external `PriconneRe-TL` checkout, or the user's runtime workspace database. Consequently, the audit could not run a genuine end-to-end JP/EN corpus import and export against those external datasets.

## 2. Confirmed findings

### MIMI-EXTRACT-001 — Missing optional columns can retire valid entries

**Severity:** High (data integrity; soft-removal rather than physical deletion)  
**Status:** Reproduced with a synthetic SQLite fixture  
**Affected component:** `src/mimi/extract/extractor.py`

#### Evidence in source

1. During extraction, an absent field in an optional table generates a warning and is skipped. The code does not add the containing table to `preserved_optional_tables` in this branch:

   - `src/mimi/extract/extractor.py:231-238`
   - Specifically, lines 232-238 append `Optional column absent: ...` and `continue`.

2. The code adds an optional table to `preserved_optional_tables` only when **none** of its configured fields are active:

   - `src/mimi/extract/extractor.py:245-248`

   Therefore, if one configured field is absent but another remains present, the table is still processed and is not protected as a partially unavailable optional table.

3. After extraction, prior active entries not seen in the new snapshot are marked `REMOVED` unless their source table is in `preserved_optional_tables`:

   - `src/mimi/extract/extractor.py:582-595`
   - The key predicate is `eid not in seen_ids ... and src_tbl not in preserved_optional_tables` at lines 584-590.

4. The nearby regression test does not cover this shape of schema drift. It declares only one field for the optional table, then drops the entire optional table:

   - `tests/test_kyouka_v3_provenance_and_pks.py:93-119`
   - It proves whole-table preservation, but does not test a present optional table with one missing declared field and at least one surviving field.

#### Reproduction performed during this audit

A temporary SQLite fixture was created outside the repository; no project files were modified.

| Step | Source schema / extraction | Observed state |
|---|---|---|
| 1 | Optional table has `name` and `description`; first extraction runs. | Both entries are `ACTIVE`. |
| 2 | Remove the `description` column while leaving the optional table and `name` column present. Run extraction again. | `name` is extracted and remains `ACTIVE`. |
| 3 | Inspect the previous `description` entry. | It is marked `REMOVED`; `preserved_optional_tables` is empty. |

This reproduces the control-flow gap described above. The entry is not physically deleted from SQLite; its `presence_status` is changed to `REMOVED`. However, it is no longer treated as an active extracted entry, so downstream translation/workpack/export flows may omit it.

#### Impact

A partial Kyouka/schema build, adapter change, or unexpected source-column omission can make previously extracted text disappear from the active corpus without a hard schema error. This is especially risky for optional tables that contain multiple independently exported text fields. The warning is emitted, but the subsequent state transition still treats the unobserved field as a real removal.

The implementation currently distinguishes:

- an absent optional table — preserved;
- an optional table with zero active configured fields — preserved;
- an optional table with one or more missing configured fields but at least one remaining field — **not preserved**.

The third case is the defect.

#### Recommended correction

Fail closed or preserve state when a configured field is absent from an optional table that is otherwise being extracted. The correct policy depends on whether column removal is ever an intentional supported schema migration:

- **Conservative option:** if any configured optional field is missing, preserve all prior entries and links for that source table for this snapshot, while extracting the fields that are present only if that mixed state is explicitly desired.
- **Strict option:** treat a missing configured field as schema drift and abort extraction until the schema change is reviewed and explicitly migrated.

Do not silently infer that a missing field means the underlying content was deleted. If intentional field retirement must be supported, make it explicit in the schema/migration policy instead of overloading “not observed in this snapshot.”

#### Required regression tests

Add a regression test alongside `test_optional_preservation_and_real_deletion` with at least two optional fields:

1. Initial extraction: both `optional.name` and `optional.description` are extracted and `ACTIVE`.
2. Second source snapshot: the optional table still exists, `name` remains, and `description` is absent.
3. Assert the documented policy: either prior `description` is preserved (including relevant unit links), or extraction fails closed with a clear schema-drift error.
4. Keep a separate test proving that a real row deletion from a complete, schema-valid snapshot still marks the corresponding entry `REMOVED`.

### MIMI-DOC-001 — CLI reference omits implemented commands

**Severity:** Low  
**Status:** Confirmed by source comparison  
**Affected files:** `docs/USAGE_GUIDE.md`, `src/mimi/cli.py`

`docs/USAGE_GUIDE.md:180-213` labels its section “Complete CLI Reference” and presents a count of “27 Top-Level Subcommands + `skill` Group”. The table does not list `auto-status` or `dashboard`.

Both commands are registered in `src/mimi/cli.py`:

- `auto-status`: `src/mimi/cli.py:487`
- `dashboard`: `src/mimi/cli.py:490-504`

They also appear in the generated `mimi --help` output. Update the table and count so operators can discover the supported health/dashboard commands and the “Complete” label is accurate.

## 3. Verification results

### Checks that passed

| Check | Result | Notes |
|---|---|---|
| Python compilation | **PASS** | `python -m compileall -q src` completed successfully. |
| CLI startup/help | **PASS** | `PYTHONPATH=src python -m mimi --help` completed successfully. |
| Active test collection | **PASS** | Pytest collected 251 tests; archive tests are excluded by `pyproject.toml`. |
| Focused regression suites | **PASS: 60 passed** | Ran extraction/provenance, glossary core, export routing/indexing, XUAT codec/forms, BossDesc alignment, and deterministic materialization tests. |
| Source database integrity | **PASS** | `PRAGMA quick_check` returned `ok`. |
| Extraction schema parity | **PASS for the supplied derived DB** | 380 source tables; all 345 tables declared in `config/extraction_schema.json` are present; the extraction schema declares 490 fields. |
| Native glossary validation/resolution | **PASS for supplied glossary + derived DB** | The glossary tree validated; resolution produced 467 units with zero unknown suffixes, unresolved sources, unresolved dialogue, unresolved targets, or missing guidance. |

### Checks that did not complete cleanly

| Check | Result | Interpretation |
|---|---|---|
| Initial full active pytest run | **INCOMPLETE** | The first `-x` run reached 146 passed and 1 skipped before the skill clause test failed because `NO_DOTNET_HOST` was raised. |
| Skill live-worker verification | **BLOCKED BY ENVIRONMENT** | `tests/test_pr6b_skill_clauses_v2.py::test_live_worker_clause_persistence_and_commit` reaches `src/mimi/skill/dotnet.py:29-32`, which requires `pwsh` or `powershell`. Neither executable exists in this Linux runner. |
| Skill balance-patch verification | **BLOCKED BY ENVIRONMENT** | `tests/test_pr6b_skill_clauses_v2.py::test_clause_balance_patch_refresh_reassembles_and_fails_closed` also reaches the real PowerShell verifier and cannot reach the expected verified state without that host. |
| Full suite after excluding the two host-dependent tests | **NOT COMPLETED** | The command exceeded the execution window. A verbose retry progressed further before termination; this is not evidence of a deadlock or a code failure. |
| Ruff lint | **NOT RUN** | `ruff` is not installed in the audit environment (`No module named ruff`). |

The PowerShell/.NET dependency is explicitly documented in `docs/USAGE_GUIDE.md` under prerequisites (“PowerShell / .NET ... Windows PowerShell (`powershell.exe`) or PowerShell 7 (`pwsh`)”). It should therefore be treated as an environment limitation for this audit, not as a newly discovered undocumented runtime dependency.

## 4. Architecture and safety observations

These are positive observations from source inspection and targeted testing, not guarantees that every code path is defect-free:

- Glossary v4 loading and resolution are structured around a validated multi-file catalogue and a resolved-units snapshot. The supplied glossary and derived database passed the validation performed here.
- Worker response handling has explicit token/placeholder checks, canonical compact token aliases, and a JSONL window-size budget in `src/mimi/ops/protocol.py`.
- Export operations include staged/apply separation and an undo/recovery subsystem. Relevant file-safety logic is centralized in `src/mimi/ops/protocol.py` and `src/mimi/xuat/`.
- Local dashboard/health serving is bound to loopback and includes token and request-origin checks in `src/mimi/ops/health.py`.
- ZIP intake applies limits and validates archive member paths/types in `src/mimi/ops/zip_bundle.py`.

These mechanisms were not all subjected to exhaustive adversarial testing in this audit.

## 5. Scope limitations / items requiring the operator's full environment

The uploaded archive contained the application source, test suite, native glossary files, extraction schema, a Kyouka-derived SQLite database, and supporting binary/configuration files. The following production inputs were not available as usable datasets in the upload:

1. The Global MasterDB English database used by `import-global`.
2. The archived JP reference database used for semantic-drift comparison.
3. The external `PriconneRe-TL` checkout, including its live `0_MasterDB/` target and game translation tree.
4. The user's populated `data/mimi.db` workspace and actual Skill Effects state.

As a result, this audit does **not** claim to have verified:

- real-world JP/EN row matching and semantic drift decisions against the operator's actual Global archives;
- full import results, translation status transitions, or imported row counts on the production corpus;
- generated `.txt` output against the actual target checkout or XUnity Auto Translator load precedence on the user's installation;
- preservation/recovery of the user's existing translations and archived exports.

The supplied derived SQLite database itself passed `quick_check` and matched the table inventory declared in the extraction schema, but this is not a substitute for the missing external English/reference datasets.

## 6. Recommended remediation order

1. **Fix MIMI-EXTRACT-001 first.** Decide whether missing optional fields should preserve prior records or cause a hard schema-drift stop. Implement that policy explicitly.
2. **Add the missing optional-column regression test.** Retain the existing absent-whole-table and real-row-deletion tests to guard both sides of the policy.
3. **Update the CLI reference.** Add `auto-status` and `dashboard` and correct the subcommand count.
4. **Run the full suite in the documented Windows/PowerShell environment.** Capture the complete result, then run Ruff with the dev dependencies installed.
5. **Run production integration checks using the actual Global EN DB, JP archive, target PriconneRe-TL checkout, and a copy of the operator's workspace.** Prefer dry-run/staging first; verify export diff and undo recovery before applying to the live checkout.

## 7. Suggested task for the next AI reviewer

> Address only `MIMI-EXTRACT-001` first. Inspect the current extraction and provenance semantics, determine the intended policy for a partially missing optional table schema, and propose the smallest safe code change. Add a regression test that starts with two optional fields and then removes exactly one field while keeping the table and remaining field present. Preserve the current behavior for genuinely deleted rows in a complete, schema-valid snapshot. Do not modify export, glossary, Global MasterDB import, unrelated CLI behavior, or archived tests as part of this fix. Report exact file/line evidence and the tests executed.

---

**Audit integrity note:** No project source files were changed during this audit. The reproduction used temporary test data outside the repository. This report records confirmed findings separately from environment limitations and unverified production workflows.
