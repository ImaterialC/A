# Precia Plan 02 (v2) — Home Pop-Out Prize Gacha Banner (`banner_10xxx`) Execution-Ready Implementation Plan

- **Status:** Execution-Ready Plan v2 (pixel-verified against local checkout; awaits owner approval before implementation)
- **Supersedes / Refines:** Lead AI Draft Plan v1 (`Precia/Plans/02_home_prize_gacha_banner_plan.md` @ `b2182b6d423649ed0aa8f2218a3733444f68667e`)
- **Milestone 1 Baseline:** Local checkout of `ImaterialC/Precia-banner-printer` (`7361935a55a432444a9a5c9ff3daf940bf3a3df9` + local Milestone 1 files from `Precia/Reports/01_prize_gacha_30484.md` @ `129c8f728befce0e178a80f629ddd4723203e184`)
- **Primary Sample Input (Local):** `banner_10426 [BC96EE5895-0FEFE415BC].png` (`256 x 256` RGBA)
- **Template Assets (Local `Template/`):**
  - `Template/Prize_canChose_3.png` (`53 x 56` RGBA)
  - `Template/Prize_Text_3.png` (`175 x 64` RGBA)
  - `Template/Prize_Text_2.png` (`237 x 60` RGBA)
- **Deployment Target (Confirmed on Disk):** `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`

---

## 1. Local Checkout & Pixel Audit Findings (Critique of Draft v1)

Direct pixel inspection of `banner_10426 [BC96EE5895-0FEFE415BC].png` and the three `Template/` sprites uncovered **four real discrepancies/blockers** against Draft v1's "direct 3-layer overlay + optional white halo" assumption.

> **Key Finding:** Pure 3-layer direct overlay **fails visually on all 3 text zones**. A naive paste leaks JP strokes above and between English letters, creates a double yellow ring smudge in the speech bubble, and smashes the bottom subtitle into both the middle title and the bottom purple/gold card border. However, **localized ROI-bounded cleanup + OpenCV TELEA inpainting** eliminates 100% of these defects cleanly **without requiring `still_unit` artwork**.

| # | Area | Exact Measured Reality on Disk | Blocker in Draft v1 | Proven Zero-`still_unit` Fix |
|---|---|---|---|---|
| 1 | **Missing visual reference** | `banner_10423 [BBEF97AA02-CB5B57957C].png` is **not present** in `d:\Precia-banner-printer` (nor in `PriconneRe-TL\...\BannerGacha\`). | Draft v1 assumed local cross-check against `banner_10423`. | Calibrate exclusively from `banner_10426` + `Template/` sprites; never reference `banner_10423` in code. |
| 2 | **Zone 1: Top-left bubble (`選べる` -> `Prize_canChose_3.png`)** | Bubble yellow ring: `x=5..53, y=62..136`; JP `選`/`る` brown strokes **kiss the inner edge of the yellow ring**. `Prize_canChose_3.png` (`53 x 56`) has a **~39 px yellow ring sliver** baked into top-left (`x<24, y<22`) + stray bottom-right corner fringe (`x>44, y>48`). | Naive paste leaks upper-left `選` stroke and creates a double yellow ring smudge. | Detect largest connected golden-yellow ring component -> morphological close (`5x5`) -> flood-fill strict interior -> clear interior + 1 px adjacent kissing brown strokes with sampled bubble cream RGB (`~[255, 255, 250]`). Strip top-left yellow sliver & corner fringe from `Prize_canChose_3.png` in memory (source PNG untouched), LANCZOS-fit to `48 x 51`, center at `(29, 98)`, and clip strictly to the bubble interior mask. |
| 3 | **Zone 2: Middle title (`✨プライズガチャ✨` -> `Prize_Text_3.png`)** | JP brown outline spans `x=3..165, y=138..182` with a uniform tall horizontal top edge (`y≈138..145`). `Prize_Text_3.png` (`175 x 64`) already has a 2-3 px white halo, **but** dips down over lowercase `r i z e`, the word gap, and `a c h a` (`y≈150..155`). Also carries a ~4 px brown cutout dot on the right tip of its left sparkle (`x=19..21, y=27..33`). | Pure overlay exposes the entire top bar of `プライズガチャ`. Thickening a white halo to cover ~15 px would create an ugly white blob. | Tight ROI (`x=6..170, y=132..195`) around JP brown strokes -> morphological close + dilate (`11x11`) to capture JP fill + JP white halo while strictly protecting the speech bubble outer contour and the card frame's rounded top-left corner -> `cv2.inpaint(..., 6, cv2.INPAINT_TELEA)` -> composite `Prize_Text_3.png` (neutralizing the `3x7` px left-sparkle dot to white halo in memory) at `(3, 134)`. |
| 4 | **Zone 3: Bottom subtitle (`ピックアップキャラを選択できる！` -> `Prize_Text_2.png`)** | JP subtitle spans `x=7..235, y=197..235` (`229 x 39` px) inside card interior (`x=5..232, y<=242`). `Prize_Text_2.png` is `237 x 60` px (opaque `233 x 54`) — **15 px taller** than the JP slot — and its small-caps (`HOOSE YOUR`, `OCUS`, `HARACTER`) sit lower than JP kanji/kana tops. | Native 1:1 paste collides with `Prize Gacha`, smashes the bottom purple/gold card border, clips off the right card edge, **and** still leaks JP tops above small-caps. | Tight ROI (`x=6..232, y=194..241`): detect JP brown outline + yellow fill (wide enough to capture anti-aliased brown edges so zero brown boundary smears occur) -> close + dilate (`9x9`) while protecting left/right/bottom frame borders (`x<5`, `x>=232`, `y>=242`) -> `cv2.inpaint(..., 5, cv2.INPAINT_TELEA)` -> LANCZOS-fit `Prize_Text_2.png` to `226 x 46` at `(6, 195)`. |

### Architectural & Integration Audit of Milestone 1 Codebase

Current local modules in `src/precia/` are compact (31-79 lines each; `scripts/check_modularity.py` passes cleanly), but four Milestone 1 assumptions need clean generalization:

1. **Hardcoded single sample & staging directory (`build.py`, `cli/main.py`):** `PNG`, `PREVIEW`, `RECORD`, and `BANNER` are module-level constants pointing only to `gacha_banner_30484` inside `output/PrizeGacha/`. Writing `banner_10426` into the same folder would clobber `30484`'s review state.
2. **Mandatory `correlation` float in `retl_deployer.reviewed_files()`:** Direct-overlay/inpaint home banners have no `still_unit` alignment correlation. Rather than faking `1.0`, `review.json` should store `filename`, `kind`, SHA-256 digests, honest kind-specific diagnostics, and optional `warning`.
3. **Hardcoded `256 x 128` + flat background in `preview/comparison.py`:** `banner_10426` is `256 x 256` with a transparent pop-out upper half. `preview.html` needs dynamic native dimensions (`256 x 256` vs `256 x 128`), a subtle CSS alpha checkerboard behind `<img>` so transparency/fringe defects are immediately visible, and generic metadata lines.
4. **Safe `--banner <path>` filename preservation:** `review.json` must record the exact target basename (`filename`), and `retl_deployer` must validate `Path(filename).name == filename` before installing to `BannerGacha\PrizeGacha\<filename>`.

---

## 2. Decisions for Owner Sign-Off

1. **CLI & Staging Isolation (`--kind` + separate staging dirs):**
   - **Recommended:** Keep `output/PrizeGacha/` and default `--kind prize-gacha` 100% backward-compatible for `30484` (including double-clicking `Precia.bat`), and stage Home Pop-Out banners in `output/PrizeGachaHome/` via:
     - `precia build --kind prize-home [--banner <path>]`
     - `precia preview --kind prize-home`
     - `precia apply --kind prize-home`
   - *Alternative:* Single staging folder `output/PrizeGacha/` where `preview`/`apply` always act on whichever banner was built last (clobbers `30484` review state).
2. **In-memory template micro-cleanup vs mutating `Template/*.png` on disk:**
   - **Recommended:** Strip `Prize_canChose_3.png`'s top-left yellow sliver/corner fringe and `Prize_Text_3.png`'s `3x7` px left-sparkle brown dot **in memory at composite time**, leaving `Template/*.png` untouched on disk.

---

## 3. Proposed Modular Design (`AGENTS.md` Compliant)

All modules stay strictly within layer boundaries and well below the `250`-line soft limit (`350`-line hard limit). `src/precia/version.py` is **untouched**.

```mermaid
flowchart LR
    CLI["cli/main.py<br/>build / preview / apply<br/>--kind prize-gacha | prize-home"]
    BUILD["build.py<br/>Kind router + staging + review.json"]
    PG["core/prize_gacha.py<br/>256x128 still_unit rebuild (unchanged)"]
    PH["core/prize_home_banner.py [NEW]<br/>256x256 localized cleanup + 3-layer overlay"]
    PREV["preview/comparison.py<br/>Dynamic size + alpha checkerboard HTML"]
    DEP["integrations/retl_deployer.py<br/>Filename + SHA-256 gate -> BannerGacha/PrizeGacha"]

    CLI --> BUILD
    CLI --> DEP
    BUILD --> PG
    BUILD --> PH
    BUILD --> PREV
```

### Module-by-Module Changes

1. **`src/precia/core/prize_home_banner.py` [NEW, ~165 lines]:**
   - Pure image processing (`numpy`, `cv2`, `PIL.Image`, `dataclasses`); zero CLI/HTML/deploy imports.
   - Validates `(256, 256)` RGBA input.
   - Declarative layout constants & typed `HomeBannerResult` (`clean_background`, `generated`, `bubble_interior_px`, `mid_inpaint_px`, `bot_inpaint_px`, `warning`).
   - `_clean_bubble()`: Watertight largest-component golden ring detection -> interior flood-fill -> sampled cream fill (including 1 px kissing brown strokes) -> returns interior clear mask, bubble protection mask, and cream RGB.
   - `_inpaint_middle_title()`: Tight ROI `x=0..182, y=126..196` brown stroke detection -> close/dilate (`11x11`) -> protects bubble outer contour, card frame top/left & rounded top-left corner, and right character flower (`x >= 170`) -> `cv2.inpaint(..., 6, cv2.INPAINT_TELEA)`.
   - `_inpaint_bottom_subtitle()`: Tight ROI `x=0..242, y=190..245` brown+yellow text detection inside `x=6..233, y=194..238` -> close/dilate (`9x9`) -> protects card borders (`x<5`, `x>=232`, `y>=242`) -> `cv2.inpaint(..., 5, cv2.INPAINT_TELEA)`.
   - `_prepare_templates()`: Strips `Prize_canChose_3.png` yellow sliver + stray corner, neutralizes `Prize_Text_3.png` left-sparkle dot, LANCZOS-fits bubble (`48x51`) and subtitle (`226x46`).
   - `build_home_banner()`: Runs cleanup, composites bubble (clipped to interior), middle title `(3, 134)`, bottom subtitle `(6, 195)`, and restores exact `original.getchannel("A")`.
   - Sanity warning if bubble interior pixel count falls outside `[1200, 3500]`.
2. **`src/precia/build.py` [MODIFY, ~105 lines]:**
   - Preserves `prize-gacha` (`30484` + `output/PrizeGacha/`) behavior while adding `"kind"` and `"filename"` to `review.json`.
   - Adds `prize-home` (`banner_10426` default or explicit `--banner <path>`, staging to `output/PrizeGachaHome/`).
   - Cleans stale non-`clean.png` candidate PNGs in `output/PrizeGachaHome/` when switching `--banner`.
3. **`src/precia/preview/comparison.py` [MODIFY, ~52 lines]:**
   - Supports dynamic native dimensions (`256 x 256` vs `256 x 128`), pure-CSS repeating checkerboard background behind `<img>` for pop-out alpha inspection, and generic summary/warning lines.
4. **`src/precia/integrations/retl_deployer.py` [MODIFY, ~55 lines]:**
   - Generalizes `reviewed_files()` to read `filename` from `review.json`, enforce plain-basename safety (`Path(filename).name == filename`), verify PNG + HTML SHA-256 hashes, and surface optional `warning` (or `< 0.75` correlation warning for `prize-gacha`).
   - Preserves exact destination (`C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha\<filename>`), exclusive create (`"xb"`), no-overwrite guard, and TOCTOU re-check.
5. **`src/precia/cli/main.py` [MODIFY, ~115 lines]:**
   - Adds `--kind {prize-gacha,prize-home}` (default `prize-gacha`) to `build`, `preview`, and `apply`.
   - Adds `--banner <path>` to `build` (valid for `prize-home`; rejected cleanly for `prize-gacha`).
   - Rejects `--title-side` cleanly for `prize-home`.
   - `Precia.bat` requires no mandatory changes (double-click remains `prize-gacha`; CLI passthrough supports `Precia.bat build --kind prize-home`, etc.).

---

## 4. Verification Plan

1. **Modularity & syntax checks:**
   - `python scripts/check_modularity.py`
   - `python -m py_compile` on all new/modified modules under `src/precia/`.
2. **Real Home Pop-Out build (`banner_10426`):**
   - `python -B -m precia build --kind prize-home`
   - Confirm `output\PrizeGachaHome\banner_10426 [BC96EE5895-0FEFE415BC].png`, `clean.png`, `preview.html`, and `review.json` exist with exact `256 x 256` RGBA size and pixel-identical alpha channel vs original JP.
3. **Milestone 1 regression check (`gacha_banner_30484`):**
   - `python -B -m precia build`
   - Confirm `output\PrizeGacha\` remains unaffected (`~0.963` correlation).
4. **Safety guards:**
   - Verify `--kind prize-home --title-side left` exits cleanly with an error.
   - Verify non-interactive `apply --kind prize-home` refuses installation without interactive TTY `APPLY`.
5. **Human visual review & deployment (owner):**
   - Open `output\PrizeGachaHome\preview.html` (`Precia.bat preview --kind prize-home`) and inspect scaled + native `256 x 256` views on the alpha checkerboard.
   - Run `Precia.bat apply --kind prize-home` interactively and type `APPLY` only after visual approval.
