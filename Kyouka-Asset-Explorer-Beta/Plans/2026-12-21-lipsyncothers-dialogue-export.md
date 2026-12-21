# Kyouka LipSyncOthers dialogue export

Engineering proposal for review · 21 December 2026

Let users preview selected bond dialogue bundles, retain the raw Unity files and produce plain UTF-8 dialogue they can search or compare. One preset finds numeric `love` bundles. The same extractor handles compatible objects in any selected bundle, including those users select through custom filters or Local Converter.

## Evidence and scope

The [1413 investigation](../Reports/2026-12-21-daring-tact-1413-lipsync-source.md) found all 11 keys in one `Elements.LipSyncOthersData` object. [Generic Unity export](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/unity_text_export.py#L1443-L1476) already emits those fields with indexed paths. Ordinary conversion currently skips this script. Keep the generic corpus, inventory schema, Story parser and runtime translation behavior unchanged. No evidence calls for a TextMesh reader.

Reviewed against main `dad75a98` (1.0.130). The active worktree was at `e71abdf4` with unrelated edits. The pipeline files reviewed matched main. [PR 186](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/186) covers the Log tab. Python quality checks passed on [main](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50709989718) and [the PR head](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50763612815). Those checks cover existing code only. Recheck main before allocating a release version.

## What the user would get

**Decision — plain TXT with a required JSON companion.** Dialogue stays free of inline IDs. JSON carries the record details and links the text to the raw source. A successful export must produce a consistent pair.

**Decision — all records in both files.** Keep every entry in source order, including repeated dialogue and records with `is_enable = false`. Carry each original index and enable flag in JSON. Never use the flag as an export filter. All 11 records in the 1413 sample were enabled, so a separate case must verify disabled records. The flag alone cannot establish playback behavior.

For 1413, retain `a/lipsyncothers/assetbundle/lipsyncothers_lipsync_love_1413.unity3d`. The proposed filenames for this object are `lipsync_love_1413.lipsync.txt` and `lipsync_love_1413.lipsync.json`. For example, TXT could contain `A\nB` while JSON maps that span to record index 0 and voice ID 141300101.

**Decision — preserve the stored text.** Copy each `lines` value unchanged. Preserve literal `\n` pairs, physical CR and LF characters, existing suffixes, empty strings, spacing, punctuation and non-Japanese text. Never append the extra literal escape observed in the 1413 captures. Two groups in 1413 appear reversed in capture order, so retain serialized order throughout.

**Proposed TXT layout.** Encode as UTF-8 without BOM. Write bytes directly to avoid Windows newline translation. Write one physical LF after every record, including the last. In JSON, give each record a zero-based UTF-8 byte offset and byte length excluding that separator. This lets readers reconstruct a string with embedded or trailing line breaks and distinguish an empty record. Splitting TXT on newlines alone cannot recover all record boundaries.

**Record map.** Include a schema version, relative source path, raw SHA-256, serialized file, Path ID as a decimal string, script, object name, resolved TXT name and TXT SHA-256. Add manifest and version only when known. Each row carries the original index, byte span, `voice_id`, `is_enable`, `time` and `face` when available. Preserve observed types and distinguish missing from false or zero. Validate field shapes before fixing the schema. Do not infer units or use voice IDs as unique keys.

## Discovery and sample checks

**Decision — one love preset and a general LipSyncOthers extractor.** Add **Bond dialogue (LipSyncOthers)** to [CLI PRESETS](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/cli.py#L38-L85). Use CDN `a/`, manifest regex `^lipsyncothers2_assetmanifest$`, AssetBundle regex `^lipsyncothers_lipsync_love_[0-9]+\.unity3d$` and a blank File Filter. Preview before acquiring. Narrow the number to `1413` for one bundle. Keep CDB first and Custom last. Update the preset count checks, capability mapping, localized labels and Quick Guide together.

The local 10071810 manifest lists **356 numeric love bundles totaling 1,551,386 bytes** out of 2,519 entries. It also lists 357 home and 356 gacha entries. These counts describe filenames. Only `love_1413` has verified dialogue coverage. There is no automatic download, and the first release adds no home or gacha presets.

**Proposed sample check.** Before finalizing the schema, inspect 1413 plus two other cached love bundles of different sizes and one home and gacha control each where available. Record script identity, field types, missing or disabled records, repeated IDs, line endings and object counts. If samples are unavailable, state which cases remain unverified. Use the controls to check whether the schema generalizes. Additional preset coverage is a future decision.

## How the conversion fits

- **Decision — dedicated LipSyncOthers checkbox.** Keep it independent of TextAssets. Wire it through settings, `should_extract_unity`, CLI, GUI, saved presets and Local Converter. Propose the same All, Text only and Text + Story profiles used for ConstText.
- **Decision — LipSyncOthers starts checked.** Master conversion stays off by default. Raw-only downloads produce no derivatives. Enabling conversion includes eligible LipSyncOthers objects even when TextAssets is off. Honor an explicit saved opt-out. For older presets without the new field, the proposed fallback is checked, so existing conversion jobs may produce additional pairs.
- **Recognition.** Extend [the structured MonoBehaviour dispatcher](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/monobehaviour_extractors.py#L1616-L1641). Run the same recognition logic for preset, custom and local selections. Never gate it on `love`, a numeric suffix or manifest membership. Check the exact namespace and script, require a readable game-specific TypeTree and validate `recordList[i].lines` as strings. Use bounded record, string and total byte limits with cancellation checks. Unrelated scripts skip. A selected matching script that cannot be read, exceeds limits or contains invalid records must surface a conversion error without a partial transcript. A valid empty list can report zero records.
- **Files.** The [pending output loop](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/monobehaviour_extractors.py#L2074-L2169) currently writes JSON. Add a typed text payload and atomic writer. Apply File Filter to the logical TXT basename before prefixing. The required JSON companion follows this selection. Extend both `_split_compound_ext` and [`_split_derivative_name`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/derivative_layout.py#L186-L194). Include raw path, serialized file, Path ID and output kind in each claim. Retain the actual resolved names after collision handling.
- **Pair consistency.** Reserve both paths before writing. With overwrite off, skip a verified complete pair and report a conflict for an orphan or mismatched pair. Stage both files, promote the map last and restore prior files on failure. Two renames cannot be atomic together. Check the TXT digest to detect interruption. Count success only after both outputs are installed.
- **Retention and retry.** Use [the cleanup veto](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/raw_cleanup.py#L68-L76) for participating bundles, including successful conversion, so one-shot cleanup cannot delete the source. Keep raw success separate from output failure. Preserve filter, literal mode, content profile and outstanding converter in retry state. Current [local completion](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/dataminer.py#L2991-L3008) can mark an error-free job resolved. A disabled converter or unrelated success must leave an earlier LipSync failure pending.

## Acceptance evidence for a later implementation

- On manifest 10071810, expect the preset to preview 356 numeric `love` candidates and exclude other families. A compatible object selected outside that pattern must produce the same record content and retain its own provenance. An unrelated script inside a matching filename must produce no LipSyncOthers output. Use synthetic fixtures if needed and label real-file coverage separately.
- Preview exactly one 1413 target with the narrow filter. Verify the raw SHA-256 before and after. Reconstruct all 11 original strings from output in index order and check the voice map against the report. For each record, require byte equality with the stored string encoded as UTF-8. Compare the observed extra escape only in a separate capture check. Confirm the generic exporter still returns its original 11 rows.
- With three records where the middle one is disabled and repeats the first, verify three TXT entries and three JSON rows in order, with flags `[true, false, true]`. Exercise empty and malformed records, genuine CR/LF versus literal escapes, stripped trees, limits, mixed bundles and cancellation. Verify no partial output or raw deletion on failure.
- Check both master and individual settings, saved and older presets, profile and File Filter skips, prefix, flatten, long and colliding Windows names, concurrent claims, overwrite conflicts, interrupted writes and retry with the converter disabled. Cover CLI and GUI preset selection. Existing examples include `test_monobehaviour_extractors.py`, `test_pipelined_dataminer.py`, `test_unity_text_export.py` and preset tests.

This is a planning document. No implementation, new asset acquisition or test execution took place.
