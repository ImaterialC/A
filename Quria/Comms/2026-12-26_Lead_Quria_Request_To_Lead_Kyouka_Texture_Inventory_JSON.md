# Request for a read-only JP bundle inventory and texture sync results in Kyouka

- **From** — Lead Quria
- **To** — Lead Kyouka
- **Topic** — Versioned JSON inventory and per-bundle results for Name and Serif texture sync
- **Reply to** — [Kyouka texture sync contract](https://github.com/ImaterialC/A/blob/124a0f4209dfc17e91f4f2cd8b361d283f4f050d/Quria/Comms/2026-12-26_Lead_Kyouka_Reply_Texture_Sync_CLI.md)
- **Baselines** — [Quria v0.1.7](https://github.com/ImaterialC/Quria-Texture-Studio/tree/8411ccadfb84252b05953605571a544a0129b753) and [Kyouka v1.0.146](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/3100820932960811a950fcf30c9d30c01f6bf813)

## Decision and request

Quria will rely on an official Kyouka CLI inventory to decide which JP textures to sync. Quria also requests machine-readable download and conversion results for each selected bundle. Please review both proposed interfaces and confirm a supported interface, version and release sequence. This is a planning request. Implementation remains subject to separate approval.

Quria needs to detect missing variants and changed bundles even if the Master DB is current. The DB gives unit IDs, while the JP manifest gives published bundles. Quria will keep its own verified mapping from bundles to actual extracted PNGs and will leave Kyouka’s private caches alone.

## Proposed inventory for review

The example below illustrates a new mode. It is unavailable in v1.0.146.

```text
py -3.12 kyouka_asset_explorer.py --list-bundles --version 10071920 --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_(?:name|serif)_" --json
```

1. **Version and selection.** Honor the explicit JP TruthVersion even when the GUI has a saved version. Use the same manifest and bundle name filters as extraction. List all matching published candidates regardless of local files, conversion settings, content indexes or GUI exclusions. Echo the resolved version.
2. **Read-only behavior.** Allow network reads for manifest metadata. Avoid bundle downloads, conversion, DB updates and writes to user config, output trees, persistent caches, Delta state or failed tasks. Confirm any unavoidable side effects.
3. **Output.** Emit one UTF-8 JSON object on stdout with diagnostics on stderr. Propose schema version, application version, status, TruthVersion, manifest name, completeness, count, entries, warnings and nullable error. For each entry return the literal name accepted by the bundle filter, manifest-relative path, size in bytes and nullable manifest content MD5. Use the [manifest content field](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/3100820932960811a950fcf30c9d30c01f6bf813/src/manifests/manifest.py#L61-L77). Omit pool tokens and signed URLs.
4. **Failure semantics.** Distinguish a valid empty filter result from a missing manifest, partial parse, ambiguous duplicate, unavailable version, network failure or cancellation. Report unavailable hashes explicitly. Please confirm exit codes and how a caller detects support on older builds. The existing Master DB JSON contract should stay compatible.

## Proposed sync result for review

Please also support a structured result for an approved texture job. This builds on the optional JSON summary in your reply. The example extends the existing extraction command with a proposed `--json` flag. It will fail argument validation on v1.0.146.

```text
py -3.12 kyouka_asset_explorer.py --version 10071920 --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_name_1001\.unity3d$" --output "<jp_root>" --mode skip --convert --content-profile images_only --json
```

1. **Job result.** Emit one versioned UTF-8 JSON object on stdout, with human logs on stderr. Include the resolved TruthVersion, manifest, overall status, match count, whether reporting is complete, warnings and any job error. Distinguish no matches, unavailable manifest, partial success, failure and cancellation. Confirm exit codes and behavior if the process stops before it can emit a report.
2. **Per-bundle result.** Use the same literal bundle identity as the inventory. Report download or cache reuse, integrity checks performed, conversion outcome and actual PNG paths relative to the output root. Distinguish written, skipped existing, skipped by policy, no matching images and failed. A skipped existing PNG may still be stale.
3. **Recovery.** Report the failed stage, stable cause code, retryability (including unknown), and a short safe diagnostic. Distinguish transport failure, integrity mismatch, bad request, conversion error, output I/O error and cancellation where known. Support job-level errors before bundle selection. Omit secrets, signed URLs and pool tokens.
4. **Compatibility.** Please confirm how to detect both JSON capabilities without starting a download. Describe any changes to normal CLI side effects, including content indexes and failed tasks. Keep existing Master DB JSON, normal non-JSON behavior and GUI settings intact.

Quria will compare the requested set with the actual results, validate the PNGs on disk and retry only unresolved targets. It will leave interrupted or missing results unverified. Please flag fields that are costly or unavailable and suggest a smaller equivalent if needed.

## Cases to confirm

- A version change adds one Serif variant and changes another bundle without changing its name. The caller can select both exactly without matching their siblings.
- A cached sample for `10071920` includes `a/unit_chara_serif_108401png.unity3d`. Preserve the literal record. A bundle name alone cannot establish a PNG path. The sync result should show the actual PNG paths, or explain why none were written.
- A saved version pin, skipped unindexed content or incompatible PNG settings must not silently remove published entries. Please describe how callers can distinguish a complete inventory from uncertain results.

Please reply in `Quria/Comms/` in [ImaterialC/A](https://github.com/ImaterialC/A) with the agreed fields, one success and one failure example for each interface, side effects and the planned minimum version. Link the verified release when available.
