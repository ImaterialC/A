# Quria JP Master DB and texture sync

Translators can check for JP updates, fill gaps in Name and Serif textures, and start work on new units without leaving Quria. Kyouka handles the CDN, database updates and texture extraction.

## In scope

-  Check the JP TruthVersion in the background at startup with `--update-master-db --check-only --json`. Offer the same check in Quria’s CLI.
- Check both `chara_name_*` and `chara_serif_*` against the active Master DB and recorded TruthVersion. Report missing files even when the DB is current.
- Offer one GUI action and an explicit CLI command when an update or repair is needed. Update `master_cdb_derived.db` as needed and extract only the required JP textures into `sources.jp_textures`. Refresh Quria so new units appear without a restart.
- **Verify existing JP textures once.** On the first approved sync, have Kyouka re-extract Name and Serif images, reusing validated local bundles where possible. Compare each PNG with the fresh extraction before recording it as verified. Use incremental checks thereafter.
- **Automatically refresh confirmed changes.** After the user opts in, replace existing JP PNGs whose source bundles have changed. Leave unrelated textures alone.
- Close SQLite handles before DB replacement. Read `kyouka_config.json` to check canonical PNG settings before extraction. Keep Quria’s sync settings separate and preserve local work when offline.

## How to detect changes

**Proposed approach.** Track each Name and Serif variant by JP root, TruthVersion, bundle fingerprint and PNG fingerprint. Compare the previous bundle with the one Kyouka validates for the active DB version. Keep a changed item pending until its PNG refresh succeeds, even if the raw bundle is already up to date on retry.

Kyouka’s [skip mode](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/files/bundle_file.py#L361-L375) preserves existing PNGs. For later changes, a targeted `--mode redownload` can replace the affected files, at the cost of a second download for changed bundles.

**First verification proposal.** The sample has matching bundle names for all 356 Name and 1,289 Serif PNGs. Copy the selected raw bundles into an empty temporary folder outside Quria’s JP scan paths. Keep their canonical directory layout. Pin Kyouka to the active DB’s TruthVersion and use `--mode skip` to validate the cache and extract fresh images. Compare dimensions and decoded RGBA pixels so a change in PNG compression alone causes no rewrite.

Keep the originals in place until each replacement passes validation. Recheck that the originals have not changed, then install verified PNGs and refreshed raw bundles in the canonical JP folders. On interruption, keep unfinished items pending. Check temporary space and cache reuse on Windows before relying on this flow.

## Which textures exist

The [Master DB reader](https://github.com/ImaterialC/Quria-Texture-Studio/blob/8411ccadfb84252b05953605571a544a0129b753/src/quria/core/database.py#L193-L224) identifies units. The local Serif sample has 243 units with only base, `_03` and `_04`, and 18 with base and all five numbered variants. Those counts describe local files. The DB alone cannot confirm the published variants.

**Require the official Kyouka JSON inventory.** The [contract request](https://github.com/ImaterialC/A/blob/main/Quria/Comms/2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md) proposes a read-only list of matching bundles, sizes and content hashes for one JP TruthVersion. Kyouka v1.0.146 lacks this interface. The minimum release and schema await confirmation. Quria will use the official interface without parsing Kyouka’s private manifest cache.

The local `10071920` manifest has 356 Name and 1,290 Serif entries. One Serif bundle, `unit_chara_serif_108401png.unity3d`, has an unusual name. Flag it separately until its contents are known. Guessing a PNG from its name could trigger repeated repair prompts.

**Proposed checks.** Compare the verified inventory and actual files against the active DB version. Report remote availability separately. If the DB advances, obtain the inventory for the version actually activated before extracting files. A missing capability, unavailable inventory or partial result leaves coverage unverified. Keep local translation and the independent DB check available.

## Recovery by cause

**Retry transient failures and report lost connectivity.** Let [Kyouka’s downloader](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/downloader.py#L571-L615) handle bounded retries. If the connection drops, tell the user what was interrupted and offer to resume pending work. If only CDN reachability is known, report that. Keep local translation available.

**Replace corrupt data selectively.** If the bundle fails the expected size or available content hash check, discard the invalid working copy and fetch that bundle again. If only the PNG is corrupt or conversion failed, retry extraction from the verified bundle in a clean folder. Keep any usable original until its replacement passes validation.

**Check the request before repeating it.** A selection that should match but returns no files calls for checking the applied TruthVersion, manifest, exact bundle names and expected outputs. [Zero matches](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/dataminer.py#L2519-L2523) can produce exit code 0. Stop on an invalid request or cancellation.

**Diagnosis limit.** Kyouka v1.0.146 [returns 1 for either failed downloads or failed conversions](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/cli.py#L969-L976). Its [JSON option](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/cli.py#L1478-L1483) covers the Master DB only. If the cause is unclear, show what remains unverified and provide the diagnostic log. Never infer corruption or delete files from an exit code alone.

**Proposed refresh.** Keep the active DB and verified files available. Track unresolved variants separately, retry only pending items, refresh source checks and clear stale previews. Show newly available assets without starting a pipeline run that could clear existing drafts.

## Open questions

- Should the Kyouka request also cover per-bundle JSON results for downloads and conversions, so Quria can explain failures reliably?

## References

[Quria v0.1.7](https://github.com/ImaterialC/Quria-Texture-Studio/tree/8411ccadfb84252b05953605571a544a0129b753) · [Kyouka texture CLI](https://github.com/ImaterialC/A/blob/124a0f4209dfc17e91f4f2cd8b361d283f4f050d/Quria/Comms/2026-12-26_Lead_Kyouka_Reply_Texture_Sync_CLI.md) · [Master DB CLI](https://github.com/ImaterialC/A/blob/fc7fb6cd210299eae7371d221f3e3f63ef75e28b/Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md)
