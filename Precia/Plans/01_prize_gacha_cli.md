# Precia PrizeGacha CLI

Give translators a default CLI workflow to rebuild a Japanese PrizeGacha banner from clean artwork, review the English result, and deploy the approved PNG. Start with [Precia at 7361935](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9) and the [initial brief](../Comms/00_initial_brief.md).

## In scope

- Use the root sample `gacha_banner_30484 [5E6036A78A-7F37E127BA].png` and `still_unit_129531.png` through default paths. The banner and unit IDs differ.
- Automatically find the crop and scale for each supplied PrizeGacha banner and matching clean artwork. Use 30484 as the first acceptance case. A fixed crop for that pair would miss the requirement.
- Match the JP framing with clean art and composite the English PrizeGacha layers from `Template/`. Check for visible Japanese lettering, seams, and misplaced overlays.
- Generate a standalone HTML comparison with the original JP on the left, generated EN on the right, and alignment confidence for the reviewer.
- Require visual review and explicit `precia apply` confirmation. Preserve the full filename and both hashes when copying the approved PNG to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`.
- Keep PrizeGacha layout rules separate from shared image processing, CLI prompts, HTML preview, and deployment so another banner type can reuse the workflow.

## Proposed reconstruction

The [JP sample](https://github.com/ImaterialC/Precia-banner-printer/blob/7361935a55a432444a9a5c9ff3daf940bf3a3df9/gacha_banner_30484%20%5B5E6036A78A-7F37E127BA%5D.png) is 256 × 128 with rounded corners. The clean still is 1408 × 792 and opaque. The [template pieces](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9/Template) provide a title, ornaments and two badge variants. They do not include the frame.

Estimate scale and position from visible artwork. Exclude the frame and likely JP graphics from the match. Check the result against visible detail elsewhere, then use the aligned still to replace the lettering, glow, badge and ornaments. Keep the original frame and transparency.

### Choosing the title side

Two existing English banners suggest the following placements. They are visual references. Verifying alignment needs matching JP originals and clean artwork.

| Existing EN example | Title | Character | Proposed badge |
| --- | --- | --- | --- |
| [30476](https://github.com/ImaterialC/PriconneRe-TL/blob/093d66d40fa84049bc32a03f54d284519525586a/src/BepInEx/Translation/en/Texture/BannerGacha/gacha_banner_30476%20%5B47F755F23B-A5EDFA1769%5D.png) | Left, like JP 30484 | Right | `Prize_canChose_2.png`, tail points right |
| [30479](https://github.com/ImaterialC/PriconneRe-TL/blob/093d66d40fa84049bc32a03f54d284519525586a/src/BepInEx/Translation/en/Texture/BannerGacha/gacha_banner_30479%20%5B3C4DA02260-E90F6241EC%5D.png) | Right | Left | `Prize_canChose_1.png`, tail points left |

Try both title positions within PrizeGacha. Compare the artwork fit and where the original graphics differ from the fitted still. If neither side wins clearly, ask for the title side. Place the selected badge and ornaments behind the same readable title. Switching sides should never mirror the lettering.

## Open questions

- Should Precia infer the title side, or should the operator select it for each pair?
- How should the workflow handle an uncertain artwork match after the side is known?
- How should the default local inputs fit with Kyouka sync and discovery?
- What should apply do if the destination already contains a different PNG with the same name?

## Out of scope

Drag-and-drop, additional banner types, and automatic banner type detection are for later releases.
