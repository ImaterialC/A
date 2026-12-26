# Precia PrizeGacha CLI

Give translators a default CLI workflow to rebuild a Japanese PrizeGacha banner from clean artwork, review the English result, and deploy the approved PNG. Start with [Precia at 7361935](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9) and the [initial brief](../Comms/00_initial_brief.md).

## In scope

- Use the root sample `gacha_banner_30484 [5E6036A78A-7F37E127BA].png` and `still_unit_129531.png` through default paths. The banner and unit IDs differ.
- Automatically find the crop and scale for each supplied PrizeGacha banner and matching clean artwork. Use 30484 as the first acceptance case. A fixed crop for that pair would miss the requirement.
- Detect whether the PrizeGacha title belongs on the left or right. Let the operator override that choice while keeping artwork alignment automatic.
- Match the JP framing with clean art and composite the English PrizeGacha layers from `Template/`. Check for visible Japanese lettering, seams, and misplaced overlays.
- Generate a standalone HTML comparison with the original JP on the left, generated EN on the right, and alignment confidence for the reviewer.
- Require visual review and explicit `precia apply` confirmation. Preserve the full filename and both hashes when copying the approved PNG to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`.
- Keep PrizeGacha layout rules separate from shared image processing, CLI prompts, HTML preview, and deployment so another banner type can reuse the workflow.

## Proposed reconstruction

The [JP sample](https://github.com/ImaterialC/Precia-banner-printer/blob/7361935a55a432444a9a5c9ff3daf940bf3a3df9/gacha_banner_30484%20%5B5E6036A78A-7F37E127BA%5D.png) is 256 × 128 with rounded corners. The clean still is 1408 × 792 and opaque. The [template pieces](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9/Template) provide a title, ornaments and two badge variants. They do not include the frame.

Estimate scale and position from visible artwork. Exclude the frame and likely JP graphics from the match. Check the result against visible detail elsewhere, then use the aligned still to replace the lettering, glow, badge and ornaments. Keep the original frame and transparency.

### Choosing the title side

The side always refers to the title. The JP originals and the existing English translations agree on placement. The badge choices below follow the direction of the bubble tail in the translations.

| Existing EN example | Title | Character | Proposed badge |
| --- | --- | --- | --- |
| [30476](https://github.com/ImaterialC/PriconneRe-TL/blob/093d66d40fa84049bc32a03f54d284519525586a/src/BepInEx/Translation/en/Texture/BannerGacha/gacha_banner_30476%20%5B47F755F23B-A5EDFA1769%5D.png) | Left, like JP 30484 | Right | `Prize_canChose_2.png`, tail points right |
| [30479](https://github.com/ImaterialC/PriconneRe-TL/blob/093d66d40fa84049bc32a03f54d284519525586a/src/BepInEx/Translation/en/Texture/BannerGacha/gacha_banner_30479%20%5B3C4DA02260-E90F6241EC%5D.png) | Right | Left | `Prize_canChose_1.png`, tail points left |

**Automatic placement with manual override.** Detect the side from the JP graphics by default. An explicit choice takes precedence even when the detector is confident. Keep artwork quality separate from layout confidence. A side override cannot make a poor crop reliable.

**Proposed CLI.** Run `precia build` for the sample. If the title lands on the wrong side, rerun with `precia build --title-side left` or `precia build --title-side right`. Recompute the fit with the selected mask and generate a new comparison. Show the side and whether it came from detection or an override.

**Proposed detection.** Compare the JP title and badge shapes on both sides, then check each candidate against the visible artwork. If the layout is ambiguous, explain how to specify a side. Anchor the badge and ornaments behind the title without flipping the lettering or artwork.

### Evidence for future alignment checks

Keep the hashed root 30484 as the reference for its preview, frame, alpha and deployment name. Two additional local JP examples cover both layouts. Under `D:\CDN\a`, the banner path is `gacha\banner\gacha_banner_<banner>.png` and the still path is `bg\still_unit_bundleroot\still_unit_<unit>\still_unit_<unit>.png`.

| JP banner | Clean still | Expected behavior |
| --- | --- | --- |
| 30484 | 129531 | Detect a left title and keep the exact hashed sample name. |
| 30476 | 139031 | Detect a left title on a different character. |
| 30479 | 130131 | Detect a right title with the badge above it. |
| 30482 | — | This is Focus Gacha. A shared filename prefix alone cannot establish PrizeGacha support. |

The additional JP files lack XUnity suffixes. Use them for local alignment and preview checks only. Never borrow hashes from an English translation. The pairs were identified visually. Alignment accuracy remains unmeasured.

### Proposed handling of uncertain matches

If a plausible crop has weak evidence, show the candidate in the comparison with a warning and explain the weak evidence. The choice of whether to allow approval remains open. If no usable crop exists, report the failure without presenting a deployable result.

## Open questions

- Should a plausible but low-confidence crop be preview-only or eligible for approval after an explicit warning?
- How should the default local inputs fit with Kyouka sync and discovery?
- What should apply do if the destination already contains a different PNG with the same name?

## Out of scope

Drag-and-drop, additional banner types, and automatic banner type detection are for later releases.
