# Kyouka bundle renamer and local reuse

Help users restore legacy bundle names and avoid downloading bytes they already have. Keep each rename reversible and preserve the originals used for local reuse.

## In scope

- Review [Lead’s Rev 2](./2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) against [v1.0.151](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/__init__.py#L1) and the [December 22 wishlist](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md).
- PR A covers the offline renamer, verified local reuse, download pipeline, CLI and extracted filename wording.
- PR B adds the Options dialog and background work after PR A. This review authorizes no implementation.

## Review

[The source audit](../Reviews/2026-12-28-bundle-renamer-rev2-audit.md) recommends keeping the split and revising the file operations, preview and undo contracts before coding. A verified copy saves bandwidth but takes a second file’s worth of space.

## Open questions

- Should PR A include a narrow change to `src/asset_inventory.py` so Apply and Revert can update proven local paths? The current six-file limit leaves some search results pointing at missing files.
- Should a missing conversion retry use its saved manifest evidence for local reuse, or require a fresh manifest?
