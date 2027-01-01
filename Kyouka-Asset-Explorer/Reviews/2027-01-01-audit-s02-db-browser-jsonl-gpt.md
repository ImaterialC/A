# S02 Adversarial Audit — Master DB Browser (M-01) & Unit JSONL / Mimi Bridge (M-02)

**Audit date:** 2027-01-01  
**Audited source:** ImaterialC/Kyouka-Asset-Explorer, version 1.1.6, branch main  
**Pinned source commit:** 81fcce33c4fa2f508e6f746d76a61c97ddfa2016  
**Commit URL:** https://github.com/ImaterialC/Kyouka-Asset-Explorer/commit/81fcce33c4fa2f508e6f746d76a61c97ddfa2016  
**Review scope:** src/db_browser.py, src/master_db_translation.py, src/translation_export.py, src/ui/db_browser_tab.py; adjacent call-path inspection of src/mdb.py and src/metadata_catalog.py where needed to validate assumptions.

## Executive assessment

The browser's read-only SQL console is materially safer than a casual SQL textbox: the pinned implementation combines SQLite URI mode=ro, query_only, an authorizer allowlist, a one-statement parser, row caps, and an interruption callback. The targeted synthetic tests did not find a write/PRAGMA/ATTACH/extension-function bypass or a multiple-statement bypass. The CSV formula sanitizer also handled the tested dangerous prefixes.

The principal defects are in translation-record identity and atomic file promotion:

1. **Medium — JSONL no-clobber is not actually no-clobber on the POSIX fallback path.** An interleaving writer can create the destination after the existence check and have its file overwritten by os.replace. This was reproduced.
2. **Medium — Unit JSONL record keys are ambiguous for composite primary keys.** Commas and equals inside key values make distinct PK tuples serialize to the same key, which then produces the same entry_id and drops one translation row. This was reproduced.
3. **Medium — Unit JSONL identity loses BLOB primary-key components.** BLOB columns are excluded from the SELECT projection, but their PK positions are still serialized from a row dictionary that does not contain them; distinct rows can therefore collapse to the same record key. This was reproduced.
4. **Medium, schema-conditional — Character Map skill/action maps collapse records that share skill_id/action_id under a composite key.** The maps use one integer column as a dictionary key and overwrite prior records. This was reproduced with a synthetic composite-key table.
5. **Medium, schema-conditional — Unit JSONL's character-story selector is narrower than Character Map's selector.** JSONL only follows chara_id_1; Character Map discovers every chara_id_N column. A story row linked by another numbered slot can appear in the browser but be absent from the unit export.
6. **Low — Quick Find's StringVar trace is not included in the tab's trace-disposal registry.** The callback is not explicitly detached when the popup is destroyed. The code-level omission is verified; actual Tcl/Tk retention behavior was not exercised in a display-backed session.
7. **Low/Medium — The nominal SQL progress budget is too permissive to be a practical time limit.** Five million progress callbacks at one callback per 1,000 SQLite VM opcodes allows roughly five billion VM opcodes before interruption; this is an operation-count ceiling, not a wall-clock deadline.

No Critical issue was established. No G-09 import-boundary violation was found in db_browser_tab.py. The main areas to prioritize are JSONL identity correctness and no-clobber promotion, then schema-drift handling and the Quick Find trace lifecycle.

## Finding index

| ID | Severity | Evidence tag | Area | Summary |
|---|---|---|---|---|
| S02-01 | Medium | [SANDBOX-PROVEN] | M-02 JSONL | POSIX fallback can overwrite a concurrently created destination |
| S02-02 | Medium | [STATIC-VERIFIED] | M-01 CSV | Same no-clobber fallback race in CSV staging helper |
| S02-03 | Medium | [SANDBOX-PROVEN] | M-02 JSONL | Ambiguous composite-PK string serialization collides |
| S02-04 | Medium | [SANDBOX-PROVEN] | M-02 JSONL | Excluded BLOB PK fields turn distinct keys into NULL components |
| S02-05 | Medium, conditional | [SANDBOX-PROVEN] | M-01 Character Map | Skill/action records keyed only by skill_id/action_id are overwritten |
| S02-06 | Medium, conditional | [STATIC-VERIFIED] | M-02 JSONL | chara_story_status export only follows chara_id_1 |
| S02-07 | Low/Medium | [STATIC-VERIFIED] | M-01 SQL | Default progress callback budget is not a useful wall-time timeout |
| S02-08 | Low | [STATIC-VERIFIED] | M-01 UI | Quick Find trace is not detached through the disposal path |

Evidence tags mean: **[SANDBOX-PROVEN]** the behavior was reproduced in the Python sandbox using real SQLite and/or file I/O against synthetic data; **[STATIC-VERIFIED]** the defect or behavior follows directly from the pinned source; **[UNVERIFIED-RUNTIME]** the relevant runtime behavior was not exercised. These tags describe evidence, not severity.

---

## 1. Real bugs

### S02-01 — JSONL no-clobber fallback can overwrite a competing writer

**Severity:** Medium  
**Evidence:** [SANDBOX-PROVEN]  
**Location:** src/translation_export.py:395-416, write_translation_entries_jsonl()

On POSIX, the preferred no-overwrite promotion uses os.link(temp, destination), which has the desired atomic fail-if-destination-exists behavior. However, when link promotion raises one of the listed fallback errors (EPERM, EXDEV, EOPNOTSUPP, or ENOSYS), the code checks os.path.lexists(destination) and then calls os.replace(temp, destination).

That check-then-replace sequence is a TOCTOU race. A concurrent process can create the destination after lexists returns false but before os.replace runs. os.replace then replaces the competing file even though overwrite=False. The docstring's no-clobber promise is therefore not true on this fallback path.

**Sandbox reproduction:** the test forced os.link to raise EPERM, made a competing writer create the destination in the interval after the fallback existence check, and then let os.replace execute. The exporter returned success and the final destination contained the exporter's JSONL rather than the competing writer's contents. This is a real file-I/O reproduction of the fallback ordering, not a timing-only speculation.

**Fix:** never use an existence check followed by replacing rename for a no-clobber operation. Use a platform primitive with atomic no-replace semantics on every supported platform/filesystem, or reserve the final path with exclusive creation and stream/copy into that reserved file with rollback. If the filesystem cannot provide the required guarantee, fail closed and report that no-clobber promotion is unavailable. Do not silently downgrade the guarantee.

### S02-02 — CSV staged promotion has the same no-clobber race

**Severity:** Medium  
**Evidence:** [STATIC-VERIFIED]  
**Location:** src/db_browser.py:763-784, _commit_staged_file()

The CSV staging helper has the same design: os.link is attempted first; selected errors fall back to lexists(destination) and then os.replace(temporary, destination). When overwrite=False, a competing creator can place a file after the check and have it overwritten by the fallback replace.

The UI currently constructs table and SQL export requests with overwrite=True (src/ui/db_browser_tab.py:1275-1329), so the immediate GUI path explicitly opts into overwrite after the user selects a filename. The helper is still public through the core export API and defaults to overwrite=False, where the no-clobber contract is affected. This is a separate code path from S02-01; only the JSONL fallback was race-injected in the sandbox.

**Fix:** share one tested no-replace promotion primitive between CSV and JSONL and remove the unsafe fallback. Preserve the distinction between an explicit overwrite request and a no-clobber request.

### S02-03 — Composite primary-key record keys are not unambiguous

**Severity:** Medium  
**Evidence:** [SANDBOX-PROVEN]  
**Location:** src/master_db_translation.py:452-469, _build_record_key(); src/master_db_translation.py:547-560, _emit_table_rows(); src/translation_export.py:115-129, build_translation_entry()

For a composite PK, _build_record_key formats components as a plain comma-joined sequence of col=value strings. It does not escape separators, quote values, type-tag components, or length-prefix them. Distinct PK tuples can therefore produce the same serialized record_key.

**Sandbox reproduction:** two distinct text-key tuples, (a="x,b=y", b="z") and (a="x", b="y,b=z"), both serialize to a=x,b=y,b=z. Since build_translation_entry hashes source_table + record_key + field_path, the two records generate the same entry_id for the same Japanese field. _emit_table_rows then deduplicates using seen_entry_ids, silently dropping one of the rows.

This is not merely cosmetic formatting: record_key is part of stable identity and the collision loses translator-visible source content.

**Fix:** encode the ordered PK tuple canonically, for example as compact JSON containing typed values, or use length-prefixed UTF-8 components. Include column names and an identity-format version. Keep display labels separate from the opaque identity key. Add regression tests for commas, equals, Unicode, NULLs, numeric-vs-text values, and empty strings.

### S02-04 — Excluding BLOB columns from the projection can erase part of the PK

**Severity:** Medium  
**Evidence:** [SANDBOX-PROVEN]  
**Location:** src/master_db_translation.py:505-527, _emit_table_rows(); src/master_db_translation.py:434-469, _pk_columns() and _build_record_key()

_emit_table_rows builds non_blob_cols and selects only those columns, but it computes pk_cols from the full schema. It then zips the reduced projection into row_dict and passes that incomplete dictionary to _build_record_key. If a declared PK contains a BLOB-typed component, row_dict has no value for that PK component; _build_record_key emits the component as None.

**Sandbox reproduction:** a synthetic table with PRIMARY KEY(group_id, blob_key) and two rows sharing group_id but with different BLOB blob_key values returned two distinct source rows but produced the same record key (group_id=1, blob_key=None). With the same source field, the entry IDs collide and the seen-entry set drops a translation row.

There is a related fallback weakness: when a table has no declared PK and no id column, _build_record_key can use rowid, but _emit_table_rows never selects or passes rowid. It instead hashes only the non-BLOB projected dictionary. Rows that differ only in an excluded BLOB field therefore also share a fallback identity.

**Fix:** make identity projection independent from the display/text projection. Always fetch every PK component, including BLOB PK values (encode them deterministically, e.g. SHA-256 plus length, or hex if suitably bounded). For rowid tables without a declared PK, explicitly select rowid and pass it to the key builder. For WITHOUT ROWID tables without a declared key, fail with a diagnostic rather than inventing unstable identity.

### S02-05 — Character Map overwrites duplicate skill/action identifiers

**Severity:** Medium, schema-conditional  
**Evidence:** [SANDBOX-PROVEN]  
**Location:** src/db_browser.py:1421-1427, skill_by_id; src/db_browser.py:1481-1486, sa_by_id

The Character Map's skill lookup builds skill_by_id keyed only by skill_id and assigns skill_by_id[sid] = record. The action lookup similarly builds sa_by_id keyed only by action_id. If a database schema permits multiple rows with the same skill_id or action_id because the true key is composite (for example an added locale/version/difficulty component), later rows overwrite earlier rows. Downstream Character Map rows then resolve only one of the variants.

**Sandbox reproduction:** a synthetic SQLite skill_data table used PRIMARY KEY(skill_id, locale) and contained two rows with skill_id=77 and distinct Japanese names. The dictionary aggregation retained only one record. The same single-column-key pattern exists for skill_action.

The current canonical game schema may make skill_id/action_id unique; this finding is specifically about the schema-drift case. It is not a claim that the pinned commit's supported live DB necessarily contains duplicate skill IDs.

**Fix:** inspect the actual PK/unique-key metadata and preserve rows as lists keyed by the relevant identity, or define an explicit canonical row-selection rule (with a visible warning when more than one variant matches). When joins require one row, include the complete composite key or a documented version selector.

### S02-06 — Unit JSONL story linking is narrower than Character Map story linking

**Severity:** Medium, schema-conditional  
**Evidence:** [STATIC-VERIFIED]  
**Location:** src/master_db_translation.py:848-858, iter_unit_translation_entries(); compare src/db_browser.py:1752-1771, build_character_map()

Unit JSONL only checks for chara_id_1 and emits chara_story_status rows where chara_id_1 = unit_id // 100 (for unit IDs at least 100). Character Map instead discovers all columns matching chara_id_N, sorts them numerically, and searches every discovered column for the candidate character IDs. It also considers both the direct unit ID and the derived ID in the high-ID case.

Consequently, a database version where a story row relates through chara_id_2, chara_id_3, or a later slot can show that row in Character Map while omitting it from the per-unit JSONL corpus. The code paths are inconsistent even though they are intended to expose related character data.

**Fix:** extract one shared schema-aware character-story relationship helper and call it from both Character Map and Unit JSONL. Apply the same ID normalization and all discovered chara_id_N columns. Add a synthetic test for a row linked only by chara_id_2 and compare the browser and JSONL results.

### S02-07 — SQL progress budget is far too large to act as a practical timeout

**Severity:** Low/Medium  
**Evidence:** [STATIC-VERIFIED]  
**Location:** src/db_browser.py:29-31 (DEFAULT_PROGRESS_TICK_LIMIT); src/db_browser.py:277-285 and 290 (_open_readonly_db)

The progress handler runs once per 1,000 SQLite VM opcodes, and the default tick limit is 5,000,000. The resulting budget is approximately five billion VM opcodes before the callback interrupts the query. That is an operation-count threshold, not a practical elapsed-time timeout. Pathological recursive queries or expensive pure-read functions may still occupy a worker for a long time before it fires. sqlite3.connect(timeout=2.0) is a lock/busy timeout and does not provide a wall-clock execution deadline.

The callback's basic cancellation and timeout mechanics did work in the sandbox when given a deliberately tiny max_ticks value. This finding is about the default budget's scale and the absence of a time deadline, not a broken cancellation callback.

**Fix:** add a monotonic deadline checked from the progress callback, with a configurable wall-time limit and cancellation event. Keep the VM-opcode ceiling as a secondary guard. Surface timeout vs user cancellation distinctly in the UI.

### S02-08 — Quick Find's per-window variable trace is not tracked for disposal

**Severity:** Low  
**Evidence:** [STATIC-VERIFIED]  
**Runtime caveat:** [UNVERIFIED-RUNTIME]  
**Location:** src/ui/db_browser_tab.py:178-180, _watch(); src/ui/db_browser_tab.py:1380 and 1427, open_quick_find(); src/ui/db_browser_tab.py:1354-1361, _close_aux_window(); src/ui/db_browser_tab.py:1713-1718, dispose()

The tab has a trace registry and removes every registered trace during dispose(). The Quick Find popup creates a local StringVar and attaches query_var.trace_add("write", _refresh) directly, without registering the trace through _watch or retaining its trace token in a popup-owned cleanup record. _close_aux_window destroys the Toplevel but does not explicitly detach that trace. The tab's dispose() therefore cannot remove this trace through _trace_bindings.

The omission is statically established. Whether the exact Tk build retains the callback/window closure after popup destruction was not measured in a display-backed runtime; treat the leak effect as unverified rather than proven.

**Fix:** store the (variable, trace token) pair on the auxiliary-window record and trace_remove it in the window's destroy/close path. A single cleanup helper should handle close, replacement, and tab disposal.

---

## 2. Checks that passed / no finding raised

### SQLite read-only controls

**Evidence:** [SANDBOX-PROVEN] for the targeted synthetic test matrix; [STATIC-VERIFIED] for the source configuration.

The SQL Console opens the database with a SQLite file URI in mode=ro, executes PRAGMA query_only=ON, installs the progress handler, and enables the strict authorizer. The authorizer allows SELECT/READ/recursive operations, permits only the explicit metadata PRAGMA allowlist, denies other action codes, and denies load_extension and fts3_tokenizer function calls.

The synthetic tests confirmed that representative INSERT, ATTACH, VACUUM INTO, PRAGMA query_only=OFF, and PRAGMA foreign_keys=OFF attempts were rejected. The tested load_extension and fts3_tokenizer calls were also denied. I found no triple-read-only bypass in the cases tested.

Important scope distinction: strict_authorizer=True is enabled for execute_readonly_sql(), not for every normal browse/export/Character Map connection. Those paths still use mode=ro plus query_only and construct their own parameterized/table-identifier-quoted queries; do not describe the authorizer as installed on every connection.

### Single-statement parser

**Evidence:** [SANDBOX-PROVEN]

The parser was exercised with semicolons inside quoted literals and comments, trailing comments after a terminator, leading empty terminators, and genuine second statements. Quoted/comment semicolons were not mistaken for statement boundaries; additional executable SQL after a terminator was rejected. No multi-statement bypass was reproduced.

The parser is long relative to the small feature, but it is not obviously redundant: it produces a clearer error and handles SQLite quoting/comments before passing one statement to sqlite3.

### Progress-handler cancellation mechanics

**Evidence:** [SANDBOX-PROVEN]

A recursive CTE with a deliberately tiny max_ticks caused the handler to interrupt and map the interrupted operation to TimeoutError. A separate run with an Event set during a long query mapped the interruption to the cancellation exception. The basic callback flagging and exception translation worked. The default threshold scale is the issue in S02-07.

### CSV formula-injection hardening

**Evidence:** [SANDBOX-PROVEN]

The real csv.writer round-trip tested ASCII equals/plus/minus/at-sign prefixes; leading spaces and tabs; tab, CR, LF and NUL control prefixes; BOM; and full-width equals/plus. Those tested values were prefixed with an apostrophe and ordinary Japanese/English text round-tripped unchanged. The inspected CSV paths apply spreadsheet_safe_cell to header and data cells (src/db_browser.py:841-850; src/translation_export.py:279-292).

No bypass was found in the tested prefix set. This is not a claim that every spreadsheet application's import heuristics have been exhaustively tested. Preserve the sanitizer and keep any new delimited export path routed through it.

### JSONL basic behavior and path checks

**Evidence:** [SANDBOX-PROVEN]

The synthetic file tests verified Unicode JSONL output, line-oriented serialization, refusal to overwrite an already-existing destination on the normal path, rejection of raw parent traversal, and rejection of a symlink parent. The race-injected fallback is the specific failure in S02-01.

### G-09 import boundary

**Evidence:** [STATIC-VERIFIED]

The module docstring in src/ui/db_browser_tab.py:1-5 states the G-09 boundary. Its imports at lines 9-18 are stdlib, Tkinter, .palette and .tooltips only. It does not import sqlite3, application services, UnityPy, or settings/thread-dispatch modules. No G-09 import violation was found in this file.

---

## 3. Overengineered / impractical aspects

These are maintainability and product critiques, not defect claims.

### 3.1 Repeated path and promotion policy

Path validation is implemented separately in db_browser.py, master_db_translation.py, and translation_export.py. The helpers overlap in symlink/reparse detection, game-directory detection, regular-file checks, and output containment policy, but have slightly different behavior and error handling. The two staged no-clobber helpers also duplicate the unsafe fallback pattern.

Consolidate this into a small path/export-safety module with a shared policy and one atomic promotion implementation. Centralizing it would prevent future hardening in one export path from being missed in another.

### 3.2 Filter DSL is powerful for its footprint, but awkward for ordinary users

The semicolon-separated filter mini-language supports several equivalent forms and numeric operators, but it has no quoting/escaping for values containing semicolons and limited affordances for compound text. Users must remember syntax such as col!=null or name:substring. A per-column filter row or simple field/operator/value builder would be more discoverable; retain an optional raw filter expression for power users.

The current substring search wraps values in %...% and casts columns to text. That is intentionally broad, but can be expensive and usually cannot take advantage of ordinary indexes. Distinguish exact ID lookup, prefix search, and contains search in the UI.

### 3.3 Table navigation is workable, but lacks direct navigation

The sidebar's in-memory name filter and Ctrl+K Quick Find are useful with hundreds of tables. However, Quick Find is just a case-insensitive substring scan, and paging offers only Prev/Next. There is no direct page-number jump, no saved filter preset, and no way to pivot a selected value into a filter without the separate Follow flow.

A compact page number control, copy-cell action, and a clearer "filter this column by selected value" action would reduce repetitive navigation.

### 3.4 Character Map is too text-dense for data inspection

The UI renders Character Map sections into one read-only Text widget (src/ui/db_browser_tab.py:867-908). This preserves all fields and is simple to implement, but multi-row sections become long label/value blocks with no column sorting, per-section filtering, copy-cell behavior, or independent export. The related-table list is separate and only follows exact unit_id-column matches.

For translators and dataminers, use one structured grid per section, show stable row/PK identity, provide copy and CSV/JSONL actions, and offer a disambiguation list rather than silently choosing the first name/alias match. Include alternate relationship columns and the reason each row was included.

### 3.5 Overview/global-search cost grows with table count

The overview executes a separate COUNT(*) for every ordinary table (src/db_browser.py:607-637). Global search inspects each table, checks for a row, reads its schema, and then performs a COUNT query with LIKE/CAST predicates across every non-BLOB column (src/db_browser.py:966-1020). Value-reference search also walks all tables (src/db_browser.py:886-943). This is understandable for a 380-table game DB, but the cost is linear in table count and can become much larger when broad scans touch large text tables.

The max_tables option limits returned hits after all tables have been searched; it does not bound the scan work. Give the user a cancellable search with per-table progress and offer a "likely ID columns only" mode. Cache schema metadata for the active DB and invalidate it when the DB changes. Consider lazy exact row counts or an explicitly labelled approximate overview; do not block initial table browsing on hundreds of full count scans.

### 3.6 Large rows are bounded by row count, not bytes

The table page is limited to at most 1,000 rows and the SQL console to 5,000 returned rows, but neither limit caps total response bytes or individual cell size. Full row strings are retained for the detail pane and CSV export path. A small number of very large text cells can still create noticeable memory/render costs. Add a byte budget and explicit truncation metadata while preserving a separate full-fidelity export path.

---

## 4. Practical recommendations, prioritized

1. **Fix identity before adding translation features.** Introduce a canonical typed PK encoder, include excluded PK components in identity, and pass rowid for rowid tables. Add tests that assert entry_id uniqueness for different composite PK tuples and rows that differ only in BLOB data.
2. **Make no-clobber truly atomic.** Share one tested no-replace primitive for JSONL and CSV. Test the fallback path by injecting a competing destination writer.
3. **Unify Character Map and Unit JSONL joins.** Use shared schema-aware relationships for chara_id_N, skill/action key variants, and other optional tables. When uniqueness is ambiguous, show all variants or explain the selected rule.
4. **Close the Quick Find trace lifecycle.** Give each auxiliary window explicit ownership of its callbacks, variable traces, and after IDs; tear them down on WM_DELETE_WINDOW, replacement, destroy, and parent disposal.
5. **Replace the default VM-only timeout with a real deadline.** Add wall-time and result-byte budgets, plus progress/cancel feedback.
6. **Optimize common large-DB workflows.** Cache PRAGMA metadata, avoid eagerly counting every table, add cancellable/progress-reporting global search, offer ID-only search, and consider keyset pagination for very large tables.
7. **Make Character Map useful as a translator/dataminer workspace.** Structured per-section tables, stable keys, copy-cell, filtering, selective export, explicit relationship provenance, and clear name/alias disambiguation would be more useful than one monolithic text dump.

## 5. Test methodology and limitations

- Source was fetched directly from the pinned GitHub commit named above. Findings and line references are against that immutable revision, not a moving branch or old documentation.
- Synthetic tests used Python's stdlib sqlite3, csv, JSON, file operations, and temporary SQLite databases. The harness exercised the inspected helper logic reconstructed from the pinned source blocks; it was not a complete import/integration run of the application package.
- Tested synthetic schemas included duplicate skill IDs under a composite key, composite PK values containing delimiter characters, and a composite PK containing a BLOB column.
- Tested file behaviors included JSONL creation, existing-file refusal, path traversal and symlink rejection, CSV writer round-trip sanitation, and an injected no-clobber fallback race.
- SQLite authorizer, parser, and progress callback tests covered representative dangerous statements and cancellation/timeout behavior; they are not an exhaustive fuzz campaign.
- UnityPy was not installed in the Python sandbox and no Unity asset decoding was attempted. It is not required for the SQLite/CSV/JSONL findings in this review.
- No display-backed Tk session was used. Popup focus, layout, platform-specific Toplevel destruction, and actual Tcl trace-retention behavior remain [UNVERIFIED-RUNTIME].
- The Mimi Bridge consumer itself was not available in this scope. JSONL producer behavior and schema were audited, but an end-to-end producer/consumer handshake, import round-trip, or consumer-side duplicate handling remains unverified.
- No source files were modified by this audit.

## 6. Final verdict

The M-01 SQL console is sensibly defensive and the tested read-only controls are effective. The larger correctness risk is M-02 record identity: composite keys are not encoded robustly, excluded BLOB PK fields can disappear from identity, and schema-dependent skill/story relationships are not handled consistently between Character Map and per-unit JSONL. The exporter also has a real no-clobber race on its POSIX fallback path.

Fix S02-01 through S02-06 before relying on JSONL as a lossless translator interchange format across schema variants. Treat S02-07 and S02-08 as targeted hardening work. Preserve the current SQL and CSV defenses, but add regression tests around their guarantees.
