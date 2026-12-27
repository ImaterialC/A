# M-08A implementation handoff — 2026-12-27

[Approved Rev 2](https://github.com/ImaterialC/A/blob/3d4b1429faa953e913b949210173696c7af3ae01/Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-m-08-all-in-one-atlas-utility-plan.md) · [v1.0.148 baseline](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/939f8ca4fc2b9506e47e7f099f1562b11b55aa23)

Use `D:\Kyouka-m08` on `feat/m-08a-atlas-utility-backend`. The three source changes are **local and uncommitted**. Include the untracked module when staging. The primary checkout stayed clean. All four baseline checks passed before coding. They do not cover this work.

## Changes and public API

`src/atlas_utility.py` implements the offline backend. Paths accept `str` or `Path`. Pass a `threading.Event` as `cancel` for cooperative cancellation.

```python
load_atlas(metadata, *, page=None, cancel=None) -> Atlas
sprite_paths(atlas) -> dict[tuple[str, int], str]
slice_atlas(metadata, output, *, page=None, restore_canvas=False, cancel=None) -> AtlasResult
compare_atlas(metadata, target, *, page=None, target_page=None, cancel=None) -> AtlasResult
rebuild_atlas(metadata, sprites, output, *, page=None, cancel=None) -> AtlasResult
```

- `Atlas.format` is `kyouka`, `xuat` or `spine`. Metadata and PNG header loading is independent of Pillow. `pages` and `regions` are tuples of frozen `AtlasPage` and `AtlasRegion` records. Page records expose name, path, width, height and pma. Region `key` is (name, index), default index -1. `box` is the physical exclusive rectangle. `canvas` is (left, top, original width, original height).
- `AtlasResult` exposes operation, counts, details and diagnostics. Keyed rows include name, index, page and status. Invalid inputs raise validation, I/O or decoder exceptions. Cancellation raises `AtlasCancelled` (RuntimeError). Existing output directories raise `FileExistsError`.
- Slice writes `atlas_slice_manifest.json` with `mode` (tight/restored) and `sprites` rows (name, index, path). Folder operations recompute paths and reject restored mode. A separate partial folder needs no manifest. Names retain subdirectories and one PNG suffix. Indexed stems use `__idxN`. All colliding stems receive a stable digest.

## CLI contract

`src/cli.py` dispatches before settings or interaction. `priconne_asset_extractor.py` preserves mixed flags for validation and handles missing requests in JSON mode. Exercise both direct CLI and the delegating `kyouka_asset_explorer.py` launcher, including equals syntax.

| Arguments | Exact count keys |
|---|---|
| `--atlas-slice META --output NEW_DIR [--restore-canvas]` | pages, sliced |
| `--atlas-compare META --atlas-target META [--atlas-target-page PNG]` | added, removed, modified, unchanged, geometry_changed, pixels_changed |
| `--atlas-compare META --atlas-target DIR` | modified, unchanged, wrong_size, missing, extra |
| `--atlas-rebuild META --atlas-sprites DIR --output NEW_DIR` | pages, replaced, supplied_unchanged, omitted |

All allow `--atlas-page PNG` for one page and `--json`. JSON emits one UTF-8 object with `operation` (slice/compare/rebuild), `outcome` (ok/error/cancelled), `counts`, `details` and `diagnostics`. Exit 0 includes differences. Exit 1 has empty counts/details and a diagnostic. Invalid combinations exit 2 on argparse stderr. Check GUI, interactive, downloader, orphan and repeated options.

## Test focus and remaining chores

- Compare matched rows use `changed_pixels` and upright exclusive `bbox`. Size changes skip pixel comparison. Atlas `changes` maps geometry fields to before/after pairs. Geometry and pixel totals count regions and may overlap. Extra folder rows carry status and path only.
- Check root/wrapped mSprites and Kyouka page ambiguity, compact/legacy Spine, multi-page overrides, all rotations, PMA warnings and restored offsets. Independently verify stored `CF/BE/AD` becomes `ABC/DEF` at 90 degrees. Verify RGB beneath zero alpha and unmasked placement on page two. Identical aliases pass. Changed overlaps fail before writing.
- Probe unsafe paths, links, case collisions, oversized headers/canvases, APNG, 16-bit PNGs, incomplete edits, cancellation and write failure. Cleanup is best effort. The game-folder guard recognizes Unity installation markers and common data directory names. Use separate derivative directories. Rebuild rereads validated files, so keep inputs stable during the operation.
- **Only check run** — `py -3.12 -m py_compile src/atlas_utility.py src/cli.py priconne_asset_extractor.py` exited 0. No runtime or fixture results. Chores owns test authoring and execution, real-file evidence, Ruff, G-09, Japanese-character checks, version and owning docs, source commit, push, PR and merge gates. M-08B remains separate.

[HANDOFF: READY FOR TESTING & CHORES]
