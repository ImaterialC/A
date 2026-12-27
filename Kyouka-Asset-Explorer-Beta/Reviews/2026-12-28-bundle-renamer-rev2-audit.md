# Rev 2 audit of canonical bundle naming and reuse

**Request changes before coding.** Keep two sequential PRs. PR A should own one preview, execution and recovery contract that the CLI can exercise independently. PR B should present that contract without choosing files again. The main risk is a successful rename that users cannot undo.

Reviewed [Lead’s Rev 2 at 517fad41](https://github.com/ImaterialC/A/blob/517fad41df18e22b05cb84e4d094c18acbee78ef/Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) on December 28, 2026. Line numbers for the proposal refer to that snapshot. The [brief](../Plans/2026-12-28-bundle-renamer-review-brief.md) tracks decisions. The corrections below are recommendations.

## Evidence and scope

Live `origin/main` matched [b675ad00, v1.0.151](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/__init__.py#L1) after PR #204. Local `main` was `939f8ca4`, so the review used the pinned Git objects. GitHub reported no open PRs, open issues #96 and #170, and [Windows and Ubuntu validation passed](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52175980757). Five checks succeeded and two cleanup jobs were skipped. These results cover the baseline only.

The [wishlist](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md) and [batch workaround](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/rename_plugin_bundles.bat#L152-L205) were unchanged from `5f1eed06` and `632f3d6d`. This was a static source and test review. No local suite, live game files, plugin, crash simulation or native Tk session was run.

## PR A blockers

### 1. The POSIX fallback can replace someone else’s file

Rev 2 lines 101–106 and 170 share the same unsafe primitive across Apply, Revert and copy publication. If a link fails and a second writer creates the target after `exists()`, Unix rename can replace it. Windows `os.rename` already rejects an occupied destination. [Python rename semantics](https://docs.python.org/3.12/library/os.html#os.rename).

- Keep Windows rename. On Linux, an optional native `RENAME_NOREPLACE` adapter gives a single operation where supported. For the portable link approach, create the new name exclusively, then remove the old name. This has a two-name interval. If neither safe option works, report unsupported and preserve the source. Drop the check-then-rename fallback. [Linux rename](https://man7.org/linux/man-pages/man2/rename.2.html) and [link](https://man7.org/linux/man-pages/man2/link.2.html).
- If unlink fails, never blindly delete the destination. Another process may have replaced it. Preserve evidence for recovery. Distinguish publishing a private staged copy from linking the archive itself.
- Treat case-folded sibling checks as a preview policy. Recheck before mutation, including dangling links. On a case-sensitive filesystem, exclusive creation only arbitrates the exact name. A root lock cannot control other programs or overlapping roots.

### 2. Persist the undo record before names change

Lines 109–144 lock only the final journal write. A process exit after the first move bypasses `finally`. A full disk, corrupt journal or failed lock can also leave a moved file without an undo entry. Two writers can select different meanings of “latest.” [The existing helpers](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/config.py#L31-L73) provide a persistent blocking lock and a temporary sibling. The caller owns publication and durability.

**Keep versioned JSON for the first release.** It is easy to inspect and avoids a second database. Add a bounded pending transaction to the journal. A single write before and after the batch avoids rewriting the entire history per row. Consider SQLite if large histories become common. It still needs recovery across filesystem moves.

1. Preview reads only. On mutation, serialize from journal load through final commit. Support cancellation while waiting or fail promptly as busy. Retain the persistent lock file. Refuse an invalid, unknown or oversized journal and preserve it for inspection.
2. Validate unique batch IDs, ordered entries, exact mode, both relative paths, same parent, allowed family mapping, positive size and digest. A fabricated in-root `.cdb` → `.unity3d` pair passes containment alone. Treat the journal as untrusted input, even with a matching digest.
3. Before moving anything, check the actual serialized size of history plus pending data. At 100,000 entries a 16 MiB cap allows under 168 bytes each before history. The sample paths, fields and full SHA-256 can exceed that. Reject before mutation and suggest a smaller selection. Write intent with action, batch, identities and hashes. Flush, sync and atomically replace the journal, syncing its directory where supported.
4. Revalidate each source and destination, then move. On cancellation stop between safe steps, finalize completed rows and report the batch ID. Keep unresolved undo entries. If publication fails, block new mutations until recovery. Avoid deleting the last recovery evidence before completion.

| Observed after interruption, in operation direction | Recovery proposal |
|---|---|
| Only original exists with expected identity | No completed move. Require a new preview to retry. |
| Only target exists and matches recorded identity and bytes | Record the move or finish the corresponding undo. |
| Both names, neither name, changed identity or uncertain evidence | Preserve both paths as found, report the conflict and require review. Never infer ownership from equal content alone. |

### 3. Bind both interfaces to the exact preview

Lines 67–75, 132–136, 217–225 and 249–253 allow Apply without a prior plan. Comparing root and mode misses an added file. Previewing batch A then reverting “latest” after batch B arrives can undo B.

**Proposed contract.** Return a deterministic preview ID over the action, root identity, mode, selected batch and journal generation, ordered endpoints, statuses and source fingerprints. Include the ID in text and JSON. Require `--apply --preview-id ID` for either CLI action. Resolve the default batch during preview and pin it. A digest detects drift, it does not authenticate the operator.

Keep the frozen plan in the GUI controller. Revalidate under lock and recheck identity and bytes immediately before each move. A stale or incomplete preview cannot authorize new work. Report any completed subset if drift occurs mid-run. Never silently rescan and apply a larger set. Preserve the proposed rule that both sides of a many-to-one collision are skipped.

### 4. Inventory search can return the previous path

Line 146 conflates identity with location. [AssetInventory](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/asset_inventory.py#L191-L208) stores `local_path` and SHA-256 separately from its four-column unique key. [Upsert](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/asset_inventory.py#L676-L689) can refresh the path, but [freshness checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/asset_inventory.py#L778-L876) ignore it. Both [inventory-only](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L2712-L2752) and [pipeline indexing](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L3397-L3438) can skip that upsert.

For example, normalize `0000011.unity3d`, index `storydata_0000011.unity3d`, then revert. [Search](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/asset_inventory.py#L907-L911) can still return the missing prefixed path. [BundleContentIndex](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/bundle_content_index.py#L348-L360) uses manifest identity and digest evidence. Preserve its raw path.

**Recommended scope change.** Allow an inventory-owned method in `src/asset_inventory.py`. Update only an existing, trusted output inventory and only rows matching the previous absolute path, measured size and SHA-256. Change just the local path, in either direction. Verify row counts and preserve pending reconciliation on failure. A database failure after a move must leave undo usable and report partial completion.

Bind the inventory explicitly to the known output root. An arbitrary archive or forced subfolder does not establish that relationship. Never search ancestors for a database or instantiate [the initializing constructor](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/asset_inventory.py#L146-L175) in preview. For standalone CLI use an explicit inventory root when needed. If the six-file limit stands, disclose stale search results and mark reconciliation incomplete. An ordinary repeat scan is insufficient.

[Local failure keys](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/failed_task_store.py#L39-L52) also contain paths. Preserve unresolved tasks and flag affected paths. Never retarget a retry by basename or lose its filter, literal flag or profile.

## PR A integration findings

### Scan boundaries and naming

The BAT’s two prefix rules match the proposal. [AssetBundle.path](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/asset_bundle.py#L170-L185) preserves the CDN basename. [The CLI fixture](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_cli_bundle_json.py#L718-L723) confirms `a/lipsyncothers/assetbundle` for the `lipsyncothers2` manifest. A rename in an archive changes a basename in place. Only reuse materializes the canonical directory.

Call unverified mappings “suggested names.” A prefix alone cannot prove an exact manifest match or plugin compatibility. In forced mode, flag the opposite family and ambiguous inputs. Preserve nonnumeric suffixes such as `storydata_movie_…`. Keep both `love_1413` and `lipsync_love_1413` untouched if they converge.

Lines 34, 82–95 and 159 overstate the helpers. [Path safety](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/path_safety.py#L46-L95) checks syntax and resolved containment. [Atlas](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/atlas_utility.py#L112-L154) adds separate length and component checks. [Raw cleanup](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/raw_cleanup.py#L119-L132) inspects original ancestors before resolution. Apply that pattern to sources, destinations, lock, journal and staging paths. Reject linked roots, in-root redirects, reparse points and ambiguous path spellings. Check the [game markers](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/atlas_utility.py#L524-L528) above the root and prune game directories encountered below it. Inspect the configured path before [resolution](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/config.py#L395-L401) hides aliases.

Use `os.scandir(directory)` with `follow_symlinks=False` on entry checks. Count every visited entry, limit depth, queues, retained warnings and cached digests. Never sort an unbounded directory first. Stop incomplete renames before Apply. A capped reuse search is a reported miss. [Python directory iteration](https://docs.python.org/3.12/library/os.html#os.scandir).

### Verified copy and fallback

**Keep the independent staged copy.** It saves a network transfer, costs a second copy and keeps the archive intact. A hardlink shares later edits and conflicts with [single-link cleanup checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/raw_cleanup.py#L50-L55). Moving consumes the archive. Reading the archive in place leaves callers without the expected canonical file. Offer the separate renamer for users who already have the correct directory.

| Case | Recommended behavior |
|---|---|
| Existing canonical file, ineligible mode, missing positive size or invalid field-2 MD5 | Keep the downloader’s existing policy. No archive walk. Field 3 is a pool token. |
| Missing eligible CDN bundle | Require genuine bundle, safe canonical destination and `.unity3d` endpoints. Exclude overrides, CDB, signatures and media. [The manifest parser](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/manifests/manifest.py#L74-L106) classifies other suffixes as bundles too. |
| Known stripped sibling | Probe it first. Only then build one lazy index per pipeline for relevant sizes. The [default output](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/config.py#L354-L356) is the app directory. Keep the 16-probe limit, deterministic order and cancellation during lock waits and reads. |
| Candidate matches | Copy to a private sibling. Bound bytes, verify copied size and MD5, and compare SHA-256 to the measured source if promising SHA equality. Sync and publish exclusively. Cached metadata alone cannot authorize publication. |
| No match, changed candidate or unreadable candidate | Continue within budget, then use ordinary network acquisition. Report incomplete coverage. Cancel stops immediately without network fallback. |
| Destination appears while publishing | Verify the winner independently. Accept only a safe size and MD5 match. Otherwise preserve it and report a retryable conflict. Ordinary [download promotion](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/downloader.py#L581-L588) can replace it. A staging write failure should also surface directly. |

Rev 2 names both `find_and_materialize` and `try_reuse_into`. Pick one API with explicit miss, hit, conflict, cancellation and error outcomes. The proposed constructor exposes extra roots, but no caller supplies them. Limit the initial user promise to `output_dir` unless an archive input is added.

### Pipeline effects that need tests

- Put reuse inside [the worker’s exception handling](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L3136-L3168). Preserve `download_meta_lock`, translate cancellation into the existing download cancellation path, and return `skipped` only after verification. [JSON](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L305-L318) infers `reused_cache` from status and metadata. [Summary handling](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L4359-L4380) schedules conversion and keeps the copy out of cleanup. A hit adds no HTTP activity. Other concurrent transfers may still be active.
- [Content filtering](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L3261-L3345) removes some fresh nonmatches. A reused copy takes the retained branch. Keep it, identify it as a local copy in logs and test that neither source nor copy disappears. Verify conversion failures remain retryable.
- [Changed Delta targets](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/gui.py#L6103-L6118) force Redownload. Preserve that. [Missing conversion retries](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L2273-L2298) force Skip even under a different user selection. Saved metadata may describe an older version. Recommend allowing reuse only for the exact saved target with complete evidence and labelling its provenance. If fresh evidence is required, bypass reuse for that retry. Keep [local conversion](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/dataminer.py#L2191-L2206) offline.

### CLI and wording

Use the two proposed action names and preview by default. Validate raw tokens before [version handling and Atlas dispatch](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/cli.py#L1993-L2003). Reject abbreviated operations, duplicates, blank values, orphan modifiers and mixed commands, including explicit defaults and `--flag=value`. Preserve existing invocations. Cover all new flags in [launcher routing](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/priconne_asset_extractor.py#L166-L180) and the [missing requests branch](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/priconne_asset_extractor.py#L52-L81). The [package imports Dataminer](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/__init__.py#L3-L5) which reaches [requests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/version_finder.py#L12). A stdlib core alone cannot promise a dependency-free launcher.

Propose exit 0 for a complete preview with classified skips or a clean execution, 1 for partial or failed execution, 2 for usage errors on stderr, 130 for cancellation. Define counts for applied, reverted, conflicted, unresolved and remaining rows. Emit a single UTF-8 JSON line for runtime outcomes in JSON mode, including partial results and cancellation. Keep diagnostics on stderr.

[The checkbox](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/ui/download_right_panel.py#L1492-L1500) also controls [sound](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/files/sound_file.py#L110-L125) and [movie](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/files/movie_file.py#L86-L99) names. Keep Flatten suggestions and manual overrides.

**Label** — Prefix extracted files with source name

**Tooltip** — Adds `<source>__` to extracted files such as PNG, WAV and MP4 to help avoid name collisions. Raw .unity3d, .awb and .usm filenames stay unchanged.

## PR B findings

**Keep Options placement, revise the tests.** Lines 241–245 preserve alias positions 0, 1 and 3. [The menu test](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_completion_popup_and_tray.py#L495-L518) also pins Folder at 5, a separator at 6 and Exit at 7, with tooltip lookups. [The busy test](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_gui_settings_and_presets.py#L374-L400) uses a fixed dictionary and expects exactly two disabled entries. Adding the third label can raise `KeyError` [during the mock lookup](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/gui.py#L6434-L6442). Assert the full new order, separators, tooltip behavior, invocation guards and restoration of prior states.

**Give the controller ownership of each preview.** Let the dialog emit immutable requests and receive plain rows. Bind callbacks to a live dialog instance, request generation, operation and batch. Invalidate on edits, disposal, a new preview or mutation. A stale callback must never re-enable Apply. Use bounded pagination or a fixed row window with totals and navigation. Adding 200 rows per tick still retains up to 100,000 Treeview rows.

**Keep cancellation reachable.** Use [the background runner](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/gui.py#L6549-L6566) and [Atlas callback pattern](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/gui.py#L8402-L8427). A modal grab must not block the only Cancel control. [Completion handling](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/gui.py#L6827-L6853) gives only Atlas special treatment for a late Cancel. Use the final rename outcome so a committed batch stays successful. Mid-batch cancellation must show completed counts and the undo ID even after the dialog closes.

## Evidence required before promotion

| Gate | Cases to add or extend |
|---|---|
| File operations | Windows and Linux destination race, unsupported link, interrupted unlink, full disk before and after movement, concurrent writers, changed source, journal overflow, corrupt IDs, nested game, redirects and tampered CDB paths. Test Apply and Revert symmetrically. Extend [path safety](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_path_safety.py#L42-L70). |
| Inventory | Index, move, search, undo and search again with unchanged bytes. Preserve unrelated rows. Exercise locked and absent databases, stale hashes and a repeat reconciliation. Extend [inventory tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_asset_inventory.py#L159-L181). |
| Pipeline | No scan on bypass, probe cap, late winner, mixed HTTP, profile rejection, disabled conversion, failed conversion and exact retry context. Extend [pipeline](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_pipelined_dataminer.py#L134), [reliability](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_download_reliability.py#L1150) and [CLI sync](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_cli_bundle_json.py#L635). |
| Interfaces | Direct and legacy CLI, no preview writes, stale tokens, JSON and exit codes, missing dependencies, import isolation, late callbacks, cancellation, closed windows and native Windows 980×680 at Tk scaling 2.0. Extend [Atlas CLI coverage](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_atlas_cli.py#L45-L102) and [media prefix tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/tests/test_wave1_skel_and_flatten.py#L416). |

Keep the existing separation between coding and Chores. Recalculate the patch from live main for each PR. Update the owning capability and ledger entries after validation. Verify the full suite, import and language checks, Windows and Ubuntu CI on each PR head and merged main. Versions 1.0.152 and 1.0.153 are conditional. If inventory repair needs separate approval, keep that decision visible before claiming full wishlist coverage.
