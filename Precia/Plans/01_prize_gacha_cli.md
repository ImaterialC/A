# Precia PrizeGacha CLI

Give translators a default CLI workflow to rebuild a Japanese PrizeGacha banner from clean artwork, review the English result, and deploy the approved PNG. Start with [Precia at 7361935](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9) and the [initial brief](../Comms/00_initial_brief.md).

## In scope

- Use the root sample `gacha_banner_30484 [5E6036A78A-7F37E127BA].png` and `still_unit_129531.png` through default paths. The banner and unit IDs differ.
- Accept local files. Given a JP banner alone, search downloaded Kyouka artwork visually and offline. A character name, alias or artwork ID can narrow the search. All hints are optional.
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

## Review and approval

**Plausible crop with low confidence.** Show the generated EN beside the original JP. Explain the uncertainty in the HTML and repeat the warning during `precia apply`. Allow the reviewer to explicitly accept that flagged result after visual inspection. Declining or cancelling leaves the destination untouched.

**Failed alignment.** If no usable crop exists, explain the failure and block deployment. A title override only changes the layout. Approval of a warning cannot supply missing artwork, an incomplete crop or a missing filename suffix.

**Proposed evidence.** Report how much visible artwork supports the match, how well details line up outside the search region, and whether a competing crop scored almost as well. Calibrate warnings with real pairs and deliberately mismatched examples before choosing thresholds. A close second match can justify a warning. A crop that leaves part of the repair area uncovered cannot produce a complete result.

## Proposed input workflow

The [CLI](https://github.com/ImaterialC/Precia-banner-printer/blob/7361935a55a432444a9a5c9ff3daf940bf3a3df9/src/precia/cli/main.py) currently prints a success message for every command. The [config loader](https://github.com/ImaterialC/Precia-banner-printer/blob/7361935a55a432444a9a5c9ff3daf940bf3a3df9/src/precia/config.py) requires Kyouka and truth state keys even for local work. The [example](https://github.com/ImaterialC/Precia-banner-printer/blob/7361935a55a432444a9a5c9ff3daf940bf3a3df9/config.example.json) points to `templates` and a sibling TL checkout. Neither path matches this setup.

### Default paths and explicit files

| Proposed input | Source of artwork |
| --- | --- |
| `precia build` | Use the root 30484 and 129531 pair and `Template/` from the editable checkout. No cache needed. |
| `precia build --banner <jp> --art <still>` | Use both files as supplied. Never silently substitute a cached copy. |
| `precia build --banner <jp>` | Search downloaded Kyouka artwork visually. Keep the supplied JP pixels and filename. |
| `precia build --banner <jp> --character "<name or alias>"` | Prioritize stills for matching characters and costume variants. |
| `precia build --banner <jp> --art-id 129531` | Look for that artwork ID and verify the image fit. |

Resolve relative Precia settings from the local config file. Store this machine's TL root in ignored `config.json` and require that root for deployment. Name hints may also use its glossary when available. If discovery fails, show how to set the cache location or pass `--art`. Never fall back to the sample for a different banner.

### Finding clean artwork offline

**Local evidence.** The installed Kyouka checkout at `d3edce9` uses `kyouka_config.json` with `output_dir` set to `D:\CDN` and nested extraction enabled. [Kyouka's path resolver](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/d3edce99ada37aa03d697eb14b4b87b9a8fe2535/src/config.py#L341-L347) anchors relative output paths at its application directory.

The local `a\bg\still_unit_bundleroot` tree contains 670 PNGs. Of these, 433 match `still_unit_<digits>.png` across 430 distinct filenames. Other files include masks and effects. Two copies of `still_unit_100761.png` have different sizes. The cached 129531 and the supplied still have identical SHA-256 digests.

**Automatic visual search with optional hints.** A banner alone is sufficient to start discovery. An explicit artwork file bypasses search and still goes through alignment.

**Proposed cache adapter.** Let a Precia cache path override the Kyouka setting. Read only local files. Retain distinct files with the same basename and collapse identical copies by content. Do not infer the artwork ID from the banner number, unit ID or parent directory.

**Proposed ranking.** Start with `still_unit_<digits>.png` files. The cache also has `unit_plate_129531.png`. Treat it as a separate asset family. A shared number does not establish that two files have the same crop. Exclude masks and effects.

1. Use optional hints to prioritize candidates. For names and aliases, consult the local Canonical Glossary v4 manifest and relevant domains together with [Kyouka's offline alias resolver](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/d3edce99ada37aa03d697eb14b4b87b9a8fe2535/src/cli.py#L1255-L1286). Keep all plausible variants. If a hint cannot be resolved or yields no plausible fit, explain why and expand to the full local search.
2. Compare visible JP details against reduced images at several scales and positions for both title sides. A whole-image comparison could miss a small crop. Keep reusable data under Precia's `_work/` and refresh entries when source files change.
3. Run full alignment on the strongest candidates. Show a clear winner with its source path. If distinct files tie, show ranked choices and let the operator select one. Without an interactive terminal, report the choices and accept a rerun with `--art`. If no match is usable, request the matching still.

Measure search time with and without a saved index. Check whether all three known stills reach the shortlist without hints and whether an incorrect hint can recover. These are future checks. No ranking or speed measurements are available yet.

## Final output in PriconneRe-TL

The approved sample goes to this exact path.

```text
C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Texture\BannerGacha\PrizeGacha\gacha_banner_30484 [5E6036A78A-7F37E127BA].png
```

The destination directory exists and was empty at inspection. The older 30476 and 30479 translations in the parent directory are visual references only. Leave them in place. Neither file conflicts with the sample. Only the exact destination path inside `PrizeGacha` can be overwritten.

### Proposed review flow

1. `precia build` stages the candidate, standalone HTML and review record under Precia's `_work/<run>/`. Embed the original and candidate in the HTML. The record identifies the inputs, title side, fit, warnings and file digests.
2. `precia apply <run>` checks that the preview and candidate still match the record. Show the full PriconneRe-TL destination and warnings. Obtain explicit confirmation of visual review. If the files change, require a fresh review.
3. After approval, write the reviewed PNG directly to the final path above. Keep review files out of the translation tree. Construct the path from the configured TL root, the existing gacha subdirectory, the single `PrizeGacha` segment and the complete original basename. No manual copy is needed.

For a repeat run, leave identical bytes untouched. If a different PNG exists at that exact path, the proposed apply prompt explicitly names the replacement. Reject or cancel without changing the file. If the destination changes during review, ask for a new review before replacing it.

## Open questions

- On a repeat run with different content at the exact final path, is explicit replacement approval in the apply prompt sufficient?

## Out of scope

Live Kyouka truth refresh, network discovery and downloads belong to a later sync workflow. Drag-and-drop, additional banner types and automatic banner type detection are also for later releases.
