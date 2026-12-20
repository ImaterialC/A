# M-SKILL-01 Slice 2 — Skill Effect workpacks and staging

**Implementation plan for review.** Mimi takes selected units from an extracted MasterDB, sends complete Skill Effect popups to Web AI or an isolated Agent, and turns valid English returns into standard `r:"^...$"=` files. The owner audits those files together with a list of gaps and omitted details. The active translation tree stays untouched.

## Agreed workflow

| Decision | What the operator gets |
| --- | --- |
| Review after staging | Collect runs validation and compilation automatically. Human review starts with the staged files. |
| Include shared effects automatically | One assigned translation per compatible effect within a dispatch. Multi-unit rules go to `Shared.txt`. |
| Configure grouping separately | Start with five unit packs per Web AI ZIP and all selected packs in one Agent job. Either size can be changed. |
| Keep valid answers | If one of 30 popups loses a token, stage the other 29 and retry just the failed one. Show incomplete coverage until it is resolved. |
| Keep dispatches independent | A new dispatch always gets fresh assignments, results and staging, even for the same units. Resume and retry stay within one run. |

This brings file staging forward from Slice 3. Use real workpacks directly. The [live-trace waiver](https://github.com/ImaterialC/A/blob/c93a5dcca18d902720d28f97003137b6ea25a526/Mimi/Reports/2026-12-21_M-SKILL-01_LiveTrace_Waived_And_Anchor_Fix.md) and [PR 19 anchor verification](https://github.com/ImaterialC/A/blob/6b13152e26393221a76340ba0329aec626860802/Mimi/Reports/2026-12-21_M-SKILL-01_PR19_Anchor_Fix_Verification.md) close the earlier prerequisite. Skip further synthetic pilots. Deployment, merge, undo and retirement of existing rules remain separate work.

## Operator experience

Add **S · Skill Effects** to [mimi.bat](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/mimi.bat). Offer Dispatch, Collect, Status and Retry. Show recent runs with their unit selection, mode, progress and folder. Let the operator select a run explicitly and open its delivery or audit folder. Keep ordinary D/P/C commands and their current dispatch pointer unchanged.

The menu and CLI should call the same functions. Choose one dispatch mode in the examples below. These command names, settings, paths and data formats are proposals.

```powershell
py -3.12 -m mimi skill dispatch --mode zip --unit 141101,141301 --dry-run
py -3.12 -m mimi skill dispatch --mode zip --unit 141101,141301

# Alternatively, dispatch all units to an Agent
py -3.12 -m mimi skill dispatch --mode agent --all

$run = Read-Host 'Run ID from Dispatch'
py -3.12 -m mimi skill status --run $run
py -3.12 -m mimi skill collect --run $run
py -3.12 -m mimi skill retry --run $run
```

1. **Dispatch.** Require either `--unit` with a list of IDs or `--all`. Preview selected units, empty units, unique items, shared references, holds, pack sizes and worker splits. Dry run writes nothing. A real dispatch prints the run ID and exact folders.
2. **Deliver.** Upload each ZIP to a high-reasoning Web AI and save the returned ZIP in that run’s `inbox/`. For Agent mode, open the assigned worker directory and use its `PROMPT.txt`. The Agent can checkpoint each pack and resume.
3. **Collect.** Read returned ZIPs or completed Agent results. Print how many items passed, failed, remain pending or need source review. Link directly to the staged files and audit report. Repeating Collect is safe.
4. **Retry and audit.** Issue a smaller delivery for failed and missing items. Collect again into the same run. Review wording, mechanics, omissions and existing translations side by side. There is no separate approval click for each item.

In [config/default_config.json](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/config/default_config.json) and [OpsConfig](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/config.py), propose `ops.skill_zip_packs_per_worker = 5` and `ops.skill_agent_packs_per_worker = null` (all). Reuse [`--packs-per-worker`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/wizard.py#L45-L53) as a positive override. Twenty nonempty packs normally yield four ZIPs or one Agent job. Split at pack boundaries for transport limits and show the reason. Report an oversized single pack explicitly. Never clip context or apply dialogue entry, line, character or wrapping budgets.

## Build one assignment list per run

**Resolve ownership before filtering.** Use [the full inventory](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/inventory.py) and [collision index](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/collisions.py). Compare initial and eligible LF-stripped retry forms across all owners. Preserve CR, U+3000 handling and retry exclusions from Slice 1. Keep lookup retry separate from resending failed work.

**Compare visible meaning and bindings.** Check ordered fragments, condition boundaries, targets, fixed facts, tags and the capture pattern after mapping owner-specific IDs to clause positions. A matching string alone is insufficient. Keep common wording when only optional metadata differs. Omit each disputed annotation and record its values and owners. Hold incompatible meanings, uncertain ordering or conflicting captures with a reason. Check overlapping numeric patterns in bounded batches, without the pilot’s global 256-pair cutoff or fixed owner counts. Hold affected keys if an overlap remains unresolved.

**Assign once.** Sort selected owners by unit ID and stable popup ID. Put each compatible item in the first selected owner’s pack. Other selected owners reference it. Build one pack per unit with work, then group packs into deliveries. A reference-only unit needs no empty job. Global ownership determines the output file even if only one unit was selected. A failed shared item leaves a gap for every affected owner.

**Example.** Almond Eye and Daring Tact share an initial lookup for their base and evolved physical attack EX skills in the 10071810 inventory. In one dispatch, compatible answers yield one rule in `Shared.txt`. In separate dispatches, each run requests its own translation and stages its own copy. The wording may differ. Keep these audit folders separate until a later merge reconciles overlapping rules.

**Why this matters.** The private MasterDB 10071810 inventory has 2,452 ready popups across 358 units and 1,345 distinct initial lookup strings. Of 171 repeated strings, 83 repeat within one unit and 88 span units. One spans 170 units. These are workload observations before compatibility checks. Measure actual coverage per run.

## Workpack contract

### What the worker sees

Give each pack a versioned `skill_effects` job type, run, worker, pack and assignment IDs, a digest of its inputs, relevant glossary and style examples. Use short opaque item and clause IDs. Send the complete popup as one translation item, with the following context.

| Level | Data |
| --- | --- |
| Owner and skill | Unit and skill IDs and names, slot and variant including RF, Japanese `skill_data.description`, skill type, `skill_cast_time` and `skill_area_width`. |
| Ordered actions | Slots 1–20 in numeric order, including gaps, repeated IDs, dependencies, visibility and occurrence IDs. Include action JP, `level_up_disp`, action type, class, details 1–3 and values 1–7. Keep context-only actions separate from visible clauses. |
| Targets and annotations | Target assignment, area, type, number, count and range. Show the source field, raw value, unit when known, evidence and eligibility for cast, duration, radius and range. Distinguish absent, null, zero, unsupported and disputed values. |
| Translation constraints | Visible clauses in order, condition scope and heading, allowed tokens, fixed numbers and protected tags per clause. Share repeated context within a pack by ID. Include full selected owner context and summarize differences across other owners. |

[Inventory assembly](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/inventory.py#L758-L798) currently drops the skill description from the popup and its hash. Include it in the new workpack fingerprint alongside source version, ordered data, lookup forms, ownership, annotations, glossary, instructions and schema revision. Keep historical verification inputs reproducible. Freeze the mapping and hashes privately. Validate against that snapshot on collection. Refuse a changed snapshot and flag a newer local database or glossary for the reviewer. A new dispatch picks up those changes.

[Metadata review](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/metadata.py) currently depends on pilot IDs. Extract the verified field rules with their applicability checks. For example, a type 36 field can supply duration from `action_value_5` and radius from `action_value_7` in the reviewed context. Golden Ship’s range comes from `target_range` in specific actions. Never label every targeting distance as a radius. Keep unverified values available for reasoning and out of the rendered annotations. Derive condition boundaries from attested JP headings, clause spans and dependencies. If a condition cannot be placed reliably, list the affected popup as a source hold in the audit. Ordinary unconditional effects need no custom skill definition.

### What the worker returns

An illustrative group for [Almond Eye 1411002](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/pilot_specs.py#L244-L258) uses three assigned tokens for its field. This is an excerpt from a complete popup.

```json
{
  "condition_id": null,
  "fragments": [
    {
      "clause_id": "c03",
      "en": "Create a field of radius {R03} dealing {V03_0} physical damage each second for {D03}."
    }
  ]
}
```

Mimi renders `►Create a field of radius 300 dealing ${2} physical damage each second for 12.5s.` Here `{V03_0}` refers to a visible value that changes in game. The radius and duration come from verified fields. The AI places the tokens in natural English and never calculates the values.

Return one JSON response per pack with echoed assignment identity and digest, plus `items[]` containing `item_id` and ordered `groups[]`. A group becomes one bullet. Adjacent fragments can share a bullet within the same condition. For a new condition, return its assigned ID and English heading once, using the heading’s own protected tokens. Join fragments with a single space. Preserve punctuation in English.

Validate every visible clause exactly once in source order, with its own token and tag counts. Reject swapped tokens even within a group, crossed conditions, unknown IDs, invented numeric literals, regex, raw replacement references and manual layout. Represent required fixed numbers with assigned tokens too. Accept long English and any number of valid groups. Leave stat names, meaning and readability to human audit.

## Delivery and recovery

Keep private JSON under the [safe skill output root](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/provenance.py), in `runs/<run_id>/`. Store the frozen source, owner map and assignment manifest there, alongside accepted answers, receipts and issues. Use atomic writes. No new database, translation cache, service or ordinary workspace migration is needed.

| Mode | Worker handoff | Return |
| --- | --- | --- |
| [Web AI ZIP](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/zip_bundle.py#L26-L60) | `out/worker_01.zip` with `README_WORKER.md`, `ASSIGNMENT.json`, packs and self-contained `check_bundle.py`. Include a copyable prompt and response example. | One ZIP with root `RETURN.json` and `responses/<pack>.response.json` files. |
| [Agent](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/agent_job.py#L22-L65) | [`<ops.agent_jobs_dir>/<run_id>/wNN/`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/manifest.py#L61-L88) or the run’s `jobs/wNN/` fallback. Supply instructions, assignment, packs, `PROMPT.txt` and `worker.py`. | Checkpoint in `results/`. Collect completed pack responses while other packs are still pending. |

Keep source paths, databases, private manifests and staged files outside worker inputs. Limit Agent work to its assigned job folder. Reuse path containment, member checks, size limits and assignment checks. Keep each retry in a fresh delivery folder with its own worker IDs so late returns cannot replace a correction. Share the transport code through a small skill-specific reader and prompt hook. The [ordinary ZIP reader](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/zip_bundle.py#L58-L101) calls a [whole-pack validator](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/ops/protocol.py#L280-L297) too early for partial recovery. Keep its default behavior intact. Both skill modes must run the same local validator even if the worker ran its helper.

| Situation | Action |
| --- | --- |
| Unsafe ZIP, unknown worker or wrong run | Reject that delivery before accepting content. Read allowed members directly. Continue with independent returns. |
| Unreadable pack or stale assignment digest | Reject the affected pack. Identify outstanding items from the frozen assignment. Never map answers by position. |
| Correctly bound pack with bad or missing items | Reject duplicate IDs for the affected item, report unknown IDs and preserve complete siblings. A failed clause invalidates its whole popup. |
| Worker has yet to return | Show pending. Treat omissions in a submitted return as missing. Allow the operator to mark an abandoned delivery missing. |
| Same answer received again | Ignore identical repeats. Flag differing answers and retain the accepted version pending explicit resolution. |
| Retry | Issue a fresh assignment ID under the original run with only unresolved worker errors or omissions and their original context. Keep earlier deliveries intact. Exclude source holds and local compiler failures from AI retries. |

## Compile and stage for audit

1. **Build the pattern locally.** Reuse [`shape`, `Shape.pattern` and `serialize`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/compiler.py). Escape fixed literals, preserve numeric spans and allocate captures in source order by occurrence and local token. Repeats within an occurrence use backreferences. Keep static rules at zero captures. Reject unbound spans, unsupported groups and bare numeric keys. Emit standard `r:"^...$"=` rules for distinct required forms, deduplicating identical patterns and checking their replacements agree.
2. **Render the popup.** Replace the pilot’s single `@` convention with the assigned token map. Escape literal dollars and insert `${n}` references. Mimi adds the verified positive cast header, `►` bullets, headings and one blank line between condition sections, with no leading blank. Use [the XUAT codec](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/xuat/codec.py) to encode logical newlines into one physical rule line.
3. **Read the files back.** Check parsed keys and replacements, then use [the .NET runner](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/dotnet.py) with timeouts. Compare full matches, captures and complete English against expected results for static inputs and at least two unequal value sets for dynamic inputs. Check near misses and overlaps. Withhold failed popups and report the reason. If .NET is unavailable, mark verification `UNVERIFIED`, retain accepted work and clearly label any locally checked drafts. Recollect after recovery without resending translations.
4. **Refresh this run only.** Build a deterministic draft from all accepted results. Publish completed files and the manifest together, preserving the last good draft on interruption. If an audited file has changed by hand, preserve it and report the difference before replacing it. The [ordinary exporter](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/xuat/exporter.py#L633-L654) clears its own tree, so keep skill drafts separate.

```text
runs/<run_id>/
  stage/0_MasterDB/SkillEffects/
    Akari(Angel)Skill_113701.txt
    Shared.txt
  audit.md
  stage_manifest.json
```

Use `<sanitized English name>Skill_<unit_id>.txt` for unit-only rules, including repeats within that unit. Check Windows filename collisions. Write only nonempty files. Keep all audit data outside the rule tree.

**Make the audit actionable.** Count selected owners, unique assignments, accepted and pending items, failures, source holds, staged items and physical rules separately. Map each rule to file, line, hash, source owners, lookup form, omitted fields and verification status. List gaps per unit, including shared failures. Where the existing translation corpus is available, flag possible literal, `r:` and `sr:` coverage separately. Offline matches do not establish runtime precedence.

**Leave a clean handoff.** Record relative paths, file hashes and ownership for later reconciliation. Independent runs can produce different English for the same shared key. A later merge must reconcile those differences before activation, keep shared rules separate and journal both sides for undo. Slice 2 performs no active writes or backups.

## Implementation order and acceptance checks

Build one end-to-end workflow. The checks below are proposed for implementation and verification. They have not run against Slice 2.

| Order | Change under `src/mimi/` unless noted | Evidence of completion |
| --- | --- | --- |
| 1. Prepare real inputs | Extend `skill/inventory.py`, `assembly.py`, `metadata.py` and `collisions.py`. Keep pilot fixtures in their existing verification path. | A real unit outside the pilot set yields complete context. A JP description edit changes the assignment digest. Numeric slot order, repeated actions, RF variants and hidden dependencies survive. Report full-inventory counts and every hold reason. |
| 2. Freeze assignments and dispatch | Add `skill/workpacks.py` for selection, context and grouping. Extend [`skill/cli.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi/skill/cli.py), config and the narrow `ops/` delivery hooks. | Reverse selection order and change worker size. Shared assignment and file ownership stay stable. Inspect a real ZIP and an isolated Agent folder. Confirm full context, safe paths and no writes during preview. |
| 3. Collect and retry | Add `skill/collection.py` for both transports, receipt handling and per-popup validation. | The same return gives the same result in both modes. Exercise a long popup, swapped tokens, a changed tag, a missing item, wrong-run input, replay and an interrupted Agent. A 29/30 partial success reaches 30/30 after one repair. |
| 4. Compile and publish drafts | Extend `skill/compiler.py` and reuse the codec and .NET runner. Add `skill/staging.py` for files and audit. Wire `mimi.bat` to the completed commands. | Read back staged rules. Check static keys, repeated values, capture numbers 9 and 10, malformed commas, fullwidth digits, LF retries, conditions and shared omissions. Recollect and compare bytes. Confirm a second run, ordinary export and a failed write leave the first draft intact. |
| 5. Review the actual files | Compare representative output with [KururuX, DaringTact, AlmondEye and GoldenShip](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character). | Check first-activation headings, distinct durations, radius versus range and omission of disputed cast time. Check Akari (Angel) 1137002 for independent local captures. Confirm ordinary dispatch and collection still use their original validation. |

**Use the references for style.** [AlmondEye.txt line 18](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character/AlmondEye.txt#L18) prints a fixed 100 TP. For 1411002, preserve the fifth capture as `${5}`. Inspect both conditional sections, the 1.05s cast, radius 300 and duration 12.5s together. A structurally valid rule can still name the wrong stat.

**Completion criterion.** An operator can take real units through either delivery mode, collect partial work, repair only gaps and audit separate XUAT files without modifying active text. Report actual coverage and verification gaps. A draft with holds or missing checks must never appear fully verified.

Based on [Mimi main at 769e0fff](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi) and the [original implementation plan](https://github.com/ImaterialC/A/blob/0bad5c4c11380b7963bf40efec539ecd42053e25/Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md).
