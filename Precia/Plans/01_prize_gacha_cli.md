# Precia PrizeGacha CLI

First, rebuild banner 30484 from the supplied clean artwork, review the English result and save the approved PNG in PriconneRe-TL. This is the first end-to-end case for [Precia at 7361935](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9). See the [initial brief](../Comms/00_initial_brief.md).

## First case and final output

1. Run `precia build` with no path arguments. Read `gacha_banner_30484 [5E6036A78A-7F37E127BA].png`, `still_unit_129531.png` and `Template/` from the Precia checkout.
2. Open the standalone HTML preview. Show the original JP on the left, generated EN on the right and alignment confidence. Keep the candidate local to Precia during review.
3. Run `precia apply` and confirm after visual inspection. Write the reviewed PNG directly to this exact destination, preserving the full filename.

```text
C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha\gacha_banner_30484 [5E6036A78A-7F37E127BA].png
```

The target folder was empty when checked. Leave the files in the parent folder alone. Cancelling approval leaves PriconneRe-TL unchanged.

## Proposed reconstruction

- Find the scale and position of the clean still from visible artwork. Exclude the JP graphics and frame from matching. Keep the original 256 × 128 canvas, rounded frame and transparency.
- Replace the JP lettering, glow, badge and ornaments with aligned artwork. For 30484, place `Prize_Decor_1.png` and `Prize_canChose_2.png` behind `Prize_Text_1.png` on the left. Check for seams, remaining JP marks and changes to the face.
- Detect the title side automatically. For a right-side title use `Prize_canChose_1.png`. Allow `--title-side left` or `--title-side right` to correct the layout without changing automatic alignment.
- Warn about a plausible low-confidence fit in the preview and allow explicit approval. Block deployment if no usable alignment exists.

## Proposed module boundaries

The existing `cli/` handles arguments and confirmation. A small build function connects the steps. Keep alignment and compositing in `core/`, with PrizeGacha masks and placement in their own module. Use `preview/` for HTML and `integrations/` for local artwork discovery and the final copy. Correct the template path to `Template/` and append `PrizeGacha` once to the configured gacha directory.

## Other agreed inputs

Keep automatic alignment reusable for other supplied PrizeGacha pairs. When only a JP banner is supplied, search the local Kyouka cache visually. Accept an optional character name, alias or artwork ID to narrow the search. The bundled sample already has its matching still and needs no lookup.

Drag-and-drop, automatic banner type detection, other banner types and live downloads are outside this first workflow.
