# Misora dialogue fitting and ADV commands

Help translators predict when the client will shrink a dialogue box. Publish the evidence and editor design in `2026-12-26_Dialogue_Resize_Formula_And_Command_Design.md` after planning.

## In scope

- Use [prior research](2026-12-26_ADV_Commands_And_Resize_Formula_Research.md) and Misora v1.5.2 at 13038ba3. Keep Misora, PriconneRe-TL, bundles and images read-only. Use Pillow with `py -3.12 -B` and verify zero new Misora bytecode files.
- For all 30 images record digit and line counts, first-line width, glyph height, pitch and span. Separate visible Normal and Emphasis frame bounds from inferred text limits.
- Compare integer font steps, continuous scaling and width scaling against all 27 sweeps. Report prediction errors and identify the smallest captures needed to distinguish remaining models across sizes, windows and spacing. The prior study left native defaults and geometry open.
- Compare the old 54/59/66/74 tiers and four/five-line rules with measurements. Use the measured thresholds for visual ruler predictions only. Preserve all existing line breaks. Cover Tier 1 overlay loss and Tier 2 highlighting separately.
- Assess phased command naming and editing for IDs 36, 85, 41, 113 and 121–123. Preserve AST contracts, .v2.txt round-trips and PA-04 continuations. Deliver design only.

## Visual calibration

Compare 57 versus 58 digits and 67 versus 68 at fixed line count, then compare three, four and five lines at matched widths where available. Treat these breakpoints and the proposed 72 and 95–96 digit equivalents as hypotheses.

Measure frame edges independently of text ink. Record changes in digit advance, glyph height and pitch across each boundary. Give an interval when adjacent samples are missing and flag any cases where several mechanisms predict the same pixels. Exclude automatic line breaking from this investigation.

## Font size as an input

Derive the formula from observed pixels and the requested size S in command 36. Track the requested size, final rendered size and measured ink height separately. The prior study documents explicit returns to 23 in 3012001 and 2102099. The operator confirmed S = 23 for every digit sweep image. Use the shortest unshrunk sample as a relative reference after checking for a stable plateau. Predictions for other requested sizes remain extrapolations until independently tested. Compare identical text at known sizes without overflow to isolate the size conversion from shrinking.
