# M-08 All-in-One Atlas Utility — Rev 2 implementation plan

Kyouka users can slice extracted atlas pages, compare versions or edits, and rebuild new PNG pages without moving sprites or changing the source. Use clean-room Python and Pillow for NGUI UIAtlas JSON and Spine text atlases. Keep one implementation for the CLI and GUI.

The [approved M-08 scope](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4fc2b9506e47e7f099f1562b11b55aa23/ROADMAP.md#L33-L43) and the decisions below are settled. The rest is a proposal for review. [Lead’s Rev 1](https://github.com/ImaterialC/A/blob/9c49e90901135258f6a4df09047012f1d52fced4/Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-m-08-all-in-one-atlas-utility-plan.md) remains available for comparison.

## Scope and decisions

- **New paths only.** Remove Rev 1’s overwrite prompt and `allow_overwrite`. Keep source pages, metadata, edited PNGs and existing outputs intact. Never write to game folders, rewrite metadata, repack bundles, edit skeletons, translate or deploy.
- **Tight Rebuild.** Slice defaults to upright, tightly cropped PNGs. Optional restored canvases are for inspection only. Rebuild accepts exact tight dimensions. Never resize, guess a crop, or discard edits in padding.
- **Partial replacements.** A folder can contain just one edited tight sprite. Preserve every omitted sprite from its original page. Reject invalid replacements before producing output.
- **Both atlas families.** Preserve page dimensions, positions and orientation, including indexed frames and multi-page Spine. Compare two atlases or an atlas and a tight sprite folder.

For example, the local `AtlasCommon.json` describes `common_broadcast_banner` as 103 × 107 with padding of 12 left, 13 right, 13 top and 8 bottom. Tight Slice exports 103 × 107. Restored Slice places it at (12, 13) on a transparent 128 × 128 canvas. Rebuild must reject the 128 × 128 edit and give the expected size.

## Delivery sequence

**Two sequential PRs.** M-08A delivers a usable command-line utility. M-08B adds the desktop workflow after M-08A merges and Windows and Ubuntu validation pass on the resulting `main`. This keeps image correctness independently reviewable at the cost of a second release and documentation update.

| PR | Scope | Ready when |
|---|---|---|
| M-08A | Shared backend, CLI and launcher | Both formats pass the pixel, safety and CLI checks below. Users can run all three operations without Tk. |
| M-08B | Atlas under Converter, using the merged backend | All three operations match the CLI results. Both Converter panels pass native layout, cancellation and regression checks. |

## Audit against v1.0.148

On 2026-12-27, local `main`, `origin/main` and GitHub matched [939f8ca4](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/939f8ca4fc2b9506e47e7f099f1562b11b55aa23). [PR #203](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/203) had merged. No PRs were open. Issues #96 and #170 were open. [Windows and Ubuntu validation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52024196972), publish and sync succeeded on that commit. This is baseline evidence only.

| Rev 1 assumption | Finding and proposed correction |
|---|---|
| Kyouka JSON might contain `material` or `mSprites` | The [exporter](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/monobehaviour_extractors.py#L1567-L1580) writes `sprites`. Parse the two dialects separately. |
| A texture hint identifies its PNG | [The extraction test](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/tests/test_monobehaviour_extractors.py#L290-L317) pairs a prefixed JSON and PNG with an unprefixed texture name. Require a unique candidate or a user choice. |
| Slice turns a stored 90° region counterclockwise | Spine already stored it counterclockwise. Slice must turn it clockwise. Test the upright result independently. |
| A PNG round-trip promises byte identity | Compare decoded RGBA across the whole page. PNG compression and ancillary chunks can change. Only inputs must retain their file hashes. |
| Editing `src/cli.py` covers all entry points | The [launcher](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/priconne_asset_extractor.py#L153-L197) can launch Tk or remove `--cli` before parsing. Handle both entry points. |
| A main tab has space | There are 11 tabs. [Ten builders](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/gui.py#L1537-L1548) include [Download and Preview together](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/gui.py#L1660-L1666). No fit measurement exists for a twelfth. |

### Evidence limits

The local reference pair named in [the optional extraction test](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/tests/test_monobehaviour_extractors.py#L1081-L1146) was inspected read-only. `D:\Kyouka-Reference\AtlasCommon.json` contains 628 top-level `mSprites` entries, `mPixelSize` and a material instance ID. The companion PNG header reports 2048 × 2048 RGBA8. No source bundle was opened.

| Reference | SHA-256 |
|---|---|
| AtlasCommon.json | `5D8A0C9B09F2275D36EC03317AE853555B3B5E69EA482D52B3584E040E861272` |
| AtlasCommon.png | `C63ADFEFCBA47EC52334E45591EBFFAA65F8E5308EFB7B74E7EDF5234B0D197E` |

This establishes the observed JSON shape. Nested dumps, real Spine pages, M-08 parser behavior and native Tk fit remain unverified. No implementation or test run occurred in this review.

## M-08A — backend and headless workflow

Keep one new `src/atlas_utility.py` with small immutable page, region and atlas records, plus operation results. Share parsing, page resolution, validation, filename mapping and upright crops. Import Pillow only for image work. [Pillow is already required](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/requirements.txt#L3). No new runtime, plugin system, external executable or extraction pipeline changes.

### 1. Read metadata and bind pages

**Kyouka.** Require `schema_version=1`, `source_type="NGUI.UIAtlas"`, `coordinate_origin="top_left_pixels"` and a matching `sprite_count`. Read `atlas`, `source_bundle`, `texture_name`, `texture_width`, `texture_height`, `pixel_size`, `derived_uv_origin` and `sprites`. Each [sprite](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/monobehaviour_extractors.py#L1323-L1357) has `name, x, y, width, height`, flat `borderLeft`, `borderRight`, `borderTop`, `borderBottom`, `paddingLeft`, `paddingRight`, `paddingTop`, `paddingBottom` and nullable `derived_uv`. Crop top-left pixels directly. Ignore UVs and pixel scale for geometry.

**XUAT / Unity.** Accept a root `mSprites` list and a single explicit `MonoBehaviour.mSprites` wrapper with the same pixel fields. Cover the wrapper with a synthetic fixture. Reject ambiguous lists and unknown schemas. Avoid recursive key searches. Never use `material.instanceID` as a file reference.

**PNG selection.** For NGUI, prefer an explicit PNG. Otherwise check a safe sibling texture hint and the sibling formed by removing the entire `.atlas.json` or `.json` suffix and adding `.png`. Deduplicate candidates. If zero or multiple files match, request an explicit PNG. Check every known dimension against the actual PNG. Use the PNG when metadata dimensions are null. Preserve its full size even when the outermost sprites occupy less space.

**Spine.** Parse `.atlas` and `.atlas.txt` by page and region sections, tolerating BOM, CRLF and optional indentation. Blank lines separate pages. Distinguish page `size` from region `size`. Accept legacy `xy + size` and `offset + orig` or compact `bounds` and `offsets`. Reject conflicting geometry. Default to no rotation, index −1, zero offsets and tight original size. Keep page `pma` visible. Skip unrelated properties such as nine-patch hints without treating them as regions.

Resolve declared PNG paths beneath the atlas directory. A single-page override can recover a renamed page. For multiple pages require the declared relative paths, and identify each missing page. Never bind by directory order. The existing [text classification](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/tests/test_wave1_skel_and_flatten.py#L101-L108) already covers both suffixes. Leave `src/cysp2skel.py` and its binary inputs alone.

### 2. Prove orientation before round-trip

Use upright tight dimensions `w × h`. Crop from the top left at `x, y`, with exclusive right and bottom edges. Reject negative positions, nonpositive dimensions, non-integers and physical rectangles outside the page before calling Pillow.

| Stored rotation | Page footprint | Slice transpose | Rebuild transpose |
|---|---|---|---|
| absent, false, 0 or 360 | w × h | none | none |
| true or 90 | h × w | ROTATE_270 | ROTATE_90 |
| 180 | w × h | ROTATE_180 | ROTATE_180 |
| 270 | h × w | ROTATE_90 | ROTATE_270 |

[Spine’s format](https://esotericsoftware.com/spine-atlas-format#Region-sections) and [libGDX’s AtlasRegion](https://github.com/libgdx/libgdx/blob/master/gdx/src/com/badlogic/gdx/graphics/g2d/TextureAtlas.java#L519-L524) describe counterclockwise storage. [libGDX swaps axes at 90°](https://github.com/libgdx/libgdx/blob/master/gdx/src/com/badlogic/gdx/graphics/g2d/TextureAtlas.java#L82-L86). Treat 180° and 270° as rectangular extensions. Reject arbitrary angles. No runtime compatibility claim follows from this math.

```text
Stored at 90°      Expected upright Slice
C F                A B C
B E                D E F
A D
```

Use six distinct pixels at a nonzero page origin. Hand-author both expectations. Opposite mistakes can cancel in a round-trip. Test inverse placement separately with a changed corner.

Restored Slice uses transparent margins. For NGUI place at (left padding, top padding). For Spine use (offsetX, originalHeight − offsetY − h) after rotation. Validate the expanded canvas and placement before allocating. Keep pixel values as stored, including premultiplied pages. Warn that edits must use the same alpha convention.

### 3. Share identity and file rules

- Match exact logical `(name, index)` across pages, with −1 for unindexed sprites. A page move is a layout change. Reject duplicate keys with both locations. Keep semantic case distinct from filesystem case.
- Keep safe nested names such as `ui/icon_01.png`. Use `fx_spark__idx0.png` for index 0. Precompute paths for the whole atlas. On a case-folded or literal suffix collision, append a short stable digest of the logical key to each colliding stem. Recheck uniqueness, including file versus folder conflicts. Fail on unresolved collisions or excessive path length.
- Validate untrusted relative paths through [path_safety](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/path_safety.py#L46-L95). Reject traversal, absolute paths, drives, device names, invalid components and resolved escapes. Do not follow directory links during folder scans. Keep names stable when the folder moves. [Derivative layout](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/derivative_layout.py#L186-L236) handles compound suffixes but its shortening depends on destination length. Avoid the extraction claim ledger.
- Write a small `atlas_slice_manifest.json` with mode and key-to-relative-path mapping. Recompute expected paths from current metadata. Never trust paths supplied by a manifest. Reject restored folders for tight Compare and Rebuild even when a sprite happens to have zero padding. A separate edits folder without a manifest must use the same tight names and sizes.

### 4. Compare and rebuild

**Compare.** Report added, removed and unchanged entries. A matched key may change both geometry and pixels. Report page, position, size, rotation, trim or NGUI border and padding changes separately. Compare upright crops of equal dimensions. A size mismatch has no pixel count. For folders show modified, unchanged, wrong size, missing and extra PNGs. Missing entries are informational in a partial folder. Keep a single result row per key and explicit totals.

Count a pixel once if any RGBA channel differs, including RGB under zero alpha. Take the bounding box of the combined channel mask in upright pixels. [Pillow defaults to alpha-only bounding boxes](https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.getbbox), which can hide RGB-only changes. Skip visual diff rendering for this proposal.

**Rebuild.** Match the supplied files against the full atlas mapping, even when only one file is present. Require at least one matching PNG. Reject unknown, unreadable, ambiguous or wrong-sized replacements before publishing any page. A missing sprite file means keep the original pixels. A missing source page is still an error.

Copy each base page at its original dimensions. Rotate replacements back and [paste without a mask](https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.paste). This replaces transparent and translucent pixels directly. No clearing pass or compositing is needed. Preserve all other pixels, including gutters. Output every page at its original relative path under the new root.

Report replaced, supplied but unchanged, and omitted counts in both CLI and GUI. For a single changed `common_broadcast_banner.png` in `AtlasCommon`, expect 1 replaced, 0 supplied unchanged and 627 omitted. An all-identical selection remains a valid round-trip.

Skip pixel-identical replacements. If a changed rectangle shares pixels with another region, stop with the affected keys before writing. This conservative rule covers aliases and partial overlap without an edit conflict resolver. Unmodified round-trips still work.

**Resource and output limits.** Proposed starting caps are 16 MiB of metadata, 64 pages, 8,192 regions, 512 characters per name, 16,384 folder entries and 16 levels of nesting. The region and name limits mirror [the exporter](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/monobehaviour_extractors.py#L45-L58). Bound page and canvas allocations to 8,192 per side and 32 megapixels each. Cap cumulative page pixels and total sprite canvas pixels separately at 256 megapixels per atlas. These are proposed limits, not format maxima.

Check real PNG headers, dimensions and bit depth before decode. Reject animated or 16-bit input to avoid silent loss. Preserve Pillow bomb protection. Process sequentially with at most one active page per side, close images on every exit, cap diagnostics and check cancellation between pages and regions.

Require a fresh output directory. Validate paths and collisions first. Create outputs exclusively and track only files created in this run. Clean up those files on cancellation or failure, report anything left behind, and never replace existing paths. Report success only after all writes finish. Avoid a promise of atomic multi-file publication.

### 5. Expose the same operations in the CLI

| Operation | Proposed arguments |
|---|---|
| Slice | `--atlas-slice META --output NEW_DIR [--restore-canvas]` |
| Compare | `--atlas-compare META --atlas-target META_OR_FOLDER` |
| Rebuild | `--atlas-rebuild META --atlas-sprites DIR --output NEW_DIR` |

Allow `--json` and single-page `--atlas-page PNG` for each. Allow `--atlas-target-page PNG` only for a second single-page atlas. Reuse the current `--output`. Reject mixed operations, orphan options, `--manifest`, downloader switches and GUI or interactive flags. Match [the existing validation tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/tests/test_cli_bundle_json.py#L942-L969).

Update `priconne_asset_extractor.py` headless detection and its missing-dependency JSON path, including `--flag=value`. The primary `kyouka_asset_explorer.py` delegates there. Extend [CLI validation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/cli.py#L1914-L1951) and dispatch before [settings load or interaction](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/cli.py#L2107-L2132). No network, settings mutation, Tk launch or Unity bundle work. Leave existing command payloads alone.

Use exit 0 for completed operations including reported differences, 1 for operation errors and 2 for argument errors. After successful parsing, JSON mode emits one UTF-8 object with operation, outcome, counts, bounded details and diagnostics. Keep argparse errors on stderr.

## M-08B — proposed Converter UI

Keep [Converter](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/gui.py#L2054-L2061) in its current slot. Place the existing [LocalConverterTab](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/ui/local_converter_tab.py#L80-L99) and a new `src/ui/atlas_tab.py` inside a `Section.TNotebook`. Default to Offline Files. This costs one inner header but avoids another fixed-width main tab.

```text
Converter
[ Offline Files ] [ Atlas ]
Metadata  [________________________________] [Browse]   [Page…]
Mode      [ Slice ▾ ]   [ ] Restore canvas for inspection
Output    [________________________________] [Browse]   [Run]
NGUI · 1 page · 628 sprites                  Filter [________]
Name                      Page         Size        Status
common_broadcast_banner   AtlasCommon   103 × 107   Tight
```

This sketch illustrates placement only. Switch the middle controls by mode. Compare exposes the second page picker for an atlas target. Rebuild shows both edits and output folders. Keep Run visible and scroll inputs if needed. Filter one bounded table and render large results in small batches.

- `src/gui.py` snapshots inputs and uses [the existing background runner](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/gui.py#L6447-L6479) with `show_log=False`, `pipeline_mode=False` and `RunCancellation`. Return one bounded result. Keep Tk calls on the main thread and distinguish cancellation from success.
- Respect G-12. [Busy locking](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/gui.py#L6326-L6399) leaves notebook and tree navigation available. Guard action bindings while busy or closing. Follow [Settings](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/ui/settings_tab.py#L565-L628) and [Spine](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/src/ui/spine_tab.py#L80-L93) for disposal of callbacks, wheel bindings and traces.
- Preserve G-09. No imports of GUI shell, config, dataminer, UnityPy, pystray or Pillow in the new view. Keep existing conversion and retry state separate.

## Verification and delivery

Run the A checks before promoting M-08A. For M-08B, repeat the A regressions and add the native Windows checks. Keep fixture results separate from real-file evidence.

| Gate | Evidence required before promotion |
|---|---|
| A — fixtures | Offline tests for both JSON forms, explicit wrapper, nullable dimensions, prefixed and ambiguous pages, legacy and compact Spine, multiple pages, indexed names, every rotation, offsets and the independent six-pixel example. |
| A — pixels | Full decoded RGBA equality on unchanged pages. Verify changed corners, semitransparent and fully transparent replacements, RGB-only and alpha-only diffs, simultaneous geometry changes, gutters and untouched pages. Check restored folder rejection. |
| A — partial folders | Supply only one changed sprite, including a rotated frame on page two. Verify every pixel outside its footprint, all page dimensions and the result counts. Try a valid edit alongside a wrong-sized PNG and expect no output. Cover empty folders, unknown PNGs and missing source pages. |
| A — failures | Malformed, out-of-bounds, oversized, unsafe and overlapping inputs, conflicting paths, existing destinations, cancellation and injected write failure. Verify input hashes, closed handles, honest partial-output diagnostics and repeatability in a new directory. |
| A — CLI | Exercise both launcher and direct CLI, equals syntax, missing dependencies, invalid combinations, JSON stdout and exit codes. Verify settings and network isolation. Run existing bundle JSON, path and extraction regressions. |
| B — native Windows | Measure full application at 980 × 680 with Tk scaling 2.0. Check main headers, both Converter panels, every mode, long paths, keyboard traversal, scrolling, Run and Cancel. [Settings’ 956 × 331 shell simulation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/tests/test_settings_tab.py#L100-L142) is a useful stress case before inner trim. Scope [Converter test lookup](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/939f8ca4/tests/test_local_converter_tab.py#L31-L45) to the original child. Exercise double submit, cancellation, error recovery, close and late callbacks. |
| A — local evidence | With local derivatives only, check the one-banner example on a disposable copy of the reference pair above. Check any explicitly identified Spine pair separately. Name exact files and outcomes. Keep unrun cases unverified. No private asset commits or broad downloads. |

### Handoff per PR

- **M-08A** uses `tests/test_atlas_utility.py` and `tests/test_atlas_cli.py`. Keep Tk and the existing Converter view unchanged.
- **M-08B** starts on a new branch from the verified merged `origin/main`. Add `tests/test_atlas_tab.py` and adjust the existing Converter test lookup. Compare GUI and CLI results for the same partial replacement, including counts and decoded page pixels.

The coding pass begins only on explicit instruction. Recheck live main before creating the proposed M-08A `D:\Kyouka-m08` worktree and `feat/m-08-atlas-utility` branch. If the baseline changes, review affected seams again. Under the current implementation-only rules, limit the coding pass to source, at most one syntax check and the required handoff in `ImaterialC/A`. Assign test authoring and execution to an explicit testing and chores pass unless those rules are overridden.

For each PR, Chores adds the regression tests, updates the owning documents and calculates the next patch from live `main`. Update `src/__init__.py`, `README.md` and `LEDGER.md` together. If uninterrupted, M-08A would be 1.0.149 and M-08B 1.0.150. Neither is reserved.

Verify the final revision with focused tests, relevant CLI or native smoke, Ruff with no new findings, G-09, zero raw Japanese in touched source and tests, compileall and full discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`. Record the tested commit, outcomes, skips and outstanding checks.

Retain the Rev 1 green-only release procedure for the authorized chores phase. Verify Windows and Ubuntu on the exact final PR head before squash merge, then verify merged main and CI before the next PR. Fall back to Lead for publication if authentication is unavailable. This planning pass authorizes no source edits or release actions.
