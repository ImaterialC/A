# Invitation — Independent Quria Calibration Design Review

You are invited to independently review the revised Quria Name + VA renderer calibration plan in the attached `quria(1).txt`. Evaluate its design on the evidence, without assuming that the Lead AI's previous review or the revised plan is correct.

## Context

Quria Texture Studio is a Python/Pillow localization toolchain. The plan proposes calibrating its Name + VA renderer against six clean Global PNG reference pairs, spanning four characters and two palettes, while preserving the existing Round 6A default. It proposes grouped cross-validation, a deterministic search, independent archive regression, numerical adoption gates, visual review, and a separation between core implementation and subsequent test execution. No coding or production activation is authorized by this review.

Repository: https://github.com/ImaterialC/Quria-Texture-Studio

Reported baseline: `main@f3ec447bce2c2afa12ab091a9901b9e207274fd1` (`v0.1.6`). Inspect the pinned source through authorized GitHub access if available, especially `src/quria/core/typography.py`, `src/quria/modules/name/qc.py`, and the existing tests. If access or raw PNGs are unavailable, distinguish source-backed findings, plan-internal findings, and unverified claims. Do not invent test results or treat the historical baseline as proof of current HEAD.

## Goal

Determine whether the revised plan is ready for core implementation, needs a focused revision, or should be simplified before proceeding. In particular, independently assess:

- Whether the sample size and reference measurements support the proposed calibration and generalization claims, including the limitations of Global fallback archive evidence.
- Whether the loss definition, candidate selection, cross-validation, and adoption gates are mathematically coherent and capable of selecting a useful profile without data leakage or metric gaming.
- Whether the 5,000-profile shared budget, staged search, checkpointing, reporting, and partition isolation are proportionate to the actual rendering problem; identify any simpler design that preserves essential safeguards.
- Whether the proposed Name/VA layer measurements are identifiable and reproducible from flattened reference PNGs, and what evidence would be needed to verify them.
- Whether font portability, Round 6A compatibility, existing Name invariants, and Serif isolation are sufficiently protected.
- Whether the implementation-versus-testing handoff is practical and appropriately quota-efficient.

Prioritize material findings. Preserve sound decisions and avoid inventing new requirements just to disagree. Provide an explicit verdict, evidence, the smallest necessary revision delta if any, and any limitations of your review. Do not implement code or mutate repositories.

## Output

Deliver the complete review as a downloadable Markdown (.md) report and a brief summary in ordinary chat text. If file export is genuinely unavailable, return the entire report in a single non-nested plain-text code block, with a short summary outside it. Do not fabricate evidence, tests, or download links.
