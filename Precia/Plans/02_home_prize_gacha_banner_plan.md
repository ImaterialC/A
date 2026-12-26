# Precia Plan 02 — Home Pop-Out Prize Gacha Banner (`banner_10xxx`) Draft Implementation Plan (v1)

- **Status:** Draft v1 (Lead AI proposal — ready for Smart Agent local inspection, critique, blocker check, and refinement)
- **Target repo:** `ImaterialC/Precia-banner-printer` (remote `main` @ `7361935a55a432444a9a5c9ff3daf940bf3a3df9`, plus local Milestone 1 work documented in `Precia/Reports/01_prize_gacha_30484.md` @ `129c8f728befce0e178a80f629ddd4723203e184`)
- **Primary sample input:** `banner_10426 [BC96EE5895-0FEFE415BC].png`
- **Visual reference (manual EN edit):** `banner_10423 [BBEF97AA02-CB5B57957C].png`
- **Template assets (3 layers in `Template/`):**
  - `Template/Prize_canChose_3.png` (`Can Choose` inner bubble fill)
  - `Template/Prize_Text_3.png` (`✨Prize Gacha✨` middle title)
  - `Template/Prize_Text_2.png` (`CHOOSE YOUR FOCUS CHARACTER!` bottom subtitle)
- **Confirmed deployment destination:** `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`

> **Note to Senior AI (Smart Agent):** This is Lead AI's initial draft prepared without direct pixel inspection of the new local PNGs. Feel free to challenge, simplify, or reshape module boundaries, cleanup heuristics, or CLI wiring based on what you observe in the local checkout and PNG files.

---

## 1. Core Design Principle: Direct Overlay-First (No `still_unit` Alignment)

Unlike `gacha_banner_30484` (which required aligning `still_unit_129531.png` to rebuild the background behind JP text), the Home Pop-Out Prize Gacha banner (`banner_10426`, matching the manual EN example `banner_10423`) is designed as a **fixed-layout direct text overlay**:

1. Keep the original JP character artwork, pop-out transparency, purple-gold rounded frame, background sparkles, and outer yellow speech-bubble ring untouched.
2. Composite 3 English PNG layers directly over the 3 fixed Japanese text slots:
   - **Top-Left Bubble (`選べる`)** -> `Template/Prize_canChose_3.png`
   - **Middle Title (`✨プライズガチャ✨`)** -> `Template/Prize_Text_3.png`
   - **Bottom Subtitle (`ピックアップキャラを選択できる！`)** -> `Template/Prize_Text_2.png`
3. **`still_unit` artwork is intentionally unused** for this banner type unless local pixel inspection reveals an unavoidable leak that cannot be handled cleanly by minimal local masking/halo around the overlay sprites.

---

## 2. Scope & Resource Boundaries

### In Scope
- Support the Home Pop-Out Prize Gacha banner type (`banner_10426` default sample, plus explicit `--banner <path>` for other banners of the same layout) using **only files already inside the local Precia checkout** (`banner_10426`, `Template/Prize_*.png`, and optional visual reference `banner_10423`).
- Keep the existing `gacha_banner_30484` workflow working without regressions.
- Reuse the standalone HTML comparison preview (**Left: Original JP** | **Right: Generated EN**) and human-approved deployment gate (`review.json` + SHA-256 verification + interactive `APPLY`) targeting:
  `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`
- Preserve exact hashed output filename (`banner_10426 [BC96EE5895-0FEFE415BC].png`).
- Comply with `AGENTS.md`: English-only codebase/docs, `< 250` lines soft / `< 350` lines hard cap per module (`scripts/check_modularity.py`), Windows non-UTF-8 console safety, and leave `src/precia/version.py` untouched.

### Out of Scope (Save Quota — Stay Local)
- No scanning or querying `D:\CDN`, `Kyouka-Asset-Explorer-Beta`, `master.db`, `master_cdb_derived.db`, or external caches.
- No `still_unit` alignment or visual search.
- No automatic banner-type detection across families, drag-and-drop UI, or live downloads.

---

## 3. Proposed Modular Layout (Draft)

```text
src/precia/
├── core/
│   ├── prize_gacha.py           # Existing 256x128 gacha_banner_* reconstruction
│   └── prize_home_banner.py     # NEW: direct 3-layer overlay for 256x256 banner_10xxx
├── build.py                     # Route between banner types (`prize-gacha` vs `prize-home`)
├── cli/
│   └── main.py                  # Expose banner-type selection (keep existing 30484 default intact)
├── preview/
│   └── comparison.py            # Shared side-by-side HTML comparison (Left: JP | Right: EN)
└── integrations/
    └── retl_deployer.py         # Shared SHA-256 verified approval & install to BannerGacha\PrizeGacha
```

---

## 4. Proposed Processing Pipeline (`prize_home_banner.py`)

1. **Validate & Load Local Assets:**
   - Load JP banner in RGBA (verify expected canvas size on disk, e.g., `256 x 256`).
   - Load `Template/Prize_canChose_3.png`, `Template/Prize_Text_3.png`, and `Template/Prize_Text_2.png` in RGBA.
2. **Declarative Placement Specification:**
   - Centralize `(x, y)` coordinates and target sizes (if any sprite requires clean resampling) in a typed spec inside `prize_home_banner.py`, calibrated against `banner_10426` and visually cross-checked with manual reference `banner_10423`.
3. **Minimal Leak-Check & Micro-Cleanup (Only Where Verified Necessary on Disk):**
   - Inspect real overlay coverage on `banner_10426` pixels first:
     - **Bubble (`選べる`):** If any JP brown stroke peeks inside the yellow speech bubble ring around `Prize_canChose_3.png`, fill a tight inner oval inside the ring with matching cream-white before compositing.
     - **Middle Title (`✨プライズガチャ✨`):** Check whether `Prize_Text_3.png` already carries a thick white outer halo like `banner_10423`. If JP strokes peek behind it, add a clean soft white outer stroke/glow behind `Prize_Text_3.png` without encroaching on the character face.
     - **Bottom Subtitle (`ピックアップキャラを選択できる！`):** Check whether `Prize_Text_2.png` fully covers the JP subtitle horizontally and vertically; tune scale/position cleanly if edges peek out.
4. **Alpha Preservation:**
   - Preserve the JP banner's exact alpha silhouette outside pasted sprites so pop-out transparency remains crisp with zero opaque box artifacts.
5. **Staging, HTML Preview & Safe Apply:**
   - Stage the generated EN PNG, standalone `preview.html`, and `review.json` locally under `output/` (keeping `30484` and `10426` review artifacts cleanly separated or clearly scoped).
   - Require human review of `preview.html` before `precia apply` copies the reviewed PNG to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha\banner_10426 [BC96EE5895-0FEFE415BC].png`.

---

## 5. Open Questions & Items for Smart Agent to Verify Locally

1. **Exact local file state & dimensions:** Verify whether `banner_10426`, `banner_10423`, and the 3 new `Template/` PNGs are already placed in the local checkout, and measure their exact pixel dimensions, alpha bounding boxes, and whether any sprite has fringe/compression artifacts.
2. **Real pixel-leak check:** Determine by inspecting actual pixels whether pure 3-layer pasting is already 100% clean or which specific region(s) need minimal inner-bubble fill / white outer stroke.
3. **Integration with existing local Milestone 1 code:** Check the exact current structure of `build.py`, `cli/main.py`, `preview/comparison.py`, `integrations/retl_deployer.py`, and `Precia.bat` (created locally in `01_prize_gacha_30484.md`, not yet pushed to GitHub) and propose the cleanest way to share preview + review/apply without breaking `30484` or exceeding line limits.
4. **Verification plan:** Confirm lean real-program verification steps (running the actual CLI on `banner_10426`, visually inspecting `preview.html` against `banner_10423`, checking `scripts/check_modularity.py`, and dry-run/protected apply checks—no bloated synthetic test churn).
