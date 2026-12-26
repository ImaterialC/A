# Precia Plan 02 — Home Pop-Out Prize Gacha Banner (`banner_10xxx`, Direct Overlay Workflow)

- **Status:** Ready for user review (designed for bounded direct execution — skip open-ended Agent Plan mode)
- **Target repo:** `ImaterialC/Precia-banner-printer` (building on local Milestone 1 handoff in `Precia/Reports/01_prize_gacha_30484.md`)
- **Primary sample input:** `banner_10426 [BC96EE5895-0FEFE415BC].png`
- **Visual reference (manual EN edit):** `banner_10423 [BBEF97AA02-CB5B57957C].png`
- **Template assets (3 layers):**
  - `Template/Prize_canChose_3.png` (`Can Choose` inner bubble fill)
  - `Template/Prize_Text_3.png` (`✨Prize Gacha✨` middle title)
  - `Template/Prize_Text_2.png` (`CHOOSE YOUR FOCUS CHARACTER!` bottom subtitle)
- **Target deployment directory:** `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha` *(confirm if `BannerGacha\` root is preferred for `banner_10xxx`)*

---

## 1. Core Insight: Direct Overlay-First (No `still_unit` Alignment Required)

Unlike `gacha_banner_30484` (which required aligning `still_unit_129531.png` to reconstruct a clean background), the Home Pop-Out Prize Gacha banner (`banner_10426` / `banner_10423`) is **fundamentally a fixed-layout direct text overlay**:

1. The character art, pop-out silhouette, rounded purple-gold frame, yellow speech bubble ring, and background sparkles stay intact from the original JP banner.
2. Three English PNG layers sit directly over the three fixed Japanese text regions:
   - **Layer 1 (Top-Left Bubble):** `Prize_canChose_3.png` covers `選べる` inside the original yellow speech bubble.
   - **Layer 2 (Middle Title):** `Prize_Text_3.png` covers `✨プライズガチャ✨` across the upper-middle frame.
   - **Layer 3 (Bottom Subtitle):** `Prize_Text_2.png` covers `ピックアップキャラを選択できる！` across the lower frame.
3. **`still_unit` is NOT required.** Because the layout is fixed and direct overlay covers virtually the entire JP text footprint, artwork alignment/warping is omitted from this banner recipe by default.

---

## 2. Hard Scope & Anti-Improvisation Guardrails

To prevent wasted quota and unrequested detours (lessons from `01_prize_gacha_30484`):

- **Strictly local inputs only:** Read ONLY the supplied banner PNG and the 3 template PNGs from `Template/` inside the Precia checkout (or explicit `--banner` CLI argument).
- **DO NOT** inspect `D:\CDN`, `Kyouka-Asset-Explorer-Beta`, `master.db`, `master_cdb_derived.db`, or external caches.
- **DO NOT** add auto-detection, Kyouka search, drag-and-drop UI, or `still_unit` fallback machinery in this milestone.
- **Keep every module under `250` lines** (hard CI cap `350` lines via `scripts/check_modularity.py`).
- **Do NOT touch `src/precia/version.py`** (handled automatically post-merge).

---

## 3. Proposed Modular Design (Zero Refactor of Existing `30484` Flow)

Keep the existing `gacha_banner_30484` flow untouched and add a dedicated, lightweight module for this banner type:

```text
src/precia/
├── core/
│   ├── prize_gacha.py           # Existing 256x128 gacha_banner_* reconstruction (untouched)
│   └── prize_home_banner.py     # NEW (~100-150 lines): direct 3-layer overlay for 256x256 banner_10xxx
├── build.py                     # Add banner-type routing (e.g., `prize-gacha` vs `prize-home`)
├── cli/
│   └── main.py                  # Add `--type` / sub-option (keep existing default working)
├── preview/
│   └── comparison.py            # Reuse existing side-by-side HTML preview (Left: JP | Right: EN)
└── integrations/
    └── retl_deployer.py         # Reuse existing SHA-256 verified approval & copy gate
```

### Module Responsibilities (`src/precia/core/prize_home_banner.py`)

1. **Input Validation:**
   - Verify the JP banner is RGBA and matches expected dimensions (check exact dimensions of `banner_10426` on disk, expected `256 x 256`).
   - Load `Prize_canChose_3.png`, `Prize_Text_3.png`, and `Prize_Text_2.png` from `Template/`.
2. **Declarative Fixed Placement Spec:**
   - Define a clean dataclass/dict holding exact `(x, y)` coordinates (and optional resize dimensions if template sprites are higher-res than target slots) calibrated once against `banner_10426` and visually verified against manual reference `banner_10423`.
3. **Minimal Edge-Leak Check & Cleanup (Only If Needed):**
   - On disk, inspect whether any JP stroke pixels from `選べる`, `✨プライズガチャ✨`, or `ピックアップキャラを選択できる！` peek out beyond the opaque pixels of the 3 EN sprites:
     - **Bubble (`選べる`):** If tiny brown pixels remain inside the yellow ring, fill a tight inner oval mask with matching cream-white (`#FFFFF5` / sampled bubble interior color) before pasting `Prize_canChose_3.png`.
     - **Middle (`✨プライズガチャ✨`):** Check whether `Prize_Text_3.png` already has a thick white outer border (as seen in `banner_10423`). If not, generate a clean soft white outer stroke/glow halo around `Prize_Text_3.png` (or subtle local mask) so no JP outline peeks through—without touching the character face on the right.
     - **Bottom (`ピックアップキャラを選択できる！`):** Verify `Prize_Text_2.png` fully covers the JP subtitle width/height; adjust placement/scale cleanly if any edge peeks out.
4. **Alpha Preservation:**
   - Preserve the original JP banner's alpha channel outside the pasted sprite bounds (keep transparent pop-out background intact; never introduce opaque bounding boxes).
5. **Output & Review Artifacts:**
   - Stage outputs under `output/PrizeHome/` (or `output/PrizeGacha/`):
     - Hashed EN PNG preserving the exact original filename (`banner_10426 [BC96EE5895-0FEFE415BC].png`).
     - Standalone `preview.html` (Left: Original JP | Right: Generated EN) via existing `preview/comparison.py`.
     - `review.json` with SHA-256 digest and destination path for safe `precia apply`.

---

## 4. CLI UX (Simple & Explicit)

- **Default run for this banner type:**
  - `precia build --type prize-home` (uses default `banner_10426 [BC96EE5895-0FEFE415BC].png` + `Template/`).
  - Or with another home Prize Gacha banner later: `precia build --type prize-home --banner <path_to_jp_banner.png>`.
- **Optional fine-tuning flags (only if needed during calibration):**
  - Keep layout constants centralized in `prize_home_banner.py` so adjustments are a 1-line edit; avoid bloating CLI flags prematurely.
- **Approval & Apply:**
  - Inspect `preview.html` (Left: JP | Right: EN).
  - Run `precia apply` (typing `APPLY`) to copy the exact hashed PNG into the confirmed `PriconneRe-TL` destination.

---

## 5. Implementation Steps & Verification Checklist

### Prerequisites (Local Checkout)
1. Place `banner_10426 [BC96EE5895-0FEFE415BC].png` (and optionally `banner_10423 [BBEF97AA02-CB5B57957C].png` as visual reference) in the Precia checkout, and add `Prize_canChose_3.png`, `Prize_Text_2.png`, `Prize_Text_3.png` to `Template/`.
2. Confirm exact `PriconneRe-TL` destination folder (`BannerGacha\PrizeGacha` vs `BannerGacha`).

### Execution Steps (Bounded Coding — No Plan Mode Needed)
1. Inspect exact pixel sizes and alpha bounds of `banner_10426`, `banner_10423`, and the 3 `Template/` PNGs in one quick local script.
2. Implement `src/precia/core/prize_home_banner.py` with calibrated coordinates and any minimal inner-bubble / white-halo cleanup only where actual pixel leaks exist.
3. Wire `--type prize-home` into `build.py` and `cli/main.py` without breaking existing `gacha_banner_30484` behavior.
4. Run `precia build --type prize-home` on `banner_10426` to generate the EN PNG and `preview.html`.
5. Visually verify `preview.html` (no peeking JP strokes, intact character/sparkles/alpha, visual parity with manual reference `banner_10423`).
6. Run `python scripts/check_modularity.py` and syntax/smoke checks; stop before installing into `PriconneRe-TL` until human approval.
