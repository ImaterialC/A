# Mimi overhaul for automatic recovery and 100% translation coverage

Mimi turns the latest complete MasterDB into a verified English translation package. It should reuse valid work, resolve predictable cases in code, and send only the remaining language work through the selected translation method. The operator should be able to run the usual sync, translate, and apply workflow without repairing individual rows or choosing between duplicate translations.

## Implementation order

Keep the current launcher and translation methods. Run recovery inside the existing workflow. The paths below are relative to `src/mimi/`. This document describes planned work. The baseline is the only measured result.

| Step | Work | Exit check |
|---|---|---|
| 1. Establish the baseline | In `extract/extractor.py` and `ops/auto_flow.py`, capture the active source inventory, existing output ownership, and original case membership before changing data. Record the snapshot and package versions. | Every source has a destination, a documented exclusion, or a visible failure. Preserve a reversible baseline for all 10,803 cases. |
| 2. Fix key generation | In `xuat/ownership.py` and `xuat/exporter.py`, map each source to its actual display keys before checking conflicts. Validate main and special slots separately against the schema and client behavior. | Verify main slots 1, 4, 5, and 10, special slots 1 and 3, and an invalid mapping. No raw slot placeholder passes as a concrete key. |
| 3. Prevent duplicate work | Group compatible uses before `workpack/splitter.py` divides jobs. Reuse valid translations in `workpack/materialize.py`. Check every linked use in `workpack/importer.py`. | Splitting across workers or changing the arrival order produces the same output and no duplicate assignments. |
| 4. Recover the backlog | Extend `ops/isolation.py`, `ops/retry_isolated.py`, and `ops/auto_flow.py` with the recovery rules below. Process the original 92 groups, 40 holds, and six slot errors through the same path as new failures. | Each original member is linked to a verified result, a confirmed retirement, or a specific outstanding failure. Outstanding failures keep the repair incomplete. |
| 5. Verify and apply | Stage managed changes and deletions. Extend `xuat/simulator.py` to check actual replacements and package precedence. Verify the installed files after apply. | An incorrect winning rule, stale ZIP entry, missing standalone key, or unexpected deletion fails verification. Restore the affected output using the existing undo mechanism. |
| 6. Validate the rollout | Run the acceptance checks below on a working copy, then repeat against the installed package. Apply the English-only rules throughout steps 1–5 and audit existing materials here. | Publish one report with coverage, recovery counts, removals, runtime evidence, and the undo reference. |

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

### Why translations disappear

A read-only check joined open conflict cases to the active entries sharing their keys and then to `translations`. All 10,757 entries were accounted for. Of these, 9,675 came from `worker_agent`, 1,078 from `worker_github`, and four had no translation. All 10,753 existing translations were `REVIEWED`. None had origin `human` or status `APPROVED`. Reconciliation of these groups requires no human translation step.

Each of the 87 literal and four regex groups contains one decoded Japanese source and multiple English outputs. In 46 literal groups the alternatives came from the same worker channel. Differences can arise even within a single translation method.

- **Magic damage.** Separate GitHub jobs translated the same Japanese template as “Deals magic damage to the frontmost enemy” and “Deals magic damage to 1 enemy in front.” The template still contained `{0}` in both jobs.
- **Physical damage.** The nine rows differ only in the final period of the English sentence.
- **Sagittarius.** Enemy `410111001` and unit `301804` share a description. The two jobs used different wording, including “Celestial Temple” and “Temple of the Starry Vault.”
- **Reserved name.** For `ラビリスタ（ニューイヤー）`, five rows already agree on “Labyrista (New Year's)” and four lack a translation. Check the reserved glossary value before filling the gap. There is no choice between competing worker translations here.

The literal check compares English candidates before skill slot expansion. When they differ, isolation omits the conflicting entries from export (`src/mimi/xuat/ownership.py`, lines 1106–1117 and 1421–1424). A separate limit in `src/mimi/xuat/exporter.py` (lines 65–85) accepts only slots 1 through 4. Fixing the wording alone still leaves slot 5 unsupported.

Skill `3003036` is `REVIEWED`, yet its standalone key `【スキル５】\n・前から敵１体に魔法ダメージ` was absent from `Enemies.txt`. Three longer descriptions contained the same text. Those occurrences do not establish that a separate Skill 5 lookup will succeed.

The default export path in `src/mimi/xuat/ownership.py` skips direct export of 11,186 active `skill_action_regex` rows. The client can request several effects as a single string, as documented in `docs/ledger/PLUGINS_AND_SKILL_HOOKS.md`. Check assembled messages before counting gaps or enabling raw rules.

## Automatic recovery

For Mesarthim, expand the shared Japanese template into the concrete keys for Basilisk's Skill 3 and Mesarthim's Skill 5 before comparing translations. Validate the slot against the source schema and the client's numbering rules. Keep display order separate. If the resulting keys differ, the two English descriptions can coexist.

1. **Inventory the work.** Save group membership for the 92 original conflicts before repair. Include active sources with no translation. Track new conflicts separately and link any split or retired keys to the original group.
2. **Resolve each failure at its cause.** Compare candidates for the same effective key and scope. Merge identical formatted results. Validate template captures and replacements for the four regex groups. Check the reserved name against glossary V4. For holds, restore the missing assignment or report the dependency. For invalid slots, repair the mapping before retrying.
3. **Verify the result.** Export valid changes, read back the actual files, and verify every affected key. A valid individual translation in `src/mimi/ops/retry_isolated.py` cannot by itself prove that an export conflict was resolved. Keep the runtime result separate from the export result.
4. **Resume safely.** Reuse the existing isolation ledger. On restart, reconcile interrupted work against the current snapshot and output before issuing another assignment. Stop repeating an unchanged failure. Show the affected keys, cause, next action, and retry trigger for every outstanding case, including reserved work.

Check the result by repeating the same sync, interrupting recovery between export and verification, and changing one source after a repair. The same snapshot should produce no duplicate assignments or edits. Changed sources must invalidate affected evidence. A completed worker batch alone cannot establish full coverage.

### Recovery during normal operation

Apply verified changes and isolate identifiable failures. If 29 of 30 independent entries pass, save the 29 and recover the remaining entry. If a malformed response makes entry identity unreliable, reject the affected submission without partial writes and rebuild it from the original assignment. Keep unrelated submissions moving.

| Trigger | Required behavior |
|---|---|
| `auto_sync` | Compare current sources and dependencies with the last attempt. Recheck unresolved cases, including legacy `REVIEW` rows. Recover an abandoned `RESERVED` case only after checking its job and receipts. Resume existing work before issuing replacements. |
| `auto_start` | Run deterministic repairs first. Reserve one job for each remaining group that needs language work. Include the previous failure and relevant contexts. Use the selected translation method. |
| `auto_collect_apply` | Validate the response against the current group. Stage valid output, apply it, and read it back. Resolve a conflict only when all required keys pass or their sources have been confirmed removed. Keep retirement distinct from successful translation. |
| Interrupted run | Reconcile the job receipt, ledger, and actual files. If a write already succeeded, finish verification without repeating the job. Restore the last consistent version if a partial write cannot be verified. |
| Repeated failure | Allow one targeted correction for a defective response. If it fails again with unchanged inputs, keep the case open with the exact reason and retry trigger. Resume automatically when the source, glossary, mapping, validator, translation, or relevant dependency changes. Retry transient I/O failures on the next run without resending valid translation work. |

Every active failure must appear in the normal run summary with its affected key, last attempt, cause, next action, and trigger. A blocked case must remain in coverage counts. A new sync must detect missing output even if a previous run marked its case resolved. No separate repair command is required.

### Prevent duplicate work and repair existing groups

Before splitting work into jobs, collect all uses of each shared source. Determine the concrete keys, lookup scope, placeholder requirements, and glossary constraints. Reuse one translation for compatible uses and keep the links to each source. Separate distinct runtime keys where context requires different text. Recheck group membership at collection so late results cannot overwrite a newer decision.

| Condition | Automatic action |
|---|---|
| Different skill slots produce distinct keys | Expand every valid slot and verify each output independently. |
| Only approved formatting differences remain | Apply the formatter once. For the physical damage example, limit punctuation handling to the relevant skill format. Preserve numbers, targets, placeholders, and effect text. |
| A single valid Glossary V4 value applies | Use it for all compatible members, including missing translations. Check the resulting names against the source and glossary. |
| Several valid wordings still compete for one key | Send one assignment through the existing translation method with the source, candidates, and relevant contexts. Validate the result across every use. For Sagittarius, resolve the temple name once for both records. |
| A rule, identity, or validation failure prevents a safe result | Retain the last valid output where still applicable. Keep the failed key visible and continue independent work. Do not count it as verified. |

Record the selected text, reason, and affected entries for undo. Preserve existing safeguards for unrelated data. Do not add a manual approval queue or a new translation method. Verify the same result when job order changes, when a duplicate response arrives, and when the same source appears in a later update.

## Cleanup during synchronization

Reuse the `REMOVED` marker in `src/mimi/extract/extractor.py` (lines 621–636). The inspected Mimi database contained 201,985 active entries and zero entries marked `REMOVED`. Older output files may still contain obsolete keys. Compare Mimi's previous output against the current source inventory.

| Source change | Response |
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

## Acceptance checks

1. **Reconcile the baseline.** For snapshot `10072000`, reconcile 87 literal groups, four regex groups, and one reserved name group. For each original group, list all resulting keys and verify every surviving member. Require zero unresolved members, holds, or invalid slots before declaring the backlog cleared. Report later additions separately.
2. **Prove coverage.** Report verified keys divided by all required active keys. Require a complete source inventory, zero unmapped required sources, zero missing or incorrect results, and zero unverified required export keys for 100% export coverage. An empty or incomplete inventory cannot pass. Report known runtime defects separately and require all targeted in-game checks to pass before closing the overhaul.
3. **Prove recovery.** Exercise a mixed batch, an unidentifiable submission, an abandoned reservation, an interrupted apply, and a duplicate response. Change one dependency after a repeated failure and confirm only affected work resumes. Require zero lost valid results and zero cases without a next action.
4. **Prove cleanup and rollback.** Remove one of two shared sources, remove the last source, restore it, and simulate an incomplete snapshot. Confirm only obsolete managed keys disappear. Restore the prior package and matching ledger state from the undo record and verify the original files.
5. **Prove convergence.** Repeat the same successful run with unchanged inputs. Require zero new jobs, duplicate cases, output edits, and deletions. Verify the four reported monster cases in game and check that generated instructions, summaries, and errors are in English.
