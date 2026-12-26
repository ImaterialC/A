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
3. **Fetch only gaps.** Use the official inventory for the active version. Select exact escaped bundle names for missing `chara_name_*` and `chara_serif_*` PNGs. Skip the texture command if the set is empty. Use Kyouka's `--mode skip` with conversion and `images_only` directly in `sources.jp_textures`. Reuse good cached bundles. Check existence and decoding only for outputs from this job.
4. **Refresh.** Rescan both JP folders and refresh source checks and previews. Preserve drafts, QC files and the four English folders. The proposed UI shows a short result such as **1 Name and 3 Serif textures added**. Keep Run Pipeline available without restarting.

For example, if only one published Serif variant is missing and the DB is current, fetch just that variant. A second sync with the same files should perform zero DB replacements, bundle downloads and conversions.

## File presence and repair

**Check file presence only.** On the first check and all later checks, compare expected PNG paths with files in the active JP folders. Skip existing files without opening, hashing or re-extracting them. Complete coverage means every expected file is present. It does not certify image integrity.

**Handle corruption when encountered.** If normal use reveals a corrupt PNG, identify the file and offer a targeted repair even though it exists. A permissions error or a locked file calls for an access warning. Never delete or replace a file based on an access error.

**Keep hybrid extraction for repairs only.** A missing file goes directly into the JP folder. If an existing PNG is known to be corrupt, [skip mode](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/files/bundle_file.py#L361-L375) would preserve it. Extract that item into a clean temporary folder, verify the output and replace only the damaged file. Reuse a valid bundle or download it again if it fails integrity checks.

**Retry according to cause.** Let [Kyouka](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/downloader.py#L571-L615) handle transient retries. Notify the user if connectivity is lost and offer to resume missing items. Retry conversion from a good bundle. Check the request and version if an expected selection matches nothing. Keep validated files, stop on cancellation and never delete files based on an exit code alone.

## Kyouka dependency

The [Master DB reader](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/core/database.py#L193-L224) identifies units. Published Serif variants vary by unit. A fixed count would produce false missing-file alerts. One example in the local `10071920` manifest, `unit_chara_serif_108401png.unity3d`, also has an unusual spelling. Flag an uncertain mapping separately to avoid repeated downloads.

The [combined request](../Comms/2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md) asks Kyouka for a read-only JSON inventory and per-bundle JSON results covering actual output paths, download, conversion, failure cause and retryability. These extensions await confirmation. Kyouka v1.0.146 [limits JSON to DB operations](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/cli.py#L1478-L1483). Preserve the independent DB check and local translation if inventory support is unavailable.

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
