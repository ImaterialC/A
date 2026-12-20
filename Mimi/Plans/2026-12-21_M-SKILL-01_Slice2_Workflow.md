# M-SKILL-01 Slice 2 — Skill Effect workpacks and staging

Each dispatch produces its own private set of Skill Effect files for audit. Mimi automatically compiles valid translations, so the owner can review the staged XUAT rules without approving each popup first.

## In scope

- Dispatch complete popups as ZIP bundles for high-reasoning Web AI or as jobs under the isolated Agent worker directory. Keep ordinary dialogue jobs unchanged.
- Include the Japanese skill description, cast time, ordered actions, parameters, durations, radii, ranges and targets from the extracted MasterDB. Keep each value tied to its source action.
- Import English and validate clause coverage, value tokens, conditions and tags without dialogue line or length limits. Mimi controls capture references and rule syntax.
- Compile standard `r:"^...$"=` rules into separate unit files and one `Shared.txt`. For identical inputs with the same meaning, keep common wording and flag omitted conflicting metadata. Hold incompatible meanings or bindings.
- Keep deployment, optional merge and undo for later. Use real workpacks without another synthetic pilot or manual live-trace prerequisite.

## One dispatch, one audit folder

Select units, choose ZIP or Agent delivery, preview the workload and dispatch. Collect returns as they arrive. Mimi stages valid rules immediately and reports any gaps. Retry only failed or missing items within that run.

| Action | Result |
| --- | --- |
| Split a dispatch across multiple workers | All deliveries share one assignment list and one staging tree. Each compatible shared effect is translated once. |
| Resume or correct a dispatch | Keep the same run ID and earlier valid answers. Refresh only that run’s draft. |
| Start a new dispatch, even for the same units | Create a fresh run ID, assignments, results and staging tree. Never reuse answers, skip work because another run finished it, or overwrite another run’s files. |

**Example.** Almond Eye and Daring Tact share an initial lookup for their base and evolved physical attack EX skills in the 10071810 inventory. In one dispatch, compatible answers yield one rule in `Shared.txt`. In separate dispatches, each run requests its own translation and stages its own copy. The wording may differ. Keep these audit folders separate until a later merge reconciles overlapping rules.

## Review after staging

**Stage valid rules automatically on import.** Check the returned English against the assigned source, then check the compiled rule. Keep invalid rules out of the files. Staging never grants approval or changes active translations.

**Keep the audit separate from ordinary export.** The [ordinary exporter](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/xuat/exporter.py#L633-L654) clears its managed staging tree. Use a private skill run directory with `0_MasterDB/SkillEffects/<name>Skill_<unit_id>.txt` and `Shared.txt`. Beside the tree, list source owners, file and line, omitted annotations, holds and missing results. Show incomplete coverage even when every written rule is valid.

**Example.** [AlmondEye’s existing rule](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character/AlmondEye.txt#L18) prints a fixed 100 TP. The [extracted example for skill 1411002](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/pilot_specs.py#L244-L258) has a fifth capture for TP. Preserve that capture. The reviewer should see the cast header, field radius, duration and both conditional sections together, with encoded line breaks in one physical XUAT rule.

## Dispatch and ownership

**Select work.** Choose unit IDs or all eligible units. Make one workpack per unit that has an assigned translation. Keep each popup intact. Group packs after resolving shared effects.

| Delivery | Adjustable default | Example with 20 unit packs |
| --- | --- | --- |
| High-reasoning Web AI | Up to five unit packs per ZIP | Four ZIPs |
| Local Agent | All selected packs in one isolated job | One job folder |

**Preview the assignment.** Show unit counts, distinct translation items, shared references and packet sizes. Let the operator override units per worker for this dispatch. Reuse the [existing override](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/wizard.py#L45-L53) and keep skill defaults separate from dialogue presets. Five units is a starting point. Actual model capacity depends on the supplied context. If an archive limit requires a smaller delivery, show the split before dispatch. Never truncate context to make a pack fit.

**Keep jobs isolated.** Reuse [Agent directory isolation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/manifest.py#L61-L88) and [ZIP packaging](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/zip_bundle.py#L26-L60). Keep skill assignments separate from the ordinary workspace pointer. Use `<agent_jobs_dir>/<run_id>/wNN/` when configured, otherwise the run’s private `jobs/wNN/`. Supply only the assignment, instructions, helper and packs needed by that worker. Let the [Agent](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/agent_job.py#L22-L65) read and checkpoint one pack at a time. Keep the database, source paths, private manifest and staged outputs outside the worker folder.

**Workload.** The local Slice 1 inventory for MasterDB 10071810 has 2,452 ready popups and 1,345 distinct initial lookup strings. Of 171 repeated strings, 83 repeat within one unit and 88 span units. One spans 170 units. Of 378 playable units, 358 have ready popups, ranging from 2 to 13 each before deduplication. These counts describe the input, before checking meaning and captures.

**Include shared effects automatically.** Check ownership across the full inventory before filtering. Assign each compatible effect once per run to the first selected owner in a stable unit order, before dividing packs among workers. Other owners reference that assignment. A unit with only references needs no empty job. Retain all owners locally. Include full selected context, compact repeated data and identify disputed fields.

**Route by ownership.** Repeats within one unit stay in that unit’s file. If two units share an effect, the first worker translates it and Mimi writes one rule to `Shared.txt`, even when the operator selects only one of the units. A missing or invalid shared answer leaves a visible gap for every affected unit.

## Worker context

**Source binding.** [Inventory](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/inventory.py#L758-L798) reads the Japanese skill description but leaves it out of the popup and its hash. Include it in the workpack and its source fingerprint. Preserve context-only actions and dependencies. The [metadata reviewer](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/metadata.py#L21-L31) currently requires known pilot IDs. Generalize verified mappings by action type and field. Keep unsupported raw values as context without presenting guesses as confirmed durations, radii or ranges.

**Translation contract.** Keep the master plan’s ordered groups. Send the complete popup with clause IDs, condition boundaries, allowed tokens and tags, relevant glossary entries and style guidance. Bind the assignment to its source context, glossary and format version. The worker writes English fragments and can join adjacent effects within a condition. Require every visible clause exactly once with its own tokens. Keep unknown condition boundaries visible for review. Block invented numbers, raw regex, replacement references and worker-supplied layout.

**Rendering.** Reuse [capture allocation and serialization](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/compiler.py#L20-L98). Replace the pilot’s single `@` convention for production work with occurrence-specific tokens. For Almond Eye 1411002 the worker can place the field’s radius and duration tokens in natural English. Mimi supplies 300 and 12.5s from verified fields and binds the TP token to capture 5. Mimi inserts the optional cast header, effect arrows and blank lines between conditions. Keep the original lookup order independent of English grouping. Read back staged rules and check decoded matches, captures and replacements with the [existing .NET runner](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/dotnet.py). Report unavailable verification explicitly. Leave wording, meaning and readability to the file audit.

## Import and correction

The [ordinary response check](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/protocol.py#L280-L297) requires a complete pack. The [ZIP reader](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/zip_bundle.py#L58-L101) applies that check before returning any answers. Use one skill validator for both delivery modes and leave ordinary checks intact.

**Check identity first.** Reject an unsafe archive or a response bound to another run, even if the selected units match. Reject a malformed or stale response at the level where its source can no longer be trusted. Never infer a missing ID from position.

**Recover by popup.** For a correctly identified return, stage each complete, valid popup. List failed or missing IDs, the reason and affected units. Build a correction workpack for just those IDs within the original run. Preserve the original context and bindings. Keep pending workers separate from failed returns. A shared failure needs one correction across its affected owners. Treat identical repeats as a no-op and flag conflicting returns for resolution. Refresh the same run’s draft from accepted results so earlier valid rules survive a correction.

**Example.** If one of 30 popups loses a token, stage 29 and mark the batch incomplete. A valid repair brings coverage to 30 without resending the other 29. Count translated popups separately from physical rules.

## Basis

Use [Mimi main at 769e0fff](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi) and the [master plan](https://github.com/ImaterialC/A/blob/0bad5c4c11380b7963bf40efec539ecd42053e25/Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md). This slice brings separate skill file staging forward from Slice 3. The [gate closure](../Reports/2026-12-21_M-SKILL-01_LiveTrace_Waived_And_Anchor_Fix.md) and [PR 19 verification](../Reports/2026-12-21_M-SKILL-01_PR19_Anchor_Fix_Verification.md) supersede the earlier trace requirement. Use KururuX, DaringTact, AlmondEye and GoldenShip in the [pinned Character folder](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character) as style references.
