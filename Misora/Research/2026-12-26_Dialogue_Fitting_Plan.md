# Misora dialogue fitting and ADV commands

Help translators predict when the client will shrink a dialogue box. Publish the evidence and editor design in `2026-12-26_Dialogue_Resize_Formula_And_Command_Design.md` after planning.

## In scope

- Use [prior research](2026-12-26_ADV_Commands_And_Resize_Formula_Research.md) and Misora v1.5.2 at 13038ba3. Keep Misora, PriconneRe-TL, bundles and images read-only. Use Pillow with `py -3.12 -B` and verify zero new Misora bytecode files.
- For all 30 images record digit and line counts, first-line width, glyph height, pitch and span. Separate visible Normal and Emphasis frame bounds from inferred text limits.
- Compare integer font steps, continuous scaling and width scaling against all 27 sweeps. Report prediction errors and identify the smallest captures needed to distinguish remaining models across sizes, windows and spacing. The prior study left native defaults and geometry open.
- Compare the old 54/59/66/74 tiers and four/five-line rules with measurements. Propose shared sizing for both rulers and Smart Auto Word Wrap. Cover Tier 1 overlay loss and Tier 2 highlighting separately.
- Assess phased command naming and editing for IDs 36, 85, 41, 113 and 121–123. Preserve AST contracts, .v2.txt round-trips and PA-04 continuations. Deliver design only.

## Open questions

- When a command combination lacks calibration, should Smart Auto Word Wrap preserve breaks, offer an estimated wrap on request, or apply an estimate automatically?
