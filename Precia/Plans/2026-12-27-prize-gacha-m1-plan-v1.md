# Precia Milestone 1 — Draft Implementation Plan (v1, Lead AI Proposal)

- **Status:** Draft v1 for Smart Agent critique, blocker discovery, and expansion
- **Target repo:** `ImaterialC/Precia-banner-printer` (`main` @ `7361935a55a432444a9a5c9ff3daf940bf3a3df9`)
- **Context brief:** `ImaterialC/A` -> `Precia/Comms/00_initial_brief.md` (`e95407c7bff6b44d910cef49bf415e2c4a67f549`)
- **Target deployment directory (user-specified):** `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`

> **Note to Senior AI (Smart Agent):** This is a first-pass draft from Lead Web AI built without local pixel inspection of the PNGs on disk. Treat every module boundary, coordinate assumption, and technical choice below as open to critique, simplification, or replacement based on what you actually observe in the local files.

---

## 1. Milestone 1 Scope (1 Banner Type First, Default CLI Paths)

### In Scope
1. **Single Banner Recipe (`prize_gacha`)** designed behind a lightweight, extensible recipe/plugin contract so future banner types can be added one by one and auto-detected later without refactoring core code.
2. **Default CLI Execution (No Drag-and-Drop Yet):**
   - `precia build` runs cleanly with default paths pointing at the repo's real sample inputs (`gacha_banner_30484 [5E6036A78A-7F37E127BA].png`, `still_unit_129531.png`, and `Template/`), while still accepting explicit CLI overrides (`--banner`, `--source`, `--recipe`, `--out-dir`).
   - `precia preview` (also auto-triggered at the end of `build`) generates a standalone side-by-side HTML comparison (**Left: Original JP** | **Right: Artificial Generated EN**), plus optional interactive overlay/slider inspection and alignment diagnostics.
   - `precia apply` deploys human-approved staged PNG(s) into the target `PriconneRe-TL` directory (`C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`), preserving exact `[HASH1-HASH2].png` filenames.
3. **Strict Modularity & Repo Hygiene:**
   - Every Python module under `src/precia/` stays well below `250` lines (hard CI cap `350` lines via `scripts/check_modularity.py`).
   - English-only code, docstrings, comments, and CLI output; Windows non-UTF-8 console safe.
   - Do not manually edit `VERSION` in `src/precia/version.py` (handled automatically post-merge).

### Explicitly Deferred (Not in Milestone 1)
- Drag-and-drop UI or web upload interface.
- Auto-detection across multiple banner families (only the recipe interface hook is introduced now).
- Kyouka truth-version sync, synonym resolution, and PriconneRe-TL Glossary v4 integration.
- Dynamic character/CV text rendering (will enter with the next banner family, e.g., pop-out `banner_10424`).

---

## 2. Proposed Modular Architecture

```text
src/precia/
├── config.py                    # Config loader (update defaults to support Template/ & recipe deploy subdirs)
├── version.py                   # Untouched (auto-bumped by CI after PR merge)
├── core/
│   ├── models.py                # Shared dataclasses: AlignResult, QualityMetrics, BuildResult, RecipeSpec
│   ├── aligner.py               # Artwork-to-banner alignment (SIFT+RANSAC + optional sub-pixel ECC)
│   ├── color_match.py           # Optional masked exposure/color alignment on non-text character region
│   ├── frame_mask.py            # Inner-canvas vs border/alpha preservation helpers
│   ├── compositor.py            # Multi-layer sprite/template placement & alpha compositing
│   └── quality_gate.py          # Non-text ROI similarity/inlier check -> AUTO_OK / NEEDS_REVIEW
├── recipes/
│   ├── base.py                  # Abstract BannerRecipe contract (name, deploy_subdir, match_score stub, build)
│   ├── registry.py              # Recipe registry (manual lookup now; auto-select hook for later)
│   └── prize_gacha.py           # PrizeGacha recipe (frame preservation + Prize_Decor_1, Prize_Text_1, Prize_canChose_*)
├── preview/
│   └── html_report.py           # Standalone HTML report (Left: Original JP | Right: Generated EN + slider/metrics)
├── integrations/
│   ├── staging.py               # Read/write local staging manifest linking generated PNGs -> target deploy subdir
│   └── retl_deployer.py         # Safe copy of approved staged PNGs into PriconneRe-TL target path
└── cli/
    ├── main.py                  # Top-level argparse router (thin)
    ├── build_cmd.py             # `precia build` handler
    ├── preview_cmd.py           # `precia preview` handler
    └── apply_cmd.py             # `precia apply` handler (interactive or --yes confirmation)
```

---

## 3. Proposed End-to-End Pipeline for `prize_gacha`

1. **Load Inputs:**
   - Original JP banner (RGBA): default `gacha_banner_30484 [5E6036A78A-7F37E127BA].png`
   - Clean unit artwork (RGB/RGBA): default `still_unit_129531.png`
   - Template component sprites in `Template/`:
     - `Prize_Decor_1.png`
     - `Prize_Text_1.png`
     - `Prize_canChose_1.png` / `Prize_canChose_2.png` (variant selectable, e.g., `--badge choose1|choose2|none` or default config)
2. **Stage 1 & 2 Alignment (`core/aligner.py`):**
   - Mask out transparent exterior (and optionally weight/prioritize the right-hand character region where JP text does not occlude the character).
   - Estimate transform (`estimateAffinePartial2D` via SIFT + Lowe ratio + RANSAC) from `still_unit_129531.png` to the JP banner canvas.
   - Refine to sub-pixel precision with `cv2.findTransformECC` on the clean character ROI if it improves correlation; reject anomalous rotation/scale.
   - Warp `still_unit` onto the banner dimensions with Lanczos resampling.
3. **Color / Exposure Alignment (`core/color_match.py`):**
   - Measure luminance/color delta between original banner and warped artwork inside the unoccluded character ROI; apply gentle gain/offset only if measurable drift exists (keep toggleable so we do not degrade already-matching colors).
4. **Border & Alpha Preservation (`core/frame_mask.py` + `recipes/prize_gacha.py`):**
   - Keep the original banner's outer rounded-rectangle alpha silhouette and purple border frame, replacing the interior cleanly with the warped artwork without leaking JP text edges (especially around top-left `選べる`).
5. **English Template Layering (`core/compositor.py` + `recipes/prize_gacha.py`):**
   - Composite `Prize_Decor_1.png`, `Prize_Text_1.png`, and the selected `Prize_canChose_*.png` badge according to a declarative recipe layout spec (JSON/YAML or typed dataclass coordinates/scales in `recipes/prize_gacha.py`), avoiding hardcoded magic numbers scattered across core code.
6. **Quality Gate & Staging (`core/quality_gate.py`, `integrations/staging.py`):**
   - Compute alignment metrics (inliers, scale, angle, character-ROI SSIM/MAE) -> classify `AUTO_OK` vs `NEEDS_REVIEW`.
   - Write generated PNG to `output/staged/PrizeGacha/<original_filename>` and record metadata in `_work/staging_manifest.json` (including resolved deploy target `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`).
7. **HTML Preview (`preview/html_report.py`):**
   - Emit standalone `output/preview.html` showing **Left: Original (JP)** vs **Right: Artificial Generated (EN)** on a dark checkerboard background, plus an optional interactive overlay slider / pixel-diff toggle and status badges.
8. **Human Approval & Deployment (`integrations/retl_deployer.py`, `cli/apply_cmd.py`):**
   - After inspecting `output/preview.html`, user runs `precia apply` (supports `--dry-run` and target override).
   - Copies approved PNGs into `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha` without altering `[HASH1-HASH2].png`.

---

## 4. Known Risks, Unverified Assumptions & Potential Blockers (For Smart Agent to Audit on Disk)

1. **UNVERIFIED — Exact Asset Dimensions & Sprite Cleanliness (`Template/`):**
   - Inspect exact pixel sizes, bounding boxes, and alpha channels of all four `Template/Prize_*.png` files on disk.
   - Check whether `Prize_Decor_1.png` or `Prize_canChose_*.png` contain opaque background artifacts, white fringe/halo, or clipped corners that could degrade compositing quality.
   - Confirm the visual difference and intended default between `Prize_canChose_1.png` and `Prize_canChose_2.png` (bubble tail left vs right).
2. **UNVERIFIED — Border Ring Thickness vs JP Text Bleed:**
   - Because there is no separate purple-border PNG in `Template/`, check the exact border thickness (in pixels) of `gacha_banner_30484 [5E6036A78A-7F37E127BA].png` and verify whether the top-left yellow `選べる` bubble overlaps the inner edge of the purple border. Determine the cleanest border-preservation method (geometric rounded-rect mask, color/edge ring, or procedural border restoration).
3. **UNVERIFIED — True Geometric Transform Between `still_unit_129531.png` and `gacha_banner_30484`:**
   - Measure on disk whether the banner uses strictly isotropic scale + translation, slight anisotropic stretch, or any crop/color grading shift compared to `still_unit_129531.png`.
4. **UNVERIFIED — Template Directory Case & Config Mismatch:**
   - Repo root uses `Template/` (capital `T`) while `config.example.json` currently uses `"templates_dir": "templates"` and `deployment.gacha_banner_subdir` does not yet model recipe-specific subdirectories like `PrizeGacha`. Recommend the cleanest config design (also mindful of case-sensitive Linux CI vs Windows local runs).
5. **UNVERIFIED — Path Handling for `C:\[Gacha]\...`:**
   - Square brackets `[Gacha]` in Windows paths can break naive `glob.glob()` calls in Python unless `Path` operations or `glob.escape()` are used. Ensure all path handling avoids raw globbing on the root path.
6. **Verification Plan (Real-Program-First):**
   - Run the actual CLI (`precia build`, inspect real `output/preview.html` and real alignment numbers on `gacha_banner_30484` + `still_unit_129531.png`, test `precia apply --dry-run`), plus `python scripts/check_modularity.py` and lean unit tests covering core invariants (no bloated mock suites).
