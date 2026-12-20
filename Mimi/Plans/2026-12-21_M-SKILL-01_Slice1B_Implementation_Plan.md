# M-SKILL-01 Slice 1B implementation plan

Give Mimi reviewers one whole-popup XUAT rule per compatible lookup, with evidence for each annotation and a reason for every hold. Prove what the serialized rule does in .NET before sending work to translators.

**Pilot boundary.** Review all 12 confirmed reference rules and Akari (Angel) `113701`. Prove the compiler offline before the live trace. Broader implementation and worker dispatch wait for live confirmation. The checks below are planned. No .NET or live-game result is claimed here.

## In scope

- Compile complete skill popups from [Slice 1A at fd42204a](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/skill). Include the offline verification work from [master plan 1C](./2026-12-20_M-SKILL-01_Implementation_Plan.md) and the [peer review gates](../Reviews/2026-12-20_M-SKILL-01_Peer_Review_Synthesis.md) in this pilot.
- Review every cast time, duration and radius or range annotation in the pilot. Expand to other action types incrementally. The collision check still covers the whole inventory.
- Keep raw text, fixtures, generated lines and detailed evidence under the private `data/skill_effects/` boundary. Leave the source corpus, MasterDB, `data/mimi.db`, ordinary extraction guard, worker jobs, export tree and deployment unchanged.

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
| `1137001` and `1137003` | Review all 22 owners. These two skills’ cast times differ (0 and 0.59 seconds). Omit the header if the group otherwise agrees. |
| `1137002` | Vary M.ATK and M.CRIT independently. Each local `{0}` changes only its own number. The fixed 24% stays intact. |
| `1137013` | Four identical clauses retain four independent captures in order. |

## Proposed compiler design

### Read one inventory snapshot

Use `validate_skill_derived_db` and `build_skill_inventory` against the read-only 20-slot DB (pilot TruthVersion `10071810`, SHA-256 `19d7c6d4…`). Record the full hash, schema and compiler revision. Reject stale five-slot inputs. Preserve held rows and reasons. Keep empty or excluded forms out of rule generation.

For each ready popup retain its owner path, variant, ordered occurrences, slot IDs and both eligible lookup templates and hashes. Use Slice 1A’s assembly and whitespace handling once. Preserve the association between visible text and its occurrence through concatenation. Hold an ambiguous association. Supply reviewed English clauses and expected results independently of the generated regex.

### Review the annotations

Build a review sheet for every reference and Akari case. Record the skill, occurrence, action row, source field and raw value, unit, conversion, expected text, evidence and decision. Account for annotations present in the reference and proposed additions. Start with the examples below and document every remaining annotation in the same way.

| Candidate | Evidence needed before use |
| --- | --- |
| Cast header | Read `skill_data.skill_cast_time` in seconds. Omit verified zero. Flag positive values absent from a reference for review, including KururuX. |
| Duration | Check type 10 `action_value_4` on `141300103` and `141300202` against 18s and 12s. Preserve fractions such as 12.5s and bind each timer to its effect. |
| Radius or range | For `1411002`, check type 36 value 7 and type 38 value 5 separately against radius 300 despite zero skill width. Require independent evidence for targeting distance. Exclude sentinels. |

Key effect mappings by action type and the class, detail and target predicates needed for that interpretation. Require a positive case and a counterexample per mapping, including reuse of the slot for another meaning. Distinguish absent columns, NULL, verified zero and unsupported contexts. Check field availability before relying on a nullable inventory value. Omit unproven optional metadata with a reason. Hold any case where omission would lose required source meaning.

### Resolve shared wording and invalidate stale reviews

1. Index eligible initial and retry forms together by full normalized lookup hash. Confirm the actual templates match. Deduplicate the same owner and key while retaining both form labels. Check across forms and owners before applying any unit filter or passing candidates to `ownership.py`.
2. Compare clause meaning, conditions, fixed values and capture positions, including repeated-token relationships. Compare positions across owners independently of their local IDs. Share compatible wording once. Keep each agreed annotation and omit only disputed or unsupported ones. List every affected owner, value and reason. Missing evidence for an owner’s meaning, incompatible meaning, incompatible binding or unresolved pattern overlap holds the affected group. Preserve ordinary export behavior.
3. Reuse Slice 1A’s `content_sha256`, which includes cast time, area width and per-occurrence parameters. Derive a versioned review fingerprint over it, eligible forms, actual mapping inputs, mapping revision, decisions including omissions, clause bindings and reviewed text. Hash the sorted owner IDs and their fingerprints with the group decision. Tie verifier evidence to this identity, the serialized line and verifier revision.
4. Recompute before reuse. A mismatch holds the affected result for fresh review and verification. Demonstrate changes to numeric metadata alone, an omitted value, a mapping, an owner outside the preview and group membership. Reordering identical input must leave the result stable.

### Compile and serialize

Use a dedicated popup compiler in `src/mimi/skill/`. Reuse the verified subset of the number grammar and the escaping from [patterns.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/xuat/patterns.py) without changing the single-row path. Escape literal spans with `dotnet_regex_escape`. Prefer strict .NET `\A` and `\z` anchors to reject a stray final LF. Preserve fixed numeric spans and allow zero captures for static text. Reject unbound tokens, unrestricted wildcards and numeric-only rules.

Allocate captures in source order by `(occurrence_id, local token index)`. Use an unambiguous backreference only within that occurrence. For Akari `1137002`, the first two actions’ local `{0}` tokens yield `${1}` and `${2}`. The third action’s 24% stays literal. Escape literal replacement dollars as `$$`.

Render an optional cast header first, then section headings and `►` effect lines. Use one LF after a cast header or heading and between ordinary effects. Use two LFs between conditional sections or before a new condition after ordinary effects. Accept headings such as “Upon first activation” and per-battle limits. Reject leading blank lines and moved clauses.

Use [codec.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/xuat/codec.py) to encode once with `format_xuat_regex_line` in standard `r:` mode. Read back each single physical line through `parse_xuat_line`. Require exact decoded pattern and replacement equality before handing them to .NET.

Before accepting a candidate, compare its pattern against the other inventory forms. Distinct template hashes can hide overlaps, for example when one skill has a fixed 24 and another accepts any number there. Use the literal spans and permitted number formats to rule out disjoint cases. Cross-match possible collisions in .NET with concrete examples. If disjointness or compatible binding cannot be established, record the competing owners and hold the candidate. Sample misses alone cannot prove disjointness.

### Verify offline

- Probe `pwsh` and `powershell`. Use a compatible .NET runtime and record host and runtime versions. Send cases as data to a fixed script. Use Base64 over UTF-8 JSON in both directions, strict decoding and a Japanese, `►`, `％` round-trip check. Apply a finite regex timeout and a process deadline. Missing runtime, corruption, timeouts or incomplete results leave affected cases **UNVERIFIED / HOLD**.
- Run `Regex.Match` on each decoded pattern and sample. Require success, index zero, full UTF-16 length, exact capture count and values, then exact `Match.Result` output against a separately reviewed expectation. Test at least two unequal value sets per dynamic case. Change one value at a time for binding checks. Require zero groups beyond group 0 for static cases.
- Exercise verified ASCII, fullwidth and grouped number forms, repeated tokens, groups 1, 9 and 10+, adjacent digits, literal dollars, U+3000, LF and CRLF. Reject malformed separators, inconsistent repeats, changed fixed values, missing clauses, extra suffixes, stray final LF and unrelated neighbors. Test one owner’s initial form against another’s retry and a pair with different hashes whose generated patterns overlap.
- Run the original reference lines and generated lines separately. Report differences in accepted inputs, meaning, annotations and layout. A candidate passes with correct DB meaning, reviewed differences, correct captures and exact expected English for that candidate. Original fan wording and aggregate header counts can differ. Keep unexplained differences on hold.
- Report 12 individual reference outcomes, all four Akari IDs, distinct physical rules, shared owners, omissions, stale rejections and holds. Require 12/12 reconstructed and verified, the Akari assertions, a stale DB rejection and a conflicting-meaning hold before progressing. Keep the Python reconstruction, .NET results and live trace separate.

## Plugin evidence and live trace

The [binary verification](../Reports/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md) confirms that the header counts as the first tuple. Consecutive detail labels also share a buffer until a title or the end of the list. A nonblank incoming argument skips the skill fixup prefix. When the hook supplies null, a nested LF-stripped call may precede the outer lookup. Treat initial and retry as candidate forms without assuming their order.

XUAT runs standard regexes against the templated original. A trimmed dictionary hit does not prove a regex hit. Preserve the decoded input and check full consumption, including a trailing-LF near miss.

The [Slice 1A verification](../Reports/2026-12-21_M-SKILL-01_Slice1A_Verification.md) found identical initial and retry forms and reconstructed 12/12 in Python. Neither the four reference units nor Akari covers exactly two visible actions. The proposed extra case, unit `102101` skill `1021002`, has two visible actions and a unique initial lookup. Record the actual header, whitespace, active labels, call order and winning lookup with client and plugin versions.

## Verification order

**Owner decision.** Run the isolated compiler pilot first. Live confirmation remains mandatory before broader implementation. This changes the timing in the [PR 17 audit](../Reviews/2026-12-21_M-SKILL-01_Slice1A_PR17_Lead_Audit.md#3-next-gate-mandatory-before-coding-slice-1b) and follows the [later handover](../Handovers/2026-12-21_M-SKILL-01_Slice1A_Merged_And_Slice1B_Next_Handover.md). The trace requirements still apply.

1. **Verify offline.** Limit implementation to the private compiler pilot and its review and verification tools. Exercise all 12 references and the four Akari cases above. Record decoded .NET results, metadata omissions, collision decisions and stale-input checks. Resolve failures before taking the compiled rules into the client.
2. **Trace the pilot in the PC client.** Include a skill with exactly two visible actions. Compare the observed tuples, label boundaries, whitespace, nested calls and winning lookup with the offline predictions. Record game and plugin versions and outcomes in `Mimi/Reports/` in A. Keep raw text private.
3. **Decide whether to expand.** If the trace is missing, inconclusive or disagrees with the compiler, hold broader implementation and worker dispatch. Correct the affected assumptions and repeat the relevant checks. If both candidate strings are identical, use the call trace to establish order. Matching text alone cannot establish it.
