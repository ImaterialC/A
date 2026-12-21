# Kyouka LipSyncOthers dialogue export

Engineering proposal for review · 21 December 2026

Let users preview selected bond dialogue bundles, retain the raw Unity files and produce plain UTF-8 dialogue they can search or compare. The file contract, activation method and family coverage below are proposals.

## Evidence and scope

The [1413 investigation](../Reports/2026-12-21-daring-tact-1413-lipsync-source.md) found all 11 keys in one `Elements.LipSyncOthersData` object. [Generic Unity export](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/unity_text_export.py#L1443-L1476) already emits those fields with indexed paths. Ordinary conversion currently skips this script. Keep the generic corpus, inventory schema, Story parser and runtime translation behavior unchanged. No evidence calls for a TextMesh reader.

Reviewed against main `dad75a98` (1.0.130). The active worktree was at `e71abdf4` with unrelated edits. The pipeline files reviewed matched main. [PR 186](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/186) covers the Log tab. Python quality checks passed on [main](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50709989718) and [the PR head](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50763612815). Those checks cover existing code only. Recheck main before allocating a release version.

## What the user would get

For 1413, keep `a/lipsyncothers/assetbundle/lipsyncothers_lipsync_love_1413.unity3d` intact. Create one `lipsync_love_1413.lipsync.txt` per matching object using the selected derivative layout. The proposed companion is `lipsync_love_1413.lipsync.json`.

| Choice | Example for one invented record | Trade-off |
| --- | --- | --- |
| **Plain TXT and JSON map** | TXT contains `A\nB`. JSON maps row 1 to index 0 and voice ID 141300101. | Clean text with auditable voice links. Requires coordinated file updates. |
| Plain TXT alone | `A\nB` | Smallest writer. A reader must reopen the bundle to verify flags and voice links. |
| Tab-separated TXT | `0<TAB>141300101<TAB>1<TAB>A\nB` | One file carries context. Tabs and actual line breaks require quoting, and consumers must parse columns. |

**Proposed text rules.** UTF-8 without BOM. Copy each string in serialized order and write a physical LF after each record, including the last. Keep duplicates, empty strings, spaces, punctuation, non-Japanese text and literal backslash-n pairs. Preserve an existing literal suffix. Never add the extra literal `\n` seen in the capture. Two groups in 1413 appear reversed in capture order. Sorting by voice ID or matching playback order would change the original sequence.

**Breaks inside a string.** Preserve actual CR and LF bytes if present. In the paired design, map each record by UTF-8 byte offset and length excluding its separator. This keeps true newlines distinct from literal escapes and handles empty strings. Do not promise one physical line per record across unverified families. If a strict one-line format is essential, choose reversible escaping for both backslashes and control characters and document the resulting change to key matching.

**Record map.** Include a schema version, relative source path, raw SHA-256, serialized file, Path ID as a decimal string, script, object name, resolved TXT name and TXT SHA-256. Add manifest and version only when known. Each row carries the original index, byte span, `voice_id`, `is_enable`, `time` and `face` when available. Preserve observed types and distinguish missing from false or zero. Validate field shapes before fixing the schema. Do not infer units or use voice IDs as unique keys. Include disabled records by default and retain their flags. A reader can filter later without losing evidence.

## Discovery and sample checks

Propose a **Bond dialogue (LipSyncOthers)** preset in [CLI PRESETS](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/cli.py#L38-L85). Use CDN `a/`, manifest regex `^lipsyncothers2_assetmanifest$`, AssetBundle regex `^lipsyncothers_lipsync_love_[0-9]+\.unity3d$` and a blank File Filter. Preview before acquiring. Narrow the number to `1413` for one bundle. Keep CDB first and Custom last. Update the preset count checks, capability mapping, localized labels and Quick Guide together.

The local 10071810 manifest lists **356 numeric love bundles totaling 1,551,386 bytes** out of 2,519 entries. It also lists 357 home and 356 gacha entries. A filename establishes a discovery candidate only. Start with love. Before fixing the record rules, inspect 1413 plus two other cached love bundles of different sizes and one home and gacha control each where available. Record script identity, field types, missing or disabled records, repeated IDs, line endings and object counts. If samples are unavailable, state which cases remain unverified. Expand presets only with positive evidence. Do not silently fetch an entire family.

## How the conversion fits

- **Activation.** Prefer a separate default-off LipSyncOthers switch for normal conversion, with the same All, Text only and Text + Story profiles used for ConstText. Wire it through settings, `should_extract_unity`, CLI, GUI, saved presets and Local Converter. Selecting a discovery preset must leave conversion under user control. Reusing `convert_text` costs less but would create new files for existing jobs because that flag defaults on when conversion is enabled. An explicit local-only export is a smaller alternative if automatic conversion is unnecessary.
- **Recognition.** Extend [the structured MonoBehaviour dispatcher](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/monobehaviour_extractors.py#L1616-L1641). Check the exact namespace and script, require a readable game-specific TypeTree and validate `recordList[i].lines` as strings. Use bounded record, string and total byte limits with cancellation checks. Unrelated scripts skip. A selected matching script that cannot be read, exceeds limits or contains invalid records must surface a conversion error without a partial transcript. A valid empty list can report zero records.
- **Files.** The [pending output loop](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/monobehaviour_extractors.py#L2074-L2169) currently writes JSON. Add a typed text payload and atomic writer. Apply File Filter to the logical TXT basename before prefixing. If paired, explain that the companion follows this selection. Extend both `_split_compound_ext` and [`_split_derivative_name`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/derivative_layout.py#L186-L194). Include raw path, serialized file, Path ID and output kind in each claim. Retain the actual resolved names after collision handling.
- **Pair consistency.** Reserve both paths before writing. With overwrite off, skip a verified complete pair and report a conflict for an orphan or mismatched pair. Stage both files, promote the map last and restore prior files on failure. Two renames cannot be atomic together. Check the TXT digest to detect interruption. Count success only after both outputs are installed. A single-file design avoids this coordination.
- **Retention and retry.** Use [the cleanup veto](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/raw_cleanup.py#L68-L76) for participating bundles, including successful conversion, so one-shot cleanup cannot delete the source. Keep raw success separate from output failure. Preserve filter, literal mode, content profile and outstanding converter in retry state. Current [local completion](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/dataminer.py#L2991-L3008) can mark an error-free job resolved. A disabled converter or unrelated success must leave an earlier LipSync failure pending.

## Acceptance evidence for a later implementation

- Preview exactly one 1413 target with the narrow filter. Verify the raw SHA-256 before and after. Reconstruct all 11 original strings from output in index order and check the voice map against the report. Confirm the generic exporter still returns its original 11 rows.
- Exercise empty, disabled, repeated and malformed records, genuine CR/LF versus literal escapes, stripped trees, limits, mixed bundles and cancellation. Verify no partial output or raw deletion on failure.
- Check default-off behavior, profile and File Filter skips, prefix, flatten, long and colliding Windows names, concurrent claims, overwrite conflicts, interrupted writes and retry with the converter disabled. Cover CLI and GUI preset selection. Existing examples include `test_monobehaviour_extractors.py`, `test_pipelined_dataminer.py`, `test_unity_text_export.py` and preset tests.

## Open choices

1. Which output contract fits the downstream reader best?
2. Should users enable ordinary conversion or run a separate local export?
3. Should the first discovery preset cover love only, and should disabled records be included in the text?

This is a planning document. No implementation, new asset acquisition or test execution took place.
