# Quria JP Master DB and texture sync

Translators can check for JP updates, fill gaps in Name and Serif textures, and start work on new units without leaving Quria. Kyouka handles the CDN, database updates and texture extraction.

## In scope

-  Check the JP TruthVersion in the background at startup with `--update-master-db --check-only --json`. Offer the same check in Quria’s CLI.
- Check both `chara_name_*` and `chara_serif_*` against the active Master DB and recorded TruthVersion. Report missing files even when the DB is current.
- Offer one GUI action and an explicit CLI command when an update or repair is needed. Update `master_cdb_derived.db` as needed and extract only the required JP textures into `sources.jp_textures`. Refresh Quria so new units appear without a restart.
- **Automatically refresh confirmed changes.** After the user opts in, replace existing JP PNGs whose source bundles have changed. Leave unrelated textures alone.
- Close SQLite handles before DB replacement. Read `kyouka_config.json` to check canonical PNG settings before extraction. Keep Quria’s sync settings separate and preserve local work when offline.

## How to detect changes

**Proposed approach.** Track each Name and Serif variant by JP root, TruthVersion, bundle fingerprint and PNG fingerprint. Compare the previous bundle with the one Kyouka validates for the active DB version. Keep a changed item pending until its PNG refresh succeeds, even if the raw bundle is already up to date on retry.

Kyouka’s [skip mode](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/files/bundle_file.py#L361-L375) preserves existing PNGs. A targeted `--mode redownload` can replace the affected files, at the cost of a second download for changed bundles.

**First sync.** A read-only scan found matching bundle names for all 356 Name and 1,289 Serif PNGs in the local CDN sample. A match by name cannot prove that the PNG came from the current bundle. A previous Kyouka run could already have updated the bundle alone.

## Open questions

-  On the first sync, should Quria adopt existing PNGs as a baseline or verify them against a fresh extraction?
- What should Quria report as complete when it has no previous sync record or cannot verify which variants exist?
- If the DB updates but some textures fail, which units should Quria make available immediately?

## References

[Quria v0.1.7](https://github.com/ImaterialC/Quria-Texture-Studio/tree/8411ccadfb84252b05953605571a544a0129b753) · [Kyouka texture CLI](https://github.com/ImaterialC/A/blob/124a0f4209dfc17e91f4f2cd8b361d283f4f050d/Quria/Comms/2026-12-26_Lead_Kyouka_Reply_Texture_Sync_CLI.md) · [Master DB CLI](https://github.com/ImaterialC/A/blob/fc7fb6cd210299eae7371d221f3e3f63ef75e28b/Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md)
