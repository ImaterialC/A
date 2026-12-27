# Kyouka bundle renamer and local reuse

Help users restore legacy bundle names and avoid downloading bytes they already have. Keep each rename reversible and preserve the originals used for local reuse.

## In scope

- Review [Lead’s Rev 2](./2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) against [v1.0.151](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/__init__.py#L1) and the [December 22 wishlist](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md).
- PR A covers the offline renamer, verified local reuse, download pipeline, CLI and extracted filename wording.
- **Approved inventory scope.** PR A now includes `src/asset_inventory.py` as its seventh source file. Apply and Revert refresh verified local paths while preserving manifest identity and object metadata. Preview stays read-only.
- PR B adds the Options dialog and background work after PR A. This review authorizes no implementation.

## Review

[The source audit](../Reviews/2026-12-28-bundle-renamer-rev2-audit.md) recommends keeping the split and revising the file operations, preview and undo contracts before coding. A verified copy saves bandwidth but takes a second file’s worth of space.

## Open questions

- When a failed CDN conversion loses its raw bundle, may it reuse a local copy verified against the saved target? The [retry planner](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/retry_planner.py#L117-L155) restores the original manifest fields. A newer manifest may describe different bytes. The alternative is to skip local reuse on this path and keep the existing CDN recovery behavior.
