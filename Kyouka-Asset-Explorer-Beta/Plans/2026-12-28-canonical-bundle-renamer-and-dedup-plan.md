# Canonical bundle renamer and verified local reuse — proposed Rev 3

Review of [Lead’s Rev 2 at 517fad41](https://github.com/ImaterialC/A/blob/517fad41df18e22b05cb84e4d094c18acbee78ef/Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) for the December 22 wishlist. See the [source audit](../Reviews/2026-12-28-bundle-renamer-rev2-audit.md) for evidence and the [brief](./2026-12-28-bundle-renamer-review-brief.md) for decisions. This is a design for review. Implementation and release are separate work.

- **Date:** 2026-12-28
- **Source baseline** — [v1.0.151 at b675ad00](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/b675ad007ebdabd4d91d559647261c91936d10e9), after PR #204.
- **Source Wishlist & Audited Commits:**
  - Durable Wishlist Spec: `docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md` (`5f1eed06`)
  - Legacy Batch Workaround: `rename_plugin_bundles.bat` (`632f3d6d`)
- **PR A** covers the offline renamer, inventory reconciliation, local reuse in Dataminer, standalone CLI and extracted filename wording.
- **PR B** adds the Options dialog after PR A merges. Recalculate each patch from live main. Only uninterrupted delivery would yield 1.0.152 and 1.0.153.
- **Decisions confirmed during review** — Include `src/asset_inventory.py` in PR A. Allow verified recovery of missing CDN conversion inputs against the original saved version. Other design refinements below are proposals.

## 1. What users can do

1. **Normalize names in place.** Preview and explicitly confirm suggested legacy names. For example, rename `0000011.unity3d` to `storydata_0000011.unity3d` in the same folder. Undo a recorded batch after checking the file’s identity and bytes. Prefix inference alone cannot establish CDN provenance or plugin compatibility.
2. **Avoid a second download.** In eligible Skip jobs, restore the canonical path from a verified local file under `output_dir`. An independent copy costs disk space and lets the original survive changes and cleanup. A rename does not reorganize directories. Extra archive roots have no user-facing caller in this proposal.
3. **Understand the prefix setting.** The checkbox controls extracted outputs. It leaves raw filenames unchanged.

### Boundaries

- Preserve raw bytes. Never repack, deploy, edit the game, or use a hardlink to the archive as a reusable copy. Exclude CDB, signatures and non-bundle inputs from both operations.
- Validate both original and resolved paths. Inspect each component before resolution for symlinks, junctions, other reparse points and ambiguous spellings. Apply this to input and output trees, inventory, lock, journal and staging paths. Use `validate_output_path_component` and `resolve_output_path` for syntax and containment. Add explicit platform length checks as in Atlas.
- Reject a root inside a game installation. Check ancestors and prune nested game trees using the Atlas markers (`UnityPlayer.dll`, `GameAssembly.dll`, `princessconnectredive_data`, `priconner_data`). Recheck at use. Preserve original configured path information where resolution would hide aliases.
- Keep core logic headless with standard library and lightweight project helpers. Keep GUI, image, Unity and HTTP imports out of the new core modules. Preserve G-09 and zero raw Japanese characters in touched source and tests.
- Leave `rename_plugin_bundles.bat`, existing CLI commands and JSON contracts intact. Preserve failed task keys. Report affected paths without redirecting local retries by basename.

## 2. PR A — core, pipeline and interfaces

### Files Strictly In Scope (PR A — Smart Agent Coding Pass)
1. `[NEW]` `src/bundle_renamer.py`
2. `[NEW]` `src/local_bundle_reuse.py`
3. `[MODIFY]` `src/dataminer.py`
4. `[MODIFY]` `src/cli.py`
5. `[MODIFY]` `priconne_asset_extractor.py`
6. `[MODIFY]` `src/ui/download_right_panel.py` (label and tooltip text only)
7. `[MODIFY]` `src/asset_inventory.py` (verified local path updates for Apply and Revert only)

### Files Strictly Out of Scope (PR A)
- `src/gui.py`, `src/ui/*` (other than the 2 wording blocks in `src/ui/download_right_panel.py`), `src/atlas_utility.py`, `src/cli_json_reports.py`, `src/downloader.py`, `src/raw_cleanup.py`, `src/bundle_content_index.py`, `src/db_updater.py`, `src/cdb_*`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent**.

### 2.1 Renamer and undo

#### Constants & Frozen Data Model
- `BUNDLE_RENAME_JOURNAL_FILENAME = ".kyouka_bundle_rename_journal.json"`
- `BUNDLE_RENAME_JOURNAL_SCHEMA_VERSION = 1`
- `BUNDLE_RENAME_JSON_SCHEMA_VERSION = 1`
- `VALID_RENAME_MODES = ("auto", "storydata", "lipsyncothers")`
- `MAX_RENAME_SCAN_ENTRIES = 100_000`
- `MAX_JOURNAL_BYTES = 16 * 1024 * 1024`
- Use immutable `PlannedRename` and `RevertEntryPlan` rows with relative endpoints, family, status, reason, measured size, SHA-256 and stable file identity for actionable sources. Keep evidence for skipped rows when available.
- `RenamePlan` and `RevertPlan` include action, canonical root and its identity, inventory binding, mode, selected batch, journal generation, ordered rows, counts, bounded warnings and completeness. Compute a deterministic `preview_id` over these inputs using a stable encoding. Exclude volatile display text, timestamps of the preview and internal lock artifacts. A digest detects drift. It grants no authority over a path.
- `RenameReport` carries the plan ID, operation, dry-run flag, root, mode, batch and journal references, outcome, counts, bounded execution rows, warnings and errors. Include schema and application versions in JSON. Distinguish planned, completed, skipped, conflicting, unresolved and remaining rows.

#### Naming and scan policy

Accept regular, nonempty `.unity3d` files only, with a case-insensitive suffix. Ignore internal files and staging artifacts. Use the BAT’s prefix rules. Flag ambiguous or opposite-family inputs in forced mode and skip them. Preserve nonnumeric suffixes.

1. **Validate the root.** Require a nonempty path to an existing directory that passes all boundary checks.
2. **Bounded walk.** Use `os.scandir(directory)` and pass `follow_symlinks=False` to entry checks. Budget all visited entries before sorting. Bound depth, queued work and diagnostics. Order results by relative POSIX path. An incomplete or cancelled scan cannot authorize Apply.
   - Auto scans `<root>/a/storydata` and `<root>/a/lipsyncothers` as their respective families. Report missing directories and reject linked directories.
   - Forced mode scans the selected root recursively as `storydata` or `lipsyncothers`.
3. **Apply the prefix once.**
   - For `storydata`
     - `name.casefold().startswith("storydata_")` → `status="already_canonical"`.
     - Else → `new_name = f"storydata_{name}"`.
   - For `lipsyncothers`
     - `name.casefold().startswith("lipsyncothers_")` → `status="already_canonical"`.
     - Else if `name.casefold().startswith("lipsync_")` → `new_name = f"lipsyncothers_{name}"`.
     - Else → `new_name = f"lipsyncothers_lipsync_{name}"`.
   - Validate the proposed component and destination under the path rules above. Mark violations `skipped_unsafe`.
4. **Detect collisions.** Count every sibling, including dangling links. Reserve names by case-folded parent and basename. Skip occupied targets. If `love_1413.unity3d` and `lipsync_love_1413.unity3d` map to the same name, mark both as collisions and leave both untouched.

#### Exclusive file operations

Apply, Revert and staged copy publication share `_rename_no_clobber`. Recheck source identity, bytes, parent and folded sibling names immediately before mutation. On case-sensitive filesystems exclusive creation protects the exact spelling only. Locks coordinate cooperating writers at the same root. External writers and overlapping roots can still race.

- **Windows** — Use `os.rename` and handle an occupied destination as a conflict.
- **POSIX** — Use a supported exclusive rename or link the verified source to a new name exclusively, then unlink the old name. The link method briefly exposes two names. For copy publication only the private stage may be linked. If exclusive publication is unavailable, stop and preserve the source. Never fall back to a check followed by ordinary POSIX rename.
- If unlink fails, preserve both names and record the conflict. Avoid deleting a destination that another writer might have changed. A second name on a staged copy also requires cleanup or a reported partial result.

#### Preview, execution and recovery

1. **Preview is read-only.** Create no lock, configuration, journal, staging file or database. Select a concrete batch during Revert preview, defaulting to the latest committed batch. Return its ID and the preview ID. Load the same immutable plan for execution or reconstruct and compare its ID. Never execute from root and mode alone.
2. **Serialize every mutation.** Use a persistent lock for this root from journal load through final commit. Provide a bounded busy response or cancellable waits. The blocking helper in `src/config.py` alone cannot provide cancellation. Under lock recheck the entire preview before writing. Reject drift, including a different latest batch, without moving anything.
3. **Validate journal version 1.** Use root-relative `.kyouka_bundle_rename_journal.json` with `schema_version`, `generation`, ordered `batches`, nullable `pending` and pending inventory repairs. Each batch stores a unique ID, UTC creation time, mode and ordered entries. Each entry stores relative source and destination, family, size, SHA-256 and file identity. Validate types, uniqueness, same parent, scope, suffix, exact mapping and containment in both directions. Refuse corrupt, unknown or oversized history intact. Treat every journal path as untrusted.
4. **Persist intent before moving.** Store the action, batch, preview ID and affected entries or references in `pending`. Preflight serialized UTF-8 sizes including history, pending data and the largest final state with repairs. A 100,000-entry scan may exceed 16 MiB. Refuse an oversized transaction before mutation and advise a smaller scope. Write via a private sibling, flush, sync, replace only the owned journal and sync the directory where supported.
5. **Execute reviewed rows only.** Apply moves eligible rows. Revert walks the selected batch in reverse. Keep missing, occupied, changed, unsafe or failed rows unresolved. Stop on cancellation or unexpected drift between safe steps. Finalize completed rows and return their counts and batch ID even when interrupted. Enter recovery if final publication fails.
6. **Recover before further mutations.** Show recovery evidence in read-only preview. Require explicit confirmation of the reviewed recovery before changing the journal. In the pending operation’s direction, an unchanged original alone means no move. A matching target alone with the recorded identity and bytes means the move completed. If both names exist, neither exists or identity is uncertain, preserve the evidence and report a conflict. Reconcile the proven subset, then require a fresh preview for further moves.
7. **Keep undo evidence.** Retain unresolved rows and outstanding inventory repairs even for the last reversed entry. A committed empty journal may retain the generation. Keep the lock file.

#### Inventory reconciliation in PR A

- Bind a known output root explicitly. In the GUI use the configured output root for selections within it. In the CLI allow `--inventory-root DIR` for the output tree containing the selected directory. Include this binding in the preview and validate it again on recovery. Never discover a database by walking ancestors or trust an arbitrary journal-supplied database location. Report when reconciliation is unavailable.
- If the CLI selection itself contains an inventory and the binding is missing, flag it during preview and require an explicit output root before execution. Keep standalone archives without an inventory usable. A later Revert of a bound batch requires the same validated binding.
- Use an existing `.kyouka_asset_inventory.sqlite3` only. Skip an absent database. Preview never constructs an initializing `AssetInventory`. Use a method in `src/asset_inventory.py` that cannot create or migrate the database.
- Match the previous absolute path, `actual_size` and `local_sha256`. Verify affected row counts in a transaction and change only `bundles.local_path`. Preserve manifest identity, object metadata, unrelated copies and the raw path in `BundleContentIndex`.
- If the move succeeds and the update fails, report partial success. Retain a pending repair and the undo record. Recheck file evidence before retrying the update. Recognize an already updated row and never repeat the move for a database retry.

### 2.2 Verified reuse and retry behavior

#### Eligibility and copy

Inside `Dataminer._run_pipeline`, use one lazy `LocalBundleReuseIndex` per eligible pipeline. Call `try_reuse_into` inside the existing `_download_item` exception handling before network acquisition. Keep the existing target ID and metadata handling.

| Situation | Result |
|---|---|
| Effective mode is Redownload or Skip Any, including a forced Redownload for changed Delta targets | Bypass reuse entirely. |
| Existing canonical file, unsupported kind, local override, invalid size or missing field-2 MD5 | Preserve existing acquisition policy without an archive walk. Refuse unsafe paths or redirections. |
| Missing genuine CDN AssetBundle in effective Skip mode | Require safe canonical `item.path`, regular `.unity3d` candidates, positive declared size and 32 hex digits in `content_md5`. Field 3 is the pool token. |
| Miss, unreadable candidate, changed source or exhausted search | Try within budget, report incomplete coverage where relevant and allow normal CDN recovery on a miss. |
| Destination appears during publication | Independently verify safe type, size and MD5. Accept a verified winner. Preserve a mismatched winner and return a retryable conflict. |
| Cancellation, staging write failure or unsafe publication | Stop. Propagate cancellation or a retryable failure without falling through to a downloader that could overwrite the destination. |

1. Probe the known stripped sibling first. For `storydata_0000011.unity3d` try `0000011.unity3d`. For `lipsyncothers_lipsync_love_1413.unity3d` try `lipsync_love_1413.unity3d` and `love_1413.unity3d`.
2. Build the size index under a cancellable lock only if needed. Search `output_dir` once, with the same path and traversal guards as the renamer. Cap at 100,000 visited entries and 16 distinct probes per target including siblings. Prefer same directory, then same filename, then other equal-size candidates in stable path order. Bound the cache. Never treat cached metadata as proof.
3. Verify size and manifest MD5, then stream to a private sibling in bounded chunks. Verify copied size and MD5 against the manifest and SHA-256 against the measured candidate. Check cancellation during reads and before publication. Sync and close the stage, publish exclusively and clean up only owned temporary files. Keep the source intact.
4. On a verified hit, log local provenance, write `download_meta[id(item)] = (item_mode, None)` under `download_meta_lock` when recording sync results, and return `(kind, item, "skipped", "")`. Count no network download or HTTP activity for this item. Other concurrent transfers may remain active. Keep existing `reused_cache` JSON semantics and test the size and MD5 flags.
5. Preserve filtering and conversion. Keep both original and copy through raw cleanup, content-profile rejection and conversion failure. Retain unresolved failures and disabled per-type work. A valid raw file is independent of conversion success.

#### Approved recovery of the original version

A conversion that failed on version 100 can lose its raw file after version 101 appears. If a local copy matches the saved version 100 evidence, restore it to the canonical target and retry conversion. A same-name version 101 file with different bytes cannot satisfy the retry.

- The [missing CDN conversion branch](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L2273-L2298) forces Skip. Permit reuse for a genuinely absent raw bundle on this path even if the selected download mode differs. Leave existing but invalid files to the normal recovery policy. Change the initial log to describe recovery without claiming a network transfer in advance.
- In `src/dataminer.py`, check the original grouped failure records before the [retry planner](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/retry_planner.py#L117-L155) can substitute `local_path`. Require a complete and unambiguous match on saved kind, `raw_path`, manifest name, truth version, pool token, positive exact size and valid field-2 MD5. Pass explicit retry eligibility into the pipeline. A rebuilt path alone cannot establish provenance.
- Apply the same copy checks as a normal hit. Log the original version and local source. Never substitute the latest manifest or use a basename as identity. On incomplete evidence or a miss, preserve existing CDN recovery for the saved target. Cancellation and unsafe publication still stop recovery.
- Keep the saved File Filter, literal flag and content profile. Preserve per-type conversion switches, paired download retry suppression and unresolved tasks. Local-only conversion retries remain offline.

### 2.3 Extracted filename setting

Only change the two wording blocks in `src/ui/download_right_panel.py`. Keep `quick_prefix_filenames_var`, `quick_prefix_filenames_check`, Flatten suggestions, manual overrides and imports unchanged.

**Label** — Prefix extracted files with source name

**Tooltip** — Adds `<source>__` to extracted files such as PNG, WAV and MP4 to help avoid name collisions. Raw .unity3d, .awb and .usm filenames stay unchanged.

### 2.4 Standalone CLI and launcher

- Use one action, `--normalize-bundle-names DIR` or `--revert-bundle-names DIR`. Preview by default. Allow `--bundle-family {auto,storydata,lipsyncothers}` for normalization only, `--batch-id ID` for Revert only and optional `--inventory-root DIR` and `--json` for either.
- Print the preview ID in text and JSON. Require `--apply --preview-id ID` together with the same inputs for mutation. A Revert preview selects and displays a batch. Revalidate that exact choice. If a pending transaction takes precedence, label the preview as recovery only. Confirming that ID may reconcile only that transaction.
- Validate original arguments before version shortcuts, Atlas dispatch, settings load or prompts. Reject blank values, abbreviations, duplicates, orphan modifiers and mixed operations even with explicit defaults or `--flag=value`. Preserve existing command behavior outside the new group.
- Cover all new options in `priconne_asset_extractor.py` headless routing, including equals syntax and missing-`requests` JSON errors. No network, configuration writes, GUI, UnityPy or PIL imports for these operations. The current package import chain still requires requests.
- Return 0 for complete preview with classified skips or clean execution, 1 for partial, incomplete or failed work, 2 for usage errors on stderr and 130 for cancellation. With `--json` emit one UTF-8 runtime report line on stdout including partial or cancelled results. Send diagnostics to stderr.

## 3. PR B — Options dialog after PR A merges

The coding scope is `src/ui/bundle_renamer_dialog.py` and `src/gui.py` only.

### 3.1 Menu and busy state

Add **Normalize Existing Bundle Names…** after the separator following Reload Aliases. Keep alias entries at 0, 1 and 3. With one inserted command, Normalize is 5, Open Output Folder is 6, the following separator is 7 and Exit is 8. Update tooltip lookups and affected tests. Add the label to `_busy_locked_options_entries`, guard invocation while busy and restore previous states.

### 3.2 Dialog and controller

- Keep `BundleRenamerDialog` limited to stdlib, Tk/ttk and existing palette and scroll helpers. Exclude GUI controller, backend, config, Unity and other heavy imports, including type-checking imports. Exchange frozen requests and plain result rows.
- Default to the output directory. Provide Browse, Auto, forced family choices, Preview Renames, Apply Renames, Preview Revert and Revert Last Batch. Show batch, inventory coverage and any recovery-only action clearly. Require explicit confirmation of that action.
- Keep the immutable plan in `src/gui.py`. Bind responses to dialog instance, request generation, action, inputs, preview ID and concrete batch. Invalidate on input edits, new previews, mutation or disposal. Enable execution only for a matching complete preview with actionable rows. Ignore stale callbacks.
- Use a bounded five-column view with Current, Target, Family, Status and Notes. Provide filtering, totals and page navigation with at most 200 rows retained in the widget. Pin actions in view at 980×680 and Tk scaling 2.0.
- Run operations via `_run_in_background(..., show_log=False, pipeline_mode=False)` and `RunCancellation`. Keep Cancel reachable during modal work. Surface completed counts and undo ID even if the dialog closes. A late cancel must preserve an already committed result. Dispose idempotently on Escape or destruction and remove traces and scheduled callbacks.

## 4. Verification and delivery

The [audit’s verification matrix](../Reviews/2026-12-28-bundle-renamer-rev2-audit.md#evidence-required-before-promotion) supplies the detailed cases. These are future gates. Baseline CI does not verify this proposal.

Keep Lead’s role split. The PR A coding report belongs at `Kyouka-Asset-Explorer-Beta/Reports/2026-12-28-bundle-renamer-pr-a-implementation-report.md` in A. Use `[HANDOFF: READY FOR TESTING & CHORES]` for each coding handoff. Under the proposed release workflow, Chores handles source commits, push, PR creation and squash merge once required checks pass.

1. **Coding handoff.** When assigned, isolate PR A in `D:\Kyouka-renamer-a` on `feat/canonical-bundle-renamer-and-reuse` at the reviewed base. Recheck drift before coding. Start PR B in `D:\Kyouka-renamer-b` from merged main. For each pass limit changes to the source allowlist and at most one `py -3.12 -m py_compile` check. Stop before tests, source commits or release work. Publish the separate testing handoff in A.
2. **PR A checks for Chores.** Add focused offline renamer and reuse tests. Cover exclusive publication on Windows and Linux, interrupted moves, pending recovery, corruption, journal limits, race winners, stale previews, cancellation and CLI routing. Extend inventory tests for search after Apply and Revert, equal-byte copies, missing or locked databases and repeat repair. Exercise pipeline, cleanup, JSON, media wording and import isolation.
3. **Retry regression for Chores.** In `tests/test_download_reliability.py`, save a version 100 failure and expose different version 101 bytes. Assert a verified original restores without HTTP and conversion receives its exact saved settings. Cover wrong MD5 at equal size, missing original raw path, incomplete identity, fallback once, paired retry suppression, cancellation and another failed conversion. Confirm local-only retries stay offline.
4. **PR B checks for Chores.** Add dialog tests and extend `test_completion_popup_and_tray.py`, `test_gui_settings_and_presets.py` and the alias menu tests. Cover order, tooltips, busy state restoration, stale callbacks, bounded pages, cancellation and disposal. Run native Windows Tk layout and keyboard smoke at the target dimensions.
5. **Promotion gates for each PR.** Chores owns focused and full discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`, compile/import checks, Ruff, G-09, zero-JP, versioning and owning docs. Recalculate the patch from live main and update `src/__init__.py`, README and LEDGER together. Update implementation status and relevant ledger sections. Verify Windows and Ubuntu CI and applicable publishing checks on the exact PR head and verify merged main before proceeding. Follow the separately authorized delivery workflow.
