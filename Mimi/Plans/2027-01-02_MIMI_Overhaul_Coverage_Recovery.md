# Mimi overhaul for automatic recovery and 100% translation coverage

Mimi must account for every required text in the latest complete MasterDB snapshot, from extraction to what players see. When a translation is missing, the operator should see why, what happens next, and what evidence will close the case.

## Scope

- **End-to-end coverage.** Track extraction, translation, export, literal and regex matching, text assembly, and the final result in the game. Keep unverified paths visible.
- **Automatic recovery.** Save valid results and isolate identifiable failures. Resume interrupted work without losing history or repeating attempts that make no progress.
- **Reconcile all 92 original conflict groups.** Trace each group to every required output key, even when a single template splits into several keys.
- **Remove obsolete text.** Remove translations whose last source has disappeared from the latest complete MasterDB. An event ending does not establish that its text has disappeared.
- **Monster regression cases.** Cover the Sagittarius description, physical Skill 2, magic Skill 3, and Mesarthim's Skill 5. Include slots above four and check how the game interprets `disp_order`.
- **English only.** Use English for all project-authored text across Mimi. Preserve Japanese source data and exact lookup keys.

## English-only acceptance criteria

- Review existing and new code, identifiers, comments, documentation, menus, prompts, logs, error messages, reports, and worker instructions. Correct mixed-language text at its source, including the templates that generate operator and worker materials.
- Inspect representative output from normal operation, isolation, recovery, and failure paths. Every instruction, explanation, and suggested action must be in English.
- Keep original game text, matching patterns, and verbatim evidence intact. Verify that language cleanup does not change lookup behavior or break stored data and worker contracts.

## Baseline

The initial inspection of Mimi snapshot `10072000` found 10,803 open cases. These counts describe ledger records. The number of missing player-facing strings still needs to be measured.

| Reason | Open cases | Evidence required |
|---|---:|---|
| `CONFLICT_UNRESOLVABLE` | 10,757 | Account for every member of all 92 original groups, including groups split by skill slot. |
| `ASSIGNMENT_HOLD` | 40 | Identify the next action and verify its outcome for each case. |
| `INVALID_ENEMY_SLOT` | 6 | Verify skill numbering and display order against the game's assembled text. |

The 92 groups comprise 87 literal conflicts, four `template_regex` conflicts in `caravan_buddy`, and one glossary V4 reserved name conflict. Four members of the name group have no translation row. Include them when collecting the group.

Skill `3003036` is `REVIEWED`, yet its standalone key `【スキル５】\n・前から敵１体に魔法ダメージ` was absent from `Enemies.txt`. Three longer descriptions contained the same text. Those occurrences do not establish that a separate Skill 5 lookup will succeed.

The default export path in `src/mimi/xuat/ownership.py` skips direct export of 11,186 active `skill_action_regex` rows. The client can request several effects as a single string, as documented in `docs/ledger/PLUGINS_AND_SKILL_HOOKS.md`. Check assembled messages before counting gaps or enabling raw rules.

## Proposed recovery flow

For Mesarthim, expand the shared Japanese template into the concrete keys for Basilisk's Skill 3 and Mesarthim's Skill 5 before comparing translations. Validate the slot against the source schema and the client's numbering rules. Keep display order separate. If the resulting keys differ, the two English descriptions can coexist.

1. **Inventory the work.** Save group membership for the 92 original conflicts before repair. Include active sources with no translation. Track new conflicts separately and link any split or retired keys to the original group.
2. **Resolve each failure at its cause.** Compare candidates for the same effective key and scope. Merge identical formatted results. Validate template captures and replacements for the four regex groups. Check the reserved name against glossary V4. For holds, restore the missing assignment or report the dependency. For invalid slots, repair the mapping before retrying.
3. **Verify the result.** Export valid changes, read back the actual files, and verify every affected key. A valid individual translation in `src/mimi/ops/retry_isolated.py` cannot by itself prove that an export conflict was resolved. Keep the runtime result separate from the export result.
4. **Resume safely.** Reuse the existing isolation ledger. On restart, reconcile interrupted work against the current snapshot and output before issuing another assignment. Stop repeating an unchanged failure. Show the affected keys, cause, next action, and owner for every outstanding case, including reserved work and cases awaiting review.

Check the result by repeating the same sync, interrupting recovery between export and verification, and changing one source after a repair. The same snapshot should produce no duplicate assignments or edits. Changed sources must invalidate affected evidence. A completed worker batch alone cannot establish full coverage.

### Proposed rules for choosing a translation

Apply the existing protections in `src/mimi/xuat/ownership.py` (lines 1050–1064) to every member before choosing a result. The current literal check can report a generic conflict first (lines 1106–1117). Check the underlying rows even if the recorded reason says only `literal`.

| After expanding the key | Proposed action |
|---|---|
| The keys differ, or all candidates produce the same valid output | Keep separate keys or emit the shared output once. Preserve each source link. |
| The same key has competing translations and none is protected | Send one assignment with the Japanese source, all candidates, and all affected contexts to the existing translation worker. Validate its choice against every use before applying it. |
| A proposed change would override protected wording, or the meanings cannot be reconciled | Preserve the existing text and present one review decision for the group. Keep unrelated work moving. |

For Sagittarius, check both English versions of the same Japanese description for protection before assigning the group. Record the winning text, reason, and affected entries so the decision can be reversed. Never choose by row order or majority count alone.

## Proposed cleanup during synchronization

Reuse the `REMOVED` marker in `src/mimi/extract/extractor.py` (lines 621–636). The inspected Mimi database contained 201,985 active entries and zero entries marked `REMOVED`. Older output files may still contain obsolete keys. Compare Mimi's previous output against the current source inventory.

| Source change | Proposed response |
|---|---|
| The final source for a key disappears from a complete snapshot | Remove the key from active output and recovery queues. Record its retirement separately from successful translations. |
| Mesarthim disappears but Basilisk still uses the same template | Remove the Skill 5 form only if it has no remaining users. Keep Skill 3 and the shared template. |
| A table fails to load, an optional column is missing, or ownership is unclear | Defer affected deletions and report the reason. Preserve shared rules and files outside Mimi's control. |
| A source returns in a later update | Revalidate the source and translation before restoring the key. |

Retain internal history for recovery. Read the output back after synchronization. Repeating the operation on the same snapshot should produce no additional deletions.

## Coverage checks

Build the required inventory from source data independently of the exporter. Map each source to the forms the game requests. Report verified, failed, and unverified counts for each stage against the same game version, plugin build, and translation package.

| Stage | Mesarthim Skill 5 example |
|---|---|
| Extraction | Unit `300303` references skill `3003036` and the expected Japanese template. |
| Translation | The English text preserves the slot, target, and damage type. |
| Effective export | Check the loaded package, ZIP contents, load order, winning rule, and replacement text for the standalone key. |
| In-game result | Compare the requested key, selected translation, and final Monster Details label. Identify machine translation fallback separately. |

The current simulator skips ZIP files and can count a regex match without checking its replacement (`src/mimi/xuat/simulator.py`, lines 55–67 and 166–182). A successful simulation alone cannot establish runtime coverage.

**Every synchronization.** Automatically check every required active key against the exported package offline. Count each required key once per lookup scope and retain links to every source. Include missing, blocked, and unverified keys in the denominator. A key passes only when the winning rule produces the expected translation. Reuse the .NET replacement checks in `src/mimi/skill/dotnet.py` where applicable.

**In the game.** Test reported defects and cases where the result is ambiguous or a display change puts it at risk. Start with the four reported monster cases. Use existing logs first. If the client still displays the wrong text, reopen the affected case even when its offline check passed. Keep unobserved outcomes and uncertain attribution marked as unverified.

Report export coverage separately from direct observations. If every required key passes the export check and four cases were observed in the game, report “100% export coverage, four cases observed in game.” A sample cannot establish 100% runtime coverage.

## Open questions

1. May a translation worker resolve competing unprotected translations automatically after validation, with protected wording and unresolved meanings reserved for human review?
2. What should happen when automatic recovery stops making progress?
