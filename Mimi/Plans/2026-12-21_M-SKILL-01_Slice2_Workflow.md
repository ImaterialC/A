# M-SKILL-01 Slice 2 — Skill Effect workpacks and staging

Mimi should take a real batch of Skill Effect popups from translation assignment to XUAT files the owner can audit. A Web AI user and a local Agent should receive the same evidence for each translation.

## In scope

- Dispatch complete popups as ZIP bundles for high-reasoning Web AI or as jobs under the isolated Agent worker directory. Keep ordinary dialogue jobs unchanged.
- Include the Japanese skill description, cast time, ordered actions, parameters, durations, radii, ranges and targets from the extracted MasterDB. Keep each value tied to its source action.
- Import English and validate clause coverage, value tokens, conditions and tags without dialogue line or length limits. Mimi controls capture references and rule syntax.
- Compile standard `r:"^...$"=` rules into separate unit files and one `Shared.txt`. For identical inputs with the same meaning, keep common wording and flag omitted conflicting metadata. Hold incompatible meanings or bindings.
- Stage files for audit. Keep deployment, optional merge and undo for later. Use real workpacks without another synthetic pilot or manual live-trace prerequisite.

## Open questions

- Should validated translations go straight into a draft tree for file review, or should a reviewer approve them before Mimi writes any rules? The first option lets the owner inspect the actual output in one pass.
- How should the operator choose units and batch sizes for Web AI and Agent work?
- When part of a return needs correction, which results should Mimi keep and how should it show gaps at audit time?

## Basis

Use [Mimi main at 769e0fff](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/769e0fff8c037bff474923d51a99e8777c376ca9/src/mimi) and the [master plan](https://github.com/ImaterialC/A/blob/0bad5c4c11380b7963bf40efec539ecd42053e25/Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md). This slice brings separate skill file staging forward from Slice 3. The [gate closure](../Reports/2026-12-21_M-SKILL-01_LiveTrace_Waived_And_Anchor_Fix.md) and [PR 19 verification](../Reports/2026-12-21_M-SKILL-01_PR19_Anchor_Fix_Verification.md) supersede the earlier trace requirement. Use KururuX, DaringTact, AlmondEye and GoldenShip in the [pinned Character folder](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character) as style references.
