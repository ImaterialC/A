# S05 Independent Adversarial Audit — Kyouka Asset Explorer 1.1.6

**Target:** `ImaterialC/Kyouka-Asset-Explorer`, main at `81fcce33c4fa2f508e6f746d76a61c97ddfa2016`  
**Audit date:** 2027-01-01  
**Scope:** Media converters (USM multitrack/AWB), Spine CYSP-to-SKEL, Atlas Utility (M-08), bundle renamer and legacy batch script.

## Executive verdict

No Critical or High findings were identified in this scope. I found three reproducible Medium issues: a USM payload-offset field-width error, non-transactional AWB multi-output installation that can leave a permanently partial extraction, and a bundle-renamer journal durability gap after files have already moved. There is also a Medium USM synchronization risk that remains runtime-unverified because no representative game USM fixture was available.

The atlas pixel operations look materially safer than the feature set may suggest: the tested 90-degree path is correct in both directions, the multi-page grouping logic handles moved regions, and the pixel/dimension limits reject oversized inputs before full image decode. CYSP varint/table bounds are similarly defensive. The main usability gap is that M-08 is a safe region patcher, not a general atlas editor.

## Findings

### S05-01 — USM payload offset is read as 16 bits instead of one byte
**[SANDBOX-PROVEN] Medium**  
**Location:** `src/files/usm_audio.py:45-48`, `_extract_tracks`

The USM payload header is 24 bytes. Its first two fields are an unknown one-byte value followed by a one-byte payload offset; padding size follows at bytes 10–11. The parser currently does:

    offset = start + 8 + int.from_bytes(header[8:10], "big")

That combines the preceding unknown byte with the actual offset byte. The independently documented layout identifies the offset as one byte at block-body offset 1, and the WannaCRI helper reads `header[9]` directly ([format analysis](https://manalogues.com/posts/2024/02/28), [WannaCRI implementation](https://github.com/donmai-me/WannaCRI/blob/master/wannacri/usm/tools.py#L739-L755)).

With the preceding byte set to 1 and the valid offset byte set to 24, this code computes 280 rather than 24. The bounds check at line 47 then rejects the packet as an invalid audio payload. I reproduced that failure with a synthetic CRID/@SFA packet; ordinary zero-prefixed packets still passed the extraction harness.

**Impact:** Multitrack audio extraction and therefore the video conversion can fail on otherwise structurally valid files where that leading byte is non-zero. The real prevalence of non-zero values in the game corpus was not established.

**Recommendation:** Read the payload offset from `header[9]` (or explicitly validate the preceding byte if the implementation intends to support only zero there). Add a regression fixture with a non-zero byte 8 and a 24-byte offset.

### S05-02 — AWB outputs are installed one by one without rollback
**[SANDBOX-PROVEN] Medium**  
**Location:** `src/files/sound_file.py:188-196`, `298-307`, `SoundFile.convert`

The converter stages and validates all non-empty vgmstream WAVs first, which is good. It then installs the output set with a simple loop calling `source.replace(target)`. There is no rollback if a later replacement fails after earlier tracks have already reached the final directory.

This becomes sticky because the non-overwrite path treats any matching existing WAV as evidence that the AWB was already converted and returns `skipped` for the whole source (lines 188–196). I reproduced a second-track install failure: the first WAV remained installed, the second did not, and the next non-overwrite attempt would take the early skip path.

**Impact:** An I/O, permission, or disk-space failure during a multi-subsong install can leave an incomplete AWB extraction that is thereafter mistaken for a completed conversion. The raw AWB remains, but the user may not realize tracks are missing.

**Recommendation:** Commit the full output set transactionally. At minimum, keep a rollback list and remove already-installed outputs if any later replace fails; alternatively persist a per-source completion manifest and only report/skip when the complete expected set is present. Add a mocked failure on the second or later replace and assert the final directory is unchanged.

### S05-03 — Bundle renames can succeed without a durable undo batch
**[SANDBOX-PROVEN] Medium**  
**Location:** `src/bundle_renamer.py:486-508`, `511-535`, `_execute`; `_save` at lines 333–346

The apply path fingerprints a source, moves it with `rename_no_clobber`, and only then appends its undo entry to the in-memory batch. The journal is persisted after the loop in the `finally` block. If the process crashes after a move but before `_save`, or if `_save` fails, the files are renamed but there is no durable entry for the move. The code catches the save exception and explicitly returns a partial outcome with “Files moved but the undo journal could not be saved”; it does not roll the moves back.

I reproduced the ordering with an injected journal-save failure: the destination existed, the source no longer existed, and no durable journal was present.

**Impact:** A destructive batch can become non-revertible through the built-in UI/CLI. This is a recoverability and operator-trust issue, not data loss, but it defeats the strongest safety feature of this tool.

**Recommendation:** Use a write-ahead journal: durably record intended source/destination/fingerprint before each move, then mark completion; or roll back every completed move if the journal cannot be durably committed. Add failure injection for `_save`, including failure after the first and after the final move. Preserve the current no-clobber and hash checks.

### S05-04 — USM multitrack mixing discards the per-block frame-time field
**[UNVERIFIED-RUNTIME] Medium**  
**Location:** `src/files/usm_audio.py:29-57`, `89-101`; `mix_usm_audio`

The parser reads the full 32-byte chunk header but extracts only channel, type, packet length, payload offset and padding. It does not inspect bytes 16–19 of the 24-byte payload header (the four-byte frame-time field). It concatenates each channel’s payload packets into an ADX file and then gives each ADX to FFmpeg as an independent input starting at time zero. The CRI USM format analysis describes that frame-time field as a timestamp used to synchronize audio/video frames ([format analysis, frame-time field](https://manalogues.com/posts/2024/02/28)).

The code comment at line 89 assumes all stems already share the movie timeline, including leading silence. That may be true for the specific game assets supported so far, but this implementation does not validate or preserve the timestamp if a track starts late or has a discontinuity. No real multitrack USM sample was available to prove an audible desynchronization, so this is deliberately not presented as a confirmed defect.

**Impact if the format uses non-zero or discontinuous per-track frame times:** stripping those times and concatenating payload can move a stem earlier or collapse a gap; the later `amix` cannot restore the missing offset.

**Recommendation:** Add real fixtures with staggered track starts and packet gaps. Either derive leading silence/sample offsets from the frame-time values, preserve timestamps through an appropriate mux path, or document and assert the supported-file invariant (for example, all extracted audio packets are continuous and aligned from time zero).

### S05-05 — CYSP unit-data cache is process-global rather than MDB-scoped
**[SANDBOX-PROVEN] Low**  
**Location:** `src/cysp2skel.py:37-38`, `166-170`; `Cysp2Skel.unit_data`

`_unit_class_data` is a class attribute. The first converter instance to evaluate `unit_data` populates it from `self.get_unit_data()`; later instances return the same dictionary even when constructed with a different `mdb`. I reproduced the cross-instance leak with two instances backed by different unit mappings.

This is harmless when the process has exactly one immutable MDB for its entire lifetime. It becomes stale when a new MDB is opened, replaced, or selected in-process: a later skeleton build can resolve unit IDs against the first database's prefab/motion metadata.

**Recommendation:** Make this an instance cache, or key a shared cache by a stable MDB identity/version and invalidate it when the backing database changes. Add a test with two independent MDB objects, not just two output directories. The existing per-instance default-base cache is correctly separated; this finding concerns only unit metadata.

### S05-06 — Atlas compare ignores Kyouka derived-UV metadata
**[SANDBOX-PROVEN] Low**  
**Location:** `src/atlas_utility.py:55-69`, `299-305`, `704-725`; `AtlasRegion.derived_uv` / `_compare_pair`

Kyouka NGUI parsing retains `derived_uv` on each region, but the geometry dictionary used by atlas-to-atlas compare includes page, position, size, rotation, trim, border and padding only. If two manifests have identical pixel rectangles and image content but differing derived-UV values, the comparison reports the region unchanged. I reproduced this omission with the comparator's geometry projection.

**Impact:** A UV-only metadata drift is invisible in Compare. This matters only if `derived_uv` is intended to be a semantic input to downstream texture mapping; if it is provenance-only metadata, the omission is acceptable but should be explicit.

**Recommendation:** Either include `derived_uv` (and any relevant atlas-level UV origin) in comparison details/counts when both sides provide it, or document that M-08 compares pixel-space regions and intentionally ignores UV hints.

### S05-07 — The legacy batch renamer has weaker, independent preview/undo state
**[STATIC-VERIFIED] Low**  
**Location:** `rename_plugin_bundles.bat:81-112`, `151-177`, `225-252`

The batch file performs a preview pass and then performs a fresh recursive scan for the apply pass. It does not apply the exact frozen preview set, so files added between confirmation and the second scan can be renamed without appearing in the preview. It also truncates its single text undo log before each new non-revert operation (line 110), discarding the previous run's undo history.

This duplicates the built-in renamer, whose GUI has explicit preview/apply and preview-revert states and whose JSON journal supports multiple SHA-256-verified batches. The BAT log has no equivalent multi-batch/hash contract.

**Recommendation:** Deprecate the BAT implementation or reduce it to a thin wrapper around the CLI renamer. If it must remain standalone, snapshot the exact planned file set and retain multiple verifiable batches rather than rescanning and truncating a single log.

## Areas that passed focused checks

### Atlas rotation, multi-page handling and decompression limits

**[SANDBOX-PROVEN]** With Pillow 12.3.0, asymmetric RGBA pixel fixtures round-tripped exactly through the source-equivalent transpose/slice/rebuild transforms at 90°, 180° and 270°. The 90° direction is correctly inverted while slicing and restored while rebuilding; the test included transparent pixels and non-uniform colors.

**[SANDBOX-PROVEN]** The multi-page grouping harness exercised unchanged regions, cross-page movement, additions and removals. It detected a region moved from one page to another while preserving the untouched region.

**[STATIC-VERIFIED]** The pre-decode dimension guard rejects sides above 8192 and pages above 32,000,000 pixels; `load_atlas` additionally caps total declared page pixels and aggregate sprite pixels. That is a useful defense against decompression bombs. The 64-page / 8192-region limits and metadata-size cap are conservative but reasonable for downloaded game metadata. No 90-degree, multi-page or decompression-bomb defect was found in the tested path.

### CYSP binary bounds and base-cache behavior

**[SANDBOX-PROVEN]** The isolated parser harness accepted a valid animation-table offset and rejected truncated and overlong varints. Existing pinned tests also cover the 255/256 animation-count boundary, malformed tables, file/aggregate byte caps, symlink escapes and per-instance default-base caching.

**[STATIC-VERIFIED]** The five-byte varint ceiling, 32-bit range check, negative-count rejection, table-offset bound and CYSP input-directory containment are appropriately defensive. I did not find a confirmed out-of-bounds read in the reviewed parser.

### Movie conversion staging and cleanup

**[SANDBOX-PROVEN]** The mocked movie staging/commit path preserved an existing MP4 when cancellation occurred before the final replace, and installed a non-empty staged result only on success.

**[STATIC-VERIFIED]** `MovieFile.convert` uses a temporary directory within the extraction destination, shares a deadline with multitrack mixing, validates a non-empty staged MP4, checks cancellation immediately before installation, and replaces the final output only after success (`src/files/movie_file.py:150-247`). Temporary-directory cleanup also contains extracted ADX and intermediate mixed outputs on failure. No confirmed movie-output cleanup defect was found.

### Bundle renamer collision and path safety

**[STATIC-VERIFIED]** The planner uses case-folded sibling/destination checks, rejects converging destinations, checks paths under a validated root, rejects linked paths/game roots, and uses no-clobber moves. The pinned test module covers preview immutability, collision/case-fold behavior, linked paths, corrupt-journal backup, multiple batches, partial revert, cancellation and POSIX link/unlink edge cases. The write-ahead gap in S05-03 is the material exception.

## Overengineered / impractical aspects

1. **The BAT is a second product, not a compatibility shim.** It has a different undo format, different guarantees, a separate collision path and a weaker one-batch history. Keeping both is more likely to confuse operators than help them. Consolidate around the built-in CLI/GUI engine.
2. **M-08 is a patcher, not an atlas editor.** Rebuild accepts tight upright PNGs matching existing region dimensions; unknown files and wrong-sized replacements are rejected. It patches existing rectangles on fresh page copies and does not repack, resize, add or remove regions (`atlas_utility.py:767-805`, `839-870`). This is safe, but texture modders who need to add sprites or change dimensions will still need an external atlas packer and metadata editing.
3. **The Atlas workflow is path-and-table oriented.** The UI provides Inspect, Slice, Compare and Rebuild with folders and a results table, but no image thumbnails or side-by-side sprite preview (`src/ui/atlas_tab.py:209-270`, `411-457`). A checkerboard preview and before/after diff view would make it much easier to spot bad crops, trim/pivot mistakes and alpha issues before rebuilding.
4. **Media conversion has hidden dependency complexity.** Settings expose vgmstream and UsmToolkit path selection/auto-detection and a converter timeout (`src/ui/settings_tab.py:114-140`, `197-200`). FFmpeg is resolved as a sibling of UsmToolkit or from PATH (`usm_audio.py:70-75`), which is technically reasonable but should be shown in a dependency status panel. The app should report the exact executable/version it will invoke and distinguish single-track conversion from the extra multitrack-mix requirement.
5. **The Spine path is intentionally narrow.** The tab is a two-step “download dependencies, build .skel” flow keyed by one six-digit unit ID (`src/ui/spine_tab.py:25-76`). That is approachable for one character, but bulk unit export, dependency provenance and a clear per-input missing-file report would improve real modding workflows.

Defensive path checks, hash verification, page/region limits, and fresh-output directories are not overengineering here: these operations act on untrusted downloaded files and can overwrite valuable extracted assets. Keep the safety model; improve the user affordances around it.

## Test coverage and audit limitations

- A local isolated harness completed **32 checks** covering Pillow rotation slice/rebuild, multi-page comparison behavior, image-size guards, renamer preview/apply/revert and injected journal failure, CYSP varint/table/cache behavior, synthetic USM track extraction and payload-offset failure, mocked FFmpeg filter/output behavior, mocked UsmToolkit stage/commit/cancel behavior, and AWB partial-install failure.
- The harness mirrors the reviewed source algorithms and injects fake tool outputs; it is not a full import/integration run of the repository package. The sandbox could not resolve GitHub for a complete clone, so the pinned repository test suite was inspected but not executed from a checkout.
- The pinned tests include `tests/test_bundle_renamer.py` and `tests/test_cysp2skel.py`. No dedicated atlas, USM, sound-file or movie-file test module was present in the retrieved `tests/` listing.
- No representative game USM/AWB/CYSP asset corpus, actual vgmstream binary, FFmpeg process, UsmToolkit binary, or Windows CMD environment was available. Therefore the USM timestamp concern and batch-script runtime behavior remain unverified; no claim is made that end-to-end media conversion succeeds on production assets.
- UnityPy was not required for this scope.

## Recommended fix order

1. Correct the USM payload-offset field width and add a packet fixture with byte 8 non-zero.
2. Make AWB multi-file output installation transactional and add a second-replace failure test.
3. Make bundle rename journal persistence write-ahead or roll back completed moves on journal failure.
4. Validate USM frame-time alignment using real multi-track files, including delayed starts and packet gaps.
5. Scope CYSP unit metadata caching to the MDB instance/version.
6. Decide whether derived UV values are part of M-08 compare semantics and test/document that contract.
7. Replace the legacy BAT's independent algorithm with a CLI wrapper.

**Overall assessment:** the feature implementations are generally security-conscious and reasonably bounded. The most important fixes are not broad rewrites; they are transaction guarantees at file-install boundaries and correctness of a couple of binary metadata assumptions. The biggest product limitation is scope: M-08 patches known atlas regions rather than supporting full atlas authoring, while multi-track USM mixing needs corpus-backed synchronization tests before it should be treated as reliable for arbitrary USM files.
