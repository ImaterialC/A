# Quria JP Master DB and texture sync

Translators can check for new JP units and fetch missing Name and Serif textures without leaving Quria. Kyouka handles the CDN, DB update and extraction.

**Working assumption from the project owner.** Published JP textures stay the same. A release can add a unit or a variant for an existing unit. A new TruthVersion never triggers a refresh of a healthy PNG. Quria does not need a history of bundle hashes, pixel comparisons or a list of upstream replacements.

## What happens on startup

- Start a background check after the GUI opens. Run Kyouka with `--update-master-db --check-only --json`. Keep local editing available and discard late results if the user switches sources. The proposed CLI equivalent is `quria jp check`.
- Compare the expected Name and Serif files for the active DB's recorded TruthVersion with the files in `sources.jp_textures`. Check both families even when the DB is current. A local deletion can leave a gap at the same version.
- Report remote availability separately from local coverage. Use a previously confirmed inventory for the same JP version when offline. If the version or expected list is unknown, say coverage is unverified. Never label an offline fallback or a saved version pin as proof of the latest JP version.
- Offer **Update JP sources** when the DB needs an update or a file needs repair. Checking alone never downloads textures or replaces the DB.

## What happens after opt-in

The GUI action and proposed `quria jp sync` command share a single workflow.

1. **Preflight.** Keep the Kyouka launcher and working directory in a separate Quria `kyouka_sync` section. Use the configured interpreter and `shell=False`. Confirm the official CDB provider and matching DB path. Read `kyouka_config.json` without saving it. Verify image conversion, default or PNG format, no flattening and no filename prefix. Explain any conflict before changing files.
2. **Update only if needed.** Pause conflicting work, close all Quria SQLite handles and prevent new readers during replacement. Invoke `--update-master-db --json` only when required. After Kyouka exits, check the active DB, including on failure. Validate status, path and actual TruthVersion before selecting textures.
3. **Fetch only gaps.** Use the official inventory for the active version. Select exact literal bundle names for missing `chara_name_*` and `chara_serif_*` PNGs. Skip the texture command if the set is empty. Use Kyouka's `--mode skip` with conversion and `--content-profile images` directly in `sources.jp_textures`. Reuse good cached bundles. Check existence and decoding only for outputs from this job.
4. **Refresh.** Rescan both JP folders and refresh source checks and previews. Preserve drafts, QC files and the four English folders. The proposed UI shows a short result such as **1 Name and 3 Serif textures added**. Keep Run Pipeline available without restarting.

For example, if only one published Serif variant is missing and the DB is current, fetch just that variant. A second sync with the same files should perform zero DB replacements, bundle downloads and conversions.

## File presence and repair

**Check file presence only.** On the first check and all later checks, compare expected PNG paths with files in the active JP folders. Skip existing files without opening, hashing or re-extracting them. Complete coverage means every expected file is present. It does not certify image integrity.

**Handle corruption when encountered.** If normal use reveals a corrupt PNG, identify the file and offer a targeted repair even though it exists. A permissions error or a locked file calls for an access warning. Never delete or replace a file based on an access error.

**Keep hybrid extraction for repairs only.** A missing file goes directly into the JP folder. If an existing PNG is known to be corrupt, [skip mode](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/files/bundle_file.py#L361-L375) would preserve it. Extract that item into a clean temporary folder, verify the output and replace only the damaged file. Reuse a valid bundle or download it again if it fails integrity checks.

**Retry according to cause.** Let [Kyouka](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/downloader.py#L571-L615) handle transient retries. Notify the user if connectivity is lost and offer to resume missing items. Retry conversion from a good bundle. Check the request and version if an expected selection matches nothing. Keep validated files, stop on cancellation and never delete files based on an exit code alone.

## Kyouka v1.0.148 is available

[PR 203](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/939f8ca4fc2b9506e47e7f099f1562b11b55aa23) shipped both [JSON interfaces](../Comms/2026-12-27_Lead_Kyouka_Reply_Texture_Inventory_JSON.md). Apply the [CLI correction and exact bundle list contract](../Comms/2026-12-27_Lead_Kyouka_Erratum_And_Unified_v1_0_148_Contract.md). The CLI accepts `--content-profile images`. Use UTF-8 for the child process and both streams. The default Windows CP932 encoding failed on help text locally.

**Read-only evidence.** With Python 3.12 and UTF-8, the DB check returned schema 1, `official_cdb`, `up_to_date` and current and previous TruthVersion `10071920`. The inventory for that version returned exit 0, `ok`, `complete=true` and 1,646 entries. These observations cover the read interfaces only. The sample version must never become a default. Extraction and DB replacement remain untested here.

## Implementation order

Use three sequential Quria PRs, each based on the latest merged main. Keep the core on stdlib and Pillow, with PySide6 optional. Include tests for each slice and leave patch bumps to the merge workflow.

### PR 1 — Read-only JP check and gap detection

**Deliverable.** Add `quria jp check` with optional `--json` and a shared check service. Put the subprocess adapter and inventory comparison under `src/quria/core/`, config loading in `core/config.py` and command routing in `cli/main.py`. Keep launcher settings in `kyouka_sync` and reuse existing source paths. No GUI import or implicit network calls in unrelated CLI commands.

- Run Kyouka in its own directory with bounded waits, separate stderr and schema checks. Use `application_version` to gate the texture APIs at 1.0.148. Older installations can still report DB status.
- Distinguish installed and remote versions. Use the active DB's recorded version for coverage. Accept only matching, complete inventory results. A missing DB, unknown version, conflicting source or partial response must not appear current.
- Query `--list-bundles --version <active> --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_(?:name|serif)_" --json`. Reuse Quria's Name and Serif filename rules for standard records. Compare the expected paths with local files, preserving variant suffixes. Never assume a fixed variant count per unit.
- Inventory identifies bundles. Only the extraction report confirms actual PNG paths. Keep duplicates and unusual names such as `unit_chara_serif_108401png.unity3d` separate from confirmed gaps. Report unresolved mappings without a recurring download prompt. Use actual output paths from a confirmed extraction when available.

**Acceptance.** Cover first launch, current DB with one missing variant, newer remote DB, offline fallback, old CLI, version mismatch and ambiguous records. An existing unreadable PNG passes the presence check. No image decoding, downloads, conversion or DB writes occur. Compare a read-only Windows smoke run with the actual inventory for that run.

### PR 2 — Explicit sync, selective repair and DB replacement

**Depends on PR 1.** Add `quria jp sync` with optional `--json` using the same service. Recheck paths and capabilities before writes. Keep the SQLite exclusion window around DB replacement in the shared service, with explicit close paths for Name and Serif readers. Prevent overlapping syncs and require other Kyouka writers to be idle.

- On DB update, validate the applied version and obtain its inventory before selecting work. On texture-only repair, skip DB replacement. Stop on a mismatched target, incompatible settings or unverified inventory.
- Write a temporary UTF-8 list of exact missing bundle basenames, one per line. Skip empty lists. Respect the 10,000-entry and 2 MiB limits. Use `--version <active> --manifest "^unit2_assetmanifest$" --bundle-list <file> --output <jp_root> --mode skip --convert --content-profile images --json`. Keep the temporary list outside scanned folders.
- Match `sync_bundles` results to requested names and the expected output root. Check effective settings, conversion outcomes and relative `output_paths`. Treat zero matches, missing reports, policy skips and missing expected output as unresolved. Verify only newly written images. Reconcile files before retrying. Apply the repair rules above to confirmed corruption.

**Acceptance.** In a disposable Windows workspace verify DB replacement with closed handles, one missing variant, a new unit after DB advancement, an empty second sync, a corrupt PNG and a connection loss. Confirm sibling files, Kyouka config, existing drafts and English folders remain unchanged. Exercise cancellation and malformed JSON with fixtures. Never run a broad redownload or a shared failed-task queue.

### PR 3 — Background startup check and one-click PySide6 action

**Depends on PRs 1 and 2.** Wire the shared service into `gui/main_window.py`. Start a separate check worker after the window is visible. Snapshot the configured sources and ignore late responses after edits or shutdown. Keep local work available while checking.

- Show one compact status with the two versions, missing counts and **Update JP sources** when actionable. Run the approved sync in a worker. Prevent conflicting readers and actions during replacement, including config-triggered preflight. Restore controls on every exit.
- Refresh both families, invalidate stale previews and QC results in memory, and show counts or a specific retry action. Keep the existing Run Pipeline button. Surface a targeted repair when normal use detects a corrupt file.

**Acceptance.** Use offscreen PySide6 tests for slow checks, offline startup, changed paths, double clicks, cancellation and cleanup. On Windows, confirm a new unit is available to the next user-initiated Run Pipeline without restarting. Compare GUI counts with the CLI for the same inputs. Verify sync alone leaves draft and QC files intact.

## Why Run Pipeline stays separate

Quria fills the [translation table](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/gui/main_window.py#L1423-L1432) from pipeline decisions. Both [Name](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/modules/name/module.py#L512-L520) and [Serif](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/modules/serif/module.py#L658-L665) clear draft directories on a run. The proposed refresh marks old results stale and leaves that step under the user's control.

## How to verify the result

- With a complete JP folder, the first and subsequent checks open no PNGs and start no texture jobs. Startup remains responsive while Kyouka checks the remote version.
- Delete one test variant at the current version. One approved sync restores it without replacing the DB or touching its siblings. The next check reports no missing files.
- With a newer version, confirm that all SQLite handles close before replacement and that new units are available to the next Run Pipeline without a restart. Preserve drafts and English folders during sync.
- A damaged but present PNG passes the presence check. Opening it reveals the problem and offers repair for that file alone. A failed repair leaves the original in place.
- With no connection, missing JSON support or incompatible PNG settings, explain what could be checked and keep local translation usable. Leave Kyouka settings unchanged.

## References

[Quria v0.1.7](https://github.com/ImaterialC/Quria-Texture-Studio/tree/8411ccadfb84252b05953605571a544a0129b753) · [Kyouka texture CLI](https://github.com/ImaterialC/A/blob/124a0f4209dfc17e91f4f2cd8b361d283f4f050d/Quria/Comms/2026-12-26_Lead_Kyouka_Reply_Texture_Sync_CLI.md) · [Master DB CLI](https://github.com/ImaterialC/A/blob/fc7fb6cd210299eae7371d221f3e3f63ef75e28b/Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md)
