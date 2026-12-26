# Quria JP Master DB and texture sync

Translators can check for JP updates, fill gaps in Name and Serif textures, and start work on new units without leaving Quria. Kyouka handles the CDN, database updates and texture extraction.

## In scope

- Check the JP TruthVersion in the background at startup with `--update-master-db --check-only --json`. Offer the same check in Quria’s CLI.
- Check both `chara_name_*` and `chara_serif_*` against the active Master DB and recorded TruthVersion. Report missing files even when the DB is current.
- Offer one GUI action and an explicit CLI command when an update or repair is needed. Update `master_cdb_derived.db` as needed and extract only the required JP textures into `sources.jp_textures`. Refresh Quria so new units appear without a restart.
- **Verify existing JP textures once.** On the first approved sync, have Kyouka re-extract Name and Serif images, reusing validated local bundles where possible. Compare each PNG with the fresh extraction before recording it as verified. Use incremental checks thereafter.
- **Automatically refresh confirmed changes.** After the user opts in, replace existing JP PNGs whose source bundles have changed. Extract new files directly and verify replacements in a temporary folder first. Leave unrelated textures alone.
- Close SQLite handles before DB replacement. Read `kyouka_config.json` to check canonical PNG settings before extraction. Keep Quria’s sync settings separate and preserve local work when offline.

## How to detect changes

**Proposed approach.** Track each Name and Serif variant by JP root, TruthVersion, bundle fingerprint and PNG fingerprint. Compare the previous bundle with the one Kyouka validates for the active DB version. Keep a changed item pending until its PNG refresh succeeds, even if the raw bundle is already up to date on retry.

## How to install JP textures

**Use a hybrid approach.** Pin every job to the active DB's TruthVersion and pass exact bundle names. Kyouka's [skip mode](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/files/bundle_file.py#L361-L375) preserves existing PNGs even if the raw bundle changes.

- **New texture.** Extract directly into `sources.jp_textures` with `--mode skip`. Check the actual output and decode the PNG before listing it as ready. Keep interrupted or invalid output pending for repair.
- **Existing texture.** For first verification, confirmed changes and repairs, extract to a clean temporary folder outside the scanned JP tree. Keep the old PNG available until the replacement passes validation. Leave it in place on failure and retry only pending work.
- **Verified and unchanged.** Skip download, extraction and rewriting. A newer DB version alone does not invalidate matching content.

**Proposed handling for ambiguous output.** If a bundle might also write to an existing path, use the temporary folder. Verify the actual output paths against the intended JP root and family. Keep unexpected files out of the live tree. If a direct extraction skips an existing file, verify it through the replacement path before recording it as current.

**First verification.** The sample has matching bundle names for all 356 Name and 1,289 Serif PNGs. Reuse eligible local raw bundles by copying them into the temporary folder with their canonical directory layout. Let Kyouka validate them with `--mode skip` and extract fresh PNGs. Compare dimensions and decoded RGBA pixels so a change in PNG compression alone causes no rewrite.

**Proposed installation checks.** Recheck that the original file has not changed. Use a validated replacement on the same volume for atomic file replacement. Record success only after the canonical PNG and raw bundle match the verified result. Check temporary space, cache reuse and recovery from an interruption between writes on Windows.

## Which textures exist

The [Master DB reader](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/core/database.py#L193-L224) identifies units. The local Serif sample has 243 units with only base, `_03` and `_04`, and 18 with base and all five numbered variants. Those counts describe local files. The DB alone cannot confirm the published variants.

**Require the official Kyouka JSON inventory.** The [contract request](https://github.com/ImaterialC/A/blob/main/Quria/Comms/2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md) proposes a read-only list of matching bundles, sizes and content hashes for one JP TruthVersion. Kyouka v1.0.146 lacks this interface. The minimum release and schema await confirmation. Quria will use the official interface without parsing Kyouka’s private manifest cache.

The local `10071920` manifest has 356 Name and 1,290 Serif entries. One Serif bundle, `unit_chara_serif_108401png.unity3d`, has an unusual name. Flag it separately until its contents are known. Guessing a PNG from its name could trigger repeated repair prompts.

**Proposed checks.** Compare the verified inventory and actual files against the active DB version. Report remote availability separately. If the DB advances, obtain the inventory for the version actually activated before extracting files. A missing capability, unavailable inventory or partial result leaves coverage unverified. Keep local translation and the independent DB check available.

## Recovery by cause

**Retry transient failures and report lost connectivity.** Let [Kyouka’s downloader](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/downloader.py#L571-L615) handle bounded retries. If the connection drops, tell the user what was interrupted and offer to resume pending work. If only CDN reachability is known, report that. Keep local translation available.

**Replace corrupt data selectively.** If the bundle fails the expected size or available content hash check, discard the invalid working copy and fetch that bundle again. If only the PNG is corrupt or conversion failed, retry extraction from the verified bundle in a clean folder. Keep any usable original until its replacement passes validation.

**Check the request before repeating it.** A selection that should match but returns no files calls for checking the applied TruthVersion, manifest, exact bundle names and expected outputs. [Zero matches](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/dataminer.py#L2519-L2523) can produce exit code 0. Stop on an invalid request or cancellation.

**Request structured sync results alongside the inventory.** The [combined Kyouka request](https://github.com/ImaterialC/A/blob/main/Quria/Comms/2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md#proposed-sync-result-for-review) asks for download, cache reuse and conversion outcomes, actual PNG paths, error cause and retryability per bundle. The interface and minimum release await Kyouka’s confirmation. Match returned items to the requested set and validate files on disk before marking them current.

**Diagnosis limit.** Kyouka v1.0.146 [returns 1 for either failed downloads or failed conversions](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/cli.py#L969-L976). Its [JSON option](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/cli.py#L1478-L1483) covers the Master DB only. If the cause is unclear, show what remains unverified and provide the diagnostic log. Never infer corruption or delete files from an exit code alone.

## Proposed Quria workflow

**Check.** Use a shared service for a background GUI check and a proposed `quria jp check` command. Run Kyouka with its configured interpreter, Kyouka working directory and `shell=False`. Keep launcher settings in a separate Quria `kyouka_sync` section. Discard late results if the user switches sources. Respect offline fallback, an unknown DB version or a saved Kyouka version pin without claiming the latest version was verified.

**Update.** Show the local and remote TruthVersions, pending Name and Serif counts and one **Update JP sources** action. The proposed CLI equivalent is `quria jp sync`. Check the supported interfaces, official CDB provider and matching DB path. Read the effective Kyouka settings without saving them. Require image conversion, default or PNG format, no flattening and no filename prefix. Report any conflicting setting before changing files.

**Protect the active DB.** Pause conflicting work and prevent new SQLite readers while all Quria handles close. Run `--update-master-db --json` only when necessary. Validate the returned status, path and active TruthVersion before selecting bundles. Reopen the current DB after the process exits, including on failure. Refresh checks and previews without running the translation pipeline or writing to Global, Manual, Re_Color or Re_Image.

**Repair example.** If the DB is current and a single published Serif variant is missing, omit the DB update. Select the exact escaped bundle basename from the inventory, pin the active TruthVersion and reuse a valid local bundle. Verify the resulting image and update its record. A second check should show no outstanding work for that variant.

## What translators see after sync

Quria fills the [translation table](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/gui/main_window.py#L1423-L1432) from pipeline decisions. Refreshing source paths alone will not add new rows. Both the [Name pipeline](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/modules/name/module.py#L512-L520) and the [Serif pipeline](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/modules/serif/module.py#L658-L665) clear draft directories during a run.

**Proposed refresh.** Reopen the active DB, rescan both JP folders, rerun source checks and mark prior results and previews stale. Preserve drafts and QC files on disk. Keep unresolved variants visible separately. Leave Run Pipeline under the user's control.

**Two options.** A read-only list could show each affected unit, family, variant and outcome immediately, with Run Pipeline available for the selected module. A shorter summary could show just the counts and let the user run the pipeline to see individual units.

## Open questions

- Should the sync result show the affected units and variants immediately, or just totals with details available after Run Pipeline?

## References

[Quria v0.1.7](https://github.com/ImaterialC/Quria-Texture-Studio/tree/8411ccadfb84252b05953605571a544a0129b753) · [Kyouka texture CLI](https://github.com/ImaterialC/A/blob/124a0f4209dfc17e91f4f2cd8b361d283f4f050d/Quria/Comms/2026-12-26_Lead_Kyouka_Reply_Texture_Sync_CLI.md) · [Master DB CLI](https://github.com/ImaterialC/A/blob/fc7fb6cd210299eae7371d221f3e3f63ef75e28b/Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md)
