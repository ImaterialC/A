# Precia PrizeGacha CLI

Give translators a default CLI workflow to rebuild a Japanese PrizeGacha banner from clean artwork, review the English result, and deploy the approved PNG. Start with [Precia at 7361935](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9) and the [initial brief](../Comms/00_initial_brief.md).

## In scope

- Use the root sample `gacha_banner_30484 [5E6036A78A-7F37E127BA].png` and `still_unit_129531.png` through default paths. The banner and unit IDs differ.
- Match the JP framing with clean art and composite the English PrizeGacha layers from `Template/`. Check for visible Japanese lettering, seams, and misplaced overlays.
- Generate a standalone HTML comparison with the original JP on the left, generated EN on the right, and alignment confidence for the reviewer.
- Require visual review and explicit `precia apply` confirmation. Preserve the full filename and both hashes when copying the approved PNG to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha`.
- Keep PrizeGacha layout rules separate from shared image processing, CLI prompts, HTML preview, and deployment so another banner type can reuse the workflow.

## Open questions

- Should the first release fit another same-layout banner and still automatically, or may it use crop settings calibrated for this sample?
- How should the workflow choose between the two `Prize_canChose` assets and handle uncertain alignment?
- How should the default local inputs fit with Kyouka sync and discovery?
- What should apply do if the destination already contains a different PNG with the same name?

## Out of scope

Drag-and-drop, additional banner types, and automatic banner type detection are for later releases.
