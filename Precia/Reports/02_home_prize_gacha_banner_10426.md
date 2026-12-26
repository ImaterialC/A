# Home Pop-Out Prize Gacha (`banner_10426`) | Implementation Handoff

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Added `src/precia/core/prize_home_banner.py` (`build_home_banner`, `_clean_bubble`, `_inpaint_middle_title`, `_inpaint_bottom_subtitle`, `_prepare_templates`) for 256x256 Home Pop-Out Prize Gacha banners using localized JP cleanup + 3-layer overlay without `still_unit` alignment. Updated `src/precia/build.py` (`build`, `stage_paths`, `_build_prize_home`, `_build_prize_gacha`, `_clean_stale_candidates`) to route `prize-gacha` vs `prize-home` with isolated staging under `output/PrizeGachaHome/`. Updated `src/precia/preview/comparison.py` (`comparison`) with dynamic native dimensions, pure-CSS alpha checkerboard background, and generic metadata/warning lines. Updated `src/precia/integrations/retl_deployer.py` (`reviewed_files`, `ReviewedCandidate`) to read and validate `filename` from `review.json` alongside SHA-256 verification and optional warnings. Updated `src/precia/cli/main.py` (`build_parser`, `apply_reviewed`, `main`) to expose `--kind {prize-gacha,prize-home}` on `build`, `preview`, and `apply`, plus `--banner` on `build`.
- Test Focus: Inspect `output\PrizeGachaHome\preview.html` (scaled and native 256x256 on alpha checkerboard) for bubble ring/interior cleanliness, middle title JP erasure and rounded top-left card border, bottom subtitle margins, and pop-out alpha silhouette; test `precia build` (`prize-gacha` 30484 regression), `--banner <path>` with another 256x256 home banner, mutual-exclusion errors (`--kind prize-home --title-side left`, `--kind prize-gacha --banner ...`), non-interactive `apply` rejection, tamper detection on `preview.html`/`png`, no-overwrite protection, and interactive `APPLY` deployment via `Precia.bat`.
- Remaining Chores: Browser rendering check, `prize-gacha` 30484 regression run, `--banner` custom path test, CLI error-guard tests, interactive `APPLY` deployment, unit tests, lint/ruff, CI, and source-repo documentation updates remain unverified.

## Produced Locally

- Plan reference: [02_home_prize_gacha_banner_plan_v2.md](../Plans/02_home_prize_gacha_banner_plan_v2.md) (`bc3b2f3739e10bce1091e4515a346850b42e835b`).
- Quick checks passed: `py_compile` on all 5 new/modified Python modules, `scripts/check_modularity.py` (passed, zero warnings), and `python -B -m precia build --kind prize-home`.
- Generated locally under `output\PrizeGachaHome\`: `banner_10426 [BC96EE5895-0FEFE415BC].png` (`256 x 256` RGBA, pixel-identical alpha channel vs original JP), `clean.png`, `preview.html`, and `review.json` (`bubble_interior_px: 2303`, `mid_inpaint_px: 7238`, `bot_inpaint_px: 9331`, `warning: null`).
- EN PNG SHA-256: `94bc74dcec1330065a73c8bebffec58f046bc06cc0cf3bb12a83df6f9edc17f0`
- Preview HTML SHA-256: `d77878f0bfcc1a3d6aaa6e68caac37b79c729cc00bf97ec40b604c02ca319d22`
- No PNG was installed into `PriconneRe-TL`. Typing `APPLY` after visual review authorizes only:

```text
C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha\banner_10426 [BC96EE5895-0FEFE415BC].png
```
