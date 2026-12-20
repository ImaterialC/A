# Independent Peer Review — M-OPS-02 Full Autonomous Pipeline & Direct PriconneRe-TL Release

**Review date:** 2026-12-20  
**Reviewer:** Independent technical reviewer  
**Verdict:** **CONDITIONAL READY — REVISE BEFORE CODING**  
**Review scope:** Static, evidence-first review of the pinned M-OPS-02 plan, the Lead Plan Review, related M-SKILL-01 decisions, and the pinned Leave-it-to-Mimi source tree. No repository files or project state were modified.

## 1. Reviewed revisions and evidence boundary

| Artifact | Pinned revision |
|---|---|
| M-OPS-02 Implementation Plan | `ImaterialC/A@34f83d65d75d1beb46a41626161a5bf6e80c1b46` |
| Lead Plan Review | `ImaterialC/A@8122762e63288ec163d00ce3018319c02e4ea065` |
| M-SKILL-01 Pre-Slice 1A Prep & DB Provenance | `ImaterialC/A@5d570643eb3fa1b37aef7c7ab58bfcfd6e1d7f3d` |
| M-SKILL-01 Peer Review Synthesis | `ImaterialC/A@787cba840f1c61110f1d117c0716dfcf293b1be0` |
| Leave-it-to-Mimi source | `ImaterialC/Leave-it-to-Mimi@bfb2f7110eef8c5c7faec05551d867419d9bfd46` |

The review is based on those immutable refs, not a presumed current `main`. The local Windows databases and `PriconneRe-TL` checkout described in the plan were not mounted in this review environment, so I did not independently re-run the stated corpus counts or inspect the live target tree. Counts such as 1,112 reserved names and 71 manual-review names are treated as baseline facts reported by the supplied plan/prep records, while code-path conclusions below are directly checked against the pinned source.

Key source anchors:

- [`ownership.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/xuat/ownership.py)
- [`exporter.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/xuat/exporter.py)
- [`archiver.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/xuat/archiver.py)
- [`collector.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/ops/collector.py)
- [`importer.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/workpack/importer.py)
- [`wizard.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/ops/wizard.py)
- [`pipeline.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/runner/pipeline.py)
- [`v3_batching.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/workpack/v3_batching.py)
- [`validator.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/workpack/validator.py)
- [`simulator.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/xuat/simulator.py)
- [`cli.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/bfb2f7110eef8c5c7faec05551d867419d9bfd46/src/mimi/cli.py)

## 2. Executive assessment

The core architecture is sound: keep SQLite schema version 2, preserve `APPROVED`/human protection, use `REVIEWED` for machine-clean work, keep full-tree apply, archive before mutation, and retain profile-independent hash-checked LIFO undo. The M-OPS-01 dispatch/receipt model provides a strong foundation for remote workers, and the exporter already has most of the necessary transactional safety machinery.

I would not start coding the plan exactly as written, however. There are three implementation blockers and several policy/design corrections:

1. **`collect --promote-clean` is incompatible with a hard guard that currently enforces draft-only import for dispatch receipts.** This is a direct source-code contradiction, not a missing test.
2. **The 71 `requires_manual_review` rows are not unconditional global export blockers.** They are checked per normalized key group, but any unresolved manual-review conflict discovered during the corpus-wide ownership pass can abort the entire export, even for a category-filtered preview of another wave. The proposed queue needs a concrete resolution workflow and the plan must distinguish 71 flagged rows from the 69 rows currently pending manual approval.
3. **The Lead Review's reason for `--retire-duplicates all` is factually wrong for ordinary literal entries under the current XUAT load algorithm.** `Character/` loads before `0_MasterDB/`, and later literal writes overwrite earlier dictionary entries. Regex registration has different first-seen-wins behavior. The mode `all` is still too destructive for a first automated wave, but not for the stated literal-shadow reason.

Additional changes should clarify no-seed status selection, the semantics of "clean", the scope of `extra_plans`, the global nature of LIFO, and how the Chores prompts handle holds and partial completion.

**Recommended outcome:** approve the overall direction after the mandatory changes in Sections 3–8. Keep the implementation split into small commits; do not introduce a generalized plug-in framework before M-SKILL-01 Slice 3 has its own proven export contract.

## 3. `requires_manual_review`: exact ownership behavior and a viable workflow

### 3.1 What `ownership.py` actually does

`resolve_corpus_ownership()` loads all ACTIVE entries and optional translations, parses v3 name metadata for the active snapshot, then groups literal entries by the collapsed four-form key **before status filtering**. For each group it computes:

- `uncovered_grp`: full group excluding rows covered by pattern rules;
- `eligible`: members whose translation status is in `allowed_statuses`, whose English text is nonblank, and whose translation source hash is not drifted;
- `chosen_en`: the single eligible English value after the divergent-translation check.

The manual-review check runs only after a group has at least one eligible translation. If there is no eligible translation for that key, the group is skipped and the unresolved manual-review row by itself does not create an export conflict.

If there is an eligible translation, every `requires_manual_review` entry in that same key group is accepted only when it has a translation with:

- `status == "APPROVED"`;
- a non-drifted source hash; and
- `en_text.strip() == chosen_en`.

Any manual-review entry failing one of those tests is appended to `ExportConflict(kind="v3_manual_review_name_conflict")`.

This yields the important distinction:

- An `UNTRANSLATED` manual-review entry does **not**, by itself, block Wave 0/1 export.
- It **does** block once any translation for the same collapsed key becomes eligible for export, unless the manual-review row is itself `APPROVED` with the same value and current source hash.
- The ownership resolver is corpus-wide and `build_export_plans()` calls it before applying `--category`/`--unit` selection. Consequently, one unresolved manual-review key can fail a category-filtered export of an otherwise unrelated category. Category filters are not conflict-isolation boundaries.

The 71 reported metadata flags should not be described as 71 rows that globally block export. The plan says 69 are `UNTRANSLATED` and 2 are already `APPROVED`. Under the proposed `manual_review_pending` rule (non-APPROVED or drifted), the immediate pending queue is approximately 69, plus any drifted approved rows. The other two should be included in the diagnostic report and checked for source/key consistency, but do not require re-approval merely because their metadata flag remains true.

### 3.2 A hidden interaction with the splitter

`prepare_v3_workpack_items()` excludes entries whose `reserved_from_llm_workpack` flag is true. It does **not** exclude entries merely because `requires_manual_review` is true. Therefore the 69 untranslated manual-review rows remain eligible for ordinary workpack splitting, and `dispatch --prepare --include-seeded` will include them through their `UNTRANSLATED` status unless an explicit exclusion is added.

That is not necessarily wrong: an agent can propose an English candidate, but it must not flow straight into export. With `collect --promote-clean`, the agent's clean answer becomes `REVIEWED`; ownership then detects the manual-review row and blocks until an owner reviews and approves it. The plan needs to state this intentionally. Otherwise the user may interpret the 71-row report as a queue that is merely displayed while the automated worker can silently satisfy the gate.

### 3.3 Concrete resolution path

The existing source supports a low-friction workflow, but M-OPS-02 must document it:

1. `materialize-names --dry-run` and the normal run should report all metadata-flagged rows, while separately reporting `manual_review_pending` (currently 69 expected) and drifted rows.
2. The 69 unresolved rows may be included in a normal workpack as *suggestions only*. Worker output is collected as `REVIEWED`, never `APPROVED`.
3. The owner inspects each row's `reason`/`review_discrepancies`, candidate (if any), and all sibling rows sharing the collapsed key. A candidate being present is not itself approval evidence; a missing candidate requires a human choice.
4. After the owner accepts/corrects the English text, run the existing targeted command `mimi approve --entry-id <id>` (repeat the option for multiple IDs). `approve_translations()` only selects ACTIVE `REVIEWED` rows by default, re-runs validation, blocks hard errors and unacknowledged Gate-5 soft flags, and then sets `APPROVED`. The origin is preserved; the protected status is `APPROVED`.
5. Re-run a full staged export/effective-map preview. It should pass the manual-review ownership gate only if the approved value exactly matches the chosen value for its complete key group.

This is viable for agent-suggested English, but there is no dedicated command in the plan for inserting a human-authored value into an empty `UNTRANSLATED` row. `approve` only promotes an existing translation; it does not create one. For that case, either make the human correction inside the bound workpack response before collection, or add a narrow manual-name review/import helper. Avoid direct SQLite edits.

**Required plan amendment:** document the above flow and report three separate counts: (a) total `requires_manual_review` metadata rows, (b) rows actually pending manual approval, and (c) currently blocking manual-review key groups. Add tests for the four cases: no eligible sibling, eligible sibling plus untranslated manual row, approved matching manual row, and approved/manual row with mismatched EN or drift.

## 4. `collect --promote-clean`: source-level contradiction and promotion semantics

### 4.1 Current code rejects the proposed mode

In pinned `src/mimi/workpack/importer.py`, the initial guard for `ops_receipts` explicitly rejects any call where `promote_clean` is true:

`ops_receipts is not None and (... or promote_clean)`

It raises `Dispatch receipts require exact pack membership and draft-only strict import`.

The current `collector.collect()` always invokes `import_responses(..., ops_receipts=..., promote_clean=False)`. Therefore adding the flag to the CLI and threading it only through `collector.collect()` is insufficient. The importer guard must be changed deliberately.

### 4.2 Safe way to enable it

Allow `promote_clean=True` for receipt-backed imports while retaining every other receipt invariant:

- `expected_packs` must still be present and exactly equal to receipt keys;
- `require_complete_packs` must remain true;
- receipt raw-response and canonical-response digests must still match;
- the frozen binding, linked-target SHA, source SHA, prior-English/status/origin baseline, snapshot, glossary digest, and exact pack membership checks remain unchanged;
- protected translations must still be rejected;
- whole-batch zero-write behavior on any parse, membership, or drift error must remain unchanged.

The existing per-target importer already has the necessary status branches: hard errors become `FLAGGED`; unacknowledged v3 Gate-5 warning hits become `DRAFT`; otherwise `promote_clean=True` selects `REVIEWED` and false selects `DRAFT`. Held entries are not emitted as complete worker responses and remain uncollected. Keep the receipt insertion and target-status outcome recording in the same database transaction as the import.

Add a test proving that a valid receipt-backed clean pack imports as `REVIEWED`, not merely a unit test of the CLI option. Add the hard/soft/hold cases and confirm the receipt state is consistent after re-collection.

### 4.3 "Clean" does not mean warning-free

`ValidationResult.is_clean_for_promotion` is defined as `ok and not soft_flags`. `import_responses()` follows the same rule. `warnings` and `advisories` are separate collections; the status decision does not require either to be empty. Gate-6/7 warnings can therefore coexist with a `REVIEWED` promotion if they do not create an error or soft flag.

That may be the intended policy, but the plan and Chores prompts currently use phrases such as "zero-soft-flag" and "7-Gate-clean" in a way that could be read as no warnings of any kind. Use the precise definition: **no validation errors and no unacknowledged Gate-5 soft flags**. Preserve all warnings/advisories in `validation_json` and surface their counts in the collector/release report. If the project instead wants all warning findings to block promotion, that is a distinct policy change and needs explicit acceptance/tests.

## 5. `APPROVED`, duplicate retirement, and XUAT precedence

### 5.1 Drop `--approve-clean` from `mimi release`

I agree with the Lead Review on this point. `REVIEWED` is the appropriate state for machine-validated output; default export already uses `--min-status REVIEWED`. `APPROVED` is a stronger, protected state and the existing `mimi approve` command is the appropriate deliberate owner action. An automatic `--approve-clean` path makes machine translation permanently protected from ordinary re-splitting and erodes the distinction between machine-checked and human-accepted content.

Remove `--approve-clean` from the release CLI and release pipeline. Do not add a release flag that implicitly acknowledges soft warnings. Keep the human approval operation separate and scoped.

### 5.2 Correction to Lead Review C-03: literal precedence

The Lead Review states that `Character/` loads before `0_MasterDB/` and that conflicting literal entries in `Character/` therefore shadow newly exported `0_MasterDB/` values. The first clause is consistent with the load-order implementation; the conclusion does not follow for ordinary literals.

The pinned Mimi simulator uses descending full-path order and assigns ordinary entries with last-write-wins semantics (`exact_map[key] = value`, and the collapsed map is replaced by each later writer). The upstream XUnity.AutoTranslator `TextTranslationCache` source confirms:

- `GetTranslationFiles()` sorts by `OrderByDescending(IsZipped)` then `ThenByDescending(FullName, OrdinalIgnoreCase)` ([upstream source](https://github.com/bbepis/XUnity.AutoTranslator/blob/master/src/XUnity.AutoTranslator.Plugin.Core/TextTranslationCache.cs));
- file loading iterates that ordered sequence;
- `AddTranslation()` assigns `_translations[key] = value`, so later-loaded literal entries replace earlier entries.

For typical paths under the same Text directory, `Character/...` sorts before `0_MasterDB/...` in descending order. The managed `0_MasterDB` literal is therefore loaded later and wins. `Character/` literals do not normally shadow it under that implementation.

**Regex precedence is different.** The upstream `AddTranslationRegex()` registers only when the regex is not already present. A regex loaded from an earlier path can block a later managed regex with the same original pattern. This distinction is important for M-SKILL-01 and for any future regex-bearing export, but M-OPS-02 ordinary literal export excludes `skill_action_regex` by default.

The current simulator's `still_shadowed_conflicting` result is useful for detecting cases where an unmanaged file really is the later literal writer; it should not be interpreted as proof that `Character/` overrides `0_MasterDB/`. If Mimi's target is a forked or pinned XUAT build with different implementation, pin that exact source/version and verify the simulator against it before relying on either conclusion.

### 5.3 Why `--retire-duplicates all` is still a bad first-wave default

Even though the stated Character-literal shadow reason is wrong, `all` remains too aggressive for automated rollout:

- `find_duplicate_lines()` scans unmanaged `.txt` files across the whole `Text/` tree, not just the category currently being translated;
- it selects unscoped parsed literal entries whose normalized collapsed JP key matches any key in the complete managed export;
- `plan_duplicate_retirement(..., retire_mode="all")` selects both identical and conflicting English values;
- the code does not distinguish machine seed, old human-authored, or intentionally curated origin for those unmanaged lines.

The archive/manifest makes the operation reversible, but does not make an unreviewed deletion safe. Full-tree apply also means each wave's retirement candidates are calculated against all current `REVIEWED`/`APPROVED` output keys, not only the latest category.

**Recommendation:** use `--retire-duplicates identical` for Wave 0 and the first live waves. Report `duplicate_conflicting_count`, `conflicting_skipped`, and representative conflicting line diffs in the preview. Permit `all` only after the owner reviews the exact conflict list for that run (or provide an explicit, reviewed conflict allowlist). Treat `still_shadowed_conflicting` as a simulator diagnostic requiring investigation, not as an automatic reason to delete conflicting lines.

Also keep the full effective-map output visible: `removed_keys`, value changes, winner movement, shadowed literal keys, blocked managed regexes, scoped-entry skips, and zip files omitted from simulation. `coverage_complete=false` is a hold, not a green check.

## 6. `run --no-seed`, `dispatch --prepare --include-seeded`, and category filtering

### 6.1 `run --no-seed` does not automatically process existing `SEEDED` rows

Current `run_full_pipeline()` always indexes PriconneRe-TL when `tl_text_dir` exists and then calls `seed_from_corpus()`. The existing `split_workpacks()` default statuses are `UNTRANSLATED`, `STALE`, and `FLAGGED`; `SEEDED` is not included by default.

The proposed `no_seed=True` option correctly skips `seed_from_corpus()`, but unless the new `--status` argument explicitly adds `SEEDED`, a database that already contains `SEEDED` translations will still leave them out of that run. `--no-seed` means "do not create/update seed rows"; it does not inherently mean "replace existing seed rows".

Define and test the exact behavior. I recommend either:

- keep `--no-seed` strictly as a seeding toggle and require `--status UNTRANSLATED,STALE,FLAGGED,SEEDED` for full replacement; or
- make the no-seed full-replacement path default to include `SEEDED`, while allowing an explicit `--status` override.

Do not leave the default ambiguous. The stated live baseline includes tens of thousands of SEEDED rows, so this choice changes whether `run --no-seed` actually completes its advertised job.

### 6.2 `dispatch --prepare --include-seeded` is sound with clear validation

The current `wizard.start()` builds fresh workpacks with statuses `UNTRANSLATED`/`STALE` (or `FLAGGED` for repair). The proposed flag should add `SEEDED` only to the prepare path. The splitter excludes protected entries *before* deduplication using `is_protected_translation()` (`APPROVED` status or `human` origin), so the seeded rows can be retranslated while approved/human values remain protected.

Reject `--include-seeded` unless `--prepare` is set; reject combinations with `--repair`, `--reuse`, or a closed/active dispatch as appropriate. Include `SEEDED` in the returned status/entry breakdown so the operator can verify what was actually selected.

### 6.3 The `Character` category fix needs full-group tests

The existing category bug is real: `_determine_key_destination()` can route source `Character` rows to output category `Units` or `Shared`, but `RoutedItem.category` is the destination category. `build_export_plans()` currently filters on destination `category` / `item.category`, so `--category Character` misses such items.

The proposed `source_category` / `source_categories` fields are directionally right. One edge to settle: derive source-category membership from the full uncovered key group, not just whichever translation rows happen to be eligible, if the CLI's meaning is "include output files containing any source occurrence from this category." Otherwise a source-category sibling that is currently untranslated can disappear from category matching even though the exported line is shared across the group.

Apply the source-category predicate consistently to:

- drifted-entry violations;
- selected entry IDs used by the validation preload loop;
- the final file-emission loop.

Keep `file_meta` and the emitted file header category as the destination (`Units`, `Shared`, etc.). Add tests for single-unit Character entries routed under `Units/`, Character entries routed to `Z_Shared.txt`, mixed-category shared keys, and drifted rows in each case.

## 7. M-SKILL-01 seam, write-ahead apply, and LIFO undo

### 7.1 Excluding `SkillEffects/` is a good immediate safety boundary

Ordinary exports must never remove files beneath `0_MasterDB/SkillEffects/` merely because they are absent from ordinary `planned_paths`. A default exclusion in `compute_managed_orphans()` is a reasonable temporary guard.

However, the proposed pair of `extra_plans` plus `managed_scope_prefix_exclusions` is not automatically a complete plug-in contract. If the default exclusion remains active in a combined run that supplies SkillEffects plans, old SkillEffects files that should be retired may remain forever. Conversely, if a combined caller disables the exclusion globally, ordinary cleanup could again delete a skill file that was omitted accidentally.

The API needs explicit scope intent. The M-SKILL-01 synthesis already describes explicit scopes (`ordinary`, `skill_effects`, `shared_skill_effects`) for Slice 3. Prefer that scope model over a generic list of prefix exclusions if the goal is a lasting integration contract.

### 7.2 If `extra_plans` is kept, merge before every downstream calculation

For correctness, plugin plans must be merged and collision-checked before all of the following:

- `planned_paths` and managed orphan computation;
- projected key map used for duplicate retirement;
- staged files and `stage_manifest.json`;
- apply write-ahead manifest entries (created/updated/removed files);
- post-apply `managed_files` bookkeeping;
- effective-map overlay and report totals.

Reject duplicate `rel_path` values between ordinary and plugin plans, reject destinations outside the managed root, and make plugin-owned file headers/metadata deterministic. Do not merge `extra_plans` after orphan planning or only at the final write step.

The existing exporter is already a unified apply transaction: it preflights write targets, writes all backups and manifest entries, flushes the write-ahead manifest before touching Text files, applies managed writes and retirements, commits SQLite metadata, and then flips the manifest to `COMMITTED`. Plugin plans should be treated as ordinary entries in that same transaction, not as a second writer or follow-up filesystem step.

### 7.3 Undo is glossary-independent, but globally LIFO and still DB-dependent

The current `undo_run()` does not load a glossary/profile and validates the manifest, target-root containment, backup hashes, destination hashes, and LIFO order. This is a valuable invariant. It is not database-independent: it still needs the Mimi SQLite `archive_runs`/`managed_files`/`archived_lines` metadata and the archive manifest/backups.

LIFO ordering applies across all archive/apply runs, not per managed scope. If an ordinary wave is followed by a skill-effect apply, the ordinary run cannot be fully undone until the later skill run is undone first. Document this in the M-SKILL-01 seam and release prompt. Keep `undo` in the profile-independent CLI recovery class.

**Simplification recommendation:** for M-OPS-02, implement only the ordinary-export hard exclusion for `SkillEffects/` and add a regression test proving it is untouched. Defer a generalized `extra_plans` API until M-SKILL-01 Slice 3 defines and tests the combined scopes. This meets the non-blocking requirement without prematurely designing a plugin framework.

## 8. `mimi release` orchestration and Chores prompt risks

### 8.1 Release preflight should be fail-closed and preview-bound

The proposed guard set is appropriate: active-dispatch guard, pending-manifest scan, derived DB hash freshness, strict v3 glossary/snapshot check, full-tree stage, staged effective-map, then optional apply. Add these requirements:

- Hold the operations lock for the entire preview-to-apply sequence; do not release it between stage, simulation, and apply.
- Bind the preview to exact source DB SHA, snapshot ID, glossary SHA, export plan/file hashes, and target `tl_text_dir`. The apply must either consume the same immutable planned bytes or recompute and prove equality before mutating the target.
- Keep `--allow-stale-db`, `--allow-removed-keys`, and `--force` exceptional and absent from normal prompts. Prefer not to expose `--allow-stale-db` at all for the first release command. `--force` already has established semantics for dirty managed files; do not broaden it.
- Treat simulator `unsupported_coverage.coverage_complete == false` as a hold. A zero `removed_keys` count is not sufficient when scoped entries or zip files were omitted from the simulation.
- Ensure a post-apply audit failure still returns the committed `run_id`, manifest path/state, audit error, and exact undo command. Once the exporter commits, the command must never hide the successful apply merely because the subsequent audit failed.

`--materialize-names` is a Mimi DB mutation, even though it leaves PriconneRe-TL untouched. For a simpler release boundary, I recommend running `mimi materialize-names` as a separate explicit step before preview. If it remains an option on release, state clearly that a preview-only invocation can mutate `mimi.db`.

### 8.2 Windows CP932 is a real test-environment failure

The M-SKILL-01 prep report records five subprocess-decoding test failures under Windows CP932 and a successful run with `PYTHONUTF8=1`. This is confirmed project evidence. Add UTF-8 mode to the documented Windows verification recipe. In PowerShell, set it in the process environment before running the suite, for example:

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_ADDOPTS = '-p no:cacheprovider'
py -3.12 -m pytest -q -ra
py -3.12 -m ruff check --no-cache src tests
```

Do not use Unix-style `PYTHONUTF8=1 command` syntax in a Windows PowerShell-only Chores prompt. Longer term, make subprocess tests specify UTF-8 encoding explicitly where the child protocol is UTF-8 JSON/text, but the environment setting is a practical immediate fix.

### 8.3 The anti-handoff sentence is not a security boundary

The current `agent_job.prompt()` ends with `Report only final counts and stop reason.` The proposed suffix is a reasonable output-format clarification, but it does not technically prevent a host agent from following higher-priority/global instructions or invoking unrelated tools. Keep it as a prompt hygiene measure only. The actual safety boundary remains the frozen assignment, expected-input hashes, `safe_path` checks, receipt/binding checks, and limiting the delegated agent's available tools/permissions. Avoid claiming the seven-word suffix guarantees repository isolation.

### 8.4 Chores Prompt 1 — direct release

Changes required before use:

- Change `--retire-duplicates all` to `--retire-duplicates identical` for the first release.
- Require `coverage_complete == true`, not only `managed_regexes_blocked_count == 0` and `removed_keys == 0`.
- Surface and stop for any nonzero conflicting-duplicate count unless the owner reviewed the precise conflicting-line report.
- Make the `release --apply` invocation exactly match the preview-bound report (same DB/glossary snapshot and target paths).
- If post-apply audit fails, still record the committed run and rollback command.

The fallback `export --stage` + `effective-map --staged` is useful during transition, but it does not provide the new release command's DB freshness and preview/apply binding unless the prompt runs those checks itself. Once `mimi release` exists and is verified, remove the fallback to avoid maintaining two operational paths.

### 8.5 Chores Prompt 2 — one autonomous wave

The stop after Phase A is appropriate: it creates the job folder and waits for the worker. But Phase B is a separate invocation after the operator confirms completion, not something the same Chores run can wait for asynchronously. State this explicitly in the prompt handoff.

The worker prompt intentionally allows holds. A pack containing a hold is not considered complete by `agent_job.observe()`. With `collect --require-all`, one held/incomplete pack makes the collector return before importing any ready packs. That is fail-closed and acceptable if the intended policy is whole-wave all-or-nothing, but it should be explicit. Add a recovery instruction: reopen the exact hold with `dispatch --reopen-hold <entry_id>`, complete the pack, then collect; do not suggest that a failed `--require-all` call partially committed clean packs.

After fixing the receipt/importer contradiction, Phase B should:

1. collect with `--require-all --promote-clean` only after all workers report Ready for collection;
2. stop on hard errors, Gate-5 soft flags, or held entries;
3. run release preview and require a complete effective-map simulation;
4. apply with `--retire-duplicates identical` initially;
5. report conflicting candidates for owner review, not silently retire them.

Do not run `--retire-duplicates all` by default on each wave. Because apply is full-tree, it can retire conflicting legacy lines for every already-exportable key in the workspace, not only the current category wave.

## 9. Recommended implementation sequence and acceptance gates

### Gate 0 — baseline cleanup

Accept the Lead recommendation: commit the three-file `Max packs = all` revert separately, verify clean tree, then branch for M-OPS-02. There is a reproducibility gap in the supplied pinned source: `wizard._choose_agent()` at `bfb2f711` still uses `DEFAULT_LIMITS["agent"]` as the Enter default and sets `args.limit = default_limit`; the described three-file revert is only present in the local working tree, not in the pinned GitHub commit I reviewed. I therefore cannot verify the precise revert diff from the supplied source ref. Make that commit first and update the M-OPS-02 baseline to the resulting commit SHA before coding. Keep tracked `default_config.json` at `v2` and `pilot_verified_modes: []`; machine-local `local_config.json` may opt into `agent` after the owner has verified it.

### Gate 1 — small correctness fixes

1. Fix source-category matching in ownership/exporter, including drift and all filtering passes.
2. Implement `materialize-names` with one deterministic preflight/validation pass and a single transaction for writes. Preserve APPROVED/human rows; report blocked reserved candidates and manual-review rows separately.
3. Add no-seed and split-status flags with explicit SEEDED semantics and argument validation.

### Gate 2 — receipt-backed clean promotion

1. Reconcile the importer draft-only guard with `collect --promote-clean` while preserving all receipt invariants.
2. Promote only `ok && not soft_flags` to `REVIEWED`; hard errors to `FLAGGED`; soft flags to `DRAFT`; holds remain uncollected.
3. Test the exact dispatch receipt path end-to-end, not only direct imports.

### Gate 3 — release preview and controlled apply

1. Drop `--approve-clean`.
2. Default duplicate retirement to `identical` (including Chores prompts).
3. Implement release preview/apply with snapshot-bound plans, coverage completeness, pending manifest checks, and guaranteed run-id reporting after post-apply audit.
4. Add the SkillEffects orphan exclusion only; defer `extra_plans` until Slice 3.

### Minimum regression tests before the first live apply

- `requires_manual_review`: untranslated by itself; untranslated with eligible sibling; approved matching; approved mismatch; drifted approved; unrelated category preview still blocked by a genuine corpus-wide conflict.
- `collect --promote-clean` with valid ops receipts, including hard, soft, held, partial, duplicate delivery, and stale binding paths.
- `run --no-seed` with pre-existing SEEDED rows, explicit statuses, and the exact documented default.
- `dispatch --prepare --include-seeded` includes seeded rows and skips APPROVED/human rows.
- `Character` source category routed to `Units`/`Shared`, mixed category key group, drift checks, and no regression to `--category Units`/`Shared`.
- XUAT literal precedence (`Character` vs `0_MasterDB`) and regex first-seen behavior, checked against the exact XUAT version used by PriconneRe-TL.
- identical vs conflicting retirement; verify `all` selects conflicting rows only when explicitly invoked and that undo restores original bytes.
- ordinary apply does not alter or prune SkillEffects; combined plugin-plan/undo tests should be deferred until Slice 3.
- apply crash windows: pre-manifest, post-manifest/pre-write, partial managed writes, post-file writes/pre-SQLite commit, post-SQLite/pre-COMMITTED; recovery and LIFO checks remain intact.
- Windows CP932 test run with the documented UTF-8-mode recipe.

## 10. Final owner decisions

| Decision | Recommendation |
|---|---|
| Commit the three-file `Max packs = all` revert first | **Yes** |
| Machine-clean worker translations | **`REVIEWED` only** |
| `--approve-clean` on release | **Drop** |
| First live duplicate retirement | **`identical`** |
| Use `all` for conflicts | Only after exact conflict-list review/explicit authorization |
| Manual-review names | Distinguish 71 flagged metadata rows from ~69 pending approvals; use reviewed workpack suggestions + targeted owner `approve --entry-id` |
| No-seed default | Explicitly decide whether `SEEDED` is included; current split default excludes it |
| SkillEffects integration | Exclude from ordinary orphan cleanup now; defer generic `extra_plans` until M-SKILL-01 Slice 3 |
| Windows verification | Run under `PYTHONUTF8=1`; document PowerShell syntax |
| Anti-handoff fence | Prompt hygiene, not a security guarantee |

**Bottom line:** M-OPS-02 is a good operational direction and can proceed without waiting for M-SKILL-01 Slices 1–3. It should not enter coding unchanged. Fix the receipt-backed promotion contradiction, define the manual-review flow, correct the XUAT precedence rationale, and reduce the initial release policy to `REVIEWED` + identical-only retirement. Those changes preserve the plan's automation goal without turning the first live waves into an unnecessarily broad destructive migration.