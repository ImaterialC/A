# Track A implementation plan — MasterDB rotation and runtime overlays

**Rev 3 · 2026-12-26 · Ready for implementation review**

Target [ImaterialC/Eris at 98eeddef](https://github.com/ImaterialC/Eris/tree/98eeddefe2bc4de9022504d8267b488aedfb2a1a) · [Rev 2](https://github.com/ImaterialC/A/blob/67f629808154200f2521879c50e63eee8d366ab5/Eris/Plans/2026-12-25_MasterDB-Hash-Rotation-Plan.md) · [Smoke 327 and Pack CI finding](https://github.com/ImaterialC/A/blob/2faadf6e88eea78774bb8943a78d414158fb39ab/Eris/Reports/2026-12-25_Smoke327-Green-and-MasterDB-Hash-Finding.md)

Recover MasterDB translations when physical table and column names rotate. A pack should serve both active clients from one logical dictionary. Keep the 1,000 built-in definitions, schema v1 and existing translation guards. Routine builds need only the database, the packaged catalogs and the usual translation inputs.

**Recommendation.** Ship the compiler, contract checks and small runtime change together. Compute a match for each physical table before grouping siblings. Publish every supported alias with a defensible identity. The December replay supports **376/376 candidates, 372/372 independently checkable Gen N identities and 744 unambiguous aliases**. Eight more hashes have two equally good names each. The proposed release policy withholds those eight until independently resolved. Claiming 752 verified mappings would hide that ambiguity.

## 1. What the replay established

Pack CI [51815039567](https://github.com/ImaterialC/Eris/actions/runs/51815039567) got a valid SQLite file and zero matching names. The old hashes survive in the November overlap, disappear in the single generation, and remain absent in December. Treat timing and two-generation overlap as observations. Do not schedule rotation by elapsed days.

### Inputs and controls

Read-only SQLite research against the Git LFS objects below. Each downloaded file matched the upstream size and SHA-256. Reproduce with `https://media.githubusercontent.com/media/Expugn/priconne-database/<full-commit>/master_jp.db`. Count physical tables separately from `sqlite_stat1`.

| Expugn snapshot | Bytes | Physical tables | SHA-256 |
|---|---:|---:|---|
| [bf142690](https://github.com/Expugn/priconne-database/commit/bf142690a78720cbb25c25ae5c304f56ef2f897f) · seed, N−1 and N | 110,919,680 | 2,022 | `a6a91f783e271483956a05ca172b063e716215ee38d0e4f8beb6a5ecd928fe84` |
| [6203db99](https://github.com/Expugn/priconne-database/commit/6203db9945cd8d1298d187763df99021f5eabc42) · N only | 55,853,056 | 1,011 | `6c474f9878dfe62a3a883b11eb8c73a34c2d40f0ac83511bed11577006b62355` |
| [7e7640cb](https://github.com/Expugn/priconne-database/commit/7e7640cb1c062478b66760ba9798f4b98915ce1e) · N and N+1 | 105,508,864 | 2,024 | `af8f202d54d02014fc7bd914cf40fdb8e2799b12f0a99a28461106d5dcece709` |

**Independent reference.** For each seed table, order rows by declared SQLite PK ordinal. Compare multisets of complete column vectors including type and PK rank, ignoring column names and physical order. Of the 376 named seed projections containing JP, 372 have one unique counterpart among the 1,011 N hashes shared by all three files. Reserve those labels for scoring. The other four share signatures. Do not give the matcher the bridge, table order or target hashes.

**Actual siblings.** December has two blocks of 1,012 physical tables in root-page order. At matching offsets, **0/1,012 differ in column count, 0/1,012 in row count** and all vector signatures agree. This is a census cross-check only. There are 983 groups of two, 12 of four and one of ten. Equal contents alone cannot establish sibling identity. Across dates, 83 of the 376 changed row count and two of those also gained an INTEGER column (`seven_event_setting`, `story_detail`). Only 69/1,011 shared N tables kept the same physical column order from the seed to the single-generation file.

### Fingerprints and assignment evidence

Use the compiler's `contains_japanese` predicate for sampling. The diagnostic sampled up to eight evenly spaced nonempty JP cells per projected JP column in PK order, including kana for recognition only. Use positions `round(j × (n−1) / 7)` for j from 0 through 7, deduplicated. That gave 552 columns, 3,914 observations and 3,826 distinct (ordered PK, text digest) pairs. Hash exact UTF-8 bytes with SHA-256 and keep the first 16 lowercase hex digits. Apply the same transform to **every** text component, including TEXT keys and row evidence. Keep the full SHA-256 for provenance of files.

- **No raw catalog text needed.** Among 117,019 distinct SQLite TEXT values across seed and December, no two different strings shared a 16-hex digest. All exact string equality tests on this population therefore agree with raw comparisons. No trimming, normalization, substring search or SQL equality against a digest. Read live values transiently for hashing and translation. This result covers these files only.
- **Independent replay.** Score each distinct matched pair once, weighted by the reciprocal of the number of logical tables sharing it. For tied candidates compare the number of matching typed values in PK-aligned rows, counting duplicates by multiset intersection. On both held-out files 362 names led outright after grouping equal scores by expected generation count, ten more separated on row evidence, and four stayed tied. All 372 checkable N winners agreed with the seed bridge. Each of those 372 had a matching December sibling. N+1 has no independent client projection oracle.
- **Four names remain indistinguishable.** `hunt_challenge_data` / `zodiac_challenge_data` and `invasion_relic_mark_series` / `labyrinth_relic_mark_series` even have identical sorted logical rows within each pair in the seed. Preserve candidate recall for all four. Withhold their ambiguous assignments and list the alternatives. Require exact, reviewed hash-to-projection evidence for each released alias. Neither sorted hash order nor raw JP breaks these ties.
- **Column identity also has limits.** Two projected fields carry identical full vectors in each of `talent_quest_area_data` (2, 3) and `zodiac_area_setting` (2, 3). Equal output is testable. Unique physical attribution is not. All eight non-PK key components had a unique 8/8 best non-PK column in both December copies.

These measurements come from diagnostic probes. The production extractor still needs verification. Rev 1's 1.30 seconds, catalog size and 337 tables / 122,416 translated cells are historical comparisons. Remeasure with a recorded translation commit and the conflict rules below.

## 2. Catalog and refresh

Keep [master_queries.json](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/compiler/data/master_queries.json) and `runtime/src/il2cpp/master_tables.inl` unchanged. Their 1,000 (physical name, logical name, composite flag) triples agree. Add a parity test. Preserve the packaged baseline separately before applying extras. The current `load_master_queries()` replaces a same-name entry, which can erase an active generation.

1. Add `compiler/data/master_anchors.json` and generation/loading in `compiler/eris_compiler/master_deobfuscator.py`. Record format version, digest algorithm and width, seed DB and query digests, logical name, composite flag, projected positions, physical width, ordered PK types and logical positions, JP column samples and key probes. Use explicit types for null, integer, real, text digest and binary digest. Preserve multiplicity for row evidence. Only include rows selected by samples. Serialize the row evidence as typed cell counts, independent of physical order. Store repeated evidence once per PK.
2. Derive positions from the ordered SELECT list and map identifiers through `PRAGMA table_info`. All 1,000 packaged queries are simple projections, but 64 omit physical fields. Never infer logical order from `cid`, sorted names, width or SQLite PK rank. For key positions outside the PK, sample eight evenly spaced rows across the full PK order, independent of JP density. Exclude PK columns from these votes. A TEXT PK needs a streaming comparison against hashed keys. Numeric tuples can use bound PK probes.
3. Add `eris-compile refresh-master-anchors --db <seed.db> --out <catalog.json> [--extra-master-queries <file>]`. Require a matching, trusted projection for each generated entry. Verify the declared table, column existence, key positions and flags. Report absent and empty projections separately. Reject ambiguous inputs, conflicting duplicate hashes, malformed catalogs and digest collisions detected during generation. Generate to a temporary file, validate and replace only on success. Stable ordering and byte-identical regeneration are gates. Keep DBs, raw probes, dumps and sample SQL values out of Git and logs.
4. Default refresh produces the full seed catalog. With extras, produce a separate supplement for the supplied projections only. Keep the existing logical-name-keyed query file format. Internally index definitions by physical hash so a packaged and a supplied query for the same name can coexist. Coalesce identical definitions, reject inconsistent flags and require a reviewed replacement for a changed logical layout. A supplement may add evidence for a compatible layout. Keep old evidence versioned by seed, score each set separately and reject competing owners. A refresh on a rotated file with no matching projections must fail visibly, never overwrite the catalog with an empty result.
5. Support `--extra-master-anchors` on `build` and `extract-master` via `config.py` and `cli.py`. Keep the current query options (`build --extra-master-queries`, `extract-master --extra-queries`). Fail explicit missing paths. Use the existing editable-install data path for both catalogs and test it outside the repo working directory. A wheel needs explicit package data because `pyproject.toml` discovers only `eris_compiler*`. Do not claim wheel support from editable CI.

**Correct the refresh backlog.** December has 772 JP-bearing physical tables. Of the 20 beyond the 752 candidates, seven pairs already have named queries that omit JP fields, two correspond to formerly JP-empty projections (`crown_unique_mission_data`, `quest_guide_skill_description`) and one pair lacks a packaged name. This classification uses historical counterparts. Check the live client SELECT before adding any field. A trusted matching query plus DB is enough to refresh. An unseen name or position needs new metadata from a maintainer first. No APK, reflection or dump parser in Pack CI.

## 3. Resolve physical tables first

Use Python stdlib SQLite in read-only mode. Validate the SQLite header, quote discovered identifiers, bind values, stream rows and close connections explicitly. Treat table names as opaque. Use ASCII full match `[A-Za-z][A-Za-z0-9]*_[0-9a-f]{64}` for hashed names, including `v1_`, `v2_` and `t_`. Preserve case. Exclude internal tables. A prefix cannot identify a generation.

### Proposed decision procedure

1. **Reserve verified exact matches.** Check every active baseline and explicit extra projection, including its FROM table and all physical columns, before executing it. Reject contradictory definitions. Surface SQL errors and stale projections. Keep an exact owner's hash reserved even if the query yields no JP. Continue over the remaining physical tables even when one hash for that name succeeded.
2. **Find candidates independently.** Index samples by typed, ordered PK tuple and text digest. Scan physical text once per table to accumulate distinct pair hits and per-column votes. Use the inverse-frequency score in §1 to prioritize probes. Keep all plausible competitors through arbitration. Require compatible PK arity and ordered types. Treat width, row count, creation order and full-vector signatures as diagnostics. A changed PK needs a new trusted projection.
3. **Require corroboration.** For each sampled JP position require more than half its anchors on one physical field, including missing rows in the denominator. For projected key positions use PK rank where known and the same majority rule over typed probes otherwise. Require a unique best one-to-one mapping of distinct positions. Permit an exchangeable group only if the competing columns are identical across every current row and the output is invariant. Recheck each build. Preserve logical ordinals even for skipped fields.
4. **Score each eligible edge.** Let H be distinct matched pairs divided by distinct seed pairs for this name. Let R be the sum of typed multiset intersection sizes across distinct sampled PK rows divided by the total seed cells in those rows. Use all physical fields for this corroboration, including unprojected fields. Missing rows contribute zero. Added fields do not dilute R. Require R ≥ 0.75. These thresholds are proposals calibrated to the snapshots. The weakest observed true per-column support was 5/8 and the minimum R was 0.775 (`invasion_difficulty_effect`).
5. **Choose one owner per physical hash.** Accept a sole eligible owner or one strictly better in both H and R than every rival. For incompatible rankings, ties or inconsistent evidence sets, quarantine the hash and report competing names and scores. Never reassign a hash to a runner-up to fill a quota. Do not resolve by iteration order. Insufficient evidence is a visible miss.
6. **Group by accepted owner.** One physical match is sufficient. For a pair containing any inferred sibling, require independent overlap evidence elsewhere in this DB. Use at least two other unambiguous logical names, each with two independently assigned hashes and identical full typed column-vector multisets within the pair. Compute controls from provisional assignments before grouping. Exclude disputed groups and the subject. Two reviewed exact mappings also suffice for their own name. Recheck flags and logical positions for each sibling. A divergent pair can pass without sharing width or contents. Where overlap is unproven, retain trusted exact matches only and flag all disputed inferences. For more than two, quarantine the inferred group. Record partial coverage if an expected sibling is missing in an overlap. Scope this check to names with catalog evidence, since the baseline also includes non-JP tables. Never truncate to the first two.
7. **Plaintext fallback last.** Only for unresolved logical names with an actual plaintext table. Keep the existing warning and documented logical-order assumption for `SELECT *` on plaintext fixtures. Never map a physical ordinal directly to an obfuscated runtime ordinal.

Overlap evidence reduces false matches. Client behavior still needs verification. Matching content can recover known positions under an unchanged client projection. It cannot detect an invisible SELECT reorder, a changed key convention or the meaning of a newly projected column. When layout drift is known or suspected, hold the affected alias pending independent client evidence. The current overlay cannot express a per-generation index remap.

### Why the sibling rule matters

The majority and containment gates alone left 369 logical names with one eligible candidate on the single-generation DB and seven with two. December doubled those multiplicities. Four are the identity ties in §1. The other three false edges below lose to the physical table's own name at H = R = 1.00 in the single-generation replay.

| Logical claimant | Actual physical owner | H | R |
|---|---|---:|---:|
| `talent_skill_title` | `team_skill_title` | 0.875 | 0.9375 |
| `team_skill_title` | `talent_skill_title` | 0.750 | 0.8125 |
| `legion_mission_category_data` | `legion_quest_data` | 0.800 | 0.8000 |

**Ownership replay.** Applying the strict two-score comparison to the eligible edges produced 372 single-generation assignments and 744 December assignments, exactly two per accepted December name. Both runs agreed with all 372 checkable N labels. This replay tested arbitration separately from the proposed overlap guard and runtime key filtering.

**Evolution stress probe.** Perturb only the December N+1 `unit_data` rows in memory. Keep the N copy at 467 rows × 25 columns. These are measured evidence scores. Reproduce the final two-alias outcome in implementation tests.

| N+1 mutation | Rows × columns | Name / kana / comment hits out of 8 | R | Required group result |
|---|---|---|---:|---|
| Append NULL column | 467 × 26 | 8 / 8 / 8 | 0.9947 | Both aliases |
| Add distinct PK row | 468 × 25 | 8 / 8 / 8 | 0.9947 | Both aliases |
| Append column and remove one sampled PK | 466 × 26 | 7 / 7 / 7 | 0.9280 | Both aliases |

For row `105801`, assert logical indices (0, 1, 2, 20) against physical (6, 18, 17, 21) in N (`v1_bbc4b012…`) and (6, 8, 19, 12) in N+1 (`v1_1e83e7e5…`). Exercise independent permutations, missing majority, equal scores, an unrelated lookalike, a third alias, one exact plus one evolved sibling, and shuffled iteration order. Supply two control pairs in small overlap fixtures. A single-generation fixture must never acquire a second inferred alias. If an unowned identical decoy makes a single-generation choice unknowable, require a reported abstention.

## 4. Build one dictionary and a physical overlay

**Model the hook's actual key.** SQLite PKs locate probes. [db_hook.cpp](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/runtime/src/hooks/db_hook.cpp) looks up (logical name, decimal col0 or col0_col1, logical index). It reads signed 32-bit integers, can substitute bound IDs for zero and requires col0 > 0. Accept exact integer values or canonical decimal text within int32 range. Reject nonrepresentable keys, nulls and out-of-range values. Report zero second components subject to bound substitution. Do not invent bound IDs. Verify all eight non-PK key positions across the three tables below, `room_unit_comments`, `seven_common_mission_data`, `seven_unique_mission_data`, `rarity6_quest_data` and `srt_action` (index 1 there, index 0 elsewhere). Both projected key fields in `srt_action` are nonnumeric text. Withhold those rows.

**Merge before filtering.** Union disjoint compatible rows. Compare original typed values for each shared runtime slot across rows and siblings, including null, empty and non-JP values. An absent row contributes no value. Read all rows of each recovered field, including those that never voted. Deduplicate equal values. Permanently suppress a conflicting slot for that build, even if a later row agrees. A shared dictionary cannot safely select between two different sources. Count disagreements by table without logging text. Preserve JP selection, `unit_data` index 2 exclusion, existing lookup precedence, placeholder parity and backreference guards. No last-row wins.

| December example, one copy | Rows | Runtime row keys | Conflicting text slots |
|---|---:|---:|---:|
| `colosseum_mission_data` | 234 | 9 | 9 |
| `dome_mission_data` | 459 | 25 | 25 |
| `hatsune_quiz` | 8 | 2 | 14 |

### Compiler boundaries

- In [extractors.py](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/compiler/eris_compiler/extractors.py), add a detailed extraction API returning `MasterExtractionResult(dumped_master, resolved_hashes, diagnostics)`. Preserve the existing `extract_master_db(db_path, queries, out_json=None) -> dict` wrapper and dump shape. Route the CLI and packager through the detailed path. The resolved map contains every confirmed active hash, including aliases with no translated cells.
- In [packager.py](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/compiler/eris_compiler/packager.py), keep precedence local DB → existing JSON dump → fetch/cache → no source. Fail a specifically requested missing DB. Restrict cached fallback to fetch failures and identify it in the report. The current broad exception also catches extraction errors. Run extraction once outside that handler. Test the zero-table guard on the actual extracted content, including local and cached DBs. Keep intentional no-source builds possible.
- A legacy dump has no physical provenance. Keep explicit extra-query aliases for dump-only compatibility and warn that rotation discovery needs a DB. Emit no inferred aliases from a dump or empty source. Use the original DB for rotation-aware builds. Defer a new dump sidecar format.
- In [builders/master.py](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/compiler/eris_compiler/builders/master.py), pass the resolved map separately. Write sorted compact `master.json` once per logical key and write `master_tables.json` from resolved hashes minus the **original** baseline. Omit an empty delta. Write at the core ZIP root before checksums. Installation puts it under `translations/`. Compare payload bytes under shuffled input. Freeze time before comparing whole ZIP hashes.
- Preserve `counts.master_tables` and `counts.master_entries` for translated logical tables and distinct translated cells. `delta_master_tables` counts emitted physical keys. Add `build-report.json.master_extraction` with source and DB SHA-256, catalog IDs, exact / inferred / plain counts, candidate and accepted logical totals, active hashes, aliases per name, control pairs, unresolved JP hashes, ambiguous owners, partial groups, missing columns, rejected keys, suppressed conflicts and reason codes. Separate the eight ambiguous hashes from the 20 outside the seed coverage. Keep diagnostics outside the distributable payload.

## 5. Make the overlay a tested pack contract

A valid example with two aliases for one composite table follows.

```json
{
  "v1_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa": {"table_name":"fixture_pair","is_composite_pk":true},
  "v2_bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb": {"table_name":"fixture_pair","is_composite_pk":true}
}
```

**Validator.** In [validator.py](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/compiler/eris_compiler/validator.py), call a dedicated helper from `_validate_core_contents`. Retain normal path, size, SHA and checksum checks. Accept absence for legacy packs. If present, require exactly one root member in core, reject misplaced copies including textures, and require a nonempty UTF-8 JSON object. Reject duplicate keys recursively during parsing, before dictionary conversion. Accumulate contextual validation errors.

- Require the §3 physical grammar, no baseline keys, and exactly `table_name` (ASCII full match `[A-Za-z_][A-Za-z0-9_]*`) and `is_composite_pk` (JSON boolean). Reject empty names, whitespace, nulls, numbers, strings masquerading as booleans and conflicting flags across aliases or with the baseline name.
- Permit new logical names and untranslated targets. The overlay also supports missing-string collection. Keep schema v1, existing manifest counts, tolerant C++ loading and the generic installer. Document the stricter producer and validator rules for older hand-built deltas.
- In `compiler/tests/test_packager_and_validate.py`, mutate valid packs for each failure above plus malformed encoding, invalid JSON and non-object values. Recompute the affected member checksums, ZIP size and manifest digest so each semantic test must produce the intended overlay error. Separately corrupt integrity metadata. Include absent, baseline-only, multiple-alias and untranslated-target positives.

**One fixture through both paths.** Extend [contract_fixture.py](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/compiler/eris_compiler/contract_fixture.py) through normal `BuildOptions` and `build_pack`. Do not patch the finished ZIP.

1. Keep baseline `unit_data` and its full projection. Make its first column INTEGER PRIMARY KEY instead of fixture-wide TEXT. Check `100101/1 → Hiyori`, index 2 missing, no baseline overlay entry. Also test exclusion at extraction with a translatable kana value.
2. Generate a tiny synthetic supplement from a separate seed DB for `fixture_pair` and two controls. Use disjoint composite PK ranges, eight rows each with exactly one translatable text column, existing fixture text and known projections. Rotate each to two fresh hashes in the target DB. Use the two example hashes above, permute fields in the second copy and add one unused column there. Keep both control pairs internally equal so the §3 overlap rule runs unchanged. Use existing Pecorine input for `fixture_pair/7_9/2`. Keep the seed definitions out of the target DB and the production catalog.
3. Assert six exact physical keys, `delta_master_tables == 6`, flags, checksum inclusion, one logical copy of each translated cell and no seed hashes. Require four translated logical tables and 25 cells including Hiyori. Validate, unpack and pass through both consumers. Verify a separate single-generation variant with the extra copies removed in pytest.
4. In [test_translation_store.cpp](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/runtime/tests/test_translation_store.cpp), leave the standalone store's `size() == 1` assertion intact. In the `ERIS_CONTRACT_FIXTURE_DIR` block assert both example entries in `contractStore.GetMasterTableOverlays()`, their exact names and true flags. For each, use the returned name and flag to construct the lookup and require `TranslateMasterDB` to return Pecorine. Assert the baseline hit, kana miss and wrong simple key miss. Retain all unrelated checks. This proves file delivery and store semantics. Android hook registration needs separate evidence.

## 6. Extract the SQL table in host-testable code

[Runtime CMake](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/runtime/CMakeLists.txt) already builds `src/core/text_utils.cpp` into `eris_core`. The hook is Android-only. Declare and implement `std::string eris::text::ExtractTableNameFromSql(std::string_view sql)` in `runtime/src/core/text_utils.{h,cpp}`. Return an owned unquoted final identifier, preserving case, or an empty string. Keep hash recognition, map lookup, IL2CPP and logging outside this function. No CMake target changes.

**Supported subset.** Use one bounded forward scan over a single SELECT. Match ASCII keywords as whole tokens outside strings, quoted identifiers and comments. Track parentheses. Accept one top-level FROM source, optional schema qualifier, alias, trailing clauses and optional final terminator. Handle doubled delimiters in strings and quoted identifiers, bracketed identifiers, line comments, block comments and whitespace including newlines. Decline unsupported or ambiguous source shapes. Avoid full SQL validation and an arbitrary line-count budget.

| Host cases in `runtime/tests/test_utf_and_text.cpp` | Expected |
|---|---|
| Mixed-case FROM, tabs, newline, bare, double-quoted, backtick or bracketed table, `main.[Name] AS x` | Exact final identifier |
| `valid_from`, string containing FROM, quoted column or comment with decoy `v1_`, real `v2_` or `t_` target | Actual source only |
| No FROM, empty or incomplete target, unterminated quote/comment, embedded NUL, unbalanced nesting | Empty |
| CTE, nested SELECT, table-valued function, comma sources, JOIN, compound or multiple statements | Empty |

Replay all 1,000 packaged SELECT strings against expected names via a generated host input or a small test harness. Keep the generic helper independent of compiler data at runtime. Include functions with commas and quoted text before FROM in the host suite.

**Hook state.** In `RegisterQueryFromSql` replace the first-`v1_` search and fixed 67-byte slice with the helper and exact `g_tableHashMap` lookup. For any non-null reused object, erase stale registration under `g_queryMutex` on every failure, including null/empty SQL and unknown targets. On success replace the entire state, resetting cached and bound IDs. Preserve existing Step, Reset, Dispose, GetInt and kana behavior. Cap warnings at eight distinct unmapped hash-shaped identifiers per process, bound the set itself, synchronize insertion and log outside the lock. Never log SQL or row values. Some misses are expected for non-JP tables.

**Compatibility limit.** `WaitForLoad()` precedes hook installation, so an older smoke-327 binary can consume this overlay format for ordinary `v1_` queries. It still selects the first such substring. New prefixes and decoy handling require the rebuilt runtime. Load order alone cannot establish visible translation on 327 or 328.

## 7. Delivery order and release gates

One Eris PR, with independently reviewable changes in this order. This revision contains planning and read-only research only. All implementation gates below remain unrun.

| Step | Deliverable | Exit evidence |
|---|---|---|
| 1 | Catalog, loader, generator, refresh CLI and baseline parity | Repeatable seed regeneration, no raw text, invalid inputs fail without replacement, supplemental refresh round trip |
| 2 | Matcher and extractor | §3 matrix in `compiler/tests/test_master_db_extractor.py` plus focused deobfuscator tests. Include text PK, non-PK keys, projection subsets, collision injection, conflicting rows and an exact match that coexists with a rotated alias |
| 3 | Builder, packager, reports, validator and fixture | §4–5 outputs, legacy dump and no-source paths, fetch/cache error separation, deterministic ordering and negative validation |
| 4 | Runtime helper, hook and contract assertions | Host tests, both contract paths and Android builds below |
| 5 | `docs/specs/translation-pack-format.md` and `compiler/README.md` | Document delta grammar, optional absence, composite flags, refresh inputs, ambiguity handling, dump limitations, diagnostics and rollback |

### Automated evidence on the implementation commit

- **[Pack CI](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/.github/workflows/pack-ci.yml).** Run the commands below from the repository root on Linux. Confirm the env-gated assertions actually execute in Debug.
- **[Runtime CI](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/.github/workflows/runtime-ci.yml).** Use its Debug host flags for ASan and UBSan with `ERIS_BUILD_TESTS=ON`, build all tests and run `ctest --test-dir build-host --output-on-failure`. Require NDK r27c builds and 16 KB ELF checks for arm64-v8a and x86_64.
- **[Patcher CI](https://github.com/ImaterialC/Eris/blob/98eeddefe2bc4de9022504d8267b488aedfb2a1a/.github/workflows/patcher-ci.yml).** Compiler and runtime paths alone do **not** trigger this workflow. Dispatch on the implementation branch with `upload_patched_xapk=false` and verify the run SHA. Require `jvm-core-and-cli` and `three-way-pack-contract`. The latter uses the generated pack, JDK 21 CLI and the installed parent directory as shown below. No Kotlin edit or path-filter expansion is needed. Record job URLs and distinguish local runs from hosted results.

```bash
pip install -e "./compiler[dev]"
pytest compiler/tests -v
python3 -m eris_compiler.contract_fixture --out /tmp/eris-contract-pack --schema docs/specs/eris-pack.schema.json
cmake -S runtime -B build-contract -DCMAKE_BUILD_TYPE=Debug -DERIS_BUILD_TESTS=ON
cmake --build build-contract --target test_translation_store --parallel
ERIS_CONTRACT_FIXTURE_DIR=/tmp/eris-contract-pack/unpacked ./build-contract/test_translation_store

# With the Patcher CI CLI artifact in place, use a fresh installation directory.
java -jar /tmp/eris-cli/eris-patcher-cli.jar install-pack \
  --local-dir /tmp/eris-contract-pack/pack --dest /tmp/eris-installed/translations \
  --runtime-version 0.1.0 --include-textures
ERIS_CONTRACT_FIXTURE_DIR=/tmp/eris-installed ./build-contract/test_translation_store
```

### Private replay, live build and release decision

1. **Pinned replay.** Use the three SHA-checked files in §1 outside Git. Regenerate from the seed only. Verify 1,000 exact seed definitions and discovery of its N partners. Without supplemental identities, require 376/376 candidate recall and 372/372 independently correct N labels on both held-out files. Require 372 and 744 emitted aliases respectively, four and eight ambiguous physical hashes explicitly withheld, zero stolen owners and both December `unit_data` aliases. Verify extraction against an independent PK-aligned comparison on shared N hashes. Use full-vector equality for the corresponding same-snapshot N+1 copy. Account for sampled rows that changed or disappeared since the seed. Record elapsed time, peak memory, catalog bytes and changes in translated totals. Keep live data out of routine CI.
2. **Reproduce the original failure path.** Dispatch Pack CI with a known Re-TL branch or tag and `skip_textures=false`. Record the actual upstream commit, DB digest, catalog digest, compiler SHA and `build-en-pack` report. Require a fresh `fetched_db` result for fetch recovery. A cache hit is separate evidence. Run `eris-compile validate-pack dist/pack --schema docs/specs/eris-pack.schema.json --verify-font-objects`. Inspect core checksums, aliases, counts and exclusions. Investigate ≤300 translated tables or ≤100,000 cells on a comparable full EN build. These are review thresholds, never universal fixture minima. Explain deviations from Rev 1 by input, withheld names, key conflicts and translation guards.
3. **Release decision.** Block promotion on an incorrect owner, unreviewed coverage loss, missing expected sibling, invalid pack, failed contract, or unexplained logical-index change. For a newer live DB report drift separately from the pinned replay. Review every new ambiguity and unresolved JP group. Accept the documented pinned exclusions only with their counts visible. Restore a missing alias through reviewed projection evidence and rebuild the complete pack.
4. **Device evidence.** On available 327 and 328 clients verify the applicable hash, known unit name and comment, unchanged kana sorting, a composite lookup, safe fallback, query reuse and bounded warnings. Record client, runtime and pack hashes. Leave unavailable device scenarios explicitly unverified. Do not infer device success from CTest.
5. **Rollback.** Retain the previous validated complete pack and compatible runtime. Reinstall them as a unit if a mapping regresses. Verify the installed overlay matches that pack or is absent when omitted. Avoid editing a checksummed ZIP in place. An old pack may still lack current hashes, so check that affected strings fall back to original text.
