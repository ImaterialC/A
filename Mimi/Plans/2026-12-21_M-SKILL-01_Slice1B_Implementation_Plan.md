# M-SKILL-01 Slice 1B implementation plan

Give Mimi reviewers one whole-popup XUAT rule per compatible lookup, with evidence for each annotation and a reason for every hold. Prove what the serialized rule does in .NET before sending work to translators.

**Approved by the owner** at [revision 2fa0ce87](https://github.com/ImaterialC/A/commit/2fa0ce87c7cf6615c1d0f0a16cda6c6d08619d86). Planning is complete. Implementation, testing and Chores remain pending.

**Pilot boundary.** Review all 12 confirmed reference rules and Akari (Angel) `113701`. Prove the compiler offline before the live trace. Broader implementation and worker dispatch wait for live confirmation. The checks below are planned. No .NET or live-game result is claimed here.

## In scope

- Compile complete skill popups from [Slice 1A at fd42204a](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/skill). Include the offline verification work from [master plan 1C](./2026-12-20_M-SKILL-01_Implementation_Plan.md) and the [peer review gates](../Reviews/2026-12-20_M-SKILL-01_Peer_Review_Synthesis.md) in this pilot.
- Review every cast time, duration and radius or range annotation in the pilot. Expand to other action types incrementally. The collision check still covers the whole inventory.
- Keep generated copies of source text, rule lines and detailed evidence under the private `data/skill_effects/` boundary. Leave the source corpus, MasterDB, `data/mimi.db`, ordinary extraction guard, worker jobs, export tree and deployment unchanged.

## Interface and files

This revision addresses the [lead review of 0f7e356a](../Reviews/2026-12-21_M-SKILL-01_Slice1B_Plan_Review.md). Add one command to [skill/cli.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/skill/cli.py). Compiling and checking the same snapshot in one run avoids a stale handoff between commands. Keep `inventory`, `preview` and the Python-only `verify-refs` unchanged.

```powershell
py -3.12 -m mimi --json skill verify-pilot
py -3.12 -m mimi --json skill verify-pilot --unit 113701
```

Use the existing configuration and optional `--copy-snapshot`. Both calls build the full inventory and run the same pilot. `--unit` takes one pilot unit ID and limits only the displayed case details. Always show the global verdict and counts, artifact paths, fingerprints and hold codes. Return 0 only for a complete offline pass, 5 for a failed, held or unverified pilot or unknown pilot unit. Retain existing argument and safety error handling. No export switch or arbitrary output path.

| File under `src/mimi/skill/` | Responsibility |
| --- | --- |
| `cli.py` | Register the command, use the existing read-only connection and safe output helpers, and return a concise summary. |
| `pilot.py` | Coordinate the inventory, reference comparisons, generated cases and evidence. |
| `pilot_specs.py` | Track data-only English cases and independent expectations. A Python module ships with Mimi without a new package-data rule. |
| `metadata.py` | Own reviewed predicates, evidence, omissions and their revision. |
| `compiler.py` | Convert Slice 1A spans and reviewed clauses into a pattern, capture map and replacement. Use the existing codec. |
| `collisions.py` | Resolve owners, compute group fingerprints and shortlist overlap checks. |
| `dotnet.py` | Run a fixed PowerShell script with batched data, timeouts and strict result decoding. |

**Tracked fixtures.** Give each case a stable ID, unit, skill, slot or variant, ordered action and occurrence bindings, original English clauses written for Mimi, reviewed metadata decisions and sample values. Store independently written expected English results separately from the clause templates. Keep this small with fixed English test strings and named value slots filled directly from sample data. Index values by occurrence and placeholder key. Never derive the expected result from generated captures or from the renderer. Shared owners may reference one English spec.

**Local inputs.** New fixtures and tests contain no copied Japanese game text, corpus lines or encoded copies. Read source clauses from the configured read-only DB at run time and the original rules from the four local files for comparison only. Reuse Slice 1A identifiers without duplicating its source anchors. Record DB and file hashes, spec revision and runtime versions. A clean checkout with those matching inputs must reproduce the pilot without a pre-existing inventory or hand-edited private file. Missing inputs cannot yield a pass.

**Private outputs.** Resolve the default directory with `resolve_safe_skill_output_dir` (normally gitignored `data/skill_effects/`). Write `pilot_rules.txt` with one serialized candidate per physical line, `pilot_review.json` with bindings, metadata, group members, omissions and holds, and `pilot_verification.json` with per-case outcomes, comparison results, timing and artifact hashes. Exclude blocked groups from usable rules. These are private audit files. Write the verdict last and accept only files from the same run with matching hashes. An incomplete run never inherits an earlier pass.

## Reference coverage

Use the [four pinned character files at 4f1d8d28](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character) and Slice 1A’s `CONFIRMED_12_REFERENCES` IDs and anchors. Check identity before comparing lines. For example, KururuX line 12 is skill `1419003` in `main_skill_2` despite its S1 label.

| Character and unit | Lines | Particular checks |
| --- | --- | --- |
| KururuX `141901` | 7, 12, 17 | Fixed values, repeated effects, first activation and two potential 1.05s header additions |
| DaringTact `141301` | 7, 12, 17 | Distinct timers, cast header before a section title and the 19-slot skill `1413003` |
| AlmondEye `141101` | 13, 18, 23 | Field radius, fractional durations and target conditions |
| GoldenShip `141001` | 10, 15, 20 | Opposite conditions around 30 seconds. Keep the threshold distinct from effect duration. |

### Akari (Angel) 113701

| Case | Expected evidence |
| --- | --- |
| `1137001` and `1137003` | Check 22 skills across 16 units against one reviewed meaning. These two skills’ cast times differ (0 and 0.59 seconds). Omit the header if the group otherwise agrees. |
| `1137002` | Vary M.ATK and M.CRIT independently. Each local `{0}` changes only its own number. The fixed 24% stays intact. |
| `1137013` | Four identical clauses retain four independent captures in order. |

## Compiler design

### Read one inventory snapshot

Run `build_skill_inventory` on the read-only 20-slot DB (pilot TruthVersion `10071810`, SHA-256 `19d7c6d4…`). It calls `validate_skill_derived_db`. Record the full hash, schema and compiler revision. Reject stale five-slot inputs. Preserve held rows and reasons. Keep empty or excluded forms out of rule generation.

For each ready popup, retain its owner path, variant, ordered occurrences, slot IDs and both eligible lookup templates and hashes. Use Slice 1A’s assembly and whitespace handling once. Preserve the association between visible text and its occurrence through concatenation. Hold an ambiguous association.

### Review the annotations

Build a review sheet for every reference and Akari case. Record the skill, occurrence, action row, source field and raw value, unit, conversion, expected text, evidence and decision. Account for annotations present in the reference and proposed additions. Start with the examples below and document every remaining annotation in the same way.

| Candidate | Evidence needed before use |
| --- | --- |
| Cast header | Read `skill_data.skill_cast_time` in seconds. Omit verified zero. Flag positive values absent from a reference for review, including KururuX. |
| Duration | Check type 10 `action_value_4` on `141300103` and `141300202` against 18s and 12s. Preserve fractions such as 12.5s and bind each timer to its effect. |
| Radius or range | For `1411002`, check type 36 value 7 and type 38 value 5 separately against radius 300 despite zero skill width. Require independent evidence for targeting distance. Exclude sentinels. |

Key effect mappings by action type and the class, detail and target predicates needed for that interpretation. Require a positive case and a counterexample per mapping, including reuse of the slot for another meaning. Distinguish absent columns, NULL, verified zero and unsupported contexts. Check field availability before relying on a nullable inventory value. Omit unproven optional metadata with a reason. Hold any case where omission would lose required source meaning.

### Resolve shared wording before export

**Group by input.** Index initial and eligible retry forms together by normalized full lookup hash. Confirm exact template equality, deduplicate each owner and key, and retain both form labels. Include known competing held inputs in conflict detection. Apply this before any unit filter and upstream of `ownership.py`. Never choose a winner by filename, unit filter or registration order.

**Review meaning once per distinct interpretation.** Compare ordered visible clause boundaries and text, fixed literals, conditions, capture roles and repeat relationships by position across owners. Then check the action type, class, relevant detail fields, target and dependency context against reviewed predicates for that meaning. Existing Slice 1A signatures help find candidates. Neither identical text nor identical action type proves equivalence.

| Evidence across owners | Decision |
| --- | --- |
| Same meaning and binding, different IDs or scaling coefficients affecting only captured magnitudes | Reuse one English review and one physical rule. Record every owner and predicate result. |
| Required meaning agrees, optional cast time, timer, radius or range disagrees or lacks evidence | Omit just that annotation for the entire group. Preserve agreed annotations and log each value and reason. |
| A new action or dependency combination falls outside the reviewed predicates | Review the distinct combination once. If it preserves the meaning, record the evidence and extend coverage to all matching owners. |
| Required meaning, condition, token role or binding conflicts or remains unresolved | Hold the entire indistinguishable lookup. No partial owner subset or duplicate fallback. Continue unrelated groups and leave ordinary exports alone. |

**Akari check.** The private `10071810` inventory has 22 different content hashes in this group. All members have one visible type 1, class 1 clause and one capture. Targeting and coefficients vary. Eight have additional hidden or dependency slots. Check `1143001` and `1143002` together because their visible `action_detail_1` is 1 instead of 2 and they link to hidden actions. Verify that generic single-enemy magic damage and the captured amount still describe every member. Do not infer targeting priority. If confirmed, emit once without the disputed cast header and report 22 covered skills. Otherwise name the unresolved interpretation and hold the key. The pilot needs no separate English draft for each co-owner.

### Invalidate stale decisions

Reuse Slice 1A’s `content_sha256`, which includes cast time, area width and per-occurrence parameters. Derive a versioned review fingerprint over it, eligible forms, actual mapping inputs, mapping revision, decisions including omissions, clause bindings and reviewed text. Hash the sorted owner IDs and their fingerprints with the group decision. Tie verifier evidence to this identity, the serialized line, sample expectations, overlap candidates and verifier revision.

Recompute before reuse. A mismatch invalidates the affected decision and evidence. Recheck the changed interpretation and rerun verification. Numeric metadata alone, an omitted value, a mapping, an owner outside the preview and membership changes must all invalidate stale evidence. Reordering identical input must leave the fingerprint stable.

### Compile and serialize

Use a dedicated popup compiler in `src/mimi/skill/`. Reuse the verified subset of the number grammar and the escaping from [patterns.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/xuat/patterns.py) without changing the single-row path. Escape literal spans with `dotnet_regex_escape`. Preserve fixed numeric spans and allow zero captures for static text. Reject unbound tokens, unrestricted wildcards and numeric-only rules.

Reuse [assembly.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/skill/assembly.py)’s form-specific spans and capture indices keyed by `(occurrence_id, placeholder_key)`. Check span coverage before substitution. For repeats within an occurrence, isolate numeric backreferences from literal digits, for example `(?:\1)0`. Keep the pilot within Python’s 1–99 numbered pattern references. Hold unsupported bindings. Keep Slice 1A’s reference-only constant inference out of emission.

For Akari `1137002`, the first two actions’ local `{0}` tokens yield `${1}` and `${2}`. The third action’s 24% stays literal. Escape literal replacement dollars as `$$`.

Render an optional cast header first, then section headings and `►` effect lines. Use one LF after a cast header or heading and between ordinary effects. Use two LFs between conditional sections or before a new condition after ordinary effects. Accept headings such as “Upon first activation” and per-battle limits. Reject leading blank lines and moved clauses.

Use [codec.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/xuat/codec.py) to encode once with `format_xuat_regex_line` in standard `r:` mode. Read back each single physical line through `parse_xuat_line`. Require exact decoded pattern and replacement equality before handing them to .NET.

### Keep end matching strict in both engines

Use the decoded pattern `\A(?:BODY)(?![\s\S])` for generated rules. The outer group adds no capture. The final assertion fails if any character remains, even LF. Check the same decoded pattern with Python 3.12 and .NET. Do not maintain a second, rewritten pattern for Python.

- [Python 3.12](https://docs.python.org/3.12/library/re.html#regular-expression-syntax) rejects `\z`. [.NET anchors](https://learn.microsoft.com/en-us/dotnet/standard/base-types/anchors-in-regular-expressions) allow a final LF with `\Z` or `$`. The [negative lookahead](https://learn.microsoft.com/en-us/dotnet/standard/base-types/grouping-constructs-in-regular-expressions#zero-width-negative-lookahead-assertions) keeps the strict boundary in the deployed expression. A verifier-only length check cannot prevent XUAT from using a successful partial match.
- [`verify_dotnet_regex`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/xuat/codec.py#L421-L447) runs Python compilation first. Use its Python-only path for syntax. The real match and replacement proof belongs to the batch below. [`simulator.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/xuat/simulator.py#L126-L140) registers decoded keys and tracks duplicates. The [workpack validator](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/workpack/validator.py#L110-L121) compiles glossary avoidance patterns. Neither establishes substitution behavior. Slice 3 must still verify competing rules and registration order.
- Keep the original 12 patterns unchanged, including `^...$`. Record their observed behavior separately. On a generated rule, appending an extra LF, CRLF or nonnumeric suffix outside the permitted grammar must produce **no match** in Python search and .NET `Regex.Match`. A successful short match fails that test.

### Bound overlap detection

Use the restricted Mimi grammar only. Exclude arbitrary third-party rules from this proof. Treat the 12 original rules as comparison cases. Competing deployed files belong to Slice 3.

1. Build one index over distinct initial and retry forms across the inventory. From each form’s literal spans remove every character the numeric grammar can emit (ASCII and fullwidth digits, permitted signs, decimal point and comma variants). Skip every numeric token and backreference. Preserve all other characters and their order. Different remaining strings prove disjointness because any common match would leave the same string. Derive the alphabet from the supported grammar and hold unsupported shapes that could compete.
2. Query this index only for pilot keys. Deduplicate unordered pairs after exact-key resolution. Stop expanding a bucket if it would exceed the run budget and hold the affected keys. For equal remaining strings compare aligned literals and numeric slots. In a clearly delimited slot, different fixed values are disjoint. For fixed `24` versus a capture, try `24`. For two captures use legal values respecting repeat constraints. Where a fixed boundary or adjacent token is ambiguous, keep the pair unresolved.
3. For each shortlisted pair, send up to two concrete probes per direction, including a forced fixed value where relevant. Check both patterns against the probes in the same .NET batch as the normal cases. Non-pilot competitors need only input patterns. A shared successful input proves overlap. Coalesce only if the accepted inputs, bindings and reviewed output are proven equivalent. Hold conflicting or unresolved overlaps. Sample misses alone never prove disjointness.
4. Initial pilot limits are 256 distinct shortlisted pairs per run, 250 ms per match and 60 seconds for the process. Record counts, limits and affected IDs. If a limit is exceeded, hold affected candidates and fail the complete pilot. Never skip excess pairs and report success. No general intersection solver, pairwise process launches or unrestricted Cartesian product is needed.

### Verify offline

- Discover `pwsh` and `powershell` on PATH. Select `pwsh` when available and compatible, otherwise `powershell`. Launch one verifier process per run, never one per rule. Record the selected host and runtime versions. Send cases as data to a fixed script. Use Base64 over UTF-8 JSON in both directions, strict decoding and a round-trip check with synthetic Japanese characters, `►` and `％`. Pass the payload on stdin, return results on stdout and check the exact case IDs. Apply a finite regex timeout and a process deadline. Missing runtime, corruption, timeouts or incomplete results leave affected cases **UNVERIFIED / HOLD**.
- Run `Regex.Match` on each decoded pattern and sample. Require success, index zero, full UTF-16 length, exact capture count and values, then exact `Match.Result` output against a separately reviewed expectation. Test at least two unequal value sets per dynamic case. Change one value at a time for binding checks. Require zero groups beyond group 0 for static cases.
- Exercise verified ASCII, fullwidth and grouped number forms, repeated tokens, groups 1, 9 and 10+, adjacent digits, literal dollars, U+3000, LF and CRLF. Reject malformed separators, inconsistent repeats, changed fixed values, missing clauses, extra suffixes, stray final LF and unrelated neighbors. Test one owner’s initial form against another’s retry and a pair with different hashes whose generated patterns overlap.
- Keep original and generated results in distinct case sets in that one batch. Report differences in accepted inputs, meaning, annotations and layout. A candidate passes with correct DB meaning, reviewed differences, correct captures and exact expected English for that candidate. Original fan wording and aggregate header counts can differ. Keep unexplained differences on hold.
- Report 12 individual reference outcomes, all four Akari IDs, distinct physical rules, shared owners, omissions, stale rejections and holds. Require 12/12 reconstructed and verified, the Akari assertions, a stale DB rejection and a conflicting-meaning hold before progressing. Keep the Python reconstruction, .NET results and live trace separate.

## Plugin evidence and live trace

The [binary verification](../Reports/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md) confirms that the header counts as the first tuple. Consecutive detail labels also share a buffer until a title or the end of the list. A nonblank incoming argument skips the skill fixup prefix. When the hook supplies null, a nested LF-stripped call may precede the outer lookup. Treat initial and retry as candidate forms without assuming their order.

XUAT runs standard regexes against the templated original. A trimmed dictionary hit does not prove a regex hit. Preserve the decoded input and check full consumption, including a trailing-LF near miss.

The [Slice 1A verification](../Reports/2026-12-21_M-SKILL-01_Slice1A_Verification.md) found identical initial and retry forms and reconstructed 12/12 in Python. Neither the four reference units nor Akari covers exactly two visible actions. The additional trace case, unit `102101` skill `1021002`, has two visible actions and a unique initial lookup. Record the actual header, whitespace, active labels, call order and winning lookup with client and plugin versions.

## Coding and Chores handoff

**Future coding pass.** Check the working tree first and preserve every existing local change and untracked file regardless of count. Sync `main` to the pinned `fd42204a1cd050272c248fc359a1a9f073b50d4f` by fast-forward where possible. Branch `feat/m-skill-01-slice1b` at that exact commit. If local state prevents a safe switch, use an isolated worktree at the pin without resetting the current tree. No destructive cleanup or `mktemp`.

Keep the pass to the modules above and one compact parametrized offline file, `tests/test_m_skill_01_slice1b.py`. Use synthetic literals and in-memory inventory records for anchors, capture identity, metadata and stale fingerprints, shared groups, overlap budgets, codec round trips and verifier failure paths. Mock the process boundary in those tests. No external DB, corpus or PowerShell dependency for unit tests.

Run only one `py -3.12 -m py_compile` invocation listing all changed Python files. Record the result, changed files and unrun checks in the A handoff, then stop. A syntax pass alone leaves the pilot unverified. Branch creation and checks belong to that later pass.

**Chores pass.** Run full Ruff and pytest checks, then the Slice 1A `skill verify-refs` baseline, both `skill verify-pilot` commands above and the real PowerShell/.NET checks on the pinned inputs. Verify identical global decisions and fingerprints with and without the unit filter, one verifier launch per run and correct handling of missing hosts, timeouts and malformed responses. Compare protected inputs and workspace state before and after. Record counts, evidence hashes and outstanding holds in A without publishing raw text.

## Verification order

**Owner decision.** Run the isolated compiler pilot first. Live confirmation remains mandatory before broader implementation. This changes the timing in the [PR 17 audit](../Reviews/2026-12-21_M-SKILL-01_Slice1A_PR17_Lead_Audit.md#3-next-gate-mandatory-before-coding-slice-1b) and follows the [later handover](../Handovers/2026-12-21_M-SKILL-01_Slice1A_Merged_And_Slice1B_Next_Handover.md). The trace requirements still apply.

1. **Verify offline.** Limit implementation to the private compiler pilot and its review and verification tools. Exercise all 12 references and the four Akari cases above. Record decoded .NET results, metadata omissions, collision decisions and stale-input checks. Resolve failures before taking the compiled rules into the client.
2. **Trace the pilot in the PC client.** Use `102101` / `1021002` for the two-visible-action check. Confirm the client variant before tracing. Compare the observed tuples, label boundaries, whitespace, nested calls and winning lookup with the offline predictions. Record game and plugin versions and outcomes in `Mimi/Reports/` in A. Keep raw text private.
3. **Decide whether to expand.** If the trace is missing, inconclusive or disagrees with the compiler, hold broader implementation and worker dispatch. Correct the affected assumptions and repeat the relevant checks. If both candidate strings are identical, use the call trace to establish order. Matching text alone cannot establish it.
