# Quria Serif Part 1 re-verification result

Date: 2026-12-18
Assignment: [Serif Part 1 re-verification](https://github.com/ImaterialC/A/blob/fe2c6d85d72b142bc7a0f610a8a9bde0ef2c2c05/Quria/Comms/2026-12-18-serif-part-1-reverification.md)
Clarification: [Lead clarification](https://github.com/ImaterialC/A/blob/a7e500a7d646bcab991b2ae3ae811abc4fcd8a20/Quria/Comms/2026-12-18-serif-part-1-reverification-clarification.md)

## Verdicts

- **Part 1: PASS.** Confirmed the `chara_serif_141001.png` JP and loose-root fixture setup/cleanup and both assertions (`UNORGANIZED_ROOT_MANUAL`; no output path). The external-reference case remains distinct from the root human override. The verbose pytest run passed, including `TestSerifDimensions.test_mixed_sources_and_manual_priority`; routing and the explicit validator test for rejecting Root/Manual sources for Global or Re_Fit passed. Offscreen unittest discovery also passed. No assertion or source edits were made.
- **Synthetic provenance: UNVERIFIED.** Current Quria `_work/quria_serif/reports/Draft_Rendered/` contains 0 PNGs. The active destination has 1,179 `Re_Image` PNGs (plus 502 Crunchyroll and 98 Global PNGs); no `Manual`, `Re_Color`, or `Re_Fit` directory is present. The current 1,277-row Quria manifest has 0 output paths, 0 output hashes, and 0 rows marked draft-rendered. Two existing prior run manifests have 193 output paths/hashes each, and one has 318; they do not establish an authoritative 759-file render set. Thus no defensible current working-tree set/hash comparison or coverage mapping to the 759 destination files could be made. No files were regenerated or moved.
- **AlphaSwap semantics: UNVERIFIED.** Installed `src/BepInEx/plugins/AlphaSwap.dll` is 10,752 bytes, SHA-256 `AAA85B40AE986025B53BA8853DEA16DAD2EB687AA6FCB0DDB9FEE9E695A71245`; Windows file and product versions report `0.0.0.0`. `local.alphaswap.cfg` identifies AlphaSwap v1.0.0, prefixes include `chara_serif_`, and `ExtraFolders` defaults to `BepInEx\Translation\{Lang}\Other\Alpha` with subfolders noted as included. The available plugin runtime audit explicitly excludes AlphaSwap. No matching source or authoritative behavior evidence was found, so recursive actual load scope, ignored paths, case handling, hash-suffix key normalization, and collision behavior remain unresolved against Quria validator assumptions. Lead follow-up needs authoritative source/evidence for those behaviors; no decompilation/install or runtime launch was performed.

## Verification and preservation

- Quria `HEAD` and `origin/main`: `f3ec447bce2c2afa12ab091a9901b9e207274fd1`; version `0.1.6`.
- `python -m pytest -v` with `QT_QPA_PLATFORM=offscreen`, `PYTHONPATH=src`: exit 0; **96 passed, 46 subtests passed** (43.65s). The target regression ran within this invocation; no extra targeted invocation was made.
- `python -m unittest discover -s tests -v` with the same environment: exit 0; **84 tests passed** (37.301s).
- Working-tree status before and after: **1,673 entries** (32 modified, 1,555 deleted, 86 untracked). No Quria tracked changes or asset operations were made during this assignment. The configured local Serif `Manual/` directory is absent.
- The GitHub CLI was unauthenticated in the prior startup check, so open PR and CI state remains unverified; this did not block local verification.

No migration, promotion, source publication, or authorization to change runtime policy is implied.
