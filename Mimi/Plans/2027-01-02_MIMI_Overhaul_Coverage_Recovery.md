# Mimi overhaul for automatic recovery and 100% translation coverage

Mimi must account for every required text in the latest complete MasterDB snapshot, from extraction to what players see. When a translation is missing, the operator should see why, what happens next, and what evidence will close the case.

## Scope

- **End-to-end coverage.** Track extraction, translation, export, literal and regex matching, text assembly, and the final result in the game. Keep unverified paths visible.
- **Automatic recovery.** Save valid results and isolate identifiable failures. Resume interrupted work without losing history or repeating attempts that make no progress.
- **Reconcile all 92 original conflict groups.** Trace each group to every required output key, even when a single template splits into several keys.
- **Remove obsolete text.** Remove translations whose last source has disappeared from the latest complete MasterDB. An event ending does not establish that its text has disappeared.
- **Monster regression cases.** Cover the Sagittarius description, physical Skill 2, magic Skill 3, and Mesarthim's Skill 5. Include slots above four and check how the game interprets `disp_order`.
- **Consistent project language.** Use English throughout this plan. Audit Mimi's menus, prompts, errors, recovery instructions, generated reports, and maintained documentation for mixed language. Preserve Japanese source data, exact lookup keys, identifiers, and quoted test inputs. The proposed standard for the application and maintained documents is English.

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

## Proposed cleanup during synchronization

Reuse the `REMOVED` marker in `src/mimi/extract/extractor.py` (lines 621–636). The inspected Mimi database contained 201,985 active entries and zero entries marked `REMOVED`. Older output files may still contain obsolete keys. Compare Mimi's previous output against the current source inventory.

| Source change | Proposed response |
|---|---|
| The final source for a key disappears from a complete snapshot | Remove the key from active output and recovery queues. Record its retirement separately from successful translations. |
| Mesarthim disappears but Basilisk still uses the same template | Remove the Skill 5 form only if it has no remaining users. Keep Skill 3 and the shared template. |
| A table fails to load, an optional column is missing, or ownership is unclear | Defer affected deletions and report the reason. Preserve shared rules and files outside Mimi's control. |
| A source returns in a later update | Revalidate the source and translation before restoring the key. |

Retain internal history for recovery. Read the output back after synchronization. Repeating the operation on the same snapshot should produce no additional deletions.

## Proposed coverage checks

Build the required inventory from source data independently of the exporter. Map each source to the forms the game requests. Report verified, failed, and unverified counts for each stage against the same game version, plugin build, and translation package.

| Stage | Mesarthim Skill 5 example |
|---|---|
| Extraction | Unit `300303` references skill `3003036` and the expected Japanese template. |
| Translation | The English text preserves the slot, target, and damage type. |
| Effective export | Check the loaded package, ZIP contents, load order, winning rule, and replacement text for the standalone key. |
| In-game result | Compare the requested key, selected translation, and final Monster Details label. Identify machine translation fallback separately. |

The current simulator skips ZIP files and can count a regex match without checking its replacement (`src/mimi/xuat/simulator.py`, lines 55–67 and 166–182). A successful simulation alone cannot establish runtime coverage.

**Proposed minimum.** Check all active keys against the exported package without launching the game on every sync. Reuse the .NET replacement checks in `src/mimi/skill/dotnet.py` where applicable. Verify reported defects, changed display paths, and ambiguous results in the game using existing logs first. Leave uncertain attribution unverified.

Report export coverage separately from direct observations. If every required key passes the export check and four cases were observed in the game, report “100% export coverage, four cases observed in game.” A sample cannot establish 100% runtime coverage.

## Open questions

1. Should all maintained Mimi documentation and application text use English?
2. Should routine checks cover every active key offline, with targeted in-game verification and explicit reporting of unobserved cases?
3. When may Mimi choose between conflicting meanings or protected human translations automatically?
4. What should happen when automatic recovery stops making progress?
