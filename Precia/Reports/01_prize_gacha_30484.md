# PrizeGacha 30484 | Implementation handoff

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Local Precia source based on `7361935`. `Precia.bat` runs build, preview and interactive apply. `cli/main.py` handles commands and approval. `build.py` uses the supplied 30484 and 129531 pair. `core/alignment.py` matches the artwork, `core/prize_gacha.py` detects the title side, reconstructs the background and composites the English layers. `preview/comparison.py` embeds JP and EN in one HTML file. `integrations/retl_deployer.py` checks the reviewed bytes and preserves the filename. `config.example.json` uses `Template`. Local `config.json` points to `C:\[Gacha]\PriconneRe-TL`.
- Test Focus: Double-click from outside the checkout, check left JP and right EN at native size, inspect seams and alpha, override the title side, check a low-confidence warning, cancel, change a reviewed file, and confirm that an existing different PNG cannot be overwritten. Verify installation only with human approval.
- Remaining Chores: BAT execution, browser rendering, interactive approval and deployment remain unverified. Tests, lint, CI and source documentation were not run or updated. The CLI targets the supplied sample only. [Cache observations](../Research/01_prize_gacha_local_assets.md) are separate from the build. Arbitrary input selection and Kyouka search are outside this delivery.

## Produced locally

The build function generated `clean.png`, the hashed EN PNG, `preview.html` and `review.json` in `output\PrizeGacha`. Visual inspection of the generated images showed a left title, clear face and intact frame. The visible patch correlation was 0.96348. One syntax check passed for all six changed Python modules.

EN PNG SHA-256 is `b1da01a064e1a6269bda0966ed22e726757e2a2b80905f17ce7398d51931638a`.

No PNG was installed. Typing `APPLY` after review authorizes this destination only.

```text
C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha\gacha_banner_30484 [5E6036A78A-7F37E127BA].png
```
