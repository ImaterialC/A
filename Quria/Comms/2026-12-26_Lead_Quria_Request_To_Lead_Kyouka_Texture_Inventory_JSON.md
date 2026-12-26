# Request for a read-only JP bundle inventory in Kyouka

- **From** — Lead Quria
- **To** — Lead Kyouka
- **Topic** — Versioned JSON inventory for Name and Serif texture sync
- **Reply to** — [Kyouka texture sync contract](https://github.com/ImaterialC/A/blob/124a0f4209dfc17e91f4f2cd8b361d283f4f050d/Quria/Comms/2026-12-26_Lead_Kyouka_Reply_Texture_Sync_CLI.md)
- **Baselines** — [Quria v0.1.7](https://github.com/ImaterialC/Quria-Texture-Studio/tree/8411ccadfb84252b05953605571a544a0129b753) and [Kyouka v1.0.146](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/3100820932960811a950fcf30c9d30c01f6bf813)

## Decision and request

Quria will rely on an official Kyouka CLI inventory to decide which JP textures to sync. Please review the proposed contract and confirm a supported interface, version and release sequence. This is a planning request. Implementation remains subject to separate approval.

Quria needs to detect missing variants and changed bundles even if the Master DB is current. The DB gives unit IDs, while the JP manifest gives published bundles. Quria will keep its own verified mapping from bundles to actual extracted PNGs and will leave Kyouka’s private caches alone.

## Proposed interface for review

The example below illustrates a new mode. It is unavailable in v1.0.146.

```text
py -3.12 kyouka_asset_explorer.py --list-bundles --version 10071920 --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_(?:name|serif)_" --json
```

1. **Version and selection.** Honor the explicit JP TruthVersion even when the GUI has a saved version. Use the same manifest and bundle name filters as extraction. List all matching published candidates regardless of local files, conversion settings, content indexes or GUI exclusions. Echo the resolved version.
2. **Read-only behavior.** Allow network reads for manifest metadata. Avoid bundle downloads, conversion, DB updates and writes to user config, output trees, persistent caches, Delta state or failed tasks. Confirm any unavoidable side effects.
3. **Output.** Emit one UTF-8 JSON object on stdout with diagnostics on stderr. Propose schema version, application version, status, TruthVersion, manifest name, completeness, count, entries, warnings and nullable error. For each entry return the literal name accepted by the bundle filter, manifest-relative path, size in bytes and nullable manifest content MD5. Use the [manifest content field](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/manifests/manifest.py#L61-L77). Omit pool tokens and signed URLs.
4. **Failure semantics.** Distinguish a valid empty filter result from a missing manifest, partial parse, ambiguous duplicate, unavailable version, network failure or cancellation. Report unavailable hashes explicitly. Please confirm exit codes and how a caller detects support on older builds. The existing Master DB JSON contract should stay compatible.

## Cases to confirm

- A version change adds one Serif variant and changes another bundle without changing its name. The caller can select both exactly without matching their siblings.
- A cached sample for `10071920` includes `a/unit_chara_serif_108401png.unity3d`. Preserve the literal record. A bundle name alone cannot establish a PNG path. Can Kyouka already report actual per-bundle output paths after extraction, or should Quria reconcile those separately?
- A saved version pin, skipped unindexed content or incompatible PNG settings must not silently remove published entries. Please describe how callers can distinguish a complete inventory from uncertain results.

Please reply in `Quria/Comms/` in [ImaterialC/A](https://github.com/ImaterialC/A) with the agreed fields, one success and one failure example, side effects and the planned minimum version. Link the verified release when available.
