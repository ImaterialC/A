# Kyouka Implementation Plan (Rev 1 — Lead Draft for Smart Agent Critique) — `M-08` All-in-One Atlas Utility (Option B, `v1.0.149`)

- **Date:** 2026-12-27
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer — Critique, Refine & Develop) → Chores/Tester Agent (Verification, Sync, Commit, Push, PR & Merge when all green)
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `939f8ca4fc2b9506e47e7f099f1562b11b55aa23` (`v1.0.148`, PR #203 merged)
- **Target Version:** `1.0.149` (allocated and synced by Chores/Tester Agent after verification)
- **Roadmap Authorization:** `M-08` — All-in-One Atlas Utility (Option B, Owner-Approved; unlocked now that `M-09` decomposition, the 3-PR Dual-AI Audit Hardening cycle, and `v1.0.148` cross-project JSON CLI are all merged).
- **Status:** **Rev 1 — Lead Draft Open for Smart Agent Critique & Development** — Smart Agent is explicitly invited to verify every format detail, UI seam, and Pillow edge case against live `v1.0.148` source, push back on any flaw, and produce a refined Rev 2 plan (or proceed directly if clean).

---

## 1. Objective & Strict Product Guardrails

Build a **clean-room Python + Pillow** (zero `.NET 6`, zero external executables) **All-in-One Atlas Utility** supporting **Slice**, **Compare**, and **Rebuild** on extracted **derivative PNG textures + atlas metadata** for both Priconne atlas formats:

1. **NGUI `UIAtlas` JSON:**
   - Kyouka's extracted `.atlas.json` schema (`src/monobehaviour_extractors.py` Wave 2A UIAtlas extraction).
   - XUAT / Unity `mSprites` JSON format (both top-level `mSprites` list and nested MonoBehaviour dump structures).
2. **Spine Texture Atlas (`.atlas` / `.atlas.txt`):**
   - LibGDX / Spine text atlas format (including `rotate: true` / `rotate: 90` / `180` / `270`, `xy`, `size`, `orig`, `offset`, `index`, `bounds`, `offsets`, and **multi-page** atlases).

### Non-Negotiable Scope Guardrails
- **Strictly derivative-only:** Operates ONLY on extracted atlas metadata files (`.atlas.json`, `.json`, `.atlas`, `.atlas.txt`) and their sibling/selected PNG texture pages.
- **Strictly OUT OF SCOPE:** Never reads/writes/repacks `.unity3d`, `.skel`, `.cysp`, `.cdb`, or `.sig` files; never modifies original game bundles or runs CAT/translation editing.
- **Non-destructive by default:** Slice writes into a dedicated output directory; Rebuild writes to a new output path (never silently overwrites the source atlas PNG unless the user explicitly chooses an output path and confirms overwrite, using atomic temp-file + `os.replace()`).
- **Strict G-09 & Zero-JP:** Any new GUI module (`src/ui/atlas_tab.py`) must import ZERO `src.gui`, `src.config`, `src.dataminer`, `UnityPy`, or `pystray` (Pillow is lazy-imported inside backend `src/atlas_utility.py`, never top-level in `src/ui/`). Zero raw Japanese characters in all new/touched `src/` and `tests/` files.
- **Bounded safety:** Enforce path-safety containment (`src/path_safety.py`) on every sprite name / page filename (reject `..`, drive letters, absolute paths, NUL bytes, Windows reserved names, and output-root escapes), cap atlas file size / sprite count / image dimensions against decompression bombs, and preserve RGBA alpha cleanly without premultiplication corruption.

---

## 2. Proposed Architecture & Modules

### 2.1 `[NEW]` `src/atlas_utility.py` — Pure Headless Backend Engine (Zero `tkinter` / `UnityPy`)
Keep all parsing, geometry, slicing, comparison, and rebuilding in one clean, independently testable module (lazy-importing `PIL.Image` only when pixel operations execute so metadata inspection/parsing works even without Pillow):

1. **Normalized Data Model (Frozen Dataclasses):**
   - `AtlasPage(filename: str, width: int | None, height: int | None, format_name: str, filter_mode: str, repeat_mode: str)`
   - `AtlasRegion(name: str, page_filename: str, x: int, y: int, width: int, height: int, rotate_deg: int = 0, orig_width: int = 0, orig_height: int = 0, offset_x: int = 0, offset_y: int = 0, index: int = -1, border: tuple[int, int, int, int] = (0, 0, 0, 0), padding: tuple[int, int, int, int] = (0, 0, 0, 0))`
   - `ParsedAtlas(format_kind: str, source_path: Path, pages: tuple[AtlasPage, ...], regions: tuple[AtlasRegion, ...], warnings: tuple[str, ...])`
     - `format_kind`: `"ngui_kyouka"` | `"ngui_xuat"` | `"spine"`
   - `SliceResult`, `CompareRegionDiff`, `CompareResult`, `RebuildResult` (all serializable via `to_dict()` for CLI `--json` or report export).

2. **Format Parsers (Auto-Detect + Explicit Override):**
   - **`parse_ngui_atlas_json(path: Path) -> ParsedAtlas`:**
     - Inspects live `src/monobehaviour_extractors.py` `.atlas.json` output schema (`sprites` / `mSprites`, `texture_name` / `material` / sibling PNG resolution, `x`, `y`, `width`, `height`, `borderLeft/Right/Top/Bottom`, `paddingLeft/Right/Top/Bottom`).
     - Handles XUAT `mSprites` JSON exports (`mSprites: [{name, x, y, width, height, border*, padding*}]`).
     - Resolves the companion PNG page cleanly (explicit `page_override` > JSON texture hint in same dir > `<stem>.png` sibling).
     - Validates coordinates (`x >= 0`, `y >= 0`, `width > 0`, `height > 0`) and flags out-of-bounds or duplicate sprite names cleanly without crashing.
   - **`parse_spine_atlas(path: Path) -> ParsedAtlas`:**
     - Parses both Spine 3.x (`xy: x, y`, `size: w, h`, `orig: ow, oh`, `offset: ox, oy`, `rotate: true|false|90|180|270`, `index: -1`) and Spine 4.x (`bounds: x, y, w, h`, `offsets: ox, oy, ow, oh`, `rotate: 90|180|270`) headers and multi-page blocks.
     - Resolves each page PNG relative to the atlas directory using `src/path_safety.py` containment (rejecting traversal in page filenames).
     - Preserves `index >= 0` disambiguation (`<name>__idx<index>.png` or `<name>_<index>.png` deterministic naming — Smart Agent to verify cleanest round-trip convention with Rebuild).
   - **`parse_atlas(path: Path) -> ParsedAtlas`:** Auto-detects format by extension + content signature cleanly.

3. **Operation 1 — `slice_atlas(...) -> SliceResult`:**
   - Supports **NGUI** and **Spine (single & multi-page)**.
   - Coordinate & rotation accuracy:
     - **NGUI:** Top-left origin `(x, y, x + w, y + h)`. Optional `apply_padding: bool = False` (default `False` = exact tight sprite crop for 1:1 round-trip Rebuild; optional `True` = expand onto transparent canvas with `paddingLeft/Right/Top/Bottom` for preview/inspection).
     - **Spine:** Top-left origin `(x, y)`. When `rotate_deg == 90` (i.e., `rotate: true` or `rotate: 90` in Spine): packed region on the atlas page has dimensions `(packed_w = height, packed_h = width)` — crop `(x, y, x + height, y + width)` and rotate **90° counter-clockwise** (`Image.Transpose.ROTATE_90` / verify exact Spine CW-vs-CCW convention against a real sample or canonical LibGDX spec!) so the sliced sprite is upright `(width, height)`. Also support `180` and `270` cleanly.
     - Optional `restore_orig_canvas: bool = False` for Spine trimmed sprites (`orig_width`, `orig_height`, `offset_x`, `offset_y` — noting Spine `offset_y` is bottom-up!). Default `False` keeps tight unrotated `(width, height)` for lossless round-trip Rebuild; emit a lightweight `atlas_slice_manifest.json` sidecar in the output folder recording original metadata + mode (`tight` vs `padded`/`untrimmed`) so Rebuild can validate exact compatibility!
   - Sanitizes every sprite filename via `src/path_safety.py` (handles nested `/` in Spine region names safely under `output_dir`, rejects traversal, resolves case-insensitive Windows collisions deterministically).
   - Writes PNGs atomically (`mkstemp` + `os.replace`) and supports `cancel_event: threading.Event | None` + progress callback.

4. **Operation 2 — `compare_atlases(base_atlas, target_atlas_or_dir, ...) -> CompareResult`:**
   - Supports two practical workflows translators/modders actually use:
     - **Atlas vs. Atlas:** Compare two versions of an atlas (e.g., old TruthVersion vs. new TruthVersion, or JP vs. EN/edited atlas) by sprite name → classifies each region as `unchanged`, `modified_pixels` (pixel RGBA diff count + bounding box), `modified_geometry` (size/rect/rotation changed), `added`, or `removed`.
     - **Atlas vs. Sliced Folder:** Compare an atlas against a folder of edited sprite PNGs → identifies which sprites are `modified_pixels` (ready to rebuild), `unchanged`, `dimension_mismatch` (warns before rebuild!), `missing_in_folder`, or `extra_in_folder`.
   - Optionally writes a visual diff preview or JSON summary report.

5. **Operation 3 — `rebuild_atlas(atlas_path, sprites_dir, output_dir, ...) -> RebuildResult`:**
   - **In-place layout rebuild (exact UV preservation):** Loads the original atlas PNG page(s) in `RGBA`, clears each replaced sprite's exact target rectangle to transparent `(0, 0, 0, 0)` (preventing alpha ghosting!), applies inverse rotation for Spine (`rotate: true/90/180/270`), validates exact pixel dimensions against `(region.width, region.height)` (or crops back from `orig`/`offset` if `atlas_slice_manifest.json` indicates `restore_orig_canvas=True`, failing loudly on dimension mismatch unless explicitly allowed), and pastes the replacement sprite directly with alpha replacement (NOT alpha-over compositing!).
   - Leaves untouched sprites byte-for-byte identical in their original positions on the atlas page.
   - Multi-page Spine support: rebuilds only pages that exist in the atlas (or all pages into `output_dir`), writing each rebuilt PNG atomically and never modifying the original source PNG unless `output_dir == source_dir` AND `allow_overwrite=True` (disabled by default!).
   - **Strict round-trip invariant:** `Slice (tight) -> Rebuild (unmodified sprites)` MUST produce a **pixel-identical RGBA image** (for every region covered by the atlas, and byte/pixel-identical across the entire page when cloning from the base page) for BOTH NGUI and rotated/multi-page Spine atlases!

---

### 2.2 `[NEW]` `src/ui/atlas_tab.py` + `[MODIFY]` `src/gui.py` — Clean G-09 Compliant GUI Tab
- Add a focused **`Atlas Utility`** tab in the main notebook (`src/gui.py` wires callbacks, busy-lock G-12, cancellation, and background thread; `src/ui/atlas_tab.py` owns all widgets with **zero** `src.gui`/`config`/`dataminer`/`UnityPy`/`pystray` imports, reusing `src/ui/palette.py`, `src/ui/scroll_helper.py`, `src/ui/tooltips.py`).
- **Compact layout (must fit `980x680` @ `tk scaling 2.0` cleanly!):**
  - Top input selector bar: Atlas Metadata file (`.atlas.json` / `.json` / `.atlas` / `.atlas.txt`) + optional Page PNG override + auto-detected format/page/region summary badge.
  - Sub-mode selector or 3 clean action panels:
    1. **Slice:** Output folder picker + `Tight (1:1 Rebuild-ready)` vs `Restore Padding / Original Canvas` toggle + **Slice Atlas** button.
    2. **Compare:** Target Atlas or Edited Sprites folder picker + **Compare** button + filterable results table (`Sprite`, `Page`, `Status`, `Base Size`, `Target Size`, `Diff Pixels`).
    3. **Rebuild:** Edited Sprites folder picker + Output folder picker (distinct from source by default) + **Rebuild Atlas PNG(s)** button.
  - Interactive Region/Result `ttk.Treeview` showing parsed regions (Name, Page, X, Y, W×H, Rotate, Status) with search filter, plus proper `dispose()` detaching all `StringVar` traces and scroll controller (preserving A-17 hygiene).
  - Respects G-12 (`_set_busy`) and `RunCancellation` cleanly.

### 2.3 `[MODIFY]` `src/cli.py` — Optional Headless CLI Support (Clean & Bounded)
- Expose lightweight non-interactive CLI sub-operations (following `--inspect-cdb` / `--list-bundles` patterns, zero GUI/UnityPy imports):
  - `--atlas-slice <atlas_path> --output <dir>` (`--restore-canvas`, `--json`)
  - `--atlas-compare <atlas_path> --atlas-target <other_atlas_or_dir>` (`--json`)
  - `--atlas-rebuild <atlas_path> --atlas-sprites <dir> --output <dir>` (`--json`)
- Keeps all existing CLI commands (`--update-master-db`, `--list-bundles`, `--manifest`, `--validate-sample`, etc.) 100% untouched.

---

## 3. Open Questions & Design Seams for Smart Agent Critique

Smart Agent should inspect live `v1.0.148` source (`src/monobehaviour_extractors.py`, `src/cysp2skel.py`, `src/gui.py`, `src/ui/settings_tab.py`, `src/ui/spine_tab.py`, `src/cli.py`) and critique/refine these seams:

1. **Exact `.atlas.json` schema in `src/monobehaviour_extractors.py`:** Verify every exact key name emitted by Kyouka's Wave 2A UIAtlas extractor (e.g., `sprites` vs `mSprites`, `texture`, `material`, `pixel_size`, `coordinates`) and any XUAT `mSprites` variations so the parser handles both natively.
2. **Spine `rotate: true` / `90` direction (CW vs CCW):** Verify exact LibGDX / Spine-Unity rotation convention (`rotate: true` = 90° clockwise in the atlas page, so Slice rotates 90° CCW or CW? Confirm against LibGDX `TextureAtlas.java` / `spine-runtimes` spec AND test with an asymmetric L-shaped synthetic sprite in round-trip!).
3. **Spine duplicate names (`index >= 0`) and `/` in region names:** Propose the cleanest deterministic filename mapping between Slice and Rebuild so nested paths (e.g., `ui/icon_01`) and indexed animation frames (`fx_spark` with `index: 0, 1, 2`) never collide and round-trip 100% losslessly.
4. **GUI Notebook Tab Count & `980x680` @ `tk scaling 2.0` budget:** Verify how many tabs currently exist in `KyoukaAssetExplorerApp` and whether adding `Atlas Utility` keeps the tab bar and tab contents cleanly within `980x680` @ `tk scaling 2.0` (or if `Atlas Utility` should live inside `Local Converter` as a sub-tab vs top-level tab — give an honest recommendation!).
5. **Scope sizing (1 PR vs 2 PRs):** Recommend whether `M-08` should ship in **1 clean PR (`v1.0.149`)** (backend + CLI + GUI tab) or split into **M-08A** (backend + CLI + full round-trip tests) and **M-08B** (GUI tab + Tk tests) if diff size would exceed comfortable review bounds.

---

## 4. Verification & Autonomous Release Contract (Updated Owner Directive)

- **Stage 1 — Smart Agent (Tier 4):**
  - `/plan` pass first: audit this Rev 1 draft against live `v1.0.148` (`939f8ca4`), critique/develop into Rev 2 in `ImaterialC/A`.
  - Coding pass (after plan confirmation): implement in isolated worktree (`D:\Kyouka-m08` on `feat/m-08-atlas-utility` from `origin/main` `939f8ca4`), write lean zero-network, zero-JP tests in `tests/test_atlas_utility.py` (and `tests/test_atlas_tab.py` if GUI included), stop after `py -3.12 -m py_compile` ONLY, and publish handoff report to `ImaterialC/A`.
- **Stage 2 — Chores / Tester Agent (Tier 3 — FULL GREEN AUTONOMY):**
  - Run all focused suites, real native Windows Tk smoke (if GUI touched), CLI smoke, Ruff (`0` added findings), G-09 AST scan (`0` violations in `src/ui/*`), zero-JP scan (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), and `1.0.149` version/doc sync.
  - **Owner-Authorized Full Publish & Merge:** Once ALL local gates pass, **Chores Agent is explicitly authorized to commit, push the branch, open the PR, wait for Windows + Ubuntu CI to turn ALL GREEN, and squash-merge directly to `main`** (only fall back to Lead Web AI for PR/merge if `gh` CLI is unauthenticated on the local machine).
