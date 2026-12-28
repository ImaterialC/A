# Wishlist 2026-12-22 · PR A implementation handoff

**2026-12-28 · Coding complete, runtime behavior unverified.** [Rev 4 §2](https://github.com/ImaterialC/A/blob/4af7b1dc/Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) against `v1.0.151` (`b675ad007ebdabd4d91d559647261c91936d10e9`). Work continues in `D:\Kyouka-renamer-a` on `feat/canonical-bundle-renamer-and-reuse`. All seven files are unstaged. Include both new modules when staging. No source commit, push, PR or merge.

## Changes and contracts

- **New `src/bundle_renamer.py`** exposes frozen plans and reports. All four calls take `root` first and the remaining arguments by keyword.
  - `plan_bundle_renames(root, *, mode="auto", cancel_event=None) -> RenamePlan`
  - `apply_bundle_renames(root, *, mode="auto", plan=None, inventory_root=None, cancel_event=None) -> RenameReport`
  - `plan_bundle_revert(root, *, batch_id=None, cancel_event=None) -> RevertPlan`
  - `revert_bundle_renames(root, *, batch_id=None, inventory_root=None, cancel_event=None) -> RenameReport`
  - Auto walks `a/storydata` and `a/lipsyncothers`. Forced modes recurse from root. Supply the same mode when applying a plan. A changed plan raises `ValueError`. Preview creates no lock, journal or DB. Undo defaults to the latest batch and verifies size and SHA-256 in reverse order. Entries keep their original source/destination orientation even on undo.
  - `preview_report(plan)` counts `rename`, `already_canonical`, `revert`, `missing`, `modified_skip`, `collision` and `skipped_unsafe` as applicable. Preview can be `ok` with skips. Execution records `renamed`, `reverted` or `error` and returns `partial` on unresolved rows. Early cancellation raises `BundleRenameCancelled`. In-loop cancellation returns `cancelled` after finalizing completed moves.
- **`src/asset_inventory.py`** adds `update_bundle_local_paths(db_path, moves) -> int`. Each move is `(old_abs, new_abs, size, sha256)`. Only matching rows change in one transaction. Absent DB returns zero. The renamer targets the existing DB under `inventory_root or root` and warns on errors. A forced subfolder run cannot infer an inventory above it.
- **New `src/local_bundle_reuse.py`** provides `LocalBundleReuseIndex(output_dir, *, cancel_event=None).try_reuse_into(dest_path, *, expected_size, expected_md5) -> LocalReuseHit | None`. A hit carries `source_path, destination_path, size_bytes, md5`. Probe stripped siblings first, then a shared lazy size index. Limits are 100,000 scanned entries and 16 candidate probes per target. Copy independently in 1 MiB chunks, verify size and MD5 again and fsync before no-clobber publication. A mismatched concurrent file raises `OSError`.
- **`src/dataminer.py`** wires reuse only in `_run_pipeline` / `_download_item` for missing SKIP-mode asset bundles with positive size and manifest content MD5. A configured path differing from the resolved root bypasses reuse to avoid scanning via links. Hits log `[REUSE]` and feed existing `skipped` accounting, sync metadata and raw retention. Misses use the normal downloader. `LocalReuseCancelled` maps to `DownloadCancelledError`. No retry changes.
- **`src/ui/download_right_panel.py`** changes only the label to “Prefix extracted files with source name” and the tooltip explaining `<source>__` and unchanged raw filenames.

## CLI and launcher

**`src/cli.py` and `priconne_asset_extractor.py`** route both forms before settings or interactive startup.

```text
--normalize-bundle-names DIR [--bundle-family {auto,storydata,lipsyncothers}] [--apply] [--json]
--revert-bundle-names DIR [--batch-id ID] [--apply] [--json]
```

Default is preview. Exit codes are 0 for ok, 1 for partial/error, 2 for usage on stderr and 130 for cancellation. Check equals syntax, repeated/orphan/blank flags, mixed operations, GUI/CLI/version flags and missing requests. JSON is one UTF-8 object from `RenameReport.to_json_dict(application_version)` with `schema_version=1, application_version, command, dry_run, outcome, root, mode, batch_id, journal_path, counts, items, warnings, error`. Commands are `normalize_bundle_names` and `revert_bundle_names`. Undo mode is `revert`. Rows contain `source_rel, destination_rel, family, status, size_bytes, sha256, reason`.

## Test focus and remaining chores

- Prioritize converging lipsync names, case-folded and dangling destinations, game roots, linked ancestors, junctions, traversal in journal entries and strict exclusion of CDB/signatures. Windows uses rename. POSIX link failure preserves the source and unlink failure leaves both names.
- Check cancellation after one move, corrupt JSON backup, edited bytes, partial undo, locked inventory and equal bytes at another path. The 16 MiB v1 journal uses a persistent lock sidecar. A sudden process kill before finalization or a failed journal write can leave unrecorded moves. Preserve the execution report if saving fails.
- Check zero HTTP on hits, no full walk on sibling hits, cache changes during copy, concurrent publication, cancellation cleanup, SKIP_ANY and redownload bypass, sync `reused_cache` with all integrity checks true and raw retention.
- Only the following syntax check ran, with exit 0.

```text
py -3.12 -m py_compile src/bundle_renamer.py src/local_bundle_reuse.py src/asset_inventory.py src/dataminer.py src/cli.py priconne_asset_extractor.py src/ui/download_right_panel.py
```

Chores owns test authoring and execution, lint, import isolation, zero-JP checks, compileall, smoke checks, version and owning docs, source delivery and green CI per Rev 4 §4. PR B remains separate.

[HANDOFF: READY FOR TESTING & CHORES]
