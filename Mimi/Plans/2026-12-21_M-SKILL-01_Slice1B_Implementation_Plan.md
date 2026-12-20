# M-SKILL-01 Slice 1B implementation plan

Give Mimi reviewers one whole-popup XUAT rule per compatible lookup, with evidence for each annotation and a reason for every hold. Prove what the serialized rule does in .NET before sending work to translators.

## In scope

- **Compile from Slice 1A.** Use the ordered occurrences and both lookup forms from [Mimi at fd42204a](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/skill). Anchor and escape the full popup. Bind captures by occurrence and placeholder key, reuse only within that occurrence, and preserve fixed numbers and all required clauses.
- **Review metadata.** Check cast time, effect duration and radius or range against the read-only 20-slot MasterDB (TruthVersion `10071810`, SHA-256 `19d7c6d4…`). Record the field, unit, transformation and evidence. Omit unsupported annotations with reasons. Slice 1A already hashes numeric inputs. Extend the fingerprint with the mapping revision and review decisions. Include sorted membership and member fingerprints for shared wording so a change outside a unit preview invalidates the group.
- **Resolve shared wording before export.** Compare all owners even for a single-unit preview. Share one rule when meaning and bindings agree. Drop only disputed annotations, record the omissions and hold incompatible groups without interrupting ordinary exports.
- **Verify the decoded rule.** Round-trip each physical line through Mimi’s codec once. Run UTF-8-safe, time-bounded .NET `Regex.Match` and `Match.Result` checks on two unequal dynamic value sets and near misses. Check full consumption, captures, layout and independently expected English. Missing .NET leaves the rule unverified and held.
- **Prove the pilot.** Compare all 12 rules in [KururuX, DaringTact, AlmondEye and GoldenShip](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character) against database meaning and layout. Keep private results under `data/skill_effects/`. Leave the source corpus, MasterDB, `data/mimi.db`, worker dispatch and deployment unchanged.

## Akari (Angel) 113701

| Case | Expected evidence |
| --- | --- |
| `1137001` and `1137003` | Review all 22 owners. The two cast times differ (0 and 0.59 seconds). Omit the header if the group otherwise agrees. |
| `1137002` | Vary M.ATK and M.CRIT independently. Each local `{0}` changes only its own number. The fixed 24% stays intact. |
| `1137013` | Four identical clauses retain four independent captures in order. |

## Plugin evidence and live trace

The [binary verification](../Reports/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md) confirms that the header counts as the first tuple. Consecutive detail labels also share a buffer until a title or the end of the list. A nonblank incoming argument skips the skill fixup prefix. When the hook supplies null, a nested LF-stripped call may precede the outer lookup. Treat initial and retry as candidate forms without assuming their order.

XUAT runs standard regexes against the templated original. A trimmed dictionary hit does not prove a regex hit. Preserve the decoded input and check full consumption, including a trailing-LF near miss.

The [Slice 1A verification](../Reports/2026-12-21_M-SKILL-01_Slice1A_Verification.md) found identical initial and retry forms and reconstructed 12/12 in Python. Neither the four reference units nor Akari covers exactly two visible actions. **Proposed extra pilot** — unit `102101`, skill `1021002`, has two visible actions and a unique initial lookup. Record the actual header, whitespace, active labels, call order and winning lookup with client and plugin versions.

## Verification order

**Owner decision.** Run the isolated compiler pilot first. Live confirmation remains mandatory before broader implementation. This changes the timing in the [PR 17 audit](../Reviews/2026-12-21_M-SKILL-01_Slice1A_PR17_Lead_Audit.md#3-next-gate-mandatory-before-coding-slice-1b) and follows the [later handover](../Handovers/2026-12-21_M-SKILL-01_Slice1A_Merged_And_Slice1B_Next_Handover.md). The trace requirements still apply.

1. **Verify offline.** Limit implementation to the private compiler pilot and its review and verification tools. Exercise all 12 references and the four Akari cases above. Record decoded .NET results, metadata omissions, collision decisions and stale-input checks. Resolve failures before taking the compiled rules into the client.
2. **Trace the pilot in the PC client.** Include a skill with exactly two visible actions. Compare the observed tuples, label boundaries, whitespace, nested calls and winning lookup with the offline predictions. Record game and plugin versions and outcomes in `Mimi/Reports/` in A. Keep raw text private.
3. **Decide whether to expand.** If the trace is missing, inconclusive or disagrees with the compiler, hold broader implementation and worker dispatch. Correct the affected assumptions and repeat the relevant checks. If both candidate strings are identical, use the call trace to establish order. Matching text alone cannot establish it.

The [master plan, 1B and 1C](./2026-12-20_M-SKILL-01_Implementation_Plan.md) and [peer synthesis](../Reviews/2026-12-20_M-SKILL-01_Peer_Review_Synthesis.md) define the compiler and offline checks. Both the offline pilot and live trace remain unrun.

## Open questions

**How far should the first reviewed metadata table go?** The proposed minimum covers cast time, DaringTact type 10 duration (value 4) and AlmondEye field radius (type 36 value 7 and type 38 value 5). Validate each mapping separately. Keep targeting distance separate from field radius and skill width. A wider pilot would also review the remaining mappings needed to explain every annotation in the 12 references. Record any gaps in either case.
