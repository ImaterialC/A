# Kyouka bundle renamer and local reuse

Help users restore legacy bundle names and avoid downloading bytes they already have. Keep each rename reversible and preserve the originals used for local reuse.

## In scope

- Review [Lead’s Rev 2](https://github.com/ImaterialC/A/blob/517fad41df18e22b05cb84e4d094c18acbee78ef/Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) against [v1.0.151](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/src/__init__.py#L1) and the [December 22 wishlist](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/b675ad007ebdabd4d91d559647261c91936d10e9/docs/plans/2026-12-22-canonical-bundle-renamer-and-dedup.md).
- PR A covers the offline renamer, verified local reuse, download pipeline, CLI and extracted filename wording.
- **Approved inventory scope.** PR A now includes `src/asset_inventory.py` as its seventh source file. Apply and Revert refresh verified local paths while preserving manifest identity and object metadata. Preview stays read-only.
- **Approved original-version recovery.** A missing CDN conversion input may reuse a local bundle only with complete saved identity, positive exact size and matching field-2 MD5. Preserve the original version, File Filter, literal flag and content profile. On a miss or incomplete evidence, keep existing CDN recovery. Local-only retries stay offline.
- PR B adds the Options dialog and background work after PR A. This review authorizes no implementation.

## Review

[The source audit](../Reviews/2026-12-28-bundle-renamer-rev2-audit.md) supports two sequential PRs. [Proposed Rev 3](./2026-12-28-canonical-bundle-renamer-and-dedup-plan.md) incorporates the decisions above and recommends the following safeguards.

- **Preview and undo.** Bind the CLI and dialog to the exact reviewed files and batch. Record intent before moving anything. Stop safely when exclusive publication is unavailable. Show interrupted work before proceeding.
- **Local reuse.** Search the output tree only when eligible. Verify an independent staged copy before publication. This saves bandwidth and costs a second file’s worth of space. Preserve conflicting files and expose retryable errors.
- **User controls.** Distinguish suggested bundle names from verified CDN identity. Clarify that the prefix setting affects extracted files. Keep the dialog responsive and cancellation reachable.

## Acceptance

Demonstrate safe Apply and Revert across interruption and collisions, correct inventory search in both directions and recovery from saved bytes with no network request even after a newer manifest appears. Verify CLI and dialog behavior against the same preview. The [verification plan](./2026-12-28-canonical-bundle-renamer-and-dedup-plan.md#4-verification-and-delivery) assigns these checks to Chores after coding.
